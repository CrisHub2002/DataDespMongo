"""Conexión a MongoDB Atlas y lectura de configuración.

No se usan librerías externas salvo PyMongo (driver oficial de MongoDB).
El archivo .env se lee con la librería estándar de Python.
"""
from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote_plus

from pymongo import MongoClient
from pymongo.database import Database

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent


def _leer_env(ruta: Path) -> dict[str, str]:
    """Lee un .env sencillo: CLAVE=valor, con comentarios y comillas."""
    datos: dict[str, str] = {}
    if not ruta.is_file():
        return datos
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        datos[clave.strip()] = valor.strip().strip('"').strip("'")
    return datos


def cargar_configuracion() -> tuple[str, str]:
    """Devuelve (uri, nombre_base_datos) sin exponer credenciales."""
    env: dict[str, str] = {}

    # Se busca .env en el directorio actual, en solucion/ y en la raíz.
    for ruta in (Path.cwd() / ".env", BASE_DIR / ".env", PROJECT_ROOT / ".env"):
        env.update(_leer_env(ruta))

    # Las variables de entorno del sistema tienen prioridad.
    claves = (
        "MONGODB_URI", "MONGODB_DB", "USUARIO_MONGODB", "PASSWORD_MONGODB",
        "CLUSTER_MONGODB", "DOMINIO_MONGDB", "DOMINIO_MONGODB",
    )
    for clave in claves:
        if os.getenv(clave):
            env[clave] = os.environ[clave]

    uri = env.get("MONGODB_URI")
    if not uri:
        usuario = env.get("USUARIO_MONGODB")
        password = env.get("PASSWORD_MONGODB")
        cluster = env.get("CLUSTER_MONGODB")
        dominio = env.get("DOMINIO_MONGDB") or env.get("DOMINIO_MONGODB")

        faltan = [
            nombre for nombre, valor in (
                ("USUARIO_MONGODB", usuario),
                ("PASSWORD_MONGODB", password),
                ("CLUSTER_MONGODB", cluster),
                ("DOMINIO_MONGDB", dominio),
            ) if not valor
        ]
        if faltan:
            raise RuntimeError(
                "Faltan variables en .env: " + ", ".join(faltan)
            )

        host = cluster if cluster.endswith(".mongodb.net") else f"{cluster}.{dominio}.mongodb.net"
        uri = (
            f"mongodb+srv://{quote_plus(usuario)}:{quote_plus(password)}"
            f"@{host}/?retryWrites=true&w=majority"
        )

    nombre_bd = env.get("MONGODB_DB", "datadespensa")
    return uri, nombre_bd


def conectar() -> tuple[MongoClient, Database]:
    """Crea el cliente, comprueba la conexión y devuelve la base de datos."""
    uri, nombre_bd = cargar_configuracion()
    cliente = MongoClient(
        uri,
        serverSelectionTimeoutMS=10000,
        appname="DataDespensa-Mongo",
    )
    cliente.admin.command("ping")
    return cliente, cliente[nombre_bd]


def cerrar(cliente: MongoClient) -> None:
    cliente.close()
