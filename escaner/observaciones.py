"""HU-09: revisa las observaciones del cliente antes de enviar la foto."""
import re
import unicodedata

MENSAJE_DATO_PERSONAL = "No escriba datos personales"
# Límite del campo: también evita que un texto enorme ponga lenta la revisión.
LARGO_MAXIMO = 1000
MENSAJE_MUY_LARGO = f"Las observaciones no pueden pasar de {LARGO_MAXIMO} caracteres"

# Lo que la gente pone entre los dígitos de un celular (espacios, guiones, puntos,
# paréntesis o guion bajo): "(300) 123.45-67" -> "(3001234567"
SEPARADOR_ENTRE_DIGITOS = re.compile(r"(?<=\d)[\s.\-()_]+(?=\d)")
# Celular colombiano: 10 dígitos que empiezan por 3, con o sin 57 adelante
CELULAR = re.compile(r"(?<!\d)(57)?3\d{9}(?!\d)")
# Correo: algo@algo.algo. Cada parte excluye la arroba para que la búsqueda no se
# vuelva lentísima con textos como "a@a@a@..." (antes: \S+@\S+\.\S+).
CORREO = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


def tiene_dato_personal(texto: str) -> bool:
    # NFKC convierte caracteres "disfrazados" a los normales: "３００" -> "300", "＠" -> "@".
    normal = unicodedata.normalize("NFKC", texto)
    numeros_juntos = SEPARADOR_ENTRE_DIGITOS.sub("", normal)
    return bool(CELULAR.search(numeros_juntos) or CORREO.search(normal))


def revisar_observaciones(texto: str | None) -> str:
    if texto is None:
        return ""
    if not isinstance(texto, str):
        raise TypeError("Las observaciones deben ser texto")
    texto = texto.strip()
    if len(texto) > LARGO_MAXIMO:
        raise ValueError(MENSAJE_MUY_LARGO)
    if tiene_dato_personal(texto):
        raise ValueError(MENSAJE_DATO_PERSONAL)
    return texto
