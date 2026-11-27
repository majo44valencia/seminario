# Bitácora de uso de IA

Proyecto: Escáner Inteligente para Plantas de Vivero
Estudiante: María José Valencia Ramírez
Funcionalidad: HU-09 Usar el escáner sin dejar datos personales (revisión del campo de observaciones)
Asistente usado: Claude (Anthropic), modo chat y agente

## Entradas

### Entrada 1

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:**

  > **Rol:** eres un desarrollador de Python con experiencia en desarrollo guiado por pruebas (TDD) y en protección de datos personales.
  >
  > **Contexto:** mi proyecto final es el «Escáner Inteligente para Plantas de Vivero». El cliente toma una foto de su planta y el sistema le dice qué planta es, qué le pasa y qué cuidado necesita. En la entrevista, el administrador del vivero fue claro en que no se guarden datos personales de los clientes (HU-09, prioridad Must). El cliente solo envía la foto y un campo opcional de observaciones. El criterio de error dice: si escribo «soy Pedro y mi cel es 3000000000» y oprimo «Analizar», debo ver «No escriba datos personales» y la foto no se envía.
  >
  > **Tarea:** antes de cualquier código, escribe:
  > 1. El contrato de una función que revise las observaciones, con este formato: nombre y firma con tipos, qué recibe, qué devuelve, supuestos y casos límite, y al menos 3 ejemplos de entrada → salida.
  > 2. Al menos 5 pruebas con pytest: 2 casos normales, 2 casos límite (campo vacío, `None`, un número que esté justo en el borde de parecer un celular) y al menos 1 caso de error que salga del criterio de aceptación.
  >
  > **Restricciones:** solo librería estándar de Python; los números cortos como «cada 3 días» o el código «PL-0007» no se deben rechazar; no escribas todavía la implementación.
  >
  > **Formato de respuesta:** primero el contrato en Markdown para pegarlo en el README, después el archivo `tests/test_observaciones.py` completo y al final una lista de los supuestos que tomaste y que yo debería confirmar con el cliente.

  El asistente propuso la función `revisar_observaciones(texto: str | None) -> str`, el contrato y 8 pruebas.
- **Decisión:** Aceptada
- **Por qué:** La función es pequeña, se puede probar sin la foto ni el servicio de visión y cumple directamente el escenario de error de la HU-09. Las pruebas cubren lo que pide la tarea: 2 normales, 3 de límite y 3 de error.
- **Verificación:** Revisé que cada prueba saliera del contrato o del criterio de aceptación. Corrí `pytest` con la función sin implementar y fallaron las 8, como debía ser.
- **Commit relacionado:** `75511c1` Pruebas de HU-09 revisar observaciones sin datos personales (en rojo)

### Entrada 2

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** «Implementa `revisar_observaciones` en `escaner/observaciones.py` cumpliendo el contrato del README y las pruebas de `tests/test_observaciones.py`». Para el celular, el asistente usó la expresión `\b3\d{9}\b`.
- **Decisión:** Aceptada con cambios
- **Por qué:** Esa expresión solo encuentra el celular cuando los 10 dígitos van pegados. La gente escribe el número como «300 123 4567» o con el +57 adelante, y así se colaba. Le pedí que antes de buscar quitara los espacios y guiones que quedan entre dos dígitos y que aceptara un 57 opcional adelante.
- **Verificación:** Con la primera versión pasaron 7 de 8 y falló `test_rechaza_celular_con_espacios_y_prefijo`. Después del cambio pasaron las 8. Además probé a mano que «cada 3 30 días» y «mide 3 metros» siguieran aceptándose y que «300-123-4567» se rechazara.
- **Commit relacionado:** `18924f1` Implementación de HU-09 con todas las pruebas en verde

