from datetime import date
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import psycopg
from app.database import get_db, handle_pg_error

router = APIRouter(prefix="/muestras", tags=["Muestras (ROM)"])


class MuestraCreate(BaseModel):
    n_ruta: str = Field(..., max_length=7)
    codigo_auxiliar: int
    n_muestra: int = Field(..., gt=0)
    fecha: Optional[date] = None
    procedencia: Literal["Planta", "Suelo"]
    especie: str = Field(..., max_length=20)
    cultivar: str = Field(..., max_length=20)


@router.get("/")
def listar_muestras(provincia: Optional[str] = None, db: psycopg.Connection = Depends(get_db)):
    query = """
        SELECT
            rom.id_registro,
            rom.n_ruta,
            r.provincia,
            r.semana,
            rom.n_muestra,
            rom.fecha,
            rom.procedencia,
            rom.especie,
            rom.cultivar,
            ax.codigo_auxiliar,
            t.reponsable_de_zona AS auxiliar_nombre
        FROM registro_oficial_muestras rom
        JOIN ruta r ON rom.n_ruta = r.n_ruta
        JOIN auxiliar ax ON rom.codigo_auxiliar = ax.codigo_auxiliar
        JOIN trabajador t ON ax.codigo_auxiliar = t.codigo
        WHERE (%s::text IS NULL OR r.provincia ILIKE %s)
        ORDER BY rom.id_registro DESC;
    """
    with db.cursor() as cur:
        cur.execute(query, (provincia, f"%{provincia}%" if provincia else None))
        return cur.fetchall()


@router.post("/", status_code=201)
def registrar_muestra(data: MuestraCreate, db: psycopg.Connection = Depends(get_db)):
    """Inserta muestra en ROM y actualiza el contador n_muestras en RUTA dentro de una transacción."""
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO registro_oficial_muestras
                        (n_ruta, codigo_auxiliar, n_muestra, fecha, procedencia, especie, cultivar)
                    VALUES (%s, %s, %s, COALESCE(%s, CURRENT_DATE), %s, %s, %s)
                    RETURNING *;
                    """,
                    (
                        data.n_ruta,
                        data.codigo_auxiliar,
                        data.n_muestra,
                        data.fecha,
                        data.procedencia,
                        data.especie,
                        data.cultivar,
                    ),
                )
                muestra = cur.fetchone()

                cur.execute(
                    """
                    SELECT n_ruta, n_muestras FROM ruta WHERE n_ruta = %s;
                    """,
                    (data.n_ruta,),
                )
                ruta_actualizada = cur.fetchone()
                return {"muestra": muestra, "ruta_actualizada": ruta_actualizada}
    except Exception as exc:
        handle_pg_error(exc)


@router.delete("/{id_registro}")
def eliminar_muestra(id_registro: int, db: psycopg.Connection = Depends(get_db)):
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    "DELETE FROM registro_oficial_muestras WHERE id_registro = %s RETURNING id_registro;",
                    (id_registro,),
                )
                row = cur.fetchone()
                if not row:
                    raise HTTPException(status_code=404, detail="Registro de muestra no encontrado.")
                return {"mensaje": f"Muestra {id_registro} eliminada."}
    except HTTPException:
        raise
    except Exception as exc:
        handle_pg_error(exc)