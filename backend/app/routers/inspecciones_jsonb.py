import json
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
import psycopg
from psycopg.types.json import Jsonb
from app.database import get_db, handle_pg_error

router = APIRouter(prefix="/inspecciones-jsonb", tags=["Módulo Híbrido NoSQL (JSONB)"])


class InspeccionJsonbCreate(BaseModel):
    n_ruta: str = Field(..., max_length=7)
    codigo_inspector: int
    datos: Dict[str, Any]


@router.post("/", status_code=201)
def crear_inspeccion_jsonb(payload: InspeccionJsonbCreate, db: psycopg.Connection = Depends(get_db)):
    """
    Almacena un documento consolidado de inspección de campo en JSONB.
    Ventaja híbrida: permite atributos variables por tipo de trampa/atrayente
    sin modificar el esquema relacional (ALTER TABLE), manteniendo integridad referencial
    en n_ruta y codigo_inspector.
    """
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO inspecciones_jsonb (n_ruta, codigo_inspector, datos)
                    VALUES (%s, %s, %s)
                    RETURNING id, n_ruta, codigo_inspector, datos, fecha_registro;
                    """,
                    (payload.n_ruta, payload.codigo_inspector, Jsonb(payload.datos)),
                )
                return cur.fetchone()
    except Exception as exc:
        handle_pg_error(exc)


@router.get("/")
def buscar_inspecciones_jsonb(
    provincia: Optional[str] = Query(None, description="Filtra dentro de datos->'ruta'->>'provincia' usando operador @> (GIN)"),
    estado_trampa: Optional[str] = Query(None, description="Filtra inspecciones que contengan trampas en estado B/M/R/C/S"),
    db: psycopg.Connection = Depends(get_db),
):
    """
    Consulta acelerada por el índice GIN (idx_inspecciones_jsonb_datos) usando el operador
    de contención JSONB (@>).
    """
    filtro_contencion: Dict[str, Any] = {}
    if provincia:
        filtro_contencion["ruta"] = {"provincia": provincia}
    if estado_trampa:
        filtro_contencion["trampas_inspeccionadas"] = [{"estado": estado_trampa}]

    query = """
        SELECT
            id,
            n_ruta,
            codigo_inspector,
            datos->>'id_inspeccion' AS id_inspeccion,
            datos->'ruta'->>'provincia' AS provincia,
            datos->'inspector_asignado'->>'responsable_de_zona' AS inspector,
            datos,
            fecha_registro
        FROM inspecciones_jsonb
        WHERE datos @> %s::jsonb
        ORDER BY id DESC;
    """
    with db.cursor() as cur:
        cur.execute(query, (json.dumps(filtro_contencion),))
        return cur.fetchall()


@router.get("/alertas-capturas")
def analizar_capturas_jsonb(
    min_capturas: int = Query(1, ge=0),
    db: psycopg.Connection = Depends(get_db),
):
    """Despliega el arreglo JSONB trampas_inspeccionadas con jsonb_array_elements para detectar capturas."""
    query = """
        SELECT
            ij.id AS id_documento,
            ij.n_ruta,
            ij.datos->>'id_inspeccion' AS id_inspeccion,
            elem->>'cd_trampa' AS cd_trampa,
            elem->>'tipo_trampa' AS tipo_trampa,
            elem->>'estado' AS estado,
            (elem->'metadatos_campo'->>'capturas_mosca')::numeric::int AS capturas_mosca,
            elem->'metadatos_campo' AS metadatos_variables
        FROM inspecciones_jsonb ij,
             jsonb_array_elements(ij.datos->'trampas_inspeccionadas') AS elem
        WHERE (elem->'metadatos_campo'->>'capturas_mosca')::numeric::int >= %s
        ORDER BY capturas_mosca DESC;
    """
    with db.cursor() as cur:
        cur.execute(query, (min_capturas,))
        return cur.fetchall()