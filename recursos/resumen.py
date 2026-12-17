"""Blueprint de resumen general consultando los tres motores de base de datos."""

from flask import Blueprint, jsonify

from conexiones import obtener_bd_mongo, obtener_cliente_redis, obtener_conexion_mysql
from recursos.accesos import CLAVE_ACTIVOS, CLAVE_TOTAL_ENTRADAS

resumen_bp = Blueprint("resumen", __name__, url_prefix="/resumen")


@resumen_bp.get("")
def obtener_resumen():
    """Consolida métricas de MySQL, MongoDB y Redis en una sola respuesta."""
    # 1. Métricas relacionales desde MySQL
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM socios")
            total_socios = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM socios WHERE estado = 'activo'")
            socios_activos = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM membresias")
            total_membresias = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) AS total FROM entrenadores WHERE activo = TRUE")
            entrenadores_activos = cursor.fetchone()["total"]

            cursor.execute(
                "SELECT COUNT(*) AS total_pagos, COALESCE(SUM(monto), 0) AS ingresos "
                "FROM pagos"
            )
            datos_pagos = cursor.fetchone()
    finally:
        conexion.close()

    # 2. Métricas documentales desde MongoDB
    bd_mongo = obtener_bd_mongo()
    total_rutinas = bd_mongo.rutinas.count_documents({})

    # 3. Métricas en memoria desde Redis
    cliente_redis = obtener_cliente_redis()
    socios_en_gimnasio = cliente_redis.scard(CLAVE_ACTIVOS)
    total_entradas = int(cliente_redis.get(CLAVE_TOTAL_ENTRADAS) or 0)

    return jsonify({
        "mysql": {
            "total_socios": total_socios,
            "socios_activos": socios_activos,
            "total_membresias": total_membresias,
            "entrenadores_activos": entrenadores_activos,
            "total_pagos": datos_pagos["total_pagos"],
            "ingresos_totales": float(datos_pagos["ingresos"]),
        },
        "mongodb": {
            "total_rutinas": total_rutinas,
        },
        "redis": {
            "socios_en_gimnasio": socios_en_gimnasio,
            "total_entradas_historicas": total_entradas,
        },
    }), 200