### Entrada 3

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** Para el correo, el asistente usó una expresión simple: `\S+@\S+\.\S+`.
- **Decisión:** Aceptada
- **Por qué:** Aquí no hay que validar si el correo existe ni si está bien escrito, solo notar que alguien está dejando un correo. Una expresión simple basta y se puede explicar en una línea.
- **Verificación:** Pasó `test_rechaza_correo_electronico` con «pedro.gomez@correo.com».
- **Commit relacionado:** `18924f1` Implementación de HU-09 con todas las pruebas en verde

### Entrada 4

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** El asistente planteó detectar también nombres, rechazando frases como «soy …» o «me llamo …».
- **Decisión:** Rechazada
- **Por qué:** Daría muchos falsos positivos: «soy nueva con las plantas» o «se llama lengua de suegra» quedarían bloqueados, y el cliente no podría enviar su foto. El criterio de aceptación ya se cumple con el celular del ejemplo. Lo dejé escrito como supuesto en el contrato y como pregunta para el administrador.
- **Verificación:** Revisé el escenario 2 de la HU-09: el ejemplo «soy Pedro y mi cel es 3000000000» se rechaza por el celular, y la prueba lo confirma.
- **Commit relacionado:** `18924f1` Implementación de HU-09 con todas las pruebas en verde

### Entrada 5

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** El asistente mencionó usar la librería `phonenumbers` para reconocer teléfonos de cualquier país.
- **Decisión:** Rechazada
- **Por qué:** El vivero atiende clientes de aquí y basta con el celular colombiano. Agregar una dependencia para eso hace más pesado el proyecto, y en el prompt pedí solo la librería estándar.
- **Verificación:** Las 8 pruebas pasan solo con `re`, que viene con Python. En `requirements.txt` solo está `pytest`.
- **Commit relacionado:** `18924f1` Implementación de HU-09 con todas las pruebas en verde

### Entrada 6

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** «Refactoriza `observaciones.py` para que se lea mejor, sin cambiar lo que hace y sin tocar las pruebas». El asistente compiló las expresiones con nombres (`CELULAR`, `CORREO`, `SEPARADOR_ENTRE_DIGITOS`), pasó el mensaje a la constante `MENSAJE_DATO_PERSONAL` y sacó la revisión a la función `tiene_dato_personal`.
- **Decisión:** Aceptada
- **Por qué:** La línea larga con dos expresiones era difícil de leer. Ahora cada patrón tiene un nombre y un comentario que dice qué busca, y `revisar_observaciones` se entiende de una leída.
- **Verificación:** Pasaron las 8 pruebas y `git diff --stat -- tests/` no mostró cambios en las pruebas.
- **Commit relacionado:** `2c7e29b` Refactor HU-09: patrones con nombre, mensaje en constante y función tiene_dato_personal

## Resumen

| Decisión | Cantidad |
|---|---|
| Aceptadas | 3 |
| Aceptadas con cambios | 1 |
| Rechazadas | 2 |

## Errores que atraparon las pruebas

En la primera versión, la prueba `test_rechaza_celular_con_espacios_y_prefijo` falló con el texto «llámenme al +57 300 123 4567». La función lo dejaba pasar porque buscaba los 10 dígitos pegados, y con espacios no los encontraba. Si eso hubiera llegado al vivero, el teléfono del cliente habría quedado guardado con la consulta, que es justo lo que la HU-09 quiere evitar. Lo corregí juntando primero los dígitos separados por espacio o guion, y buscando después el celular con un 57 opcional adelante.

## Reflexión final

Lo que más me sirvió del asistente fue escribir las expresiones regulares, que es lo que más me cuesta. Pero también fue donde más tuve que revisar. La primera versión parecía correcta y pasaba casi todo, y solo la prueba con espacios mostró que un número escrito como lo escribe la gente se colaba. Por eso valió la pena pensar las pruebas antes del código, y pensarlas desde cómo escribe un cliente real y no desde el ejemplo perfecto. También aprendí a decirle que no a sugerencias que sonaban completas, como detectar nombres, porque iban a bloquear a clientes que no estaban haciendo nada malo. En la próxima funcionalidad le pediría al asistente que me proponga casos raros desde el principio y confirmaría con el cliente los supuestos antes de programar.

