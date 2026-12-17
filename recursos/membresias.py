"""Blueprint para la gestión de membresías en MySQL."""

from flask import Blueprint, jsonify, request
import pymysql

from conexiones import obtener_conexion_mysql

membresias_bp = Blueprint("membresias", __name__, url_prefix="/membresias")


@membresias_bp.get("")
def listar_membresias():
    """Lista los planes de membresía disponibles."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, duracion_dias, precio, descripcion "
                "FROM membresias ORDER BY precio ASC"
            )
            membresias = cursor.fetchall()
        return jsonify(membresias), 200
    finally:
        conexion.close()


@membresias_bp.get("/<int:membresia_id>")
def obtener_membresia(membresia_id):
    """Obtiene una membresía por su ID."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, duracion_dias, precio, descripcion "
                "FROM membresias WHERE id = %s",
                (membresia_id,),
            )
            membresia = cursor.fetchone()
        if not membresia:
            return jsonify({"error": "Membresía no encontrada"}), 404
        return jsonify(membresia), 200
    finally:
        conexion.close()


@membresias_bp.post("")
def crear_membresia():
    """Crea un nuevo plan de membresía."""
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre")
    duracion_dias = datos.get("duracion_dias")
    precio = datos.get("precio")
    descripcion = datos.get("descripcion", "")

    if not nombre or duracion_dias is None or precio is None:
        return jsonify({
            "error": "Los campos 'nombre', 'duracion_dias' y 'precio' son obligatorios"
        }), 400

    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO membresias (nombre, duracion_dias, precio, descripcion) "
                "VALUES (%s, %s, %s, %s)",
                (nombre, duracion_dias, precio, descripcion),
            )
            nuevo_id = cursor.lastrowid
        conexion.commit()
        return jsonify({"mensaje": "Membresía creada", "id": nuevo_id}), 201
    except pymysql.IntegrityError:
        conexion.rollback()
        return jsonify({"error": "Ya existe una membresía con ese nombre"}), 409
    finally:
        conexion.close()


@membresias_bp.delete("/<int:membresia_id>")
def eliminar_membresia(membresia_id):
    """Elimina una membresía si no tiene pagos asociados."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("DELETE FROM membresias WHERE id = %s", (membresia_id,))
            filas = cursor.rowcount
        conexion.commit()
        if filas == 0:
            return jsonify({"error": "Membresía no encontrada"}), 404
        return jsonify({"mensaje": "Membresía eliminada"}), 200
    except pymysql.IntegrityError:
        conexion.rollback()
        return jsonify({"error": "No se puede eliminar: tiene pagos asociados"}), 409
    finally:
        conexion.close()
