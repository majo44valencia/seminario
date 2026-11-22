# Registro de pruebas: tabla de casos y pruebas de la IA

Proyecto: Escáner Inteligente para Plantas de Vivero (HU-09, usar el escáner sin dejar datos personales)
Estudiante: María José Valencia Ramírez
Fecha: 2026-11-22
Repositorio: https://github.com/majo44valencia/seminario (rama `semana7-pruebas`)

Las pruebas nuevas de esta semana están en `tests/test_reglas_hu09.py` y los datos inventados están en `tests/conftest.py`. Las pruebas de las semanas 5 y 6 siguen en `tests/test_observaciones.py` y no las toqué. En total pasan **57 pruebas** con `pytest -v`.

Para poder probar cada regla por aparte, separé la revisión en dos funciones, `tiene_celular` y `tiene_correo`, sin cambiar lo que hace el código (commit `f51f646`; las 18 pruebas de antes siguieron pasando). No usé `pytest.approx` porque en esta HU no hay decimales.

## 1. Tabla de casos

Le puse un código a cada caso (P de partición, L de límite, y T o D para las filas de las tablas de decisión). Ese mismo código aparece como comentario al lado de cada fila del `parametrize`, así es fácil ir de la tabla a la prueba.

### Regla: `tiene_celular` dice si en el texto hay un celular

**Regla completa (el oráculo):** sale de la HU-09 y del contrato del README, con lo que agregamos en la semana 6. Un celular colombiano son **10 dígitos que empiezan por 3**, con o sin 57 (o +57) adelante. Cuenta aunque la persona lo escriba separado con espacios, guiones, puntos, paréntesis o guion bajo, y aunque use números de ancho completo («３００…»). Pero si hay más dígitos pegados antes o después, ya no es un celular (por ejemplo, un número de factura largo).

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Partición válida | P1 celular pegado | 3001234567 | Hay celular | `test_tiene_celular[3001234567-True]` |
| Partición válida | P2 con espacios | 300 123 4567 | Hay celular | `test_tiene_celular[300 123 4567-True]` |
| Partición válida | P3 con paréntesis, punto y guion | (300) 123.45-67 | Hay celular | `test_tiene_celular[(300) 123.45-67-True]` |
| Partición válida | P4 con +57 | +57 300 123 4567 | Hay celular | `test_tiene_celular[+57 300 123 4567-True]` |
| Partición válida | P5 con 57 pegado | 573001234567 | Hay celular | `test_tiene_celular[573001234567-True]` |
| Partición válida | P6 números de ancho completo | ３００１２３４５６７ | Hay celular | `test_tiene_celular[３００…-True]` |
| Partición válida | P7 dos celulares separados por un espacio | Llamar al 3000000003 3000000004 | Hay celular | `test_tiene_celular[Llamar al 3000000003 3000000004-True]` |
| Partición válida | P8 un número suelto antes del celular | compré 2 3001234567 | Hay celular | `test_tiene_celular[compré 2 3001234567-True]` |
| Partición inválida | P9 10 dígitos que no empiezan por 3 | 2001234567 | No hay | `test_tiene_celular[2001234567-False]` |
| Partición inválida | P10 solo números cortos | la riego cada 3 días y mide 30 cm | No hay | `test_tiene_celular[la riego…-False]` |
| Partición inválida | P11 texto vacío | «» | No hay | `test_tiene_celular[-False]` |
| Límite | L1 un dígito menos que un celular | 312345678 (9 dígitos) | No hay | `test_tiene_celular[312345678-False]` |
| Límite | L2 un dígito pegado antes | 13001234567 (11 dígitos) | No hay | `test_tiene_celular[13001234567-False]` |
| Límite | L3 un dígito pegado después | 30012345678 (11 dígitos) | No hay | `test_tiene_celular[30012345678-False]` |
| Límite | L4 el 57 con solo 9 dígitos detrás | 57312345678 | No hay | `test_tiene_celular[57312345678-False]` |

