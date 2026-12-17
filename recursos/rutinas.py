"""Blueprint para la gestión de rutinas personalizadas en MongoDB."""

from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request

from conexiones import obtener_bd_mongo

rutinas_bp = Blueprint("rutinas", __name__, url_prefix="/rutinas")


def _serializar_rutina(doc):
    """Convierte el ObjectId de MongoDB a cadena para respuestas JSON."""
    doc["id"] = str(doc.pop("_id"))
    return doc


@rutinas_bp.get("")
def listar_rutinas():
    """Lista todas las rutinas almacenadas en MongoDB (con filtro opcional por socio_id)."""
    bd = obtener_bd_mongo()
    socio_id = request.args.get("socio_id", type=int)
    filtro = {"socio_id": socio_id} if socio_id is not None else {}

    rutinas = [_serializar_rutina(doc) for doc in bd.rutinas.find(filtro)]
    return jsonify(rutinas), 200


@rutinas_bp.get("/<rutina_id>")
def obtener_rutina(rutina_id):
    """Obtiene una rutina por su ObjectId."""
    try:
        oid = ObjectId(rutina_id)
    except InvalidId:
        return jsonify({"error": "ID de rutina inválido"}), 400

    bd = obtener_bd_mongo()
    rutina = bd.rutinas.find_one({"_id": oid})
    if not rutina:
        return jsonify({"error": "Rutina no encontrada"}), 404
    return jsonify(_serializar_rutina(rutina)), 200


@rutinas_bp.post("")
def crear_rutina():
    """Crea una nueva rutina documental con lista de ejercicios en MongoDB."""
    datos = request.get_json(silent=True) or {}
    socio_id = datos.get("socio_id")
    nombre = datos.get("nombre")
    ejercicios = datos.get("ejercicios")

    if socio_id is None or not nombre or not isinstance(ejercicios, list):
        return jsonify({
            "error": "Los campos 'socio_id', 'nombre' y 'ejercicios' (lista) son obligatorios"
        }), 400

    documento = {
        "socio_id": int(socio_id),
        "entrenador_id": datos.get("entrenador_id"),
        "nombre": nombre,
        "objetivo": datos.get("objetivo", "acondicionamiento"),
        "nivel": datos.get("nivel", "intermedio"),
        "ejercicios": ejercicios,
        "fecha_creacion": datetime.now(timezone.utc).isoformat(),
    }

    bd = obtener_bd_mongo()
    resultado = bd.rutinas.insert_one(documento)
    return jsonify({"mensaje": "Rutina creada", "id": str(resultado.inserted_id)}), 201


@rutinas_bp.delete("/<rutina_id>")
def eliminar_rutina(rutina_id):
    """Realiza el borrado lógico de una rutina marcándola como inactiva."""
    try:
        oid = ObjectId(rutina_id)
    except InvalidId:
        return jsonify({"error": "ID de rutina inválido"}), 400

    bd = obtener_bd_mongo()
    resultado = bd.rutinas.update_one(
        {"_id": oid},
        {"$set": {"estado": "inactivo"}},
    )
    if resultado.matched_count == 0:
        return jsonify({"error": "Rutina no encontrada"}), 404
    return jsonify({"mensaje": "Rutina dada de baja (inactiva)"}), 200