## Semana 6: revisión de código y seguridad

Asistente usado: Claude (Anthropic), en modo agente, trabajando en la rama `semana6-revision`.

### Entrada 7

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Le pedí una segunda revisión con el prompt de la semana: «Actúa como revisor de código Python con experiencia en seguridad [...] Tabla: línea | problema | severidad | corrección sugerida. No reescribas todo el código. Separa los problemas seguros de las sospechas que habría que verificar». Me devolvió 8 hallazgos.
- **Decisión:** Aceptada con cambios
- **Por qué:** No todo lo que dijo era un error. 4 hallazgos eran reales: la expresión del correo que se pone lentísima, el celular con paréntesis o puntos, los números de ancho completo y el error raro cuando llega un número. 2 eran falsos positivos: lo de «inyectar» en las expresiones regulares (son fijas) y lo de guardar en logs (la función no guarda nada). Lo de los nombres ya lo había decidido en la entrada 4. El último (bloquear «compré 312 345 6789 semillas») sí pasa, pero es raro, así que lo dejé como pendiente.
- **Verificación:** Probé cada hallazgo con Python sobre el código de la semana 5 y medí el tiempo de la expresión del correo. La tabla completa está en la sección 3 de `revision_seguridad.md`.
- **Commit relacionado:** `cc0439a` (el código que se revisó)

### Entrada 8

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Para la expresión del correo, la IA propuso cambiar `\S+@\S+\.\S+` por `[^\s@]+@[^\s@]+\.[^\s@]+`.
- **Decisión:** Aceptada con cambios
- **Por qué:** Con la expresión nueva, «a@a@a@…» ya no se demora. Pero cuando medí un texto largo con una sola arroba y sin punto, seguía demorándose (40.000 caracteres tardaban casi 3 segundos). Por eso además le puse un límite de 1000 caracteres al campo, que de todas formas es más que suficiente para unas observaciones. Como eso cambia lo que hace la función, agregué pruebas nuevas y no toqué las de antes.
- **Verificación:** Antes, «a@» repetido 2000 veces tardaba 13 segundos. Ahora el peor caso de 1000 caracteres tarda 0,002 segundos. Las 8 pruebas de antes siguen pasando.
- **Commit relacionado:** `0b802e5` Seguridad (ReDoS): la expresión del correo se volvía lentísima

### Entrada 9

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Para que el celular no se colara, la IA propuso aceptar más separadores entre los dígitos (espacios, guiones, puntos, paréntesis y guion bajo) y normalizar el texto con `unicodedata.normalize("NFKC", ...)` antes de revisarlo.
- **Decisión:** Aceptada
- **Por qué:** Así es como la gente escribe de verdad un número: «(300) 123 4567» o «300.123.4567». Y algunos teclados de celular ponen los números de ancho completo. Lo que me preocupaba era empezar a bloquear frases normales, así que antes de aceptarlo probé varias.
- **Verificación:** Probé que «la riego cada 3 30 días», «mide 3 metros», «tiene 3 (tres) hojas y 1.5 m» y «la sembré el 3.10.2026 a las 3:00» siguieran pasando, y pasaron. Las pruebas nuevas con 4 formas de escribir el celular y con ancho completo pasan.
- **Commit relacionado:** `3b719e3` y `0cde250` Seguridad (datos personales)

