from fastapi import FastAPI, HTTPException
import psycopg
from app.database import DATABASE_URL
from app.routers import (
    personal,
    solicitudes,
    equipos,
    muestras,
    trampas,
    reportes,
    inspecciones_jsonb,
)

app = FastAPI(
    title="API Backend SENASA - Vigilancia Fitosanitaria",
    description="API REST en SQL puro (psycopg3) con transacciones ACID, reportes CSV y módulo híbrido JSONB.",
    version="2.0.0",
)

app.include_router(personal.router)
app.include_router(solicitudes.router)
app.include_router(equipos.router)
app.include_router(muestras.router)
app.include_router(trampas.router)
app.include_router(reportes.router)
app.include_router(inspecciones_jsonb.router)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "servicio": "SENASA API SQL Puro"}


@app.get("/ready", tags=["Health"])
def readiness_check():
    try:
        with psycopg.connect(DATABASE_URL, connect_timeout=3) as conn:
            migracion, version = conn.execute(
                "SELECT to_regprocedure('public.validar_datos_inspeccion(jsonb,text,integer)'), current_setting('server_version')"
            ).fetchone()
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail="PostgreSQL no disponible.") from exc
    if migracion is None:
        raise HTTPException(status_code=503, detail="Esquema SENASA sin inicializar.")
    return {"status": "ok", "postgresql": version}