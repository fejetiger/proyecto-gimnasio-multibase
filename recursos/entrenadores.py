"""Blueprint para la gestión de entrenadores en MySQL."""

from flask import Blueprint, jsonify, request
import pymysql

from conexiones import obtener_conexion_mysql

entrenadores_bp = Blueprint("entrenadores", __name__, url_prefix="/entrenadores")


@entrenadores_bp.get("")
def listar_entrenadores():
    """Lista todos los entrenadores registrados."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, especialidad, correo, activo "
                "FROM entrenadores ORDER BY id DESC"
            )
            entrenadores = cursor.fetchall()
        return jsonify(entrenadores), 200
    finally:
        conexion.close()


@entrenadores_bp.post("")
def crear_entrenador():
    """Registra un nuevo entrenador en MySQL."""
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre")
    especialidad = datos.get("especialidad")
    correo = datos.get("correo")
    activo = datos.get("activo", True)

    if not nombre or not especialidad or not correo:
        return jsonify({
            "error": "Los campos 'nombre', 'especialidad' y 'correo' son obligatorios"
        }), 400

    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO entrenadores (nombre, especialidad, correo, activo) "
                "VALUES (%s, %s, %s, %s)",
                (nombre, especialidad, correo, activo),
            )
            nuevo_id = cursor.lastrowid
        conexion.commit()
        return jsonify({"mensaje": "Entrenador registrado", "id": nuevo_id}), 201
    except pymysql.IntegrityError:
        conexion.rollback()
        return jsonify({"error": "El correo del entrenador ya existe"}), 409
    finally:
        conexion.close()


@entrenadores_bp.delete("/<int:entrenador_id>")
def eliminar_entrenador(entrenador_id):
    """Elimina un entrenador por su ID."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("DELETE FROM entrenadores WHERE id = %s", (entrenador_id,))
            filas = cursor.rowcount
        conexion.commit()
        if filas == 0:
            return jsonify({"error": "Entrenador no encontrado"}), 404
        return jsonify({"mensaje": "Entrenador eliminado"}), 200
    finally:
        conexion.close()