### Entrada 10

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Trabajo del agente: «En la rama `semana6-revision`, configura ruff en `pyproject.toml`, corrige los hallazgos reales uno por commit, agrega pruebas nuevas sin modificar las que existen, fija las versiones, escribe los docstrings, el README con las 8 secciones y el `.env.example`. No elimines archivos».
- **Decisión:** Aceptada con cambios
- **Por qué:** El agente trabajó en su propia rama y dejó un commit por cada corrección. Cuando quiso subir el `.env.example`, Git dijo que estaba ignorado por la regla `.env.*`. En vez de forzarlo, agregamos la excepción `!.env.example` al `.gitignore`, para que quede bien para cualquiera que clone el proyecto. Lo que tenía el README de la semana 5 quedó como anexo y no se quitó ninguna prueba. Revisé el diff antes de subir la rama a GitHub.
- **Verificación:** `git diff main..semana6-revision -- tests/` solo muestra líneas agregadas. En una copia limpia del repositorio, con `pip install -r requirements.txt`, pasan las 18 pruebas, ruff dice «All checks passed!» y `python ejemplo.py` muestra los resultados esperados.
- **Commit relacionado:** `f6395e6` a `f6540d8` (rama `semana6-revision`)

### Resumen de la semana 6

| Decisión | Cantidad |
|---|---|
| Aceptadas | 1 |
| Aceptadas con cambios | 3 |
| Rechazadas | 0 |

## Semana 7: pruebas de las reglas y registro de pruebas

Asistente usado: Claude (Anthropic), en modo agente, trabajando en la rama `semana7-pruebas`.

### Entrada 11

- **Fecha:** 2026-11-22
- **Prompt o sugerencia:** «Te doy la HU-09 y el contrato de `revisar_observaciones`. Propón casos de prueba para `tiene_celular`, `tiene_correo`, `tiene_dato_personal` y `revisar_observaciones` usando particiones de equivalencia (incluidas las inválidas), valores límite (el último valor de una partición y el primero de la siguiente) y tablas de decisión para las funciones que juntan varias condiciones. Dime de dónde sale cada esperado y qué partes de la regla no están claras.» Antes, para poder probar cada regla por aparte, separamos la revisión en `tiene_celular` y `tiene_correo` sin cambiar lo que hace el código.
- **Decisión:** Aceptada con cambios
- **Por qué:** Revisé la propuesta con las cinco preguntas de la semana. Estaban los celulares escritos de muchas formas, los números que no son celulares y los bordes de 9 y 11 dígitos. Al pensar en lo que la regla no dejaba claro, agregué un caso que me preocupaba: dos celulares escritos uno al lado del otro, separados solo por un espacio. También me quedaron preguntas que anoté: si los 1000 caracteres se cuentan con o sin los espacios de los lados, qué mensaje sale si el texto es largo y además trae un celular, y si los teléfonos fijos o un correo escrito con palabras también se deberían bloquear.
- **Verificación:** Cada resultado esperado de la tabla lo saqué de la HU-09 y del contrato del README, sin correr el código. Las tablas y las ambigüedades están en la sección 1 de `registro_pruebas.md`.
- **Commit relacionado:** `f51f646` Refactor: separar tiene_dato_personal en tiene_celular y tiene_correo

### Entrada 12

- **Fecha:** 2026-11-22
- **Prompt o sugerencia:** «Escribe las pruebas con pytest en `tests/test_reglas_hu09.py` a partir de las reglas y de mi tabla revisada: `@pytest.mark.parametrize` con un comentario por fila, `pytest.raises` con el tipo de error exacto, esperados fijos que salgan de la regla y el fixture `observaciones_sinteticas`. No modifiques el código de `escaner/`.» La IA entregó 24 pruebas: 22 pasaban y 2 fallaban.
- **Decisión:** Aceptada con cambios
- **Por qué:** Las 2 que fallaban eran las de los dos celulares separados por un espacio, y tenían razón: el código juntaba todos los dígitos en un número de 20 cifras y no reconocía ninguno. Era un defecto real, así que arreglé el código y no la prueba. De las demás, corregí 7 (comparaban con `==` en vez de `is`, aceptaban cualquier error o no probaban el borde exacto de 1000) y descarté 3 que estaban repetidas. Ruff también me avisó de una que usaba `pytest.raises(Exception)`. Todo está en la sección 2 de `registro_pruebas.md`.
- **Verificación:** Antes del arreglo, la prueba de los dos celulares fallaba. Después pasó, y las 18 pruebas de las semanas 5 y 6 siguieron pasando. Al final pasan las 57 con `pytest -v` y ruff dice «All checks passed!».
- **Commit relacionado:** `079ef0e` Corrección: dos celulares separados solo por un espacio se colaban y `56dd732` Pruebas semana 7

