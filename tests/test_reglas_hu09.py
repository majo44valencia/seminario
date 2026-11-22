"""Semana 7: pruebas de las reglas de la HU-09.

Los casos salen de particiones de equivalencia, valores límite y tablas de decisión
(ver registro_pruebas.md). La IA escribió un borrador y esta es la versión que revisé.
Cada esperado sale de la regla, no de correr el código.
"""
import pytest

from escaner.observaciones import (
    revisar_observaciones,
    tiene_celular,
    tiene_correo,
    tiene_dato_personal,
)

MENSAJE_DATO = "No escriba datos personales"
MENSAJE_LARGO = "Las observaciones no pueden pasar de 1000 caracteres"


# ---------------------------------------------------------------------------
# Regla 1. tiene_celular: hay celular si aparecen 10 dígitos que empiezan por 3,
# con o sin 57 (o +57) adelante, aunque estén separados por espacios, guiones, puntos,
# paréntesis o guion bajo, y sin más dígitos pegados antes o después.
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("3001234567", True),  # P1 celular de 10 dígitos pegado
        ("300 123 4567", True),  # P2 con espacios
        ("(300) 123.45-67", True),  # P3 con paréntesis, punto y guion
        ("+57 300 123 4567", True),  # P4 con +57
        ("573001234567", True),  # P5 con 57 pegado (12 dígitos en total)
        ("３００１２３４５６７", True),  # P6 con números de ancho completo
        ("Llamar al 3000000003 3000000004", True),  # P7 dos celulares separados por un espacio
        ("compré 2 3001234567", True),  # P8 un número suelto antes del celular
        ("2001234567", False),  # P9 10 dígitos que no empiezan por 3
        ("la riego cada 3 días y mide 30 cm", False),  # P10 solo números cortos
        ("", False),  # P11 texto vacío
        ("312345678", False),  # L1 9 dígitos: uno menos que un celular
        ("13001234567", False),  # L2 un dígito pegado antes: 11 dígitos
        ("30012345678", False),  # L3 un dígito pegado después: 11 dígitos
        ("57312345678", False),  # L4 57 más solo 9 dígitos
    ],
)
def test_tiene_celular(texto, esperado):
    assert tiene_celular(texto) is esperado


# ---------------------------------------------------------------------------
# Regla 2. tiene_correo: hay correo si aparece algo@algo.algo (texto sin espacios,
# una arroba, texto, un punto y texto). La arroba de ancho completo cuenta igual.
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("escríbanme a pedro.gomez@correo.com", True),  # P1 correo normal dentro de una frase
        ("PEDRO@CORREO.COM", True),  # P2 en mayúsculas
        ("pedro.gomez＠correo.com", True),  # P3 arroba de ancho completo
        ("a@b.c", True),  # L1 el correo más corto posible: una letra en cada parte
        ("pedro@correo", False),  # P4 sin punto después de la arroba
        ("@correo.com", False),  # L2 nada antes de la arroba
        ("pedro@.com", False),  # L3 nada entre la arroba y el punto
        ("pedro arroba correo punto com", False),  # P5 escrito con palabras (no lo cubre la regla)
        ("", False),  # P6 texto vacío
    ],
)
def test_tiene_correo(texto, esperado):
    assert tiene_correo(texto) is esperado


# ---------------------------------------------------------------------------
# Regla 3. tiene_dato_personal: hay dato personal si hay celular O hay correo.
# Tabla de decisión: C1 ¿hay celular?, C2 ¿hay correo?
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("mi cel 3001234567 y mi correo a@b.co", True),  # T1 C1 sí, C2 sí
        ("mi cel 3001234567", True),  # T2 C1 sí, C2 no
        ("mi correo a@b.co", True),  # T3 C1 no, C2 sí
        ("las hojas están amarillas", False),  # T4 C1 no, C2 no
    ],
)
def test_tiene_dato_personal(texto, esperado):
    assert tiene_dato_personal(texto) is esperado


# ---------------------------------------------------------------------------
# Regla 4. revisar_observaciones (HU-09, escenario 2): el campo es opcional; si no es
# texto se rechaza; si pasa de 1000 caracteres se rechaza; si trae un dato personal se
# rechaza con "No escriba datos personales"; si no, se envía sin espacios sobrantes.
# Tabla de decisión: C1 ¿llegó None?, C2 ¿es texto?, C3 ¿cabe en 1000?, C4 ¿trae dato?
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "valor, esperado",
    [
        (None, ""),  # D1 C1 sí: campo sin llenar
        ("  hojas con puntos blancos  ", "hojas con puntos blancos"),  # D5 todo bien
    ],
)
def test_revisar_observaciones_casos_que_se_envian(valor, esperado):
    assert revisar_observaciones(valor) == esperado


@pytest.mark.parametrize(
    "valor, error, mensaje",
    [
        (3001234567, TypeError, "Las observaciones deben ser texto"),  # D2 C2 no
        ("a" * 1001, ValueError, MENSAJE_LARGO),  # D3 C3 no
        # D3 muy largo y además con dato personal: se avisa primero lo del largo
        ("a" * 995 + " 3001234567", ValueError, MENSAJE_LARGO),
        ("mi cel es 3001234567", ValueError, MENSAJE_DATO),  # D4 C4 sí
    ],
)
def test_revisar_observaciones_casos_rechazados(valor, error, mensaje):
    with pytest.raises(error, match=mensaje):
        revisar_observaciones(valor)


@pytest.mark.parametrize(
    "texto",
    [
        "a" * 1000,  # L1 justo 1000 caracteres: todavía cabe
        # L2 1000 caracteres más espacios a los lados: los espacios no se cuentan
        "  " + "a" * 1000 + "  ",
    ],
)
def test_revisar_observaciones_acepta_hasta_1000_caracteres(texto):
    assert revisar_observaciones(texto) == "a" * 1000


def test_revisar_observaciones_rechaza_1001_caracteres():
    # L3 el primer largo que ya no cabe
    with pytest.raises(ValueError, match=MENSAJE_LARGO):
        revisar_observaciones("b" * 1001)


# ---------------------------------------------------------------------------
# Datos sintéticos del vivero (fixture de conftest.py)
# ---------------------------------------------------------------------------
def test_observaciones_sinteticas_del_vivero(observaciones_sinteticas):
    equivocadas = [
        (texto, caso)
        for texto, trae_dato, caso in observaciones_sinteticas
        if tiene_dato_personal(texto) is not trae_dato
    ]
    assert equivocadas == []


def test_observaciones_sinteticas_sin_dato_se_envian_iguales(observaciones_sinteticas):
    for texto, trae_dato, _caso in observaciones_sinteticas:
        if not trae_dato:
            assert revisar_observaciones(texto) == texto