**Ambigüedades encontradas:**
- **«compré 2 3001234567»:** ¿el 2 cuenta como un dígito «pegado» al celular? Entre los dos hay un espacio, así que decidí que **no** está pegado y que sí es un celular. Si no, cualquiera podría esconder su número poniendo un dígito suelto adelante.
- **Un número de 10 cifras que empieza por 3 pero no es un celular** (una cédula o una factura) también se bloquea. La regla no lo distingue. Ya estaba como pendiente desde la semana 6 y sigue siendo pregunta para el administrador.
- **Teléfonos fijos** (por ejemplo, uno que empiece por 60): la HU dice «sin dar mi nombre ni mi teléfono», pero el contrato solo habla del celular. Por ahora no se detectan. Se lo voy a preguntar al administrador.

### Regla: `tiene_correo` dice si en el texto hay un correo

**Regla completa (el oráculo):** del contrato del README: hay un correo si aparece algo con la forma **algo@algo.algo**, es decir, texto sin espacios, una arroba, más texto, un punto y más texto. Desde la semana 6, la arroba de ancho completo («＠») cuenta igual.

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Partición válida | P1 correo normal dentro de una frase | escríbanme a pedro.gomez@correo.com | Hay correo | `test_tiene_correo[escríbanme…-True]` |
| Partición válida | P2 en mayúsculas | PEDRO@CORREO.COM | Hay correo | `test_tiene_correo[PEDRO@CORREO.COM-True]` |
| Partición válida | P3 arroba de ancho completo | pedro.gomez＠correo.com | Hay correo | `test_tiene_correo[pedro.gomez＠correo.com-True]` |
| Partición inválida | P4 sin punto después de la arroba | pedro@correo | No hay | `test_tiene_correo[pedro@correo-False]` |
| Partición inválida | P5 escrito con palabras | pedro arroba correo punto com | No hay | `test_tiene_correo[pedro arroba…-False]` |
| Partición inválida | P6 texto vacío | «» | No hay | `test_tiene_correo[-False]` |
| Límite | L1 el correo más corto posible | a@b.c | Hay correo | `test_tiene_correo[a@b.c-True]` |
| Límite | L2 nada antes de la arroba | @correo.com | No hay | `test_tiene_correo[@correo.com-False]` |
| Límite | L3 nada entre la arroba y el punto | pedro@.com | No hay | `test_tiene_correo[pedro@.com-False]` |

**Ambigüedades encontradas:** un correo escrito con palabras («pedro arroba correo punto com») no tiene la forma algo@algo.algo, así que según la regla **no** es un correo. Lo probé así, pero queda como pregunta: ¿el administrador quiere bloquear también eso?

### Regla: `tiene_dato_personal` junta las dos anteriores

**Regla completa (el oráculo):** criterio de error de la HU-09: hay un dato personal si en las observaciones hay **un celular o un correo**.

**Tabla de decisión** (C1 ¿hay celular?, C2 ¿hay correo?):

| Regla | C1 | C2 | Resultado | Entrada de la prueba |
|---|---|---|---|---|
| T1 | Sí | Sí | Hay dato personal | mi cel 3001234567 y mi correo a@b.co |
| T2 | Sí | No | Hay dato personal | mi cel 3001234567 |
| T3 | No | Sí | Hay dato personal | mi correo a@b.co |
| T4 | No | No | No hay | las hojas están amarillas |

Aquí no se puede simplificar: con dos condiciones salen 4 combinaciones y probé todas.

### Regla: `revisar_observaciones` decide si las observaciones se pueden enviar con la foto

**Regla completa (el oráculo):** HU-09, escenario 2, más el contrato del README y lo que agregamos en la semana 6. El campo de observaciones es opcional: si llega vacío (`None`), se envía «». Si llega algo que no es texto, se rechaza con `TypeError` «Las observaciones deben ser texto». Si pasa de **1000 caracteres**, se rechaza con `ValueError` «Las observaciones no pueden pasar de 1000 caracteres». Si trae un dato personal, se rechaza con `ValueError` «No escriba datos personales», y la foto no se envía. Si todo está bien, se envía el texto sin los espacios del principio y del final.