### Entrada 13

- **Fecha:** 2026-11-22
- **Prompt o sugerencia:** «Inventa 12 observaciones que escribiría un cliente de un vivero en Neiva: 8 sin datos personales y 4 con datos personales ficticios (celulares que empiecen por 300 000 000 y un correo con el dominio ejemplo.com). Incluye casos difíciles: tildes, ñ, apóstrofo, texto vacío, un valor en cero, números que no son celulares (precios, medidas, el código de una planta) y celulares escritos de formas raras.»
- **Decisión:** Aceptada con cambios
- **Por qué:** Las observaciones venían bien, pero a cada una le puse yo, con la regla, si trae o no un dato personal, en vez de confiar en lo que decía la IA. También agregué la de los dos celulares separados por un espacio, que fue la que encontró el defecto. Revisé que ningún nombre, celular o correo fuera de una persona real y no puse datos míos ni de mi familia.
- **Verificación:** Las uso en el fixture `observaciones_sinteticas` de `tests/conftest.py`. Una prueba revisa que cada observación se clasifique como yo dije, y otra que las que no traen datos se envíen tal cual, con sus tildes, su ñ y su apóstrofo.
- **Commit relacionado:** `56dd732` Pruebas semana 7

### Entrada 14

- **Fecha:** 2026-11-22
- **Prompt o sugerencia:** Le pedí al agente que metiera 10 errores a propósito en `escaner/observaciones.py`, uno a la vez, que corriera las pruebas después de cada uno y que los deshiciera con `git restore`. Lo hicimos con las pruebas de la semana 6, con el borrador de la IA y con mis pruebas revisadas.
- **Decisión:** Aceptada
- **Por qué:** Es la única forma de saber si las pruebas de verdad avisan cuando algo se daña. Con las pruebas de la semana 6, y también con el borrador de la IA, 3 errores pasaban sin que nada fallara: no revisar los dígitos pegados antes o después del celular, y rechazar un texto de exactamente 1000 caracteres. Por eso agregué esos límites.
- **Verificación:** Con mis pruebas de la semana 7, los 10 errores hacen fallar al menos una prueba. `git status` quedó limpio después de cada error. La tabla está en la sección 3 de `registro_pruebas.md`.
- **Commit relacionado:** `56dd732` Pruebas semana 7

### Resumen de la semana 7

| Decisión | Cantidad |
|---|---|
| Aceptadas | 1 |
| Aceptadas con cambios | 3 |
| Rechazadas | 0 |

## Entrega final

Asistente usado: Claude (Anthropic), en modo agente, trabajando en la rama `entrega-final`.

