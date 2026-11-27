"""Datos del diseño de la semana 4 (versión corregida): matriz y API."""
HISTORIAS = {
    "HU-01": "Abrir el escáner con el código del mostrador",
    "HU-02": "Saber qué planta es a partir de la foto",
    "HU-03": "Ver si la planta tiene señales de enfermedad",
    "HU-04": "Recibir los pasos de cuidado",
    "HU-05": "Ver el producto del vivero y si hay en bodega",
    "HU-06": "Corregir la planta y el diagnóstico (empleado)",
    "HU-07": "Resumen de causas del mes (administrador)",
    "HU-08": "Guardar la foto cuando no hay señal",
    "HU-09": "Usar el escáner sin dar datos personales",
}
PESOS = [
    ("No guardar datos personales", 5, "RNF-04, HU-09 y «De la gente no quiero ni el nombre, solo la foto»"),
    ("Abrir sin instalar nada", 4, "HU-01 y «Que escanee un código en el mostrador y abra la cámara, sin instalar nada»"),
    ("Funcionar sin señal", 3, "HU-08 (Could), RNF-05 y «Al fondo del vivero no hay señal ni para llamar»"),
    ("Resultado en menos de 20 segundos", 4, "RNF-01 y «Más de veinte segundos esperando y el cliente se va a otro mostrador»"),
    ("Acierto en especie y diagnóstico", 4, "RNF-02, RNF-03 y «Si de veinte plantas acierta dieciséis, quedo contento»"),
    ("Corrección y resumen para el vivero", 3, "HU-06 (Must), HU-07 y «Un empleado tiene que poder cambiar el nombre si el sistema se equivoca»"),
    ("Costo bajo por consulta", 4, "P-02: ni el cliente ni el vivero quieren pagar por cada foto"),
    ("Fácil de mantener para una sola persona", 5, "Lo construyo y lo mantengo yo sola, en Python (semanas 5 a 7)"),
]
PUNTAJES = {
    "A": [4, 5, 3, 4, 4, 5, 3, 5],
    "B": [5, 1, 5, 4, 2, 3, 4, 2],
    "C": [1, 4, 3, 3, 4, 3, 2, 3],
}
# (método, ruta, historias, cuerpo o parámetros, respuestas)
API = [
    ("GET", "/", ["HU-01"], "No aplica. Es la página que abre el código del mostrador.", "200"),
    ("POST", "/consultas", ["HU-02", "HU-03", "HU-08", "HU-09"],
     "Formulario con la foto (JPG o PNG) y observaciones opcionales", "201; 400 «No escriba datos personales»; 413 la foto pesa más de 8 MB; 422 la foto no se puede leer"),
    ("GET", "/consultas/{codigo}", ["HU-02", "HU-03"], "No aplica", "200; 404 la consulta no existe"),
    ("GET", "/causas/{id}/pasos", ["HU-04"], "No aplica", "200; 404 «Un empleado le indicará el cuidado»"),
    ("GET", "/causas/{id}/productos", ["HU-05"], "No aplica", "200 con existencias (0 = «Agotado»)"),
    ("PATCH", "/consultas/{codigo}", ["HU-06"], '{"planta": "Suculenta", "causa": "Falta de agua"}', "200; 401 sin sesión de empleado; 409 «La consulta ya está cerrada»"),
    ("GET", "/resumenes/{anio}/{mes}", ["HU-07"], "No aplica", "200 (lista vacía = «No hubo consultas en ese mes»); 403 si no es administrador"),
]
