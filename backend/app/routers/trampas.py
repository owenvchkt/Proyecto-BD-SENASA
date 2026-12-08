from datetime import date
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import psycopg
from app.database import get_db, handle_pg_error

router = APIRouter(prefix="/trampas", tags=["Trampas y ROT"])


class TrampaCreate(BaseModel):
    cd_trampa: str = Field(..., max_length=9)
    n_ruta: str = Field(..., max_length=7)
    tipo_trampa: Literal["JT", "ML"]
    estado: Literal["B", "M", "R", "C", "S"]
    codigo_inspector: int


class InspeccionTrampaROTCreate(BaseModel):
    cod_trampa: str = Field(..., max_length=11)
    cd_trampa_base: str = Field(..., max_length=9)
    codigo_tecnico: int
    fecha: Optional[date] = None
    exposicion: float = Field(..., gt=0)
    placa: str = Field(..., max_length=10)
    kilometraje_inicial: float = Field(..., ge=0)
    kilometraje_final: float = Field(..., ge=0)
    nuevo_estado_trampa: Literal["B", "M", "R", "C", "S"]


@router.get("/")
def listar_trampas(estado: Optional[str] = None, db: psycopg.Connection = Depends(get_db)):
    query = """
        SELECT
            tr.cd_trampa,
            tr.n_ruta,
            r.provincia,
            tr.tipo_trampa,
            tr.estado,
            tr.codigo_inspector,
            t.reponsable_de_zona AS inspector_nombre,
            tv.placa AS placa_inspector
        FROM trampas tr
        JOIN ruta r ON tr.n_ruta = r.n_ruta
        JOIN tecnico_vigilancia tv ON tr.codigo_inspector = tv.codigo_t_v
        JOIN trabajador t ON tv.codigo_t_v = t.codigo
        WHERE (%s::text IS NULL OR tr.estado = %s)
        ORDER BY tr.cd_trampa;
    """
    with db.cursor() as cur:
        cur.execute(query, (estado, estado))
        return cur.fetchall()


@router.post("/", status_code=201)
def crear_trampa(data: TrampaCreate, db: psycopg.Connection = Depends(get_db)):
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO trampas (cd_trampa, n_ruta, tipo_trampa, estado, codigo_inspector)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING *;
                    """,
                    (data.cd_trampa, data.n_ruta, data.tipo_trampa, data.estado, data.codigo_inspector),
                )
                return cur.fetchone()
    except Exception as exc:
        handle_pg_error(exc)


@router.post("/inspeccion-rot", status_code=201)
def registrar_inspeccion_rot(data: InspeccionTrampaROTCreate, db: psycopg.Connection = Depends(get_db)):
    """
    Transacción ACID multi-tabla:
    1. Inserta en registro_oficial_trampas (valída chk_rot_km: kilometraje_final >= kilometraje_inicial).
    2. Actualiza el estado operativo en trampas.
    3. Lee el kilometraje de vehiculo actualizado por el trigger del ROT.
    Si cualquier regla falla, PostgreSQL hace ROLLBACK total.
    """
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    "SELECT cd_trampa FROM trampas WHERE cd_trampa = %s FOR UPDATE;",
                    (data.cd_trampa_base,),
                )
                if cur.fetchone() is None:
                    raise HTTPException(status_code=404, detail=f"Trampa base '{data.cd_trampa_base}' no encontrada.")

                cur.execute(
                    """
                    INSERT INTO registro_oficial_trampas
                        (cod_trampa, cd_trampa_base, codigo_tecnico, fecha, exposicion, placa, kilometraje_inicial, kilometraje_final)
                    VALUES (%s, %s, %s, COALESCE(%s, CURRENT_DATE), %s, %s, %s, %s)
                    RETURNING *;
                    """,
                    (
                        data.cod_trampa,
                        data.cd_trampa_base,
                        data.codigo_tecnico,
                        data.fecha,
                        data.exposicion,
                        data.placa,
                        data.kilometraje_inicial,
                        data.kilometraje_final,
                    ),
                )
                rot = cur.fetchone()

                cur.execute(
                    """
                    UPDATE trampas
                    SET estado = %s
                    WHERE cd_trampa = %s
                    RETURNING cd_trampa, estado;
                    """,
                    (data.nuevo_estado_trampa, data.cd_trampa_base),
                )
                trampa = cur.fetchone()

                cur.execute(
                    """
                    SELECT placa, kilometraje_inicial, kilometraje_final
                    FROM vehiculo WHERE placa = %s;
                    """,
                    (data.placa,),
                )
                vehiculo = cur.fetchone()

                return {
                    "mensaje": "Inspección ROT registrada y estado/kilometraje sincronizados (COMMIT).",
                    "rot": rot,
                    "trampa_actualizada": trampa,
                    "vehiculo_actualizado": vehiculo,
                }
    except HTTPException:
        raise
    except Exception as exc:
        handle_pg_error(exc)