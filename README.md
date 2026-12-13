# DataDespensa · MongoDB

Proyecto de consola en Python que implementa las 20 operaciones de MongoDB sobre el negocio de DataDespensa. El modelo documental se deriva del esquema MySQL `DataDespensa/init.sql`.

## Contenido

```text
├── guia/
│   └── GUIA_DATADESPENSA_MONGODB.md   # documentación y guía paso a paso
├── solucion/
│   ├── app.py                         # menú de operaciones
│   ├── db.py                          # conexión a MongoDB
│   ├── operaciones.py                 # las 20 operaciones
│   ├── seed.py                        # datos de ejemplo
│   ├── ui.py                          # entrada/salida por consola
│   └── requirements.txt               # solo pymongo
└── .env                               # credenciales locales (ignorado por Git)
```

## Inicio rápido

```bash
cd solucion
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py
```

La guía completa está en [`guia/GUIA_DATADESPENSA_MONGODB.md`](guia/GUIA_DATADESPENSA_MONGODB.md).
