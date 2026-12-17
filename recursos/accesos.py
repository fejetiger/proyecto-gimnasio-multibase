"""Blueprint para el registro rápido de accesos (entradas/salidas) en Redis."""

import json
from datetime import datetime, timezone
from flask import Blueprint, jsonify, request

from conexiones import obtener_cliente_redis

accesos_bp = Blueprint("accesos", __name__, url_prefix="/accesos")

CLAVE_ACTIVOS = "gimnasio:socios_activos"
CLAVE_HISTORIAL = "gimnasio:accesos:historial"
CLAVE_TOTAL_ENTRADAS = "gimnasio:accesos:total_entradas"


@accesos_bp.get("")
def listar_accesos():
    """Devuelve los socios actualmente dentro del gimnasio y el historial reciente."""
    cliente = obtener_cliente_redis()
    activos = sorted(cliente.smembers(CLAVE_ACTIVOS))
    historial_crudo = cliente.lrange(CLAVE_HISTORIAL, 0, 19)
    historial = [json.loads(item) for item in historial_crudo]
    total_entradas = int(cliente.get(CLAVE_TOTAL_ENTRADAS) or 0)

    return jsonify({
        "socios_dentro": activos,
        "cantidad_dentro": len(activos),
        "total_entradas": total_entradas,
        "historial_reciente": historial,
    }), 200


@accesos_bp.post("/entrada")
def registrar_entrada():
    """Registra la entrada de un socio al gimnasio en Redis."""
    datos = request.get_json(silent=True) or {}
    socio_id = datos.get("socio_id")
    if socio_id is None:
        return jsonify({"error": "El campo 'socio_id' es obligatorio"}), 400

    socio_str = str(socio_id)
    cliente = obtener_cliente_redis()
    registro = {
        "socio_id": int(socio_id),
        "tipo": "entrada",
        "fecha": datetime.now(timezone.utc).isoformat(),
    }

    cliente.sadd(CLAVE_ACTIVOS, socio_str)
    cliente.lpush(CLAVE_HISTORIAL, json.dumps(registro))
    cliente.ltrim(CLAVE_HISTORIAL, 0, 99)
    total = cliente.incr(CLAVE_TOTAL_ENTRADAS)

    return jsonify({
        "mensaje": "Entrada registrada",
        "socio_id": int(socio_id),
        "total_entradas": total,
    }), 201


@accesos_bp.post("/salida")
def registrar_salida():
    """Registra la salida de un socio del gimnasio en Redis."""
    datos = request.get_json(silent=True) or {}
    socio_id = datos.get("socio_id")
    if socio_id is None:
        return jsonify({"error": "El campo 'socio_id' es obligatorio"}), 400

    socio_str = str(socio_id)
    cliente = obtener_cliente_redis()
    estaba_dentro = cliente.srem(CLAVE_ACTIVOS, socio_str)
    if not estaba_dentro:
        return jsonify({"error": "El socio no tiene una entrada activa"}), 404

    registro = {
        "socio_id": int(socio_id),
        "tipo": "salida",
        "fecha": datetime.now(timezone.utc).isoformat(),
    }
    cliente.lpush(CLAVE_HISTORIAL, json.dumps(registro))
    cliente.ltrim(CLAVE_HISTORIAL, 0, 99)

    return jsonify({"mensaje": "Salida registrada", "socio_id": int(socio_id)}), 200