**Tabla de decisión** (C1 ¿llegó `None`?, C2 ¿es texto?, C3 ¿cabe en 1000 caracteres?, C4 ¿trae un dato personal?; el guion «-» quiere decir que esa condición no importa):

| Regla | C1 | C2 | C3 | C4 | Resultado | Entrada de la prueba |
|---|---|---|---|---|---|---|
| D1 | Sí | - | - | - | Se envía «» | `None` |
| D2 | No | No | - | - | TypeError «Las observaciones deben ser texto» | el número 3001234567 |
| D3 | No | Sí | No | - | ValueError «…no pueden pasar de 1000 caracteres» | 1001 letras; y 995 letras más un celular |
| D4 | No | Sí | Sí | Sí | ValueError «No escriba datos personales» | mi cel es 3001234567 |
| D5 | No | Sí | Sí | No | Se envía sin espacios sobrantes | «  hojas con puntos blancos  » |

Con cuatro condiciones de sí o no salen 16 combinaciones, pero quedan en 5. Si llegó `None` no hay nada más que revisar. Si no es texto, no se puede medir ni buscar nada. Y si es demasiado largo, se rechaza sin buscar datos personales.

| Técnica | Límite | Entrada | Esperado | Prueba |
|---|---|---|---|---|
| Límite | L1 justo 1000 caracteres | «a» × 1000 | Se envía igual | `test_revisar_observaciones_acepta_hasta_1000_caracteres[texto0]` |
| Límite | L2 1000 caracteres más espacios a los lados | «  » + «a» × 1000 + «  » | Se envía sin los espacios | `…acepta_hasta_1000_caracteres[texto1]` |
| Límite | L3 el primer largo que ya no cabe | «b» × 1001 | ValueError «…no pueden pasar de 1000 caracteres» | `test_revisar_observaciones_rechaza_1001_caracteres` |

**Ambigüedades encontradas:**
- **¿Los 1000 caracteres se cuentan antes o después de quitar los espacios de los lados?** La regla no lo dice. Decidí contarlos **después**, porque lo que importa es lo que de verdad se envía (caso L2).
- **Si el texto es demasiado largo y además trae un celular, ¿qué mensaje sale?** Tampoco lo dice. Decidí que salga primero lo del largo, porque un texto tan largo ni siquiera se revisa (fila D3 con el celular).
- El límite de 1000 lo escogí yo en la semana 6 para que la revisión no se pusiera lenta. Sigue pendiente confirmarlo con el administrador.

## 2. Pruebas de la IA descartadas o corregidas

**Prompt usado:** «Eres una tester de Python. Te doy cuatro reglas de la HU-09 y mi tabla de casos revisada (particiones, límites y tablas de decisión). Escribe las pruebas con pytest en `tests/test_reglas_hu09.py`: usa `@pytest.mark.parametrize` con un comentario por fila, `pytest.raises` con el tipo de error exacto y esperados fijos que salgan de la regla. Usa el fixture `observaciones_sinteticas` de `tests/conftest.py`. No modifiques el código de `escaner/`.» (Entrada 12 de la bitácora.)

La IA me entregó un primer borrador con 24 pruebas. **22 pasaban y 2 fallaban.** Antes de tocar nada revisé la regla: las 2 que fallaban tenían razón, porque el código dejaba pasar dos celulares escritos uno al lado del otro. Era un **defecto real**, así que corregí el código y no la prueba (commit `079ef0e`, ver más abajo). Después revisé cada prueba con las tres preguntas: ¿el esperado sale de la regla?, ¿fallaría si rompo el código?, ¿prueba algo que ninguna otra prueba revisa? Las que no aparecen en esta tabla las dejé como venían.

