"""Ejemplo de uso de revisar_observaciones (HU-09). Ejecución: python ejemplo.py"""
from escaner.observaciones import revisar_observaciones

ejemplos = [
    "  las hojas de abajo se pusieron amarillas  ",
    "la riego cada 3 días y mide 30 cm",
    None,
    "soy Pedro y mi cel es 300 123 4567",
    "escríbanme a pedro.gomez@correo.com",
]

for texto in ejemplos:
    try:
        resultado = revisar_observaciones(texto)
        print(f"{texto!r} -> se envía: {resultado!r}")
    except ValueError as error:
        print(f"{texto!r} -> {error}")
