"""HU-09: revisa las observaciones del cliente antes de enviar la foto."""
import re
import unicodedata

MENSAJE_DATO_PERSONAL = "No escriba datos personales"
MENSAJE_NO_ES_TEXTO = "Las observaciones deben ser texto"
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


def tiene_celular(texto: str) -> bool:
    """Dice si el texto trae un celular colombiano.

    Antes de buscar, convierte los caracteres "disfrazados" a los normales (NFKC)
    y junta los dígitos que vienen separados por espacios, guiones, puntos,
    paréntesis o guion bajo, para encontrar el celular como lo escribe la gente.

    Args:
        texto: El texto que se va a revisar.

    Returns:
        True si encuentra 10 dígitos seguidos que empiezan por 3, con o sin 57
        adelante, y sin más dígitos pegados antes o después; False si no.
    """
    # NFKC convierte "３００" en "300".
    normal = unicodedata.normalize("NFKC", texto)
    numeros_juntos = SEPARADOR_ENTRE_DIGITOS.sub("", normal)
    # Se busca también en el texto sin juntar: si alguien escribe dos celulares separados
    # por un espacio ("3001234567 3109876543"), al juntarlos quedan 20 dígitos seguidos
    # y ninguno se reconocía.
    return CELULAR.search(numeros_juntos) is not None or CELULAR.search(normal) is not None


def tiene_correo(texto: str) -> bool:
    """Dice si el texto trae algo con forma de correo electrónico (algo@algo.algo).

    Args:
        texto: El texto que se va a revisar. Se normaliza con NFKC, así que
            "＠" cuenta como "@".

    Returns:
        True si encuentra texto sin espacios, una arroba, más texto, un punto y
        más texto; False si no.
    """
    return CORREO.search(unicodedata.normalize("NFKC", texto)) is not None


def tiene_dato_personal(texto: str) -> bool:
    """Dice si el texto trae un celular colombiano o un correo electrónico.

    Args:
        texto: El texto que se va a revisar.

    Returns:
        True si tiene_celular o tiene_correo encuentran algo; False si ninguna.
    """
    return tiene_celular(texto) or tiene_correo(texto)


def revisar_observaciones(texto: str | None) -> str:
    """Revisa el campo de observaciones antes de enviar la foto (HU-09).

    Args:
        texto: Lo que el cliente escribió en observaciones. Como el campo es
            opcional, puede llegar como None.

    Returns:
        El texto sin espacios al inicio ni al final, listo para enviar. Si llegó
        None, vacío o con solo espacios, devuelve "".

    Raises:
        TypeError: Si llega algo que no es texto ni None, por ejemplo un número.
        ValueError: Si el texto pasa de LARGO_MAXIMO caracteres, con el mensaje
            MENSAJE_MUY_LARGO.
        ValueError: Si el texto trae un celular o un correo, con el mensaje
            "No escriba datos personales". En ese caso la foto no se envía.
    """
    if texto is None:
        return ""
    if not isinstance(texto, str):
        raise TypeError(MENSAJE_NO_ES_TEXTO)
    limpio = texto.strip()
    if len(limpio) > LARGO_MAXIMO:
        raise ValueError(MENSAJE_MUY_LARGO)
    if tiene_dato_personal(limpio):
        raise ValueError(MENSAJE_DATO_PERSONAL)
    return limpio
