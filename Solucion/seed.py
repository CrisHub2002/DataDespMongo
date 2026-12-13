"""Datos de ejemplo de DataDespensa.

El modelo se deriva del esquema MySQL de `DataDespensa/init.sql`:
- Se conservan los identificadores naturales (id_zona, id_donante, ...).
- Se desnormalizan nombres (zona, donante, producto, categoria) para consultar.
- Las tablas de detalle se guardan como arrays dentro del documento principal.
- Se incluyen a propósito valores nulos y atributos ausentes para los puntos 7 y 8.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from pymongo.database import Database

COLECCIONES = [
    "zonas", "categorias_producto", "donantes", "productos", "familias",
    "voluntarios", "donaciones", "lotes", "rutas", "entregas", "alertas",
]


def _ahora() -> datetime:
    return datetime.now(timezone.utc)


def _hoy() -> datetime:
    return _ahora().replace(hour=0, minute=0, second=0, microsecond=0)


def _fecha(dias: int) -> datetime:
    return _hoy() + timedelta(days=dias)


def _completar_timestamps(docs: list[dict]) -> list[dict]:
    ahora = _ahora()
    for doc in docs:
        doc.setdefault("created_at", ahora)
        doc.setdefault("updated_at", ahora)
    return docs


def crear_indices(db: Database) -> None:
    db.zonas.create_index("id_zona", unique=True)
    db.zonas.create_index([("nombre", 1), ("distrito", 1)], unique=True)
    db.categorias_producto.create_index("id_categoria", unique=True)
    db.categorias_producto.create_index("nombre", unique=True)
    db.donantes.create_index("id_donante", unique=True)
    db.donantes.create_index(
        "cif_nif",
        unique=True,
        partialFilterExpression={"cif_nif": {"$type": "string"}},
    )
    db.productos.create_index("id_producto", unique=True)
    db.productos.create_index([("nombre", 1), ("unidad_medida", 1)], unique=True)
    db.familias.create_index("id_familia", unique=True)
    db.familias.create_index("codigo_anonimo", unique=True)
    db.voluntarios.create_index("id_voluntario", unique=True)
    db.donaciones.create_index("id_donacion", unique=True)
    db.lotes.create_index("id_lote", unique=True)
    db.lotes.create_index("codigo_lote", unique=True)
    db.lotes.create_index([("fecha_caducidad", 1), ("estado", 1)])
    db.lotes.create_index([("zona", 1), ("estado", 1)])
    db.rutas.create_index("id_ruta", unique=True)
    db.entregas.create_index("id_entrega", unique=True)
    db.alertas.create_index("id_alerta", unique=True)


def _datos_zonas() -> list[dict]:
    return _completar_timestamps([
        {"id_zona": 1, "nombre": "Centro", "distrito": "Centro", "codigo_postal": "28001",
         "latitud": 40.4168, "longitud": -3.7038, "poblacion_estimada": 45000, "activa": True},
        {"id_zona": 2, "nombre": "Norte", "distrito": "Chamartín", "codigo_postal": "28036",
         "latitud": 40.4722, "longitud": -3.6761, "poblacion_estimada": 38000, "activa": True},
        {"id_zona": 3, "nombre": "Sur", "distrito": "Usera", "codigo_postal": "28026",
         "latitud": 40.3740, "longitud": -3.7060, "poblacion_estimada": 52000, "activa": True},
        {"id_zona": 4, "nombre": "Este", "distrito": "San Blas", "codigo_postal": "28032",
         "latitud": 40.4320, "longitud": -3.6100, "poblacion_estimada": 41000, "activa": True},
    ])


def _datos_categorias() -> list[dict]:
    return _completar_timestamps([
        {"id_categoria": 1, "nombre": "Lácteos", "id_categoria_padre": None,
         "descripcion": "Leche y derivados", "activa": True},
        {"id_categoria": 2, "nombre": "Conservas", "id_categoria_padre": None,
         "descripcion": "Conservas y semiconservas", "activa": True},
        {"id_categoria": 3, "nombre": "Frutas y verduras", "id_categoria_padre": None,
         "descripcion": "Productos frescos", "activa": True},
        {"id_categoria": 4, "nombre": "Panadería", "id_categoria_padre": None,
         "descripcion": "Pan y bollería", "activa": True},
        {"id_categoria": 5, "nombre": "Bebidas", "id_categoria_padre": None,
         "descripcion": "Agua y refrescos", "activa": True},
        {"id_categoria": 6, "nombre": "Higiene", "id_categoria_padre": None,
         "descripcion": "Productos de higiene personal", "activa": True},
        {"id_categoria": 7, "nombre": "Aceites", "id_categoria_padre": None,
         "descripcion": "Aceites comestibles", "activa": True},
    ])


def _datos_donantes() -> list[dict]:
    return _completar_timestamps([
        {"id_donante": 1, "tipo_donante": "supermercado", "nombre": "Supermercado Centro",
         "cif_nif": "B12345678", "contacto_nombre": "Ana López", "telefono": "910000001",
         "email": "ana@supercentro.es", "direccion": "Calle Mayor 1", "id_zona": 1,
         "zona": "Centro", "acuerdo": "convenio", "activo": True,
         "fecha_alta": _fecha(-200), "observaciones": "Recogida semanal"},
        {"id_donante": 2, "tipo_donante": "comercio", "nombre": "Panadería Norte",
         "cif_nif": "B87654321", "contacto_nombre": "Luis Pérez", "telefono": "910000002",
         "email": "luis@panaderianorte.es", "direccion": "Calle Norte 22", "id_zona": 2,
         "zona": "Norte", "acuerdo": "mensual", "activo": True,
         "fecha_alta": _fecha(-150), "observaciones": None},
        {"id_donante": 3, "tipo_donante": "instituto", "nombre": "IES Centro",
         "cif_nif": "Q2800000A", "contacto_nombre": "Marta Ruiz", "telefono": "910000003",
         "email": "marta@iescentro.es", "direccion": "Avenida Centro 5", "id_zona": 1,
         "zona": "Centro", "acuerdo": "puntual", "activo": True,
         "fecha_alta": _fecha(-100), "observaciones": "Campañas escolares"},
        {"id_donante": 4, "tipo_donante": "particular", "nombre": "María García",
         "cif_nif": None, "contacto_nombre": "María García", "telefono": "600000004",
         "email": "maria@example.org", "direccion": "Calle Sur 8", "id_zona": 3,
         "zona": "Sur", "acuerdo": None, "activo": True,
         "fecha_alta": _fecha(-80), "observaciones": None},
        {"id_donante": 5, "tipo_donante": "comercio", "nombre": "Frutería Este",
         "cif_nif": "B11223344", "contacto_nombre": "Carmen Vidal", "telefono": "910000005",
         "email": "carmen@fruteriaeste.es", "direccion": "Calle Este 3", "id_zona": 4,
         "zona": "Este", "acuerdo": "convenio", "activo": True,
         "fecha_alta": _fecha(-60), "observaciones": "Fruta de temporada"},
    ])


def _datos_productos() -> list[dict]:
    return _completar_timestamps([
        {"id_producto": 1, "id_categoria": 1, "categoria": "Lácteos", "nombre": "Leche entera",
         "unidad_medida": "L", "vida_util_dias": 7, "perecedero": True,
         "alergenos": ["lácteos"], "activo": True},
        {"id_producto": 2, "id_categoria": 1, "categoria": "Lácteos", "nombre": "Leche semidesnatada",
         "unidad_medida": "L", "vida_util_dias": 7, "perecedero": True,
         "alergenos": ["lácteos"], "activo": True},
        {"id_producto": 3, "id_categoria": 1, "categoria": "Lácteos", "nombre": "Leche sin lactosa",
         "unidad_medida": "L", "vida_util_dias": 7, "perecedero": True,
         "alergenos": [], "activo": True},
        {"id_producto": 4, "id_categoria": 7, "categoria": "Aceites", "nombre": "Aceite de oliva",
         "unidad_medida": "L", "vida_util_dias": 365, "perecedero": False,
         "alergenos": [], "activo": True},
        {"id_producto": 5, "id_categoria": 2, "categoria": "Conservas", "nombre": "Tomate triturado",
         "unidad_medida": "kg", "vida_util_dias": 365, "perecedero": False,
         "alergenos": [], "activo": True},
        {"id_producto": 6, "id_categoria": 3, "categoria": "Frutas y verduras", "nombre": "Manzanas",
         "unidad_medida": "kg", "vida_util_dias": 14, "perecedero": True,
         "alergenos": [], "activo": True},
        {"id_producto": 7, "id_categoria": 4, "categoria": "Panadería", "nombre": "Pan integral",
         "unidad_medida": "kg", "vida_util_dias": 3, "perecedero": True,
         "alergenos": ["gluten"], "activo": True},
        {"id_producto": 8, "id_categoria": 5, "categoria": "Bebidas", "nombre": "Agua mineral",
         "unidad_medida": "L", "vida_util_dias": 365, "perecedero": False,
         "alergenos": [], "activo": True},
        {"id_producto": 9, "id_categoria": 6, "categoria": "Higiene", "nombre": "Gel de ducha",
         "unidad_medida": "ud", "vida_util_dias": 730, "perecedero": False,
         "alergenos": [], "activo": True},
    ])

def _datos_familias() -> list[dict]:
    return _completar_timestamps([
        {"id_familia": 1, "codigo_anonimo": "FAM-0001", "nombre_tutor": "Lucía M.",
         "num_adultos": 2, "num_menores": 2, "id_zona": 1, "zona": "Centro",
         "prioridad": "alta", "alergias": ["lácteos", "frutos secos"],
         "dietas": ["sin lactosa"], "situacion_social": "Desempleo de larga duración",
         "fecha_alta": _fecha(-120), "activa": True},
        {"id_familia": 2, "codigo_anonimo": "FAM-0002", "nombre_tutor": "Ahmed B.",
         "num_adultos": 1, "num_menores": 3, "id_zona": 2, "zona": "Norte",
         "prioridad": "alta", "alergias": ["lácteos", "frutos secos"],
         "dietas": ["halal"], "situacion_social": "Familia monoparental",
         "fecha_alta": _fecha(-90), "activa": True},
        {"id_familia": 3, "codigo_anonimo": "FAM-0003", "nombre_tutor": "Rosa P.",
         "num_adultos": 2, "num_menores": 0, "id_zona": 3, "zona": "Sur",
         "prioridad": "media", "alergias": ["gluten"], "dietas": [],
         "situacion_social": "Ingresos bajos", "fecha_alta": _fecha(-70), "activa": True},
        {"id_familia": 4, "codigo_anonimo": "FAM-0004", "nombre_tutor": None,
         "num_adultos": 1, "num_menores": 1, "id_zona": 4, "zona": "Este",
         "prioridad": "baja", "alergias": [], "dietas": ["vegetariana"],
         "situacion_social": "Persona refugiada", "fecha_alta": _fecha(-45), "activa": True},
        {"id_familia": 5, "codigo_anonimo": "FAM-0005", "nombre_tutor": "Carmen S.",
         "num_adultos": 3, "num_menores": 2, "id_zona": 1, "zona": "Centro",
         "prioridad": "media", "alergias": ["lácteos"], "dietas": [],
         "situacion_social": "Paro parcial", "fecha_alta": _fecha(-30), "activa": True},
        {"id_familia": 6, "codigo_anonimo": "FAM-0006", "nombre_tutor": "José L.",
         "num_adultos": 1, "num_menores": 0, "id_zona": 2, "zona": "Norte",
         "prioridad": "baja", "alergias": None, "dietas": None,
         "situacion_social": "Persona mayor sola", "fecha_alta": _fecha(-20), "activa": True},
    ])


def _datos_voluntarios() -> list[dict]:
    return _completar_timestamps([
        {"id_voluntario": 1, "nombre": "Elena Ruiz", "telefono": "600000001",
         "email": "elena@example.org", "id_zona": 1, "zona": "Centro",
         "disponibilidad": "Martes y jueves", "habilidades": ["conducción", "reparto"],
         "tiene_vehiculo": True, "activo": True, "fecha_alta": _fecha(-300)},
        {"id_voluntario": 2, "nombre": "Mario Gil", "telefono": "600000002",
         "email": "mario@example.org", "id_zona": 2, "zona": "Norte",
         "disponibilidad": "Sábados", "habilidades": ["carga", "reparto"],
         "tiene_vehiculo": True, "activo": True, "fecha_alta": _fecha(-250)},
        {"id_voluntario": 3, "nombre": "Sara Peña", "telefono": "600000003",
         "email": "sara@example.org", "id_zona": 3, "zona": "Sur",
         "disponibilidad": "Lunes y miércoles", "habilidades": ["clasificación"],
         "tiene_vehiculo": False, "activo": True, "fecha_alta": _fecha(-180)},
        {"id_voluntario": 4, "nombre": "Diego Torres", "telefono": "600000004",
         "email": "diego@example.org", "id_zona": 4, "zona": "Este",
         "disponibilidad": "Viernes", "habilidades": ["conducción"],
         "tiene_vehiculo": True, "activo": True, "fecha_alta": _fecha(-90)},
    ])


def _datos_donaciones() -> list[dict]:
    return _completar_timestamps([
        {"id_donacion": 1, "id_donante": 1, "donante": "Supermercado Centro",
         "fecha": _fecha(-5), "canal": "recogida", "id_zona": 1, "zona": "Centro",
         "valor_estimado": 120.50, "estado": "recibida",
         "observaciones": "Lácteos y conservas",
         "detalles": [
             {"id_detalle_donacion": 1, "id_producto": 1, "producto": "Leche entera",
              "cantidad": 40.0, "unidad": "L", "precio_estimado": 0.95},
             {"id_detalle_donacion": 2, "id_producto": 5, "producto": "Tomate triturado",
              "cantidad": 20.0, "unidad": "kg", "precio_estimado": 1.20},
         ]},
        {"id_donacion": 2, "id_donante": 2, "donante": "Panadería Norte",
         "fecha": _fecha(-3), "canal": "entrega_en_donante", "id_zona": 2, "zona": "Norte",
         "valor_estimado": 45.0, "estado": "recibida", "observaciones": None,
         "detalles": [
             {"id_detalle_donacion": 3, "id_producto": 7, "producto": "Pan integral",
              "cantidad": 15.0, "unidad": "kg", "precio_estimado": 2.10},
         ]},
        {"id_donacion": 3, "id_donante": 3, "donante": "IES Centro",
         "fecha": _fecha(-2), "canal": "recogida", "id_zona": 1, "zona": "Centro",
         "valor_estimado": 60.0, "estado": "registrada",
         "observaciones": "Campaña de recogida",
         "detalles": [
             {"id_detalle_donacion": 4, "id_producto": 2, "producto": "Leche semidesnatada",
              "cantidad": 24.0, "unidad": "L", "precio_estimado": 0.90},
             {"id_detalle_donacion": 5, "id_producto": 8, "producto": "Agua mineral",
              "cantidad": 30.0, "unidad": "L", "precio_estimado": 0.35},
         ]},
        {"id_donacion": 4, "id_donante": 4, "donante": "María García",
         "fecha": _fecha(-1), "canal": "entrega_en_donante", "id_zona": 3, "zona": "Sur",
         "valor_estimado": None, "estado": "recibida",
         "observaciones": "Productos frescos",
         "detalles": [
             {"id_detalle_donacion": 6, "id_producto": 6, "producto": "Manzanas",
              "cantidad": 18.0, "unidad": "kg", "precio_estimado": 1.50},
             {"id_detalle_donacion": 7, "id_producto": 3, "producto": "Leche sin lactosa",
              "cantidad": 12.0, "unidad": "L", "precio_estimado": 1.10},
         ]},
        {"id_donacion": 5, "id_donante": 5, "donante": "Frutería Este",
         "fecha": _fecha(-1), "canal": "recogida", "id_zona": 4, "zona": "Este",
         "valor_estimado": 75.25, "estado": "recibida",
         "observaciones": "Fruta de temporada",
         "detalles": [
             {"id_detalle_donacion": 8, "id_producto": 6, "producto": "Manzanas",
              "cantidad": 25.0, "unidad": "kg", "precio_estimado": 1.40},
             {"id_detalle_donacion": 9, "id_producto": 4, "producto": "Aceite de oliva",
              "cantidad": 10.0, "unidad": "L", "precio_estimado": 6.50},
         ]},
    ])

_OMITIR = object()


def _datos_lotes(
    donaciones: list[dict],
    productos: list[dict],
    donantes: list[dict],
) -> list[dict]:
    """20 lotes con casos límite: nulos, ausentes, caducados y parciales."""
    productos_por_id = {p["id_producto"]: p for p in productos}
    donantes_por_id = {d["id_donante"]: d for d in donantes}
    detalles: dict[int, tuple[dict, dict]] = {}
    for donacion in donaciones:
        for detalle in donacion["detalles"]:
            detalles[detalle["id_detalle_donacion"]] = (donacion, detalle)

    # (detalle, inicial, disponible, dias_entrada, dias_caducidad, temperatura, estado, ubicacion)
    plantillas = [
        (1, 40.0, 40.0, -20, 5, 4.0, "disponible", "Cámara 1"),
        (1, 25.0, 10.0, -30, 2, 4.0, "reservado", "Cámara 1"),
        (1, 30.0, 30.0, -40, -1, 4.0, "disponible", "Cámara 1"),
        (2, 20.0, 20.0, -25, 180, None, "disponible", "Estante A"),
        (2, 15.0, 5.0, -35, 150, None, "reservado", None),
        (3, 15.0, 15.0, -2, 1, 18.0, "disponible", "Estante B"),
        (3, 10.0, 0.0, -10, -1, 18.0, "entregado", "Estante B"),
        (4, 24.0, 24.0, -15, 6, 4.0, "disponible", "Cámara 2"),
        (4, 12.0, 12.0, -20, 3, 4.0, "disponible", _OMITIR),
        (5, 30.0, 30.0, -18, 300, None, "disponible", "Estante C"),
        (5, 18.0, 0.0, -50, -10, None, "caducado", _OMITIR),
        (6, 18.0, 18.0, -3, 10, 8.0, "disponible", "Cámara 3"),
        (6, 12.0, 4.0, -5, -3, 8.0, "reservado", None),
        (7, 12.0, 12.0, -12, 5, 4.0, "disponible", _OMITIR),
        (7, 8.0, 8.0, -22, -2, 4.0, "merma", "Cámara 2"),
        (8, 25.0, 20.0, -4, 9, 8.0, "disponible", "Cámara 3"),
        (8, 15.0, 15.0, -1, 12, 8.0, "reservado", _OMITIR),
        (9, 10.0, 10.0, -60, 200, None, "disponible", "Estante D"),
        (1, 20.0, 20.0, -5, 4, 4.0, "disponible", "Cámara 1"),
        (6, 30.0, 12.0, -7, 7, 8.0, "reservado", "Cámara 3"),
        (1, 10.0, 10.0, -30, -5, 4.0, "caducado", "Cámara 1"),
    ]

    lotes: list[dict] = []
    for id_lote, (id_detalle, inicial, disponible, dias_entrada, dias_caducidad,
                  temperatura, estado, ubicacion) in enumerate(plantillas, start=1):
        donacion, detalle = detalles[id_detalle]
        producto = productos_por_id[detalle["id_producto"]]
        donante = donantes_por_id[donacion["id_donante"]]
        fecha_entrada = _fecha(dias_entrada)
        fecha_caducidad = _fecha(dias_caducidad)
        if fecha_caducidad < fecha_entrada:
            raise ValueError(f"Lote {id_lote}: caducidad anterior a la entrada")

        lote = {
            "id_lote": id_lote,
            "id_detalle_donacion": id_detalle,
            "id_donacion": donacion["id_donacion"],
            "codigo_lote": f"LOTE-{fecha_entrada.year}-{fecha_entrada.month:02d}{fecha_entrada.day:02d}-{id_lote:02d}",
            "id_donante": donante["id_donante"],
            "donante": donante["nombre"],
            "id_producto": producto["id_producto"],
            "producto": producto["nombre"],
            "categoria": producto["categoria"],
            "unidad_medida": producto["unidad_medida"],
            "id_zona": donacion["id_zona"],
            "zona": donacion["zona"],
            "cantidad_inicial": inicial,
            "cantidad_disponible": disponible,
            "fecha_entrada": fecha_entrada,
            "fecha_caducidad": fecha_caducidad,
            "temperatura": temperatura,
            "estado": estado,
        }
        if ubicacion is not _OMITIR:
            lote["ubicacion"] = ubicacion
        lotes.append(lote)
    return _completar_timestamps(lotes)

def _datos_entregas(lotes: list[dict]) -> list[dict]:
    por_id = {lote["id_lote"]: lote for lote in lotes}

    def detalle(id_detalle: int, id_lote: int, cantidad: float, estado: str) -> dict:
        lote = por_id[id_lote]
        return {
            "id_detalle_entrega": id_detalle,
            "id_lote": id_lote,
            "codigo_lote": lote["codigo_lote"],
            "producto": lote["producto"],
            "cantidad": cantidad,
            "unidad": lote["unidad_medida"],
            "estado": estado,
        }

    return _completar_timestamps([
        {"id_entrega": 1, "id_familia": 1, "familia_codigo": "FAM-0001",
         "id_zona": 1, "zona": "Centro", "fecha_entrega": _fecha(-1),
         "estado": "entregada", "observaciones": "Entrega completa",
         "id_ruta": 1, "ruta_codigo": "RUT-0001",
         "detalles": [detalle(1, 1, 6.0, "entregado"), detalle(2, 4, 2.0, "entregado")]},
        {"id_entrega": 2, "id_familia": 2, "familia_codigo": "FAM-0002",
         "id_zona": 2, "zona": "Norte", "fecha_entrega": _fecha(-1),
         "estado": "entregada", "observaciones": None,
         "id_ruta": 1, "ruta_codigo": "RUT-0001",
         "detalles": [detalle(3, 6, 3.0, "entregado")]},
        {"id_entrega": 3, "id_familia": 3, "familia_codigo": "FAM-0003",
         "id_zona": 3, "zona": "Sur", "fecha_entrega": None,
         "estado": "planificada", "observaciones": "Pendiente de confirmar",
         "id_ruta": 2, "ruta_codigo": "RUT-0002",
         "detalles": [detalle(4, 12, 4.0, "entregado")]},
        {"id_entrega": 4, "id_familia": 4, "familia_codigo": "FAM-0004",
         "id_zona": 4, "zona": "Este", "fecha_entrega": _fecha(1),
         "estado": "en_ruta", "observaciones": None,
         "id_ruta": 2, "ruta_codigo": "RUT-0002",
         "detalles": [detalle(5, 16, 5.0, "entregado")]},
        {"id_entrega": 5, "id_familia": 5, "familia_codigo": "FAM-0005",
         "id_zona": 1, "zona": "Centro", "fecha_entrega": _fecha(2),
         "estado": "planificada", "observaciones": "Incluir productos sin lactosa",
         "id_ruta": 3, "ruta_codigo": "RUT-0003",
         "detalles": [detalle(6, 19, 4.0, "entregado")]},
    ])


def _datos_rutas(entregas: list[dict]) -> list[dict]:
    def parada(id_parada: int, id_entrega: int, orden: int, hora: str,
               hora_real: str | None, estado: str, observaciones: str | None = None) -> dict:
        entrega = next(e for e in entregas if e["id_entrega"] == id_entrega)
        return {
            "id_parada": id_parada,
            "id_entrega": id_entrega,
            "familia_codigo": entrega["familia_codigo"],
            "orden": orden,
            "hora_estimada": hora,
            "hora_real": hora_real,
            "estado": estado,
            "observaciones": observaciones,
        }

    return _completar_timestamps([
        {"id_ruta": 1, "fecha": _fecha(-1), "id_voluntario": 1, "voluntario": "Elena Ruiz",
         "vehiculo": "Furgoneta", "km_estimados": 12.5, "km_reales": 13.0,
         "hora_inicio": "09:00", "hora_fin": "12:30", "estado": "completada",
         "paradas": [parada(1, 1, 1, "09:30", "09:40", "entregada"),
                     parada(2, 2, 2, "10:30", "10:45", "entregada")]},
        {"id_ruta": 2, "fecha": _fecha(1), "id_voluntario": 2, "voluntario": "Mario Gil",
         "vehiculo": "Coche", "km_estimados": 8.0, "km_reales": None,
         "hora_inicio": "10:00", "hora_fin": None, "estado": "planificada",
         "paradas": [parada(3, 3, 1, "10:30", None, "pendiente"),
                     parada(4, 4, 2, "11:30", None, "pendiente")]},
        {"id_ruta": 3, "fecha": _fecha(2), "id_voluntario": 4, "voluntario": "Diego Torres",
         "vehiculo": "Furgoneta", "km_estimados": 15.0, "km_reales": None,
         "hora_inicio": "09:30", "hora_fin": None, "estado": "planificada",
         "paradas": [parada(5, 5, 1, "10:00", None, "pendiente")]},
    ])


def _datos_alertas() -> list[dict]:
    return _completar_timestamps([
        {"id_alerta": 1, "tipo": "caducidad", "id_lote": 3, "id_ruta": None,
         "id_entrega": None, "fecha": _fecha(-1), "nivel": "critica",
         "estado": "abierta", "descripcion": "Lote de leche caducado sin repartir",
         "id_voluntario": None, "fecha_resolucion": None},
        {"id_alerta": 2, "tipo": "stock_bajo", "id_lote": 2, "id_ruta": None,
         "id_entrega": None, "fecha": _fecha(-2), "nivel": "aviso",
         "estado": "en_proceso", "descripcion": "Quedan pocas unidades reservadas",
         "id_voluntario": 3, "fecha_resolucion": None},
        {"id_alerta": 3, "tipo": "ruta_retrasada", "id_lote": None, "id_ruta": 2,
         "id_entrega": None, "fecha": _fecha(-1), "nivel": "aviso",
         "estado": "abierta", "descripcion": "Ruta pendiente de confirmar",
         "id_voluntario": 2, "fecha_resolucion": None},
        {"id_alerta": 4, "tipo": "incidencia", "id_lote": None, "id_ruta": None,
         "id_entrega": 3, "fecha": _fecha(-3), "nivel": "info",
         "estado": "resuelta", "descripcion": "Dirección de entrega corregida",
         "id_voluntario": 1, "fecha_resolucion": _fecha(-2)},
        {"id_alerta": 5, "tipo": "caducidad", "id_lote": 11, "id_ruta": None,
         "id_entrega": None, "fecha": _fecha(-5), "nivel": "critica",
         "estado": "resuelta", "descripcion": "Lote retirado y registrado como merma",
         "id_voluntario": None, "fecha_resolucion": _fecha(-4)},
    ])


def reset(db: Database) -> dict[str, int]:
    """Borra y vuelve a crear todas las colecciones de la aplicación."""
    for nombre in COLECCIONES:
        db[nombre].drop()
    crear_indices(db)

    zonas = _datos_zonas()
    categorias = _datos_categorias()
    donantes = _datos_donantes()
    productos = _datos_productos()
    familias = _datos_familias()
    voluntarios = _datos_voluntarios()
    donaciones = _datos_donaciones()
    lotes = _datos_lotes(donaciones, productos, donantes)
    entregas = _datos_entregas(lotes)
    rutas = _datos_rutas(entregas)
    alertas = _datos_alertas()

    db.zonas.insert_many(zonas)
    db.categorias_producto.insert_many(categorias)
    db.donantes.insert_many(donantes)
    db.productos.insert_many(productos)
    db.familias.insert_many(familias)
    db.voluntarios.insert_many(voluntarios)
    db.donaciones.insert_many(donaciones)
    db.lotes.insert_many(lotes)
    db.entregas.insert_many(entregas)
    db.rutas.insert_many(rutas)
    db.alertas.insert_many(alertas)

    return {nombre: db[nombre].count_documents({}) for nombre in COLECCIONES}


def resumen(db: Database) -> None:
    print("\nResumen de datos de ejemplo:")
    for nombre in COLECCIONES:
        print(f"  {nombre:22s} {db[nombre].count_documents({}):3d} documentos")
    print("\nCasos límite preparados:")
    print(f"  Lotes con temperatura nula:        {db.lotes.count_documents({'temperatura': {'$type': 'null'}})}")
    print(f"  Lotes sin atributo ubicacion:      {db.lotes.count_documents({'ubicacion': {'$exists': False}})}")
    print(f"  Lotes con ubicacion nula:          {db.lotes.count_documents({'ubicacion': {'$type': 'null'}})}")
    print(f"  Lotes caducados:                   {db.lotes.count_documents({'estado': 'caducado'})}")
    print(f"  Lotes con cantidad parcial:        {db.lotes.count_documents({'$expr': {'$lt': ['$cantidad_disponible', '$cantidad_inicial']}})}")
    print(f"  Familias con array de alergias:    {db.familias.count_documents({'alergias': {'$type': 'array'}})}")


def main() -> None:
    import db as dbmod

    cliente, base = dbmod.conectar()
    try:
        reset(base)
        resumen(base)
        print("\nDatos de ejemplo cargados correctamente.")
    finally:
        dbmod.cerrar(cliente)


if __name__ == "__main__":
    main()