| Prueba generada | Decisión | Por qué | En su lugar |
|---|---|---|---|
| `test_tiene_celular[Llamar al 3000000003 3000000004-True]` | Conservada | Falló, pero el esperado sale de la regla: hay un celular y no se puede dejar pasar. El error estaba en el código | Corregí el código: ahora también busca el celular en el texto sin juntar los dígitos |
| `test_tiene_celular`, `test_tiene_correo` y `test_tiene_dato_personal` (comparaban con `== esperado`) | Corregida | Se quedaban cortas: con `==`, la prueba pasa aunque la función devuelva `1` o cualquier cosa que «parezca» verdadera, y la regla dice sí o no | Comparo con `is esperado`, que solo acepta `True` o `False` |
| `test_tiene_celular_devuelve_booleano` | Descartada | Repetida: después de cambiar a `is`, todas las filas ya revisan que salga `True` o `False` | Nada |
| `test_tiene_celular` (las 8 filas de la IA) | Corregida | Le faltaban los límites. Sin ellos, cuando rompí el código para que no revisara los dígitos pegados antes o después (M2 y M3), ninguna prueba del borrador falló | Agregué L2, L3 y L4 (11 dígitos y el 57 con 9 dígitos) y las particiones P3, P5, P8 y P11 |
| `test_tiene_correo` (las 5 filas de la IA) | Corregida | Le faltaban la arroba de ancho completo y los bordes de la forma algo@algo.algo | Agregué P3 y los límites L1 (a@b.c), L2 (@correo.com) y L3 (pedro@.com) |
| `test_revisar_observaciones_dato_personal` con `pytest.raises(Exception)` | Corregida | Se quedaba corta: pasaba con **cualquier** error, incluso uno por otra cosa. Ruff también la marcó (aviso B017) | `pytest.raises(ValueError, match="No escriba datos personales")` (fila D4) |
| `test_revisar_observaciones_muy_largo` con «a» × 2000 | Corregida | 2000 no es un límite: está muy lejos del borde. Cuando cambié `>` por `>=` (M4), el código rechazaba un texto de 1000 justos y esta prueba igual pasaba | Probé el borde exacto: 1000 se envía (L1 y L2) y 1001 se rechaza (L3), revisando el mensaje |
| `test_revisar_observaciones_no_texto` (`TypeError` sin mensaje) | Corregida | No revisaba el mensaje | Fila D2 con `match="Las observaciones deben ser texto"` |
| `test_revisar_observaciones_none` y `test_revisar_observaciones_texto_normal` | Descartada como pruebas sueltas | Repetidas: las dos ya existían desde la semana 5 | Las dejé solo como filas D1 y D5 de la tabla de decisión, para que la tabla quede completa |
| `test_observaciones_sinteticas` (un `for` con un `assert` adentro) | Corregida | Cuando falló por el defecto, el mensaje solo decía `False == True`, sin decir **cuál** texto fallaba | Ahora junto los textos que salen mal en una lista y reviso que quede vacía, así el error muestra cuál fue |
| (las que faltaban) | Agregadas por mí | El borrador no tenía la tabla de decisión de `revisar_observaciones` ni el caso de un texto largo que además trae un celular | Filas D1 a D5 y la prueba de los datos sintéticos que no traen datos personales y se envían iguales |

**Decisión:** Conservada, Corregida o Descartada.

**Defecto real que encontraron las pruebas:** si alguien escribe dos celulares separados solo por un espacio («3001234567 3109876543»), el código juntaba todos los dígitos en un número de 20 cifras y no reconocía ninguno de los dos. Lo mismo pasaba con «compré 2 3001234567». Lo arreglé buscando el celular también en el texto sin juntar (commit `079ef0e`). No cambié ninguna prueba para que pasara.

## 3. Romper el código a propósito

Metí cada error en `escaner/observaciones.py`, uno a la vez. Después de cada uno corrí todas las pruebas y lo deshice con `git restore`. Lo hice tres veces: con las pruebas que tenía de la semana 6, con el borrador de la IA y con mis pruebas ya revisadas.

