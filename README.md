# Escáner Inteligente para Plantas de Vivero

Proyecto final del Seminario de Inteligencia Artificial Aplicada al Ciclo de Vida del Software (FET).

Estudiante: María José Valencia Ramírez

## 1. Qué es

Con una foto tomada desde el celular, el escáner le dice al cliente del vivero qué planta tiene, qué le pasa y qué cuidado necesita. Un empleado puede corregir el resultado cuando el sistema se equivoca. El cliente no deja nombre, teléfono ni correo: solo la foto y, si quiere, unas observaciones.

### Funcionalidad de la semana 5

#### Historia de usuario

**HU-09 (Must).** Como cliente, quiero usar el escáner sin dar mi nombre ni mi teléfono para que mis datos no queden en el vivero.

**Criterios de aceptación**

- **Escenario 1: solo se pide la foto.** Dado que abro el escáner, cuando reviso lo que me pide, entonces solo me pide la foto y un campo opcional de observaciones.
- **Escenario 2 (error): dato personal en observaciones.** Dado que escribo «soy Pedro y mi cel es 3000000000» en observaciones, cuando oprimo «Analizar», entonces veo «No escriba datos personales» y la foto no se envía hasta que lo borre.

Esta semana construí la parte que revisa el campo de observaciones antes de enviar la foto, que es la que hace cumplir el escenario 2.

#### Contrato de la función

**Nombre y firma**

```python
def revisar_observaciones(texto: str | None) -> str
```

Archivo: `escaner/observaciones.py`

**Qué recibe**

El texto que el cliente escribió en el campo de observaciones (`str`). Como el campo es opcional, también puede llegar vacío o como `None`.

**Qué devuelve**

El texto listo para enviar junto con la foto (`str`), sin espacios al inicio ni al final. Si el campo llegó vacío, con solo espacios o como `None`, devuelve `""`. Si el texto trae un dato personal, no devuelve nada: lanza `ValueError` con el mensaje `"No escriba datos personales"`, y la foto no se envía.

**Supuestos y casos límite**

- Se considera dato personal un número de celular colombiano (10 dígitos que empiezan por 3), escrito junto, con espacios o con guiones, y con o sin el +57 adelante. También un correo electrónico (algo@algo.algo).
- Los números cortos no son datos personales: «la riego cada 3 días», «mide 30 cm» o el código de una planta como «PL-0007» se aceptan.
- Un número de 9 dígitos que empieza por 3 no es un celular y se acepta; con 10 dígitos ya se rechaza.
- `None`, `""` y un texto con solo espacios devuelven `""`.
- Un nombre suelto («soy Pedro») no se puede distinguir de forma segura del nombre de una planta, así que esta versión no lo detecta. Queda como pregunta para el cliente.

**Ejemplos (entrada → salida)**

| # | Entrada | Salida |
|---|---|---|
| 1 | `"  las hojas de abajo se pusieron amarillas  "` | `"las hojas de abajo se pusieron amarillas"` |
| 2 | `"la riego cada 3 días y mide 30 cm"` | `"la riego cada 3 días y mide 30 cm"` |
| 3 | `None` | `""` |
| 4 | `"soy Pedro y mi cel es 3000000000"` | `ValueError: No escriba datos personales` |
| 5 | `"escríbanme a pedro.gomez@correo.com"` | `ValueError: No escriba datos personales` |
| 6 | `"mi cel (300) 123 4567"` | `ValueError: No escriba datos personales` |
| 7 | un texto de más de 1000 caracteres | `ValueError: Las observaciones no pueden pasar de 1000 caracteres` |
| 8 | `3001234567` (un número, no texto) | `TypeError: Las observaciones deben ser texto` |

**Cambios de la semana 6 (revisión de seguridad).** En la revisión encontré que un celular escrito como «(300) 123 4567», «300.123.4567» o con números de ancho completo («３００…») se colaba, así que ahora también se detecta. Además, la expresión del correo se ponía lentísima con textos raros como «a@a@a@…», y por eso cambié la expresión y le puse un límite de 1000 caracteres al campo. Si llega algo que no es texto, ahora sale un error claro. Todo está explicado en [revision_seguridad.md](revision_seguridad.md).

## 2. Requisitos

- Python 3.10 o más nuevo (yo lo probé con Python 3.14).
- Git, para descargar el repositorio.
- Por ahora no necesita base de datos ni claves. La variable que va a usar el servicio de visión está en `.env.example`.

## 3. Instalación

