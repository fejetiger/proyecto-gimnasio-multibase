"""Pruebas unitarias de los endpoints del Sistema de Gestión de Gimnasio."""

import json
import os
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from bson import ObjectId

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import crear_app


@pytest.fixture
def cliente():
    """Crea un cliente de pruebas de Flask."""
    app = crear_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def _crear_conexion_mysql_falsa(resultados_fetchone=None, resultados_fetchall=None, lastrowid=1, rowcount=1):
    """Genera un mock sencillo de conexión y cursor PyMySQL."""
    cursor = MagicMock()
    if resultados_fetchone is not None:
        cursor.fetchone.side_effect = list(resultados_fetchone)
    if resultados_fetchall is not None:
        cursor.fetchall.return_value = resultados_fetchall
    cursor.lastrowid = lastrowid
    cursor.rowcount = rowcount

    conexion = MagicMock()
    conexion.cursor.return_value.__enter__.return_value = cursor
    conexion.cursor.return_value.__exit__.return_value = False
    return conexion, cursor


def test_inicio(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert "T3-01" in datos["proyecto"]
    assert len(datos["motores"]) == 3


def test_listar_socios(cliente, monkeypatch):
    socios_ficticios = [
        {"id": 1, "nombre": "Ana Torres", "correo": "ana@correo.local", "estado": "activo"}
    ]
    conexion, _ = _crear_conexion_mysql_falsa(resultados_fetchall=socios_ficticios)
    monkeypatch.setattr("recursos.socios.obtener_conexion_mysql", lambda: conexion)

    respuesta = cliente.get("/socios")
    assert respuesta.status_code == 200
    assert respuesta.get_json()[0]["nombre"] == "Ana Torres"


def test_crear_socio_valido(cliente, monkeypatch):
    conexion, _ = _crear_conexion_mysql_falsa(lastrowid=10)
    monkeypatch.setattr("recursos.socios.obtener_conexion_mysql", lambda: conexion)

    respuesta = cliente.post(
        "/socios",
        json={"nombre": "Pedro Gómez", "correo": "pedro@correo.local", "telefono": "555-0200"},
    )
    assert respuesta.status_code == 201
    assert respuesta.get_json()["id"] == 10
    conexion.commit.assert_called_once()


def test_crear_socio_sin_datos(cliente):
    respuesta = cliente.post("/socios", json={"nombre": "Solo Nombre"})
    assert respuesta.status_code == 400


def test_listar_membresias(cliente, monkeypatch):
    membresias = [{"id": 1, "nombre": "Mensual Básico", "duracion_dias": 30, "precio": 550.0}]
    conexion, _ = _crear_conexion_mysql_falsa(resultados_fetchall=membresias)
    monkeypatch.setattr("recursos.membresias.obtener_conexion_mysql", lambda: conexion)

    respuesta = cliente.get("/membresias")
    assert respuesta.status_code == 200
    assert respuesta.get_json()[0]["nombre"] == "Mensual Básico"


def test_crear_entrenador(cliente, monkeypatch):
    conexion, _ = _crear_conexion_mysql_falsa(lastrowid=3)
    monkeypatch.setattr("recursos.entrenadores.obtener_conexion_mysql", lambda: conexion)

    respuesta = cliente.post(
        "/entrenadores",
        json={
            "nombre": "Marta Díaz",
            "especialidad": "Pilates",
            "correo": "marta@gimnasio.local",
        },
    )
    assert respuesta.status_code == 201
    assert respuesta.get_json()["id"] == 3


def test_registrar_pago(cliente, monkeypatch):
    conexion, _ = _crear_conexion_mysql_falsa(
        resultados_fetchone=[
            {"id": 1},
            {"id": 2, "duracion_dias": 30, "precio": 550.0},
        ],
        lastrowid=7,
    )
    monkeypatch.setattr("recursos.pagos.obtener_conexion_mysql", lambda: conexion)

    respuesta = cliente.post(
        "/pagos",
        json={"socio_id": 1, "membresia_id": 2, "metodo_pago": "tarjeta"},
    )
    assert respuesta.status_code == 201
    datos = respuesta.get_json()
    assert datos["id"] == 7
    assert "fecha_vencimiento" in datos


def test_crear_y_listar_rutinas_mongo(cliente, monkeypatch):
    oid = ObjectId()
    coleccion = MagicMock()
    coleccion.insert_one.return_value = SimpleNamespace(inserted_id=oid)
    coleccion.find.return_value = [
        {
            "_id": oid,
            "socio_id": 1,
            "nombre": "Rutina Fuerza",
            "ejercicios": [{"nombre": "Sentadilla", "series": 4, "repeticiones": 10}],
        }
    ]
    bd_falsa = SimpleNamespace(rutinas=coleccion)
    monkeypatch.setattr("recursos.rutinas.obtener_bd_mongo", lambda: bd_falsa)

    resp_post = cliente.post(
        "/rutinas",
        json={
            "socio_id": 1,
            "nombre": "Rutina Fuerza",
            "ejercicios": [{"nombre": "Sentadilla", "series": 4, "repeticiones": 10}],
        },
    )
    assert resp_post.status_code == 201
    assert resp_post.get_json()["id"] == str(oid)

    resp_get = cliente.get("/rutinas")
    assert resp_get.status_code == 200
    assert resp_get.get_json()[0]["nombre"] == "Rutina Fuerza"


def test_accesos_redis(cliente, monkeypatch):
    redis_falso = MagicMock()
    redis_falso.incr.return_value = 5
    redis_falso.smembers.return_value = {"1"}
    redis_falso.lrange.return_value = [
        json.dumps({"socio_id": 1, "tipo": "entrada", "fecha": "2026-12-17T10:00:00+00:00"})
    ]
    redis_falso.get.return_value = "5"
    redis_falso.srem.return_value = 1
    monkeypatch.setattr("recursos.accesos.obtener_cliente_redis", lambda: redis_falso)

    resp_entrada = cliente.post("/accesos/entrada", json={"socio_id": 1})
    assert resp_entrada.status_code == 201
    assert resp_entrada.get_json()["total_entradas"] == 5

    resp_lista = cliente.get("/accesos")
    assert resp_lista.status_code == 200
    assert resp_lista.get_json()["cantidad_dentro"] == 1

    resp_salida = cliente.post("/accesos/salida", json={"socio_id": 1})
    assert resp_salida.status_code == 200


def test_resumen_multibase(cliente, monkeypatch):
    conexion, _ = _crear_conexion_mysql_falsa(
        resultados_fetchone=[
            {"total": 10},
            {"total": 8},
            {"total": 3},
            {"total": 2},
            {"total_pagos": 12, "ingresos": 7500.0},
        ]
    )
    bd_falsa = SimpleNamespace(rutinas=MagicMock(count_documents=MagicMock(return_value=6)))
    redis_falso = MagicMock()
    redis_falso.scard.return_value = 4
    redis_falso.get.return_value = "25"

    monkeypatch.setattr("recursos.resumen.obtener_conexion_mysql", lambda: conexion)
    monkeypatch.setattr("recursos.resumen.obtener_bd_mongo", lambda: bd_falsa)
    monkeypatch.setattr("recursos.resumen.obtener_cliente_redis", lambda: redis_falso)

    respuesta = cliente.get("/resumen")
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["mysql"]["total_socios"] == 10
    assert datos["mysql"]["ingresos_totales"] == 7500.0
    assert datos["mongodb"]["total_rutinas"] == 6
    assert datos["redis"]["socios_en_gimnasio"] == 4
    assert datos["redis"]["total_entradas_historicas"] == 25
