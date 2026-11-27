"""Pruebas de la API de la demo local: python -m escaner.servidor."""
import http.client
import json
import threading
from urllib.parse import urlsplit

import pytest

from escaner.servidor import crear_servidor


@pytest.fixture
def url():
    servidor = crear_servidor(puerto=0)
    hilo = threading.Thread(target=servidor.serve_forever, args=(0.05,), daemon=True)
    hilo.start()
    host, puerto = servidor.server_address[:2]
    yield f"http://{host}:{puerto}"
    servidor.shutdown()
    servidor.server_close()


def pedir(url, metodo="GET", cuerpo=None):
    """Hace la petición y devuelve (código, texto de la respuesta)."""
    datos = None
    if cuerpo is not None:
        datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode()
    partes = urlsplit(url)
    conexion = http.client.HTTPConnection(partes.hostname, partes.port, timeout=5)
    try:
        conexion.request(metodo, partes.path, body=datos,
                         headers={"Content-Type": "application/json"})
        respuesta = conexion.getresponse()
        return respuesta.status, respuesta.read().decode()
    finally:
        conexion.close()


def revisar(url, cuerpo):
    return pedir(url + "/api/observaciones", "POST", cuerpo)


def test_la_pagina_de_la_demo_carga(url):
    codigo, texto = pedir(url + "/")
    assert codigo == 200
    assert "Escáner de plantas" in texto


def test_el_servidor_solo_escucha_en_este_computador(url):
    assert url.startswith("http://127.0.0.1:")


def test_entrega_las_observaciones_de_ejemplo(url):
    codigo, texto = pedir(url + "/api/ejemplos")
    ejemplos = json.loads(texto)
    assert codigo == 200
    assert "Soy Ñusta, mi cel es 300 000 0001" in ejemplos


def test_una_observacion_normal_se_envia_sin_espacios_a_los_lados(url):
    codigo, texto = revisar(url, {"observaciones": "  Las hojas se pusieron amarillas  "})
    assert codigo == 200
    esperado = {"se_envia": True, "observaciones": "Las hojas se pusieron amarillas"}
    assert json.loads(texto) == esperado


def test_sin_observaciones_la_foto_se_envia_igual(url):
    codigo, texto = revisar(url, {"observaciones": None})
    assert codigo == 200
    assert json.loads(texto) == {"se_envia": True, "observaciones": ""}


@pytest.mark.parametrize(
    "observaciones",
    ["soy Pedro y mi cel es 3000000000", "Mi número es +57 (300) 000-0002",
     "escríbanme a pedro.gomez@ejemplo.com"],
)
def test_un_dato_personal_responde_400_y_la_foto_no_se_envia(url, observaciones):
    codigo, texto = revisar(url, {"observaciones": observaciones})
    assert codigo == 400
    assert json.loads(texto) == {"se_envia": False, "error": "No escriba datos personales"}


@pytest.mark.parametrize(
    ("cuerpo", "mensaje"),
    [
        ({"observaciones": 5}, "Las observaciones deben ser texto"),
        ({"observaciones": "a" * 1001}, "Las observaciones no pueden pasar de 1000 caracteres"),
        ({"texto": "hola"}, 'Falta el campo "observaciones"'),
        (["hola"], 'Falta el campo "observaciones"'),
        (b"no es json", "El cuerpo debe ser un JSON"),
    ],
)
def test_datos_invalidos_responden_400_con_el_motivo(url, cuerpo, mensaje):
    codigo, texto = revisar(url, cuerpo)
    assert codigo == 400
    assert json.loads(texto)["error"] == mensaje


def test_un_cuerpo_muy_grande_responde_413(url):
    codigo, _ = revisar(url, {"observaciones": "x" * 20_000})
    assert codigo == 413


@pytest.mark.parametrize("ruta", ["/servidor.py", "/../observaciones.py", "/.env", "/demo/x"])
def test_no_entrega_archivos_que_no_son_de_la_pagina(url, ruta):
    codigo, _ = pedir(url + ruta)
    assert codigo == 404