### Entrada 15

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** Al ordenar los documentos para la entrega final noté que el diseño que entregué en la semana 4 describía otro sistema: una plataforma para evaluar ejercicios de programación, con usuarios que suben código. Le pedí rehacer el diseño para el escáner a partir de mis requisitos de la semana 3 (necesidades con cita, HU-01 a HU-09, RNF-01 a RNF-05 y preguntas pendientes) y del código de las semanas 5 a 7. Propuso tres alternativas (página web con API en Python, app nativa con el modelo en el celular y bot de WhatsApp), la matriz, los diagramas, dos ADR, el modelo de datos y la API.
- **Decisión:** Aceptada con cambios
- **Por qué:** La alternativa de WhatsApp parecía práctica, pero el celular del cliente le llega al vivero en cada mensaje, que es justo lo que prohíbe la HU-09, y la app nativa obliga a instalar, que contradice la HU-01. La propuesta de borrar las fotos a los 30 días la dejé escrita como propuesta mientras el cliente responde la P-04, no como requisito.
- **Verificación:** Escribí `docs/verificacion_S4/revisar_diseno.py`, que recalcula la matriz (A = 133, B = 103, C = 90), revisa que cada historia tenga una ruta, que no haya verbos en las rutas, que el modelo no guarde teléfono, correo, cédula ni dirección y que cada flecha diga su tecnología. Da 0 problemas. Para saber si el programa sirve, le metí a propósito un campo `telefono` en el modelo y le quité la ruta de la HU-04, y marcó los dos.
- **Commit relacionado:** `eace5e9` Documentos de los módulos 1 a 3 en docs/, diseño de la semana 4 corregido

### Entrada 16

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** Le pedí una demo visual de la HU-09: la pantalla del escáner con la foto, el campo de observaciones y el botón «Analizar», que muestre en rojo «No escriba datos personales» cuando hay un celular o un correo. Escribió primero las pruebas de la API (en rojo) y después `escaner/servidor.py`, solo con la librería estándar, y la página en `escaner/web/`.
- **Decisión:** Aceptada con cambios
- **Por qué:** Ruff marcó una línea de 102 caracteres en las pruebas y la partí antes del commit. La foto solo se muestra en la página y nunca se envía al servidor, porque el análisis de la foto todavía no existe y no tiene sentido mover una foto sin necesidad. El servidor solo escucha en 127.0.0.1, rechaza consultas de más de 10 KB y solo entrega la página y su `app.js`.
- **Verificación:** Las 18 pruebas de la API fallaron antes de escribir el servidor y pasaron después; las 57 anteriores siguieron pasando sin tocarlas. Abrí la página en un navegador real: «Las hojas de abajo se pusieron amarillas» sale como lista para enviar, «Soy Ñusta, mi cel es 300 000 0001» sale en rojo, sin observaciones también se envía, y `<img src=x onerror=alert(1)>` se muestra como texto sin ejecutarse. La consola del navegador no mostró errores.
- **Commit relacionado:** `2f3e168` (pruebas en rojo) y `9a261bc` (servidor y página)

### Entrada 17

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** en la misma conversación con Claude, con la tarea de la semana 10 y la plantilla del informe, el pedido fue armar el trabajo final: ordenar `docs/`, redactar el informe con sus ocho secciones y las 8 diapositivas con las cifras de mis documentos y del repositorio.
- **Decisión:** Aceptada con cambios
- **Por qué:** En la diapositiva de los casos ponía que la IA «propuso un bot de WhatsApp» como si fuera un error; en realidad era una de las tres alternativas del diseño, y la cambié para que diga eso. En la fila de fundamentos del informe no sé qué herramienta usé en cada prompt del banco, porque el documento no lo dice, así que quedó como «chatbot de IA».
- **Verificación:** Un programa revisó los 66 enlaces del informe contra el repositorio (archivos de la rama `entrega-final`, ramas y commits), y ninguno quedó roto. Volví a correr cada cifra: `pytest` (75 pruebas), la cobertura con pytest-cov (100 % en `observaciones.py`), `ruff check .`, `pip-audit` y `revisar_diseno.py` (0 problemas). La medición del correo de la diapositiva 5 la corrí de nuevo: 2000 caracteres tardan 1,471 s con la expresión de la semana 5 y 0,000 s con la de la semana 6. La tabla de errores sembrados la copié de `registro_pruebas.md`.
- **Commit relacionado:** el de la entrega final

### Resumen de la entrega final

| Decisión | Cantidad |
|---|---|
| Aceptadas | 0 |
| Aceptadas con cambios | 3 |
| Rechazadas | 0 |
