from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import psycopg
from app.database import get_db, handle_pg_error

router = APIRouter(prefix="/equipos", tags=["Equipos y Vehículos"])


class EquipoInventarioCreate(BaseModel):
    codigo_equipo: str = Field(..., max_length=10)
    tipo_equipo: Literal["Mochila fumigadora", "Motosierra"]
    id_solicitud: Optional[int] = None


class VehiculoFlotaCreate(BaseModel):
    placa: str = Field(..., max_length=10)
    n_ruta: str = Field(..., max_length=7)
    tipo_de_vehiculo: Literal["Camioneta", "Moto", "Combi"]
    nombre: Optional[str] = Field(None, max_length=50)
    kilometraje_inicial: float = Field(..., ge=0)
    kilometraje_final: float = Field(..., ge=0)


@router.get("/")
def listar_equipos(db: psycopg.Connection = Depends(get_db)):
    query = """
        SELECT
            se.codigo_equipo,
            se.tipo_equipo,
            se.id_solicitud,
            CASE WHEN se.id_solicitud IS NULL THEN 'DISPONIBLE' ELSE 'ASIGNADO' END AS estado_disponibilidad,
            t.reponsable_de_zona AS asignado_a,
            s.motivo_de_solicitud
        FROM solicitud_equipo se
        LEFT JOIN solicitud s ON se.id_solicitud = s.id_solicitud
        LEFT JOIN trabajador t ON s.codigo = t.codigo
        ORDER BY se.codigo_equipo;
    """
    with db.cursor() as cur:
        cur.execute(query)
        return cur.fetchall()


@router.post("/", status_code=201)
def registrar_equipo(data: EquipoInventarioCreate, db: psycopg.Connection = Depends(get_db)):
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO solicitud_equipo (codigo_equipo, tipo_equipo, id_solicitud)
                    VALUES (%s, %s, %s)
                    RETURNING codigo_equipo, tipo_equipo, id_solicitud;
                    """,
                    (data.codigo_equipo, data.tipo_equipo, data.id_solicitud),
                )
                return cur.fetchone()
    except Exception as exc:
        handle_pg_error(exc)


@router.get("/vehiculos")
def listar_vehiculos_flota(db: psycopg.Connection = Depends(get_db)):
    query = """
        SELECT
            v.placa,
            v.tipo_de_vehiculo,
            v.nombre AS conductor_asignado,
            v.kilometraje_inicial,
            v.kilometraje_final,
            (v.kilometraje_final - v.kilometraje_inicial) AS km_recorridos,
            r.n_ruta,
            r.provincia,
            r.semana
        FROM vehiculo v
        JOIN ruta r ON v.n_ruta = r.n_ruta
        ORDER BY v.placa;
    """
    with db.cursor() as cur:
        cur.execute(query)
        return cur.fetchall()


@router.post("/vehiculos", status_code=201)
def registrar_vehiculo_flota(data: VehiculoFlotaCreate, db: psycopg.Connection = Depends(get_db)):
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO vehiculo (placa, n_ruta, tipo_de_vehiculo, nombre, kilometraje_inicial, kilometraje_final)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING *;
                    """,
                    (
                        data.placa,
                        data.n_ruta,
                        data.tipo_de_vehiculo,
                        data.nombre,
                        data.kilometraje_inicial,
                        data.kilometraje_final,
                    ),
                )
                return cur.fetchone()
    except Exception as exc:
        handle_pg_error(exc)