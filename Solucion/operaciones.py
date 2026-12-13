"""Las 20 operaciones del enunciado, basadas en el esquema MySQL de DataDespensa."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

import ui

ESTADOS_LOTE = ["disponible", "reservado", "entregado", "caducado", "merma"]
TIPOS_DONANTE = ["supermercado", "comercio", "particular", "instituto"]
ACUERDOS = ["convenio", "mensual", "puntual"]


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


def _hoy() -> datetime:
    return _ahora().replace(hour=0, minute=0, second=0, microsecond=0)


def _siguiente_id(db: Database, coleccion: str, campo: str) -> int:
    ultimo = db[coleccion].find_one(sort=[(campo, -1)], projection={campo: 1})
    return (ultimo[campo] + 1) if ultimo else 1


def _listar_zonas(db: Database) -> list[str]:
    return [z["nombre"] for z in db.zonas.find({}, {"_id": 0, "nombre": 1}).sort("id_zona", 1)]


def _codigo_lote(id_lote: int, fecha: datetime) -> str:
    return f"LOTE-{fecha.year}-{fecha.month:02d}{fecha.day:02d}-{id_lote:02d}"


def _buscar_zona(db: Database, nombre: str) -> dict | None:
    return db.zonas.find_one({"nombre": nombre}, {"_id": 0})


def _productos_con_detalle(db: Database) -> list[dict]:
    ids = set()
    for donacion in db.donaciones.find({}, {"_id": 0, "detalles.id_producto": 1}):
        for detalle in donacion.get("detalles", []):
            ids.add(detalle["id_producto"])
    return list(db.productos.find({"id_producto": {"$in": list(ids)}}, {"_id": 0}).sort("id_producto", 1))


def op_01_insertar_donante(db: Database, datos: dict | None = None) -> dict:
    ui.cabecera_operacion(1, "Insertar un donante", "insert_one")
    zonas = _listar_zonas(db)
    if not zonas:
        raise ValueError("No hay zonas. Ejecuta primero el seed de datos.")

    if datos is None:
        datos = {
            "tipo_donante": ui.pedir_opcion("Tipo de donante", TIPOS_DONANTE, "comercio"),
            "nombre": ui.pedir_texto("Nombre del donante"),
            "cif_nif": ui.pedir_texto("CIF/NIF (opcional, Enter para omitir)", obligatorio=False),
            "contacto_nombre": ui.pedir_texto("Persona de contacto (opcional)", obligatorio=False),
            "telefono": ui.pedir_texto("Teléfono (opcional)", obligatorio=False),
            "email": ui.pedir_texto("Email (opcional)", obligatorio=False),
            "direccion": ui.pedir_texto("Dirección (opcional)", obligatorio=False),
            "zona": ui.pedir_opcion("Zona", zonas, zonas[0]),
            "acuerdo": ui.pedir_opcion("Acuerdo", ACUERDOS, "puntual"),
            "observaciones": ui.pedir_texto("Observaciones (opcional)", obligatorio=False),
        }

    tipo = datos.get("tipo_donante")
    if tipo not in TIPOS_DONANTE:
        raise ValueError(f"Tipo de donante no válido: {tipo}")
    zona = _buscar_zona(db, datos.get("zona", ""))
    if not zona:
        raise ValueError(f"La zona no existe: {datos.get('zona')}")
    acuerdo = datos.get("acuerdo")
    if acuerdo and acuerdo not in ACUERDOS:
        raise ValueError(f"Acuerdo no válido: {acuerdo}")

    id_donante = _siguiente_id(db, "donantes", "id_donante")
    doc = {
        "id_donante": id_donante,
        "tipo_donante": tipo,
        "nombre": (datos.get("nombre") or "").strip(),
        "cif_nif": (datos.get("cif_nif") or "").strip() or None,
        "contacto_nombre": (datos.get("contacto_nombre") or "").strip() or None,
        "telefono": (datos.get("telefono") or "").strip() or None,
        "email": (datos.get("email") or "").strip() or None,
        "direccion": (datos.get("direccion") or "").strip() or None,
        "id_zona": zona["id_zona"],
        "zona": zona["nombre"],
        "acuerdo": acuerdo,
        "activo": True,
        "fecha_alta": _hoy(),
        "observaciones": (datos.get("observaciones") or "").strip() or None,
        "created_at": _ahora(),
        "updated_at": _ahora(),
    }
    if not doc["nombre"]:
        raise ValueError("El nombre del donante es obligatorio.")
    try:
        resultado = db.donantes.insert_one(doc)
    except DuplicateKeyError as exc:
        raise ValueError("Ya existe un donante con ese CIF/NIF.") from exc
    doc["_id"] = resultado.inserted_id
    print("Donante insertado:")
    ui.mostrar_documentos([doc])
    print(f"inserted_id: {resultado.inserted_id}")
    return doc


def op_02_insertar_varios_lotes(
    db: Database,
    producto_nombre: str | None = None,
    cantidad: float | None = None,
) -> list[dict]:
    ui.cabecera_operacion(2, "Insertar varios lotes", "insert_many")
    productos = _productos_con_detalle(db)
    if not productos:
        raise ValueError("No hay productos con detalle de donación. Ejecuta el seed.")

    if producto_nombre is None:
        nombres = [p["nombre"] for p in productos]
        producto_nombre = ui.pedir_opcion("Producto de los lotes", nombres, nombres[0])
    producto = next((p for p in productos if p["nombre"] == producto_nombre), None)
    if producto is None:
        raise ValueError(f"Producto no encontrado: {producto_nombre}")

    if cantidad is None:
        cantidad = ui.pedir_float("Cantidad por lote", 5.0, 0.1)
    if cantidad <= 0:
        raise ValueError("La cantidad por lote debe ser mayor que cero.")

    donacion = db.donaciones.find_one(
        {"detalles.id_producto": producto["id_producto"]},
        {"_id": 0},
        sort=[("id_donacion", 1)],
    )
    if not donacion:
        raise ValueError("No se encontró una donación para ese producto.")
    detalle = next(d for d in donacion["detalles"] if d["id_producto"] == producto["id_producto"])
    donante = db.donantes.find_one({"id_donante": donacion["id_donante"]}, {"_id": 0})
    if not donante:
        raise ValueError("No se encontró el donante de la donación.")

    base_id = _siguiente_id(db, "lotes", "id_lote")
    hoy = _hoy()
    nuevos: list[dict] = []
    for indice, dias in enumerate((7, 14, 21)):
        id_lote = base_id + indice
        fecha_entrada = hoy
        fecha_caducidad = hoy + timedelta(days=dias)
        nuevos.append({
            "id_lote": id_lote,
            "id_detalle_donacion": detalle["id_detalle_donacion"],
            "id_donacion": donacion["id_donacion"],
            "codigo_lote": _codigo_lote(id_lote, fecha_entrada),
            "id_donante": donante["id_donante"],
            "donante": donante["nombre"],
            "id_producto": producto["id_producto"],
            "producto": producto["nombre"],
            "categoria": producto["categoria"],
            "unidad_medida": producto["unidad_medida"],
            "id_zona": donacion["id_zona"],
            "zona": donacion["zona"],
            "cantidad_inicial": cantidad,
            "cantidad_disponible": cantidad,
            "fecha_entrada": fecha_entrada,
            "fecha_caducidad": fecha_caducidad,
            "temperatura": 4.0 if producto["perecedero"] else None,
            "estado": "disponible",
            "ubicacion": "Almacén central",
            "created_at": _ahora(),
            "updated_at": _ahora(),
        })

    print(f"Donación de origen: {donacion['id_donacion']} · detalle {detalle['id_detalle_donacion']}")
    resultado = db.lotes.insert_many(nuevos)
    for doc, insertado in zip(nuevos, resultado.inserted_ids):
        doc["_id"] = insertado
    print("Lotes insertados:")
    ui.mostrar_documentos(nuevos)
    print(f"inserted_ids: {resultado.inserted_ids}")
    return nuevos


def op_03_actualizar_un_lote(
    db: Database,
    codigo_lote: str | None = None,
    nuevo_estado: str | None = None,
) -> dict | None:
    ui.cabecera_operacion(3, "Actualizar un lote", "update_one")
    lotes = list(db.lotes.find(
        {}, {"_id": 0, "codigo_lote": 1, "producto": 1, "estado": 1, "cantidad_disponible": 1}
    ).sort("codigo_lote", 1))
    if not lotes:
        raise ValueError("No hay lotes. Ejecuta el seed.")

    if codigo_lote is None:
        print("Lotes disponibles:")
        for lote in lotes:
            print(f"  {lote['codigo_lote']} · {lote['producto']} · {lote['estado']} · {lote['cantidad_disponible']}")
        codigo_lote = ui.pedir_texto("Código del lote", defecto=lotes[0]["codigo_lote"])

    lote = db.lotes.find_one({"codigo_lote": codigo_lote})
    if not lote:
        raise ValueError(f"No existe el lote {codigo_lote}")

    if nuevo_estado is None:
        defecto = "reservado" if lote["estado"] != "reservado" else "disponible"
        nuevo_estado = ui.pedir_opcion("Nuevo estado", ESTADOS_LOTE, defecto)
    if nuevo_estado not in ESTADOS_LOTE:
        raise ValueError(f"Estado no válido: {nuevo_estado}")

    print("Documento antes de la actualización:")
    ui.mostrar_documentos([lote])
    resultado = db.lotes.update_one(
        {"codigo_lote": codigo_lote},
        {"$set": {"estado": nuevo_estado, "updated_at": _ahora()}},
    )
    despues = db.lotes.find_one({"codigo_lote": codigo_lote})
    print("Documento después de la actualización:")
    ui.mostrar_documentos([despues])
    print(f"matched_count={resultado.matched_count}, modified_count={resultado.modified_count}")
    return despues


def op_04_actualizar_varios_lotes(db: Database, fecha_limite: datetime | None = None) -> list[dict]:
    ui.cabecera_operacion(4, "Actualizar varios lotes caducados", "update_many")
    if fecha_limite is None:
        fecha_limite = _hoy()
    filtro = {
        "fecha_caducidad": {"$lt": fecha_limite},
        "estado": {"$nin": ["entregado", "caducado", "merma"]},
    }
    antes = list(db.lotes.find(filtro).sort("fecha_caducidad", 1))
    print(f"Filtro: {filtro}")
    if not antes:
        print("No hay lotes caducados pendientes de actualizar.")
        return []

    print("Documentos antes de la actualización:")
    ui.mostrar_documentos(antes)
    resultado = db.lotes.update_many(
        filtro,
        {"$set": {"estado": "caducado", "updated_at": _ahora()}},
    )
    despues = list(db.lotes.find({"_id": {"$in": [d["_id"] for d in antes]}}).sort("fecha_caducidad", 1))
    print("Documentos después de la actualización:")
    ui.mostrar_documentos(despues)
    print(f"matched_count={resultado.matched_count}, modified_count={resultado.modified_count}")
    return despues

def op_05_lotes_por_zona(db: Database, zona: str | None = None) -> list[dict]:
    ui.cabecera_operacion(5, "Obtener lotes por un atributo (zona)", 'find({"zona": ...})')
    zonas = _listar_zonas(db)
    if not zonas:
        raise ValueError("No hay zonas. Ejecuta el seed.")
    if zona is None:
        zona = ui.pedir_opcion("Zona", zonas, zonas[0])
    filtro = {"zona": zona}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    ui.mostrar_documentos(docs, f"No hay lotes en la zona {zona}.")
    return docs


def op_06_lotes_por_zona_y_estado(
    db: Database,
    zona: str | None = None,
    estado: str | None = None,
) -> list[dict]:
    ui.cabecera_operacion(
        6, "Obtener lotes por varios atributos (zona y estado)",
        'find({"zona": ..., "estado": ...})',
    )
    zonas = _listar_zonas(db)
    if not zonas:
        raise ValueError("No hay zonas. Ejecuta el seed.")
    if zona is None:
        zona = ui.pedir_opcion("Zona", zonas, zonas[0])
    if estado is None:
        estado = ui.pedir_opcion("Estado", ESTADOS_LOTE, "disponible")
    if estado not in ESTADOS_LOTE:
        raise ValueError(f"Estado no válido: {estado}")
    filtro = {"zona": zona, "estado": estado}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    ui.mostrar_documentos(docs, "No hay lotes que cumplan ambos filtros.")
    return docs


def op_07_lotes_temperatura_no_nula(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        7, "Lotes con temperatura no nula",
        'find({"temperatura": {"$ne": null}})',
    )
    filtro = {"temperatura": {"$ne": None}}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    nulos = db.lotes.count_documents({"temperatura": {"$type": "null"}})
    ui.mostrar_documentos(docs)
    print(f"Lotes con temperatura informada: {len(docs)}")
    print(f"Lotes con temperatura null (no incluidos): {nulos}")
    return docs


def op_08_lotes_sin_ubicacion(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        8, "Lotes que no tienen el atributo ubicación",
        'find({"ubicacion": {"$exists": false}})',
    )
    filtro = {"ubicacion": {"$exists": False}}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    nulos = db.lotes.count_documents({"ubicacion": {"$type": "null"}})
    ui.mostrar_documentos(docs)
    print(f"Lotes sin el atributo: {len(docs)}")
    print(f"Lotes con ubicacion: null (sí tienen el atributo, no se incluyen): {nulos}")
    return docs


def op_09_productos_por_categorias(
    db: Database,
    categorias: list[str] | None = None,
) -> list[dict]:
    ui.cabecera_operacion(
        9, "Productos cuyo valor está en una lista",
        'find({"categoria": {"$in": [...]}})',
    )
    if categorias is None:
        categorias = ["Lácteos", "Conservas", "Bebidas"]
    filtro = {"categoria": {"$in": categorias}}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.productos.find(filtro).sort("id_producto", 1))
    ui.mostrar_documentos(docs)
    return docs


def op_10_lotes_cantidad_mayor(
    db: Database,
    minimo: float | None = None,
) -> list[dict]:
    ui.cabecera_operacion(
        10, "Lotes con cantidad disponible superior a un valor",
        'find({"cantidad_disponible": {"$gt": X}})',
    )
    if minimo is None:
        minimo = ui.pedir_float("Cantidad mínima (exclusiva)", 10.0, 0.0)
    filtro = {"cantidad_disponible": {"$gt": minimo}}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.lotes.find(filtro).sort("cantidad_disponible", -1))
    ui.mostrar_documentos(docs)
    return docs


def op_11_lotes_or(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        11, "Lotes que cumplen una condición u otra",
        'find({"$or": [{"zona": "Centro"}, {"estado": "caducado"}]})',
    )
    filtro = {"$or": [{"zona": "Centro"}, {"estado": "caducado"}]}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    ui.mostrar_documentos(docs)
    return docs


def op_12_lotes_no_entregados(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        12, "Lotes que no cumplen la condición estado = entregado",
        'find({"$nor": [{"estado": "entregado"}]})',
    )
    filtro = {"$nor": [{"estado": "entregado"}]}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    ui.mostrar_documentos(docs)
    return docs

def op_13_eliminar_una_alerta(
    db: Database,
    id_alerta: int | None = None,
    confirmar: bool = True,
) -> dict | None:
    ui.cabecera_operacion(13, "Eliminar una alerta", "delete_one")
    alertas = list(db.alertas.find(
        {}, {"_id": 0, "id_alerta": 1, "tipo": 1, "nivel": 1, "estado": 1, "descripcion": 1}
    ).sort("id_alerta", 1))
    if not alertas:
        print("No hay alertas para eliminar.")
        return None

    if id_alerta is None:
        print("Alertas disponibles:")
        for alerta in alertas:
            print(f"  {alerta['id_alerta']} · {alerta['tipo']} · {alerta['nivel']} · {alerta['estado']}")
        id_alerta = ui.pedir_entero("ID de la alerta a eliminar", alertas[0]["id_alerta"], 1)

    alerta = db.alertas.find_one({"id_alerta": id_alerta})
    if not alerta:
        raise ValueError(f"No existe la alerta {id_alerta}")
    print("Documento que se va a eliminar:")
    ui.mostrar_documentos([alerta])
    if confirmar and not ui.confirmar("¿Confirmar eliminación?"):
        print("Operación cancelada.")
        return None

    resultado = db.alertas.delete_one({"id_alerta": id_alerta})
    print(f"deleted_count={resultado.deleted_count}")
    print("Alerta eliminada:")
    ui.mostrar_documentos([alerta])
    return alerta


def op_14_eliminar_lotes_caducados(
    db: Database,
    confirmar: bool = True,
) -> list[dict]:
    ui.cabecera_operacion(14, "Eliminar varios lotes caducados", "delete_many")
    filtro = {"estado": "caducado"}
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    print(f"Filtro aplicado: {filtro}")
    if not docs:
        print("No hay lotes caducados para eliminar.")
        return []

    print(f"Se van a eliminar {len(docs)} lotes:")
    ui.mostrar_documentos(docs)
    if confirmar and not ui.confirmar("¿Confirmar eliminación?"):
        print("Operación cancelada.")
        return []

    resultado = db.lotes.delete_many(filtro)
    print(f"deleted_count={resultado.deleted_count}")
    return docs


def op_15_lotes_orden_caducidad_asc(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        15, "Lotes ordenados por fecha de caducidad ascendente",
        'find().sort("fecha_caducidad", 1)',
    )
    docs = list(db.lotes.find({}).sort("fecha_caducidad", 1))
    ui.mostrar_documentos(docs)
    return docs


def op_16_lotes_orden_cantidad_desc(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        16, "Lotes ordenados por cantidad disponible descendente",
        'find().sort("cantidad_disponible", -1)',
    )
    docs = list(db.lotes.find({}).sort("cantidad_disponible", -1))
    ui.mostrar_documentos(docs)
    return docs


def op_17_primeros_diez_lotes(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        17, "Búsqueda limitada a 10 registros",
        'find().sort("codigo_lote", 1).limit(10)',
    )
    total = db.lotes.count_documents({})
    docs = list(db.lotes.find({}).sort("codigo_lote", 1).limit(10))
    print(f"Total de lotes en la colección: {total}")
    print(f"Documentos devueltos por limit(10): {len(docs)}")
    ui.mostrar_documentos(docs)
    return docs


def op_18_productos_regex(db: Database, patron: str | None = None) -> list[dict]:
    ui.cabecera_operacion(
        18, "Productos cuyo nombre coincide con una expresión regular",
        'find({"nombre": {"$regex": patron, "$options": "i"}})',
    )
    if patron is None:
        patron = ui.pedir_texto("Patrón regex", defecto="^Leche")
    try:
        re.compile(patron)
    except re.error as exc:
        raise ValueError(f"Expresión regular no válida: {exc}") from exc

    filtro = {"nombre": {"$regex": patron, "$options": "i"}}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.productos.find(filtro).sort("id_producto", 1))
    ui.mostrar_documentos(docs, "Ningún producto coincide con el patrón.")
    return docs


def op_19_familias_alergias(
    db: Database,
    alergias: list[str] | None = None,
) -> list[dict]:
    ui.cabecera_operacion(
        19, "Familias con todas las alergias indicadas (operación de array)",
        'find({"alergias": {"$all": [...]}})',
    )
    if alergias is None:
        alergias = ["lácteos", "frutos secos"]
    filtro = {"alergias": {"$all": alergias}}
    print(f"Filtro aplicado: {filtro}")
    docs = list(db.familias.find(filtro).sort("codigo_anonimo", 1))
    ui.mostrar_documentos(docs, "Ninguna familia tiene todas esas alergias.")
    return docs


def op_20_lotes_parcialmente_consumidos(db: Database) -> list[dict]:
    ui.cabecera_operacion(
        20, "Lotes con cantidad disponible menor que la inicial (evaluation)",
        'find({"$expr": {"$lt": ["$cantidad_disponible", "$cantidad_inicial"]}})',
    )
    filtro = {"$expr": {"$lt": ["$cantidad_disponible", "$cantidad_inicial"]}}
    print(f"Filtro aplicado: {filtro}")
    print("$expr compara dos campos del mismo documento, sin usar una constante.")
    docs = list(db.lotes.find(filtro).sort("codigo_lote", 1))
    ui.mostrar_documentos(docs)
    return docs
