"""Aplicación principal Flask para el Sistema de Gestión de Gimnasio Multibase."""

from flask import Flask, jsonify

from conexiones import obtener_bd_mongo, obtener_cliente_redis, obtener_conexion_mysql
from recursos.accesos import accesos_bp
from recursos.entrenadores import entrenadores_bp
from recursos.membresias import membresias_bp
from recursos.pagos import pagos_bp
from recursos.resumen import resumen_bp
from recursos.rutinas import rutinas_bp
from recursos.socios import socios_bp


def crear_app():
    """Construye y configura la aplicación Flask con todos sus Blueprints."""
    app = Flask(__name__)
    app.json.ensure_ascii = False

    # Registro de Blueprints por recurso
    app.register_blueprint(socios_bp)
    app.register_blueprint(membresias_bp)
    app.register_blueprint(pagos_bp)
    app.register_blueprint(entrenadores_bp)
    app.register_blueprint(rutinas_bp)
    app.register_blueprint(accesos_bp)
    app.register_blueprint(resumen_bp)

    @app.get("/")
    def inicio():
        return jsonify({
            "proyecto": "T3-01: Sistema de Gestión de Gimnasio Multibase",
            "motores": ["MySQL (pymysql)", "MongoDB (pymongo)", "Redis (redis-py)"],
            "rutas": [
                "/socios",
                "/membresias",
                "/pagos",
                "/entrenadores",
                "/rutinas",
                "/accesos",
                "/resumen",
                "/salud",
            ],
        })

    @app.get("/salud")
    def salud():
        estado = {"mysql": False, "mongodb": False, "redis": False}
        errores = {}

        try:
            conn = obtener_conexion_mysql()
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
            conn.close()
            estado["mysql"] = True
        except Exception as exc:
            errores["mysql"] = str(exc)

        try:
            bd = obtener_bd_mongo()
            bd.command("ping")
            estado["mongodb"] = True
        except Exception as exc:
            errores["mongodb"] = str(exc)

        try:
            cliente = obtener_cliente_redis()
            cliente.ping()
            estado["redis"] = True
        except Exception as exc:
            errores["redis"] = str(exc)

        codigo = 200 if all(estado.values()) else 503
        return jsonify({"estado": estado, "errores": errores}), codigo

    return app


app = crear_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
