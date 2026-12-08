from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import psycopg
from app.database import get_db, handle_pg_error

router = APIRouter(prefix="/personal", tags=["Personal"])


class PersonalCreate(BaseModel):
    reponsable_de_zona: str = Field(..., max_length=50)
    zona: str = Field(..., max_length=20)
    telefono: Optional[int] = None
    rol: Literal["analista", "tecnico_vigilancia", "tecnico_cin", "auxiliar"]
    # Campos según subtipo
    romf: Optional[str] = Field(None, max_length=50)
    placa: Optional[str] = Field(None, max_length=10)
    analista: Optional[int] = None
    tecnico_cin: Optional[int] = None
    # Opcional: asignar trabajo diario al crear auxiliar (3ra tabla)
    n_ruta_trabajo: Optional[str] = Field(None, max_length=7)
    tipo_de_control: Optional[Literal["Quimico", "Biologico", "Cultural"]] = None


class PersonalUpdate(BaseModel):
    reponsable_de_zona: Optional[str] = Field(None, max_length=50)
    zona: Optional[str] = Field(None, max_length=20)
    telefono: Optional[int] = None
    placa: Optional[str] = Field(None, max_length=10)


@router.get("/")
def listar_personal(zona: Optional[str] = None, db: psycopg.Connection = Depends(get_db)):
    query = """
        SELECT
            t.codigo,
            t.reponsable_de_zona,
            t.zona,
            t.telefono,
            CASE
                WHEN a.codigo_analista IS NOT NULL THEN 'analista'
                WHEN tv.codigo_t_v IS NOT NULL THEN 'tecnico_vigilancia'
                WHEN tc.codigo_t_c IS NOT NULL THEN 'tecnico_cin'
                WHEN ax.codigo_auxiliar IS NOT NULL THEN 'auxiliar'
                ELSE 'sin_rol'
            END AS rol,
            COALESCE(tv.placa, tc.placa, ax.placa) AS placa,
            a.romf,
            td.n_ruta AS ruta_trabajo_diario,
            td.tipo_de_control
        FROM trabajador t
        LEFT JOIN analista a ON t.codigo = a.codigo_analista
        LEFT JOIN tecnico_vigilancia tv ON t.codigo = tv.codigo_t_v
        LEFT JOIN tecnico_cin tc ON t.codigo = tc.codigo_t_c
        LEFT JOIN auxiliar ax ON t.codigo = ax.codigo_auxiliar
        LEFT JOIN trabajo_diario td ON ax.codigo_auxiliar = td.auxiliar_encargado
        WHERE (%s::text IS NULL OR t.zona ILIKE %s)
        ORDER BY t.codigo;
    """
    with db.cursor() as cur:
        cur.execute(query, (zona, f"%{zona}%" if zona else None))
        return cur.fetchall()


@router.post("/", status_code=201)
def crear_personal(data: PersonalCreate, db: psycopg.Connection = Depends(get_db)):
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO trabajador (reponsable_de_zona, zona, telefono)
                    VALUES (%s, %s, %s)
                    RETURNING codigo, reponsable_de_zona, zona, telefono;
                    """,
                    (data.reponsable_de_zona, data.zona, data.telefono),
                )
                trabajador = cur.fetchone()
                codigo = trabajador["codigo"]

                if data.rol == "analista":
                    if not data.romf:
                        raise HTTPException(status_code=400, detail="El rol 'analista' requiere 'romf'.")
                    cur.execute(
                        "INSERT INTO analista (codigo_analista, romf) VALUES (%s, %s);",
                        (codigo, data.romf),
                    )
                elif data.rol == "tecnico_vigilancia":
                    if not data.placa:
                        raise HTTPException(status_code=400, detail="El rol 'tecnico_vigilancia' requiere 'placa'.")
                    cur.execute(
                        "INSERT INTO tecnico_vigilancia (codigo_t_v, placa) VALUES (%s, %s);",
                        (codigo, data.placa),
                    )
                elif data.rol == "tecnico_cin":
                    if not data.analista or not data.placa:
                        raise HTTPException(status_code=400, detail="El rol 'tecnico_cin' requiere 'analista' y 'placa'.")
                    cur.execute(
                        "INSERT INTO tecnico_cin (codigo_t_c, analista, placa) VALUES (%s, %s, %s);",
                        (codigo, data.analista, data.placa),
                    )
                elif data.rol == "auxiliar":
                    if not data.analista or not data.tecnico_cin:
                        raise HTTPException(status_code=400, detail="El rol 'auxiliar' requiere 'analista' y 'tecnico_cin'.")
                    cur.execute(
                        "INSERT INTO auxiliar (codigo_auxiliar, analista, tecnico_cin, placa) VALUES (%s, %s, %s, %s);",
                        (codigo, data.analista, data.tecnico_cin, data.placa),
                    )
                    if data.n_ruta_trabajo and data.tipo_de_control:
                        cur.execute(
                            """
                            INSERT INTO trabajo_diario (auxiliar_encargado, tipo_de_control, n_ruta)
                            VALUES (%s, %s, %s);
                            """,
                            (codigo, data.tipo_de_control, data.n_ruta_trabajo),
                        )

                return {**trabajador, "rol": data.rol}
    except HTTPException:
        raise
    except Exception as exc:
        handle_pg_error(exc)


@router.patch("/{codigo}")
def actualizar_personal(codigo: int, data: PersonalUpdate, db: psycopg.Connection = Depends(get_db)):
    try:
        with db.transaction():
            with db.cursor() as cur:
                cur.execute(
                    """
                    UPDATE trabajador
                    SET reponsable_de_zona = COALESCE(%s, reponsable_de_zona),
                        zona = COALESCE(%s, zona),
                        telefono = COALESCE(%s, telefono)
                    WHERE codigo = %s
                    RETURNING codigo, reponsable_de_zona, zona, telefono;
                    """,
                    (data.reponsable_de_zona, data.zona, data.telefono, codigo),
                )
                row = cur.fetchone()
                if not row:
                    raise HTTPException(status_code=404, detail="Trabajador no encontrado.")

                if data.placa is not None:
                    cur.execute("UPDATE tecnico_vigilancia SET placa = %s WHERE codigo_t_v = %s;", (data.placa, codigo))
                    cur.execute("UPDATE tecnico_cin SET placa = %s WHERE codigo_t_c = %s;", (data.placa, codigo))
                    cur.execute("UPDATE auxiliar SET placa = %s WHERE codigo_auxiliar = %s;", (data.placa, codigo))
                elif "placa" in data.model_fields_set:
                    cur.execute("UPDATE auxiliar SET placa = NULL WHERE codigo_auxiliar = %s;", (codigo,))

                return row
    except HTTPException:
        raise
    except Exception as exc:
        handle_pg_error(exc)


@router.delete("/{codigo}")
def eliminar_personal(codigo: int, db: psycopg.Connection = Depends(get_db)):
    try:
        with db.transaction():
            with db.cursor() as cur:
                # Elimina en cascada subtipos (ON DELETE CASCADE) y libera solicitudes
                cur.execute("DELETE FROM solicitud WHERE codigo = %s;", (codigo,))
                cur.execute("DELETE FROM trabajador WHERE codigo = %s RETURNING codigo;", (codigo,))
                deleted = cur.fetchone()
                if not deleted:
                    raise HTTPException(status_code=404, detail="Trabajador no encontrado.")
                return {"mensaje": f"Trabajador {codigo} y registros dependientes eliminados."}
    except HTTPException:
        raise
    except Exception as exc:
        handle_pg_error(exc)