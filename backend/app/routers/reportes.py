import csv
import io
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
import psycopg
from app.database import get_db

router = APIRouter(prefix="/reportes", tags=["Reportes y Exportación CSV"])


def _generar_csv_response(rows: list[dict], filename: str) -> StreamingResponse:
    output = io.StringIO()
    if rows:
        writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    else:
        output.write("sin_resultados\n")

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/productividad-inspectores")
def reporte_productividad_inspectores(
    min_inspecciones: int = Query(1, ge=1, description="Filtro HAVING mínimo de inspecciones ROT"),
    formato: str = Query("json", pattern="^(json|csv)$"),
    db: psycopg.Connection = Depends(get_db),
):
    """
    Agregación compleja con JOIN en 4 tablas, GROUP BY y HAVING.
    Soporta vista previa JSON o descarga directa en CSV (?formato=csv).
    """
    query = """
        SELECT
            t.codigo AS codigo_inspector,
            t.reponsable_de_zona AS inspector,
            t.zona,
            tv.placa,
            rot.total_inspecciones_rot,
            rot.promedio_dias_exposicion,
            rot.km_totales_recorridos,
            COALESCE(tr.trampas_asignadas_en_red, 0) AS trampas_asignadas_en_red
        FROM trabajador t
        JOIN tecnico_vigilancia tv ON t.codigo = tv.codigo_t_v
        JOIN (
            SELECT codigo_tecnico, COUNT(*) AS total_inspecciones_rot,
                   ROUND(AVG(exposicion), 2) AS promedio_dias_exposicion,
                   SUM(kilometraje_final - kilometraje_inicial) AS km_totales_recorridos
            FROM registro_oficial_trampas
            GROUP BY codigo_tecnico
            HAVING COUNT(*) >= %s
        ) rot ON tv.codigo_t_v = rot.codigo_tecnico
        LEFT JOIN (
            SELECT codigo_inspector, COUNT(*) AS trampas_asignadas_en_red
            FROM trampas
            GROUP BY codigo_inspector
        ) tr ON tv.codigo_t_v = tr.codigo_inspector
        ORDER BY total_inspecciones_rot DESC, km_totales_recorridos DESC;
    """
    with db.cursor() as cur:
        cur.execute(query, (min_inspecciones,))
        rows = cur.fetchall()

    if formato == "csv":
        return _generar_csv_response(rows, "reporte_productividad_inspectores_senasa.csv")
    return {"total_registros": len(rows), "datos": rows}


@router.get("/muestras-por-ruta/csv")
def exportar_muestras_por_ruta_csv(
    min_muestras: int = Query(1, ge=1),
    db: psycopg.Connection = Depends(get_db),
):
    """Descarga directa en CSV de muestras agregadas por ruta y especie usando GROUP BY y HAVING."""
    query = """
        SELECT
            r.n_ruta,
            r.provincia,
            r.semana,
            rom.especie,
            rom.procedencia,
            COUNT(rom.id_registro) AS total_registros_rom,
            SUM(rom.n_muestra) AS suma_muestras_recolectadas,
            COUNT(DISTINCT rom.codigo_auxiliar) AS auxiliares_participantes
        FROM ruta r
        JOIN registro_oficial_muestras rom ON r.n_ruta = rom.n_ruta
        JOIN auxiliar ax ON rom.codigo_auxiliar = ax.codigo_auxiliar
        GROUP BY r.n_ruta, r.provincia, r.semana, rom.especie, rom.procedencia
        HAVING COUNT(rom.id_registro) >= %s
        ORDER BY r.semana DESC, suma_muestras_recolectadas DESC;
    """
    with db.cursor() as cur:
        cur.execute(query, (min_muestras,))
        rows = cur.fetchall()

    return _generar_csv_response(rows, "reporte_muestras_por_ruta_senasa.csv")