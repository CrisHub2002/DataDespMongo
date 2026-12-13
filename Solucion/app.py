"""Aplicación de consola DataDespensa · MongoDB.

Ejecuta:  python app.py
"""
from __future__ import annotations

import ctypes
import os
import sys

from pymongo.errors import PyMongoError

import db as dbmod
import operaciones as ops
import seed
import ui


def _configurar_consola() -> None:
    """Fuerza UTF-8 en la consola de Windows para mostrar acentos y símbolos."""
    if os.name == "nt":
        try:
            ctypes.windll.kernel32.SetConsoleOutputCP(65001)
        except Exception:
            pass
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            try:
                flujo.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


_configurar_consola()

GRUPOS = [
    ("INSERCIONES", [
        (1, "Insertar un donante", ops.op_01_insertar_donante),
        (2, "Insertar varios lotes", ops.op_02_insertar_varios_lotes),
    ]),
    ("ACTUALIZACIONES", [
        (3, "Actualizar un lote", ops.op_03_actualizar_un_lote),
        (4, "Actualizar varios lotes caducados", ops.op_04_actualizar_varios_lotes),
    ]),
    ("CONSULTAS", [
        (5, "Lotes por zona", ops.op_05_lotes_por_zona),
        (6, "Lotes por zona y estado", ops.op_06_lotes_por_zona_y_estado),
        (7, "Lotes con temperatura no nula", ops.op_07_lotes_temperatura_no_nula),
        (8, "Lotes sin el atributo ubicación", ops.op_08_lotes_sin_ubicacion),
        (9, "Productos por lista de categorías", ops.op_09_productos_por_categorias),
        (10, "Lotes con cantidad superior a un umbral", ops.op_10_lotes_cantidad_mayor),
        (11, "Lotes que cumplen una condición u otra", ops.op_11_lotes_or),
        (12, "Lotes que no están entregados", ops.op_12_lotes_no_entregados),
    ]),
    ("BORRADOS", [
        (13, "Eliminar una alerta", ops.op_13_eliminar_una_alerta),
        (14, "Eliminar varios lotes caducados", ops.op_14_eliminar_lotes_caducados),
    ]),
    ("ORDENACIÓN, LÍMITE, REGEX, ARRAYS Y EVALUACIÓN", [
        (15, "Lotes ordenados por caducidad ascendente", ops.op_15_lotes_orden_caducidad_asc),
        (16, "Lotes ordenados por cantidad descendente", ops.op_16_lotes_orden_cantidad_desc),
        (17, "Primeros 10 lotes", ops.op_17_primeros_diez_lotes),
        (18, "Productos por expresión regular", ops.op_18_productos_regex),
        (19, "Familias con todas las alergias ($all)", ops.op_19_familias_alergias),
        (20, "Lotes parcialmente consumidos ($expr)", ops.op_20_lotes_parcialmente_consumidos),
    ]),
]


def mostrar_menu() -> None:
    print("\n" + "=" * 78)
    print("DataDespensa · MongoDB · Menú de operaciones")
    print("=" * 78)
    for nombre, opciones in GRUPOS:
        print(f"\n--- {nombre} ---")
        for numero, texto, _ in opciones:
            print(f"  {numero:2d}. {texto}")
    print("\n--- UTILIDADES ---")
    print("  21. Restablecer datos de ejemplo")
    print("   0. Salir")


def buscar_operacion(numero: int):
    for _, opciones in GRUPOS:
        for n, _, funcion in opciones:
            if n == numero:
                return funcion
    return None


def main() -> None:
    print("Conectando con MongoDB Atlas...")
    try:
        cliente, base = dbmod.conectar()
    except Exception as exc:
        print("\nNo se pudo conectar con MongoDB.")
        print(f"Detalle: {exc}")
        print("Revisa el archivo .env y la conexión a internet.")
        return

    try:
        try:
            if base.lotes.count_documents({}) == 0 or base.donantes.count_documents({}) == 0:
                print("Base de datos vacía. Cargando datos de ejemplo...")
                seed.reset(base)
                seed.resumen(base)
        except Exception as exc:
            print(f"\nNo se pudieron preparar los datos de ejemplo: {exc}")
            return

        while True:
            mostrar_menu()
            entrada = ui.pedir_texto("\nElige una operación", defecto="0")
            try:
                numero = int(entrada)
            except ValueError:
                print("Introduce un número del menú.")
                continue

            if numero == 0:
                print("\nHasta luego.")
                break
            if numero == 21:
                if ui.confirmar("Se borrarán y recrearán los datos. ¿Continuar?"):
                    seed.reset(base)
                    seed.resumen(base)
                    print("Datos de ejemplo restablecidos.")
                else:
                    print("Operación cancelada.")
                ui.pausar()
                continue

            funcion = buscar_operacion(numero)
            if funcion is None:
                print("Opción no válida.")
                continue

            try:
                funcion(base)
            except (ValueError, RuntimeError, PyMongoError) as exc:
                print(f"\nError: {exc}")
            except KeyboardInterrupt:
                print("\nOperación cancelada por el usuario.")
            ui.pausar()
    except KeyboardInterrupt:
        print("\n\nSaliendo de la aplicación...")
    finally:
        dbmod.cerrar(cliente)


if __name__ == "__main__":
    main()
