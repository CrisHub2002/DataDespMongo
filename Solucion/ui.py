"""Entrada y salida por consola, solo con la librería estándar."""
from __future__ import annotations

import json
from datetime import date, datetime
from typing import Any, Iterable

from bson import ObjectId
from bson.decimal128 import Decimal128


def titulo(texto: str) -> None:
    print("\n" + "=" * 78)
    print(texto)
    print("=" * 78)


def cabecera_operacion(numero: int, texto: str, operacion: str) -> None:
    print("\n" + "#" * 78)
    print(f"OPERACIÓN {numero} · {texto}")
    print(f"Operación MongoDB: {operacion}")
    print("#" * 78)


def _serializar(valor: Any) -> Any:
    if isinstance(valor, ObjectId):
        return str(valor)
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    if isinstance(valor, Decimal128):
        return str(valor)
    return str(valor)


def mostrar_documentos(
    documentos: Iterable[dict],
    vacio: str = "No hay documentos.",
) -> None:
    docs = list(documentos)
    if not docs:
        print(vacio)
        return
    print(f"Documentos mostrados: {len(docs)}")
    for indice, doc in enumerate(docs, 1):
        print(f"\n--- Documento {indice} ---")
        print(json.dumps(doc, indent=2, ensure_ascii=False, default=_serializar))


def pedir_texto(
    mensaje: str,
    defecto: str | None = None,
    obligatorio: bool = True,
) -> str:
    while True:
        etiqueta = mensaje
        if defecto is not None:
            etiqueta += f" [{defecto}]"
        valor = input(etiqueta + ": ").strip()
        if not valor and defecto is not None:
            return defecto
        if valor or not obligatorio:
            return valor
        print("Este campo es obligatorio.")


def pedir_entero(
    mensaje: str,
    defecto: int | None = None,
    minimo: int | None = None,
) -> int:
    while True:
        texto = pedir_texto(mensaje, str(defecto) if defecto is not None else None)
        try:
            valor = int(texto)
        except ValueError:
            print("Introduce un número entero válido.")
            continue
        if minimo is not None and valor < minimo:
            print(f"El valor debe ser mayor o igual que {minimo}.")
            continue
        return valor


def pedir_float(
    mensaje: str,
    defecto: float | None = None,
    minimo: float | None = None,
) -> float:
    while True:
        texto = pedir_texto(mensaje, str(defecto) if defecto is not None else None)
        try:
            valor = float(texto.replace(",", "."))
        except ValueError:
            print("Introduce un número válido.")
            continue
        if minimo is not None and valor < minimo:
            print(f"El valor debe ser mayor o igual que {minimo}.")
            continue
        return valor


def pedir_opcion(
    mensaje: str,
    opciones: list[str],
    defecto: str | None = None,
) -> str:
    print(f"\n{mensaje}")
    for indice, opcion in enumerate(opciones, 1):
        print(f"  {indice}. {opcion}")
    while True:
        texto = pedir_texto("Elige una opción", defecto=defecto)
        if texto in opciones:
            return texto
        if texto.isdigit() and 1 <= int(texto) <= len(opciones):
            return opciones[int(texto) - 1]
        print("Opción no válida.")


def confirmar(mensaje: str) -> bool:
    return pedir_texto(mensaje + " (s/N)", defecto="N").lower() in {"s", "si", "sí"}


def pausar() -> None:
    input("\nPulsa Enter para volver al menú...")
