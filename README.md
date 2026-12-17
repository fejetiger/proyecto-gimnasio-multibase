# T3-01: Proyecto Multibase de datos — Sistema de Gestión de Gimnasio

Proyecto académico individual desarrollado con **Python + Flask** (sin ORM) y **tres motores de base de datos** orquestados con Docker:

| Motor | Uso en el sistema | Driver |
| :--- | :--- | :--- |
| **MySQL 8.0** | Socios, membresías, entrenadores y pagos (datos relacionales) | `pymysql` (SQL directo) |
| **MongoDB 7** | Rutinas personalizadas con listas flexibles de ejercicios | `pymongo` |
| **Redis 7** | Control rápido de accesos (entradas, salidas y aforo actual) | `redis` |

## Estructura del proyecto

```text
proyecto-gimnasio-multibase/
├── docker-compose.yml
├── schema.sql
├── conexiones.py
├── app.py
├── requirements.txt
├── recursos/
│   ├── socios.py
│   ├── membresias.py
│   ├── pagos.py
│   ├── entrenadores.py
│   ├── rutinas.py
│   ├── accesos.py
│   └── resumen.py
├── tests/
│   └── test_endpoints.py
└── README.md
```

## Requisitos previos

- Docker y Docker Compose
- Python 3.10 o superior

## Puesta en marcha

1. **Levantar las tres bases de datos en Docker:**

   ```bash
   docker compose up -d
   ```

   MySQL ejecutará automáticamente `schema.sql` al iniciar por primera vez.

2. **Crear entorno virtual e instalar dependencias:**

   ```bash
   python -m venv .venv
   # En Windows PowerShell:
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Ejecutar la aplicación Flask:**

   ```bash
   python app.py
   ```

   La API quedará disponible en `http://localhost:5000`.

## Endpoints principales

- `GET /` — Información general de la API.
- `GET /salud` — Verifica la conexión con MySQL, MongoDB y Redis.
- `GET /socios`, `GET /socios/<id>`, `POST /socios`, `PUT /socios/<id>`, `DELETE /socios/<id>` — Gestión de socios (MySQL).
- `GET /membresias`, `GET /membresias/<id>`, `POST /membresias`, `DELETE /membresias/<id>` — Planes de membresía (MySQL).
- `GET /entrenadores`, `POST /entrenadores`, `DELETE /entrenadores/<id>` — Entrenadores (MySQL).
- `GET /pagos`, `POST /pagos` — Registro de pagos y cálculo de vencimiento (MySQL).
- `GET /rutinas`, `GET /rutinas/<id>`, `POST /rutinas`, `DELETE /rutinas/<id>` — Rutinas de entrenamiento (MongoDB).
- `GET /accesos`, `POST /accesos/entrada`, `POST /accesos/salida` — Control de entradas/salidas e historial (Redis).
- `GET /resumen` — Tablero consolidado con métricas de MySQL, MongoDB y Redis.

## Pruebas

Para ejecutar las pruebas unitarias de los endpoints:

```bash
pytest -v
```
