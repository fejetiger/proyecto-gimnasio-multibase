"""Módulo de conexiones a los tres motores de base de datos: MySQL, MongoDB y Redis."""

import os
import pymysql
from pymongo import MongoClient
import redis


def obtener_conexion_mysql():
    """Crea y devuelve una conexión directa a MySQL usando PyMySQL (sin ORM)."""
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "gimnasio_user"),
        password=os.getenv("MYSQL_PASSWORD", "gimnasio_pass"),
        database=os.getenv("MYSQL_DATABASE", "gimnasio_db"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


def obtener_bd_mongo():
    """Devuelve la instancia de la base de datos documental en MongoDB."""
    uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    nombre_bd = os.getenv("MONGO_DB", "gimnasio_mongo")
    cliente = MongoClient(uri, serverSelectionTimeoutMS=3000)
    return cliente[nombre_bd]


def obtener_cliente_redis():
    """Devuelve un cliente conectado a Redis con respuestas decodificadas en UTF-8."""
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        db=int(os.getenv("REDIS_DB", "0")),
        decode_responses=True,
        socket_connect_timeout=3,
    )
