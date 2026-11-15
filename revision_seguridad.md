# Informe de revisión de código y seguridad

Proyecto: Escáner Inteligente para Plantas de Vivero (HU-09, usar el escáner sin dejar datos personales)
Estudiante: María José Valencia Ramírez
Fecha: 2026-11-14
Repositorio: https://github.com/majo44valencia/seminario (rama `semana6-revision`)
Commit revisado: `cc0439a`, que es la entrega de la semana 5 (rama `main`). Las correcciones están en la rama `semana6-revision`.

## 1. Herramientas y criterios

- **Linter:** ruff 0.17.5 con las reglas E (estilo), F (errores), B (errores probables) y S (seguridad). La configuración está en `pyproject.toml`. Al final dice «All checks passed!».
- **Revisión de dependencias:** pip-audit sobre `requirements.txt`. Resultado: sin vulnerabilidades conocidas.
- **Pruebas:** pytest 9.2.0. Antes tenía 8 pruebas y ahora tengo 18, todas pasan. No cambié ninguna de las pruebas que ya existían.
- **Lista de revisión:** la de la semana 6 (que el código funcione y tenga pruebas, que se entienda y que sea seguro).
- **Revisión con IA:** le pedí a Claude una segunda revisión con el prompt de la semana (está en la sección 3).

### Puntos de seguridad revisados

| Punto | ¿Aplica? | Resultado |
|---|---|---|
| Inyección (consultas con parámetros) | Por ahora no, porque la HU-09 no usa base de datos. Lo que sí revisé fue el texto que escribe el cliente, que es justo lo que esta función recibe. | No hay consultas. Las expresiones regulares son fijas y el texto del cliente nunca se vuelve parte de la expresión. Encontré otros problemas con ese texto: H-01, H-02, H-03 y H-04 |
| Secretos (código, historial, .gitignore, .env.example) | Sí | No hay claves en el código ni en el historial (lo busqué con `git log -p --all`). El `.env` ya estaba en `.gitignore`, pero faltaba el `.env.example`, y además `.gitignore` lo tapaba: H-06 |
| Contraseñas (scrypt, bcrypt o argon2 con sal) | No: el cliente no crea cuenta y el proyecto todavía no guarda usuarios. | Queda pendiente para cuando exista el inicio de sesión de los empleados (P-02) |
| Control de acceso (rol verificado y prueba de abuso) | Todavía no: la HU-09 la usa cualquier cliente, sin cuenta, y eso es a propósito. | Queda pendiente para la HU donde el empleado corrige el resultado (P-02). Sí agregué pruebas de abuso con textos tramposos |
| Dependencias (existen, necesarias, versión fijada, pip-audit) | Sí | pytest estaba como `pytest>=8`, sin versión fija: H-05. pip-audit no encontró vulnerabilidades |

## 2. Tabla de hallazgos

Los números de línea son los del commit revisado, `cc0439a`.

| Id | Archivo y línea | Problema | Categoría (OWASP o tipo) | Severidad | Corrección | Commit |
|---|---|---|---|---|---|---|
| H-01 | escaner/observaciones.py:11 | La expresión del correo (`\S+@\S+\.\S+`) se ponía lentísima con textos como «a@a@a@…». Con 4000 caracteres tardó 13 segundos, y con 8000, más de 100. Alguien podría dejar trabado el servidor a propósito | Denegación de servicio (ReDoS) | Alta | Una expresión nueva donde cada parte no puede tener arroba, y un límite de 1000 caracteres para el campo. Ahora el peor caso tarda 0,002 segundos. Dos pruebas de abuso | `0b802e5` |
| H-02 | escaner/observaciones.py:7 | El celular se colaba si se escribía con paréntesis, puntos o guion bajo: «(300) 123 4567», «300.123.4567», «300_123_4567» | A04 Diseño inseguro (fuga de datos personales) | Media | Se aceptan más separadores entre los dígitos. Prueba con 4 formas distintas | `3b719e3` |
| H-03 | escaner/observaciones.py:15-16 | El celular y el correo se colaban con caracteres de ancho completo («３００１２３４５６７», «pedro＠correo.com»), que salen en algunos teclados | A04 Diseño inseguro (fuga de datos personales) | Media | El texto se normaliza con NFKC antes de revisarlo. Prueba nueva | `0cde250` |
| H-04 | escaner/observaciones.py:22 | Si llegaba algo que no era texto (un número, una lista), salía `AttributeError: 'int' object has no attribute 'strip'` | Validación de entrada | Baja | Ahora sale `TypeError` con un mensaje claro. Prueba nueva | `eb4af47` |
| H-05 | requirements.txt:1 | `pytest>=8` no tiene versión fija, así que se podía instalar otra sin saberlo | A06 Componentes vulnerables (versión sin fijar) | Baja | `pytest==9.2.0` y `ruff==0.17.5` | `529d8c7` |
| H-06 | .gitignore:6 | No había `.env.example`, y la regla `.env.*` también lo ignoraba, así que aunque lo crearas no se subía | A05 Configuración (secretos) | Baja | `.env.example` sin valores y la excepción `!.env.example`. El `.env` sigue ignorado | `1ef197b` |
| H-07 | escaner/observaciones.py:14, 19 | Las funciones no tenían docstrings, y `revisar_observaciones` reasignaba el parámetro `texto` | Legibilidad | Baja | Docstrings con qué reciben, devuelven y lanzan, y la variable `limpio` | `7561ecc` |
| H-08 | (todo el proyecto) | No había linter configurado | Herramientas | Baja | ruff configurado en `pyproject.toml` | `f6395e6` |

