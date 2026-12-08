from typing import List, Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import psycopg
from app.database import get_db, handle_pg_error

router = APIRouter(prefix="/solicitudes", tags=["Solicitudes (ACID)"])


class VehiculoItem(BaseModel):
    matricula: str = Field(..., max_length=10)
    tipo_vehiculo: Literal["Camioneta", "Moto", "Combi"]


class EquipoItem(BaseModel):
    codigo_equipo: str = Field(..., max_length=10)
    tipo_equipo: Literal["Mochila fumigadora", "Motosierra"]


class SolicitudCreate(BaseModel):
    codigo_trabajador: int
    tipo_de_solicitud: Literal["Vehiculo", "Equipo", "Mixta"]
    motivo_de_solicitud: str = Field(..., max_length=50)
    tiempo_uso: Optional[float] = Field(None, gt=0)
    vehiculos: List[VehiculoItem] = []
    equipos: List[EquipoItem] = []


@router.get("/")
def listar_solicitudes(db: psycopg.Connection = Depends(get_db)):
    query = """
        SELECT
            s.id_solicitud,
            s.codigo AS codigo_trabajador,
            t.reponsable_de_zona AS solicitante,
            t.zona,
            s.tipo_de_solicitud,
            s.motivo_de_solicitud,
            s.tiempo_uso,
            COALESCE(
                json_agg(DISTINCT jsonb_build_object('matricula', sv.matricula, 'tipo_vehiculo', sv.tipo_vehiculo))
                FILTER (WHERE sv.matricula IS NOT NULL), '[]'
            ) AS vehiculos_asignados,
            COALESCE(
                json_agg(DISTINCT jsonb_build_object('codigo_equipo', se.codigo_equipo, 'tipo_equipo', se.tipo_equipo))
                FILTER (WHERE se.codigo_equipo IS NOT NULL), '[]'
            ) AS equipos_asignados
        FROM solicitud s
        JOIN trabajador t ON s.codigo = t.codigo
        LEFT JOIN solicitud_vehiculo sv ON sv.id_solicitud = s.id_solicitud
        LEFT JOIN solicitud_equipo se ON se.id_solicitud = s.id_solicitud
        GROUP BY s.id_solicitud, s.codigo, t.reponsable_de_zona, t.zona,
                 s.tipo_de_solicitud, s.motivo_de_solicitud, s.tiempo_uso
        ORDER BY s.id_solicitud DESC;
    """
    with db.cursor() as cur:
        cur.execute(query)
        return cur.fetchall()


@router.post("/", status_code=201)
def crear_solicitud_transaccional(data: SolicitudCreate, db: psycopg.Connection = Depends(get_db)):
    """
    Proceso crítico ACID:
    1. Inserta cabecera en SOLICITUD.
    2. Registra/vincula unidades en SOLICITUD_VEHICULO y/o SOLICITUD_EQUIPO.
    3. Confirma los recursos juntos o revierte la cabecera y todas las asignaciones.
    """
    tipo_recursos = {(True, False): "Vehiculo", (False, True): "Equipo", (True, True): "Mixta"}
    if tipo_recursos.get((bool(data.vehiculos), bool(data.equipos))) != data.tipo_de_solicitud:
        raise HTTPException(status_code=400, detail="Los recursos deben corresponder al tipo de solicitud.")
    if (len({v.matricula for v in data.vehiculos}) != len(data.vehiculos)
            or len({e.codigo_equipo for e in data.equipos}) != len(data.equipos)):
        raise HTTPException(status_code=400, detail="La solicitud contiene recursos repetidos.")

    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO solicitud (codigo, tipo_de_solicitud, motivo_de_solicitud, tiempo_uso)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id_solicitud, codigo, tipo_de_solicitud, motivo_de_solicitud, tiempo_uso;
                    """,
                    (data.codigo_trabajador, data.tipo_de_solicitud, data.motivo_de_solicitud, data.tiempo_uso),
                )
                solicitud = cur.fetchone()
                id_sol = solicitud["id_solicitud"]

                for v in sorted(data.vehiculos, key=lambda v: v.matricula):
                    cur.execute(
                        """
                        INSERT INTO solicitud_vehiculo (matricula, tipo_vehiculo, id_solicitud)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (matricula) DO UPDATE
                        SET id_solicitud = EXCLUDED.id_solicitud
                        WHERE solicitud_vehiculo.id_solicitud IS NULL
                          AND solicitud_vehiculo.tipo_vehiculo = EXCLUDED.tipo_vehiculo
                        RETURNING matricula;
                        """,
                        (v.matricula, v.tipo_vehiculo, id_sol),
                    )

                    if cur.fetchone() is None:
                        raise HTTPException(status_code=409, detail=f"Vehículo {v.matricula} ocupado o con otro tipo.")

                for e in sorted(data.equipos, key=lambda e: e.codigo_equipo):
                    cur.execute(
                        """
                        INSERT INTO solicitud_equipo (codigo_equipo, tipo_equipo, id_solicitud)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (codigo_equipo) DO UPDATE
                        SET id_solicitud = EXCLUDED.id_solicitud
                        WHERE solicitud_equipo.id_solicitud IS NULL
                          AND solicitud_equipo.tipo_equipo = EXCLUDED.tipo_equipo
                        RETURNING codigo_equipo;
                        """,
                        (e.codigo_equipo, e.tipo_equipo, id_sol),
                    )

                    if cur.fetchone() is None:
                        raise HTTPException(status_code=409, detail=f"Equipo {e.codigo_equipo} ocupado o con otro tipo.")

                return {
                    "mensaje": "Transacción confirmada (COMMIT)",
                    "solicitud": solicitud,
                    "vehiculos": [v.model_dump() for v in data.vehiculos],
                    "equipos": [e.model_dump() for e in data.equipos],
                }
    except HTTPException:
        raise
    except Exception as exc:
        handle_pg_error(exc)


@router.delete("/{id_solicitud}")
def anular_solicitud(id_solicitud: int, db: psycopg.Connection = Depends(get_db)):
    """Elimina la solicitud; gracias a ON DELETE SET NULL, los equipos y vehículos quedan libres."""
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    "DELETE FROM solicitud WHERE id_solicitud = %s RETURNING id_solicitud;",
                    (id_solicitud,),
                )
                row = cur.fetchone()
                if not row:
                    raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
                return {"mensaje": f"Solicitud {id_solicitud} eliminada; recursos liberados (SET NULL)."}
    except HTTPException:
        raise
    except Exception as exc:
        handle_pg_error(exc)