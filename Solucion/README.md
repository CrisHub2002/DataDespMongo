# DataDespensa · MongoDB

Aplicación de consola en Python para gestionar donantes, productos, lotes, familias, rutas y entregas de un banco de alimentos. Resuelve los 20 puntos del enunciado y muestra siempre los documentos creados, actualizados, obtenidos o eliminados.

La documentación completa, con el modelo derivado del esquema MySQL y la explicación de cada operación, está en:

```text
../guia/GUIA_DATADESPENSA_MONGODB.md
```

## Requisitos

- Python 3.10 o superior.
- PyMongo (única dependencia).
- Acceso a MongoDB Atlas o a una instancia de MongoDB.

## Instalación

```bash
cd solucion
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración

Copia `.env.example` como `.env` y rellena las credenciales. El archivo `.env` puede estar en esta carpeta o en la raíz del proyecto.

```env
USUARIO_MONGODB=tu_usuario
PASSWORD_MONGODB=tu_password
CLUSTER_MONGODB=cluster0
DOMINIO_MONGDB=tu_dominio
MONGODB_DB=datadespensa
```

## Uso

```bash
python seed.py     # carga o restablece los datos de ejemplo
python app.py      # abre el menú de las 20 operaciones
```

Si la base está vacía, `app.py` carga los datos de ejemplo automáticamente. La opción `21` del menú también permite restablecerlos.

## Estructura

| Archivo | Contenido |
|---|---|
| `app.py` | Menú y control de la aplicación |
| `db.py` | Conexión, lectura del `.env` y configuración |
| `operaciones.py` | Las 20 operaciones del enunciado |
| `seed.py` | Datos de ejemplo y casos límite |
| `ui.py` | Formato de salida y entrada por consola |
| `requirements.txt` | `pymongo` |

## Seguridad

No subas el `.env` real al repositorio. Está incluido en `.gitignore`.