**Severidad:** alta (deja ver o cambiar datos sin permiso, deja ver secretos o puede tumbar el servicio), media (un error que puede pasar o un riesgo que depende de algo más), baja (estilo o qué tan fácil es mantener el código).

### Avisos del linter no corregidos

| Regla | Archivo y línea | Por qué se mantiene |
|---|---|---|
| S101 | tests/test_observaciones.py (todas las pruebas) | `assert` es la forma normal de comprobar resultados en pytest. Lo permití solo en la carpeta `tests` con `per-file-ignores` en `pyproject.toml`; en el código del escáner sigue prohibido |

## 3. Revisión con IA

**Prompt usado:** «Actúa como revisor de código Python con experiencia en seguridad. Módulo `escaner/observaciones.py` del Escáner Inteligente para Plantas de Vivero (HU-09: el cliente no debe dejar datos personales en las observaciones). Revisa corrección, legibilidad y seguridad: inyección, secretos, contraseñas, control de acceso y dependencias. Tabla: línea | problema | severidad (alta, media, baja) | corrección sugerida. No reescribas todo el código. Separa los problemas seguros de las sospechas que habría que verificar.» (Entrada 7 de la bitácora.)

| Hallazgo de la IA | ¿Real o falso positivo? | Cómo lo verifiqué |
|---|---|---|
| La expresión del correo puede ponerse muy lenta con textos raros (ReDoS) | Real (H-01) | Medí el tiempo con «a@» repetido: 1000 veces tardó 1,7 s, 2000 veces 13 s y 4000 veces 104 s |
| Un celular con paréntesis o puntos no se detecta | Real (H-02) | Probé «mi cel (300) 123 4567» y «300.123.4567», y los dos pasaron sin error |
| Los números de ancho completo no se detectan | Real (H-03) | Probé «３００１２３４５６７» y pasó sin error |
| Si llega un número en vez de texto, se cae con un error raro | Real (H-04) | Llamé la función con `3001234567` (número) y salió `AttributeError` |
| El texto del cliente podría «inyectarse» en las expresiones regulares | Falso positivo | Las expresiones se escriben una sola vez en el código (`re.compile`). El texto del cliente solo se busca, nunca se vuelve parte de la expresión |
| Las observaciones podrían quedar guardadas en algún log | Falso positivo | La función no escribe en ningún archivo ni en ningún log: solo devuelve el texto o lanza un error |
| No detecta nombres como «soy Pedro» | Falso positivo como error: es una decisión ya tomada | En la semana 5 decidí no detectar nombres, porque bloquearía frases como «soy nueva con las plantas» (entrada 4 de la bitácora). Lo dejé como pregunta para el administrador |
| Juntar los dígitos puede bloquear textos normales, como «compré 312 345 6789 semillas» | Sospecha confirmada, pero poco probable | Lo probé y sí lo bloquea. Es raro que un cliente escriba eso, así que lo dejé en pendientes (P-01) |

**Lo que la IA no encontró:** la IA dijo que faltaba el `.env.example`, pero no se dio cuenta de que la regla `.env.*` del `.gitignore` también lo tapaba. Lo descubrí cuando quise subirlo y Git dijo que estaba ignorado. Si no me hubiera fijado, el archivo nunca habría llegado al repositorio, aunque yo creyera que sí. Lo arreglé con la excepción `!.env.example` (H-06).

## 4. Pendientes

| Pendiente | Por qué no se corrigió todavía | Plan |
|---|---|---|
| P-01: falsos positivos y formas que todavía se cuelan: una cantidad de 10 cifras que empieza por 3 se bloquea, y no se detectan números en otros alfabetos (por ejemplo «٣٠٠…») ni correos escritos con palabras («pedro arroba correo punto com») | Arreglar uno puede empeorar el otro, y hay que hablarlo con el administrador del vivero | Preguntarle al administrador qué prefiere: bloquear de más o dejar pasar algunos casos raros |
| P-02: control de acceso y contraseñas | El cliente no tiene cuenta, y la parte del empleado que corrige el resultado todavía no existe | Cuando se haga esa HU: que solo entre el rol empleado, contraseñas con scrypt o bcrypt con sal y una prueba de abuso (si un cliente intenta corregir, debe recibir 403) |
| P-03: el límite de 1000 caracteres se escogió sin preguntarle al cliente | Hacía falta un límite para corregir H-01 | Confirmar el límite con el administrador y mostrarlo en el campo de la pantalla |

**Claves expuestas:** Ninguna. Revisé todo el historial con `git log -p --all`.