| Cambio introducido | Archivo y línea | ¿Falló alguna? (semana 6) | ¿Falló alguna? (borrador IA) | ¿Falló alguna? (semana 7) | Qué hice |
|---|---|---|---|---|---|
| M1 cambié `3\d{9}` por `3\d{8}`: un celular de 9 dígitos | observaciones.py:15 | Sí, 8 | Sí, 17 | Sí, 21 | Nada, ya estaba protegido |
| M2 quité la revisión de dígitos pegados **antes** del celular | observaciones.py:15 | **No, ninguna** | **No, ninguna** | Sí: `test_tiene_celular[13001234567-False]` | Agregué el límite L2 |
| M3 quité la revisión de dígitos pegados **después** del celular | observaciones.py:15 | **No, ninguna** | **No, ninguna** | Sí: `test_tiene_celular[30012345678-False]` | Agregué el límite L3 |
| M4 cambié `>` por `>=` en el largo: rechaza 1000 justos | observaciones.py:93 | **No, ninguna** | **No, ninguna** | Sí: las 2 de `…acepta_hasta_1000_caracteres` | Agregué los límites L1 y L2 |
| M5 bajé el límite de 1000 a 100 | observaciones.py:8 | Sí, 2 | Sí, 2 | Sí, 7 | Nada |
| M6 cambié `or` por `and`: solo bloquea si hay celular **y** correo | observaciones.py:67 | Sí, 8 | Sí, 12 | Sí, 12 | Nada |
| M7 quité el NFKC de `tiene_celular` | observaciones.py:36 | Sí, 1 | Sí, 2 | Sí, 2 | Nada |
| M8 volví a los separadores de la semana 5 (solo espacio y guion) | observaciones.py:13 | Sí, 4 | Sí, 5 | Sí, 6 | Nada |
| M9 devolví el texto sin quitarle los espacios | observaciones.py:97 | Sí, 2 | Sí, 3 | Sí, 4 | Nada |
| M10 cuando llega `None`, devolví `None` en vez de «» | observaciones.py:89 | Sí, 1 | Sí, 2 | Sí, 2 | Nada |

**Resultado:** con las pruebas de la semana 6, 3 de los 10 errores pasaban sin que nada fallara (M2, M3 y M4), y el borrador de la IA tampoco los detectaba. Los tres eran bordes que nadie había probado: los dígitos pegados al celular y el límite exacto de 1000. Con mis pruebas de esta semana, los 10 errores hacen fallar al menos una prueba.

## 4. Datos de prueba

**Origen:** son observaciones inventadas (sintéticas). Las generó la IA y yo las revisé a mano. Están en `tests/conftest.py`, en el fixture `observaciones_sinteticas`, que entrega una lista nueva en cada prueba. Al lado de cada texto puse a mano, con la regla, si trae o no un dato personal. Confirmo que no hay datos de personas reales: los nombres son inventados, los celulares son de mentira (todos empiezan por 300 000 000) y el correo usa el dominio de ejemplo «ejemplo.com». No usé datos míos ni de mi familia.

**Contexto local:** son cosas que de verdad escribiría un cliente de un vivero en Neiva: la begonia del balcón, la «lengua de suegra», regar con agua de la llave, comprar en la plaza de Las Granjas o en un vivero de Altico, y pagar $35.000.

**Casos difíciles incluidos:**
- Tildes: «La begonia del balcón tiene manchas café».
- Ñ: «La señora del vivero dijo que el año pasado dio piñas» y «Soy Ñusta».
- Apóstrofo: «Es una 'lengua de suegra'» y «Andrés D'Alessandro».
- Texto vacío: «».
- Valor en cero: «Le eché 0 gramos de abono este mes».
- Números que **no** son celulares: «1,5 m», «cada 3 días», «PL-0007» y «$35.000».
- Celulares escritos de formas difíciles: con espacios, con +57, paréntesis y guion, y dos celulares seguidos separados por un espacio (este fue el que descubrió el defecto).
