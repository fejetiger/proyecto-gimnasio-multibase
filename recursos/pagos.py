"""Blueprint para el registro y consulta de pagos en MySQL."""

from datetime import date, timedelta
from flask import Blueprint, jsonify, request

from conexiones import obtener_conexion_mysql

pagos_bp = Blueprint("pagos", __name__, url_prefix="/pagos")


@pagos_bp.get("")
def listar_pagos():
    """Lista todos los pagos con el nombre del socio y de la membresía."""
    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                SELECT p.id, p.socio_id, s.nombre AS socio_nombre,
                       p.membresia_id, m.nombre AS membresia_nombre,
                       p.monto, p.metodo_pago, p.fecha_pago, p.fecha_vencimiento
                FROM pagos p
                INNER JOIN socios s ON p.socio_id = s.id
                INNER JOIN membresias m ON p.membresia_id = m.id
                ORDER BY p.fecha_pago DESC
                """
            )
            pagos = cursor.fetchall()
        return jsonify(pagos), 200
    finally:
        conexion.close()


@pagos_bp.post("")
def registrar_pago():
    """Registra un pago calculando automáticamente la fecha de vencimiento."""
    datos = request.get_json(silent=True) or {}
    socio_id = datos.get("socio_id")
    membresia_id = datos.get("membresia_id")
    metodo_pago = datos.get("metodo_pago", "efectivo")

    if not socio_id or not membresia_id:
        return jsonify({"error": "Los campos 'socio_id' y 'membresia_id' son obligatorios"}), 400

    if metodo_pago not in ("efectivo", "tarjeta", "transferencia"):
        return jsonify({"error": "Método de pago inválido"}), 400

    conexion = obtener_conexion_mysql()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT id FROM socios WHERE id = %s", (socio_id,))
            if not cursor.fetchone():
                return jsonify({"error": "Socio no encontrado"}), 404

            cursor.execute(
                "SELECT id, duracion_dias, precio FROM membresias WHERE id = %s",
                (membresia_id,),
            )
            membresia = cursor.fetchone()
            if not membresia:
                return jsonify({"error": "Membresía no encontrada"}), 404

            monto = datos.get("monto", membresia["precio"])
            fecha_vencimiento = date.today() + timedelta(days=int(membresia["duracion_dias"]))

            cursor.execute(
                "INSERT INTO pagos (socio_id, membresia_id, monto, metodo_pago, fecha_vencimiento) "
                "VALUES (%s, %s, %s, %s, %s)",
                (socio_id, membresia_id, monto, metodo_pago, fecha_vencimiento),
            )
            nuevo_id = cursor.lastrowid
        conexion.commit()
        return jsonify({
            "mensaje": "Pago registrado",
            "id": nuevo_id,
            "fecha_vencimiento": fecha_vencimiento.isoformat(),
        }), 201
    finally:
        conexion.close()