```bash
git clone -b semana7-pruebas https://github.com/majo44valencia/seminario.git
cd seminario
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

En Mac o Linux, el paso de activar es `source .venv/bin/activate`. Cuando el proyecto use variables de entorno, copia `.env.example` con el nombre `.env` y llena los valores. El `.env` no se sube a Git.

## 4. Ejecución

### Demo local (página web)

```bash
python -m escaner.servidor
```

Abre sola el navegador en http://127.0.0.1:8000. En Windows también se puede dar doble clic a `DEMO.bat`. No necesita instalar nada aparte de Python.

La página es la pantalla del escáner: se escoge la foto de la planta, se escriben las observaciones (opcionales) y se oprime «Analizar». Si las observaciones son normales, dice que la foto se enviaría con ellas. Si traen un celular o un correo, sale en rojo «No escriba datos personales» y la foto no se envía (HU-09, escenario 2). A la derecha hay ejemplos inventados para probar. La foto solo se muestra en la página: no se envía a ningún lado, porque el análisis de la foto (HU-02 y HU-03) todavía no está construido.

El servidor solo escucha en este computador (127.0.0.1), acepta consultas de máximo 10 KB, no guarda nada y solo entrega la página y su `app.js`. La API tiene dos rutas:

| Método y ruta | Qué hace | Respuestas |
|---|---|---|
| `GET /api/ejemplos` | Las observaciones de ejemplo de `demo/ejemplos_observaciones.json` | 200 |
| `POST /api/observaciones` | Recibe `{"observaciones": "..."}` y responde `{"se_envia": true, "observaciones": "..."}` | 200; 400 con un dato personal, si no es texto, si pasa de 1000 caracteres, sin el campo o si no es JSON; 413 más de 10 KB |

### Ejemplo en la terminal

Para ver la revisión con varios ejemplos, sin abrir el navegador:

```bash
python ejemplo.py
```

Salida esperada:

```
'  las hojas de abajo se pusieron amarillas  ' -> se envía: 'las hojas de abajo se pusieron amarillas'
'la riego cada 3 días y mide 30 cm' -> se envía: 'la riego cada 3 días y mide 30 cm'
None -> se envía: ''
'soy Pedro y mi cel es 300 123 4567' -> No escriba datos personales
'escríbanme a pedro.gomez@correo.com' -> No escriba datos personales
```

## 5. Pruebas

```bash
pytest
ruff check --select E,F,B,S .
```

- `pytest -v` corre las 75 pruebas y muestra el nombre de cada una. En `tests/test_servidor.py` están las 18 de la API de la demo local: la página, los ejemplos, revisar observaciones y los errores 400, 404 y 413. En `tests/test_observaciones.py` están las de las semanas 5 y 6: los casos normales, los límite y los de error de la HU-09, más las pruebas de abuso (celulares escritos de otras formas, textos muy largos o con muchas arrobas y datos que no son texto). En `tests/test_reglas_hu09.py` están las de la semana 7, que armé con particiones de equivalencia, valores límite y tablas de decisión, y usan las observaciones inventadas de `tests/conftest.py`. Cómo diseñé cada caso está en [registro_pruebas.md](registro_pruebas.md).
- `ruff check` revisa el estilo, los errores y la seguridad del código. La configuración está en `pyproject.toml` y debe decir «All checks passed!».
- Para revisar las librerías: `pip install pip-audit` y después `pip-audit -r requirements.txt`.
- Los documentos de las semanas 2 a 4 están ordenados en [docs/LEEME.md](docs/LEEME.md), y el informe final en [informe_final.pdf](informe_final.pdf).

## 6. Estructura

```
.
├── README.md                 Este archivo
├── bitacora_ia.md            Bitácora de uso de IA
├── revision_seguridad.md     Informe de revisión de código y seguridad (semana 6)
├── registro_pruebas.md       Tabla de casos y revisión de las pruebas de la IA (semana 7)
├── .env.example              Variables de entorno sin valores
├── .gitignore
├── LICENSE
├── pyproject.toml            Configuración de ruff
├── pytest.ini                Configuración de pytest
├── requirements.txt          Librerías con la versión fija
├── ejemplo.py                Ejemplo que se corre con python ejemplo.py
├── DEMO.bat                  En Windows, abre la demo local con doble clic
├── informe_final.md / .pdf   Informe final del proyecto integrador
├── demo/
│   └── ejemplos_observaciones.json   Observaciones inventadas para la demo
├── docs/
│   ├── LEEME.md              Índice de los documentos de cada módulo
│   ├── modulos/              PDF de las semanas 2 a 4 (la semana 4 en su versión corregida)
│   ├── verificacion_S4/      Diagramas y programa que revisa el diseño
│   └── sustentacion.pdf      Diapositivas de la sustentación final
├── escaner/
│   ├── __init__.py
│   ├── observaciones.py      La revisión de las observaciones (HU-09)
│   ├── servidor.py           Demo local: python -m escaner.servidor
│   └── web/                  La página de la demo (index.html y app.js)
└── tests/
    ├── conftest.py               Observaciones inventadas del vivero (fixture)
    ├── test_observaciones.py     Pruebas de las semanas 5 y 6
    ├── test_reglas_hu09.py       Pruebas de las reglas (semana 7)
    └── test_servidor.py          Pruebas de la API de la demo
```

## 7. Uso de IA

Usé Claude (Anthropic), en modo chat y en modo agente. En la semana 5 me ayudó a escribir el contrato, las pruebas y las expresiones regulares de la HU-09. En la semana 6 lo usé para una segunda revisión de seguridad y para las correcciones. En la semana 7 me ayudó a proponer casos de prueba, a escribir un borrador de las pruebas y a inventar las observaciones de prueba; revisé cada prueba contra la regla, y las que corregí o descarté están en [registro_pruebas.md](registro_pruebas.md). El agente trabajó en una rama aparte (`semana6-revision`), con un commit por cada corrección, y revisé los cambios antes de subirlos. Todo lo que sugirió lo comprobé con las pruebas y con ruff. En [bitacora_ia.md](bitacora_ia.md) está qué acepté, qué cambié y qué rechacé, y en [revision_seguridad.md](revision_seguridad.md) está cuáles hallazgos de la IA eran reales y cuáles no.

## 8. Autora y licencia

- Autora: María José Valencia Ramírez, Fundación Escuela Tecnológica de Neiva (FET).
- Licencia: MIT. Ver [LICENSE](LICENSE).

## Anexo: notas de la semana 5

### Cómo correr las pruebas

Se necesita Python 3.10 o superior. Desde la carpeta del proyecto:

```bash
pip install -r requirements.txt
pytest
```

Las pruebas están en `tests/test_observaciones.py`.

### Estructura

```
.
├── README.md
├── bitacora_ia.md
├── requirements.txt
├── escaner/
│   ├── __init__.py
│   └── observaciones.py
└── tests/
    └── test_observaciones.py
```
