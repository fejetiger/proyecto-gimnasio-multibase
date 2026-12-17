"""Blueprint para la gestión de socios en MySQL."""

from flask import Blueprint, jsonify, request
import pymysql

from conexiones import obtener_conexion_mysql

socios_bp = Blueprint("socios", __name__, url_prefix="/socios")


@socios_bp.get("")
def listar_socios():
    """Lista todos los socios registrados en MySQL."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, correo, telefono, estado, fecha_registro "
                "FROM socios ORDER BY id DESC"
            )
            socios = cursor.fetchall()
        return jsonify(socios), 200
    finally:
        conexion.close()


@socios_bp.get("/<int:socio_id>")
def obtener_socio(socio_id):
    """Obtiene un socio específico por su ID."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, correo, telefono, estado, fecha_registro "
                "FROM socios WHERE id = %s",
                (socio_id,),
            )
            socio = cursor.fetchone()
        if not socio:
            return jsonify({"error": "Socio no encontrado"}), 404
        return jsonify(socio), 200
    finally:
        conexion.close()


@socios_bp.post("")
def crear_socio():
    """Registra un nuevo socio en MySQL."""
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre")
    correo = datos.get("correo")
    telefono = datos.get("telefono")
    estado = datos.get("estado", "activo")

    if not nombre or not correo:
        return jsonify({"error": "Los campos 'nombre' y 'correo' son obligatorios"}), 400

    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO socios (nombre, correo, telefono, estado) VALUES (%s, %s, %s, %s)",
                (nombre, correo, telefono, estado),
            )
            nuevo_id = cursor.lastrowid
        conexion.commit()
        return jsonify({"mensaje": "Socio registrado", "id": nuevo_id}), 201
    except pymysql.IntegrityError:
        conexion.rollback()
        return jsonify({"error": "El correo ya está registrado"}), 409
    finally:
        conexion.close()


@socios_bp.put("/<int:socio_id>")
def actualizar_socio(socio_id):
    """Actualiza los datos de un socio existente."""
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre")
    correo = datos.get("correo")
    telefono = datos.get("telefono")
    estado = datos.get("estado", "activo")

    if not nombre or not correo:
        return jsonify({"error": "Los campos 'nombre' y 'correo' son obligatorios"}), 400

    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "UPDATE socios SET nombre = %s, correo = %s, telefono = %s, estado = %s "
                "WHERE id = %s",
                (nombre, correo, telefono, estado, socio_id),
            )
            filas = cursor.rowcount
        conexion.commit()
        if filas == 0:
            return jsonify({"error": "Socio no encontrado"}), 404
        return jsonify({"mensaje": "Socio actualizado"}), 200
    except pymysql.IntegrityError:
        conexion.rollback()
        return jsonify({"error": "El correo ya pertenece a otro socio"}), 409
    finally:
        conexion.close()


@socios_bp.delete("/<int:socio_id>")
def eliminar_socio(socio_id):
    """Realiza el borrado lógico de un socio marcando su estado como 'inactivo'."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "UPDATE socios SET estado = 'inactivo' WHERE id = %s",
                (socio_id,),
            )
            filas = cursor.rowcount
        conexion.commit()
        if filas == 0:
            return jsonify({"error": "Socio no encontrado"}), 404
        return jsonify({"mensaje": "Socio dado de baja (inactivo)"}), 200
    finally:
        conexion.close()
