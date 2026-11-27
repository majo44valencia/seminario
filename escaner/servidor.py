"""Demo local de la HU-09: la pantalla del escáner que revisa las observaciones.

Uso: python -m escaner.servidor   (abre http://127.0.0.1:8000 en el navegador)

Solo usa la librería estándar de Python. No guarda nada y no analiza la foto: la foto
se muestra en la página, pero nunca se envía a este servidor. Lo que se prueba es que
las observaciones con un celular o un correo no dejan enviar la consulta.
"""
import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from escaner.observaciones import revisar_observaciones

HOST = "127.0.0.1"  # solo este computador: la demo no se publica en la red
PUERTO = 8000
LIMITE_CUERPO = 10_000  # bytes; las observaciones tienen máximo 1000 caracteres
CARPETA_WEB = Path(__file__).parent / "web"
EJEMPLOS = Path(__file__).parent.parent / "demo" / "ejemplos_observaciones.json"
# Lista cerrada: solo se entregan estos archivos, nunca una ruta que pida el navegador.
ARCHIVOS_WEB = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
ERROR_JSON = "El cuerpo debe ser un JSON"
ERROR_SIN_CAMPO = 'Falta el campo "observaciones"'
ERROR_GRANDE = "La consulta es demasiado grande"


def crear_servidor(puerto: int = PUERTO) -> ThreadingHTTPServer:
    """Crea el servidor de la demo.

    Args:
        puerto: puerto local; 0 deja que el sistema escoja uno libre (para pruebas).

    Returns:
        El servidor, listo para serve_forever(). Solo escucha en 127.0.0.1.
    """

    class Manejador(BaseHTTPRequestHandler):
        def log_message(self, formato, *args):  # sin ruido en la terminal ni en pytest
            pass

        def _responder(self, codigo: int, cuerpo: bytes, tipo: str) -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(cuerpo)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(cuerpo)

        def _json(self, codigo: int, datos) -> None:
            cuerpo = json.dumps(datos, ensure_ascii=False).encode()
            self._responder(codigo, cuerpo, "application/json; charset=utf-8")

        def do_GET(self):  # el nombre lo exige http.server
            if self.path == "/api/ejemplos":
                self._json(200, json.loads(EJEMPLOS.read_text(encoding="utf-8")))
            elif self.path in ARCHIVOS_WEB:
                nombre, tipo = ARCHIVOS_WEB[self.path]
                self._responder(200, (CARPETA_WEB / nombre).read_bytes(), tipo)
            else:
                self._json(404, {"error": "No encontrado"})

        def do_POST(self):
            if self.path != "/api/observaciones":
                self._json(404, {"error": "No encontrado"})
                return
            try:
                largo = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                self._json(400, {"error": ERROR_JSON})
                return
            if largo > LIMITE_CUERPO:
                self.rfile.read(min(largo, 10 * LIMITE_CUERPO))
                self._json(413, {"error": ERROR_GRANDE})
                return
            try:
                datos = json.loads(self.rfile.read(largo))
            except (json.JSONDecodeError, UnicodeDecodeError):
                self._json(400, {"error": ERROR_JSON})
                return
            if not isinstance(datos, dict) or "observaciones" not in datos:
                self._json(400, {"error": ERROR_SIN_CAMPO})
                return
            try:
                limpio = revisar_observaciones(datos["observaciones"])
            except (TypeError, ValueError) as error:
                self._json(400, {"se_envia": False, "error": str(error)})
                return
            self._json(200, {"se_envia": True, "observaciones": limpio})

    return ThreadingHTTPServer((HOST, puerto), Manejador)


def main() -> int:
    """Arranca la demo y abre el navegador."""
    servidor = crear_servidor()
    url = f"http://{HOST}:{servidor.server_address[1]}"
    print(f"Demo del escáner en {url}  (Ctrl + C para cerrarla)")
    webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nDemo cerrada.")
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
