"""Datos de prueba SINTÉTICOS para la HU-09 (vivero en Neiva, Huila).

Los generó la IA con contexto local (plantas, barrios y costumbres de riego del Huila) y los
revisé a mano. No hay personas reales: los nombres son inventados, los celulares son
ficticios (300 000 00xx) y los correos usan el dominio de ejemplo «ejemplo.com».
"""
import pytest

# (texto, ¿trae dato personal?, qué caso difícil cubre). El esperado lo puse a mano con la regla.
OBSERVACIONES_SINTETICAS = [
    ("La begonia del balcón tiene manchas café en las hojas", False, "tildes"),
    ("La riego con agua de la llave, la compré en la plaza de Las Granjas", False, "lugar local"),
    ("Es una 'lengua de suegra' y se está doblando", False, "apóstrofo"),
    ("La señora del vivero dijo que el año pasado dio piñas", False, "ñ"),
    ("", False, "texto vacío"),
    ("Le eché 0 gramos de abono este mes", False, "valor en cero"),
    ("Mide 1,5 m, la riego cada 3 días y es la PL-0007", False, "números cortos y código"),
    ("Me costó $35.000 en el vivero de Altico", False, "precio con punto de miles"),
    ("Soy Ñusta, mi cel es 300 000 0001", True, "ñ y celular con espacios"),
    ("Escríbanle a Andrés D'Alessandro: andres.dalessandro@ejemplo.com", True, "apóstrofo, correo"),
    ("Mi número es +57 (300) 000-0002", True, "celular con +57, paréntesis y guion"),
    ("Llamar al 3000000003 3000000004", True, "dos celulares separados por un espacio"),
]


@pytest.fixture
def observaciones_sinteticas():
    """Lista nueva de observaciones inventadas en cada prueba."""
    return list(OBSERVACIONES_SINTETICAS)
