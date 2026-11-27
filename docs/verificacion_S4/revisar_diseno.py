"""Revisa el diseño de la semana 4 contra los requisitos de la semana 3.

Uso: python revisar_diseno.py   (desde esta carpeta)
"""
import re
from pathlib import Path

from datos_diseno import API, HISTORIAS, PESOS, PUNTAJES

problemas = []

# 1. Matriz: los totales se recalculan y se dice cuál gana.
totales = {k: sum(p[1] * v for p, v in zip(PESOS, vals)) for k, vals in PUNTAJES.items()}
print("Totales de la matriz:", totales, "-> gana", max(totales, key=totales.get))
for alt, vals in PUNTAJES.items():
    if len(vals) != len(PESOS) or not all(1 <= v <= 5 for v in vals):
        problemas.append(f"Alternativa {alt}: puntajes incompletos o fuera de 1 a 5")

# 2. Cada historia de la semana 3 tiene dónde cumplirse en la API.
cubiertas = {h for fila in API for h in fila[2]}
for hu in HISTORIAS:
    if hu not in cubiertas:
        problemas.append(f"{hu} no tiene ninguna ruta en la API")

# 3. Rutas sin verbos (REST).
VERBOS = ("crear", "obtener", "listar", "borrar", "eliminar", "actualizar", "enviar", "get", "create")
for metodo, ruta, *_ in API:
    if any(v in ruta.lower() for v in VERBOS):
        problemas.append(f"{metodo} {ruta} tiene un verbo en la ruta")

# 4. Modelo de datos: ningún campo con datos personales del cliente (RNF-04, HU-09).
PROHIBIDOS = ("telefono", "celular", "correo", "email", "cedula", "direccion", "nombre_cliente")
modelo = Path("modelo.mmd").read_text(encoding="utf-8")
if re.search(r"^\s*CLIENTE\b", modelo, re.M):
    problemas.append("El modelo tiene una entidad CLIENTE")
for campo in PROHIBIDOS:
    if re.search(rf"\b\w*{campo}\w*\b", modelo):
        problemas.append(f"El modelo guarda un dato personal: {campo}")

# 5. Diagramas: cada flecha dice qué hace y con qué tecnología, entre corchetes.
for nombre in ("contexto.mmd", "contenedores.mmd"):
    texto = Path(nombre).read_text(encoding="utf-8")
    flechas = re.findall(r'-->\|"(.*?)"\|', texto)
    for f in flechas:
        partes = f.split("<br/>")
        if len(partes) < 2 or not partes[-1].startswith("["):
            problemas.append(f"{nombre}: flecha sin la tecnología: «{f}»")
        elif len(partes[0].split()) < 3:
            problemas.append(f"{nombre}: flecha con descripción muy corta: «{partes[0]}»")
    print(f"{nombre}: {len(flechas)} flechas revisadas")

print("Problemas:", len(problemas))
for p in problemas:
    print("  -", p)
