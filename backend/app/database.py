import os
from typing import Generator
from fastapi import HTTPException
import psycopg
from psycopg.rows import dict_row
from psycopg import errors as pg_errors

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://senasa_user:senasa_pass@localhost:5432/senasa_db",
)


def get_db() -> Generator[psycopg.Connection, None, None]:
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    try:
        yield conn
    finally:
        conn.close()


def handle_pg_error(exc: Exception) -> None:
    if isinstance(exc, pg_errors.UniqueViolation):
        raise HTTPException(
            status_code=409,
            detail=f"Conflicto de unicidad en la base de datos: {exc.diag.message_detail or str(exc)}",
        )
    if isinstance(exc, pg_errors.ForeignKeyViolation):
        raise HTTPException(
            status_code=400,
            detail=f"Violación de llave foránea (referencia inexistente o en uso): {exc.diag.message_detail or str(exc)}",
        )
    if isinstance(exc, pg_errors.CheckViolation):
        if exc.diag.constraint_name == "chk_rot_km_ultimo":
            raise HTTPException(status_code=409, detail=exc.diag.message_primary)
        raise HTTPException(
            status_code=400,
            detail=f"Violación de regla CHECK ({exc.diag.constraint_name}): {exc.diag.message_primary}",
        )
    if isinstance(exc, psycopg.Error):
        raise HTTPException(status_code=400, detail=f"Error SQL: {str(exc)}")
    raise exc