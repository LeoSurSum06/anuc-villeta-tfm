"""Servidor HTTP local del aplicativo (solo biblioteca estándar).

Medidas de seguridad: escucha únicamente en 127.0.0.1; rechaza cabeceras Host ajenas (protege
contra DNS rebinding); las peticiones que cambian estado exigen un token CSRF de la sesión y un
Origin local; el cuerpo JSON tiene tope de tamaño; los archivos estáticos salen de una lista
cerrada; las respuestas llevan CSP estricta y no se exponen trazas de error.
"""
import json
import mimetypes
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from .logica import Aplicativo, ErrorUso

ESTATICOS = Path(__file__).resolve().parent / "static"
TOPE_CUERPO = 8 * 1024
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "font-src 'self'; connect-src 'self'; media-src 'none'; object-src 'none'; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
TIPOS = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".js": "text/javascript; charset=utf-8", ".ttf": "font/ttf", ".otf": "font/otf",
         ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".ico": "image/x-icon"}


def crear_servidor(puerto=8765, abrir=False, semilla=0):
    app = Aplicativo(semilla)
    token = secrets.token_urlsafe(24)
    hosts = {f"127.0.0.1:{puerto}", f"localhost:{puerto}"}
    origenes = {f"http://{h}" for h in hosts}
    permitidos = {p.name: p for p in ESTATICOS.rglob("*") if p.is_file()}

    class Manejador(BaseHTTPRequestHandler):
        server_version = "CuadernoDeCampo"
        sys_version = ""
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):          # sin registro de acceso: no hay datos que guardar
            pass

        # ----------------------------------------------------------- utilidades
        def _cabeceras(self, tipo, n, extra=None):
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(n))
            self.send_header("Content-Security-Policy", CSP)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()

        def _json(self, datos, codigo=200):
            cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf8")
            self.send_response(codigo)
            self._cabeceras("application/json; charset=utf-8", len(cuerpo))
            self.wfile.write(cuerpo)

        def _host_valido(self):
            return self.headers.get("Host", "") in hosts

        # ----------------------------------------------------------- GET
        def do_GET(self):
            if not self._host_valido():
                return self._json({"error": "Host no permitido"}, 403)
            url = urlparse(self.path)
            ruta = url.path
            if ruta in ("/", "/index.html"):
                html = (ESTATICOS / "index.html").read_text(encoding="utf8").replace("{{CSRF}}", token)
                cuerpo = html.encode("utf8")
                self.send_response(200)
                self._cabeceras(TIPOS[".html"], len(cuerpo))
                return self.wfile.write(cuerpo)
            if ruta.startswith("/static/"):
                f = permitidos.get(ruta.rsplit("/", 1)[-1])
                if f is None or ruta != "/static/" + f.relative_to(ESTATICOS).as_posix():
                    return self._json({"error": "No encontrado"}, 404)
                cuerpo = f.read_bytes()
                self.send_response(200)
                self._cabeceras(TIPOS.get(f.suffix, mimetypes.guess_type(f.name)[0] or "application/octet-stream"),
                                len(cuerpo), {"Cache-Control": "no-cache"})
                return self.wfile.write(cuerpo)
            try:
                if ruta == "/api/info":
                    return self._json(app.info())
                if ruta == "/api/estado":
                    return self._json(app.estado(parse_qs(url.query).get("codigo", [""])[0]))
                if ruta == "/api/simulacion":
                    return self._json(app.consultar_simulacion(parse_qs(url.query).get("id", [""])[0]))
            except ErrorUso as e:
                return self._json({"error": str(e)}, 400)
            self._json({"error": "No encontrado"}, 404)

        # ----------------------------------------------------------- POST
        def do_POST(self):
            if not self._host_valido():
                return self._json({"error": "Host no permitido"}, 403)
            origen = self.headers.get("Origin")
            if origen is not None and origen not in origenes:
                return self._json({"error": "Origen no permitido"}, 403)
            if not secrets.compare_digest(self.headers.get("X-CSRF", ""), token):
                return self._json({"error": "Token no válido: recargue la página"}, 403)
            if not self.headers.get("Content-Type", "").startswith("application/json"):
                return self._json({"error": "Se esperaba JSON"}, 415)
            try:
                n = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self._json({"error": "Longitud no válida"}, 400)
            if n < 0 or n > TOPE_CUERPO:
                return self._json({"error": "Cuerpo demasiado grande"}, 413)
            try:
                d = json.loads(self.rfile.read(n) or b"{}")
                if not isinstance(d, dict):
                    raise ValueError
            except ValueError:
                return self._json({"error": "JSON no válido"}, 400)
            ruta = urlparse(self.path).path
            try:
                if ruta == "/api/registrar":
                    return self._json(app.registrar(d))
                if ruta == "/api/siguiente":
                    return self._json(app.siguiente(d.get("codigo")))
                if ruta == "/api/responder":
                    return self._json(app.responder(d.get("codigo"), d))
                if ruta == "/api/borrar":
                    return self._json(app.borrar(d.get("codigo")))
                if ruta == "/api/ruta":
                    return self._json(app.ruta(d))
                if ruta == "/api/preguntar":
                    return self._json(app.preguntar(d))
                if ruta == "/api/simular":
                    return self._json(app.lanzar_simulacion(d))
            except ErrorUso as e:
                return self._json({"error": str(e)}, 400)
            except Exception:                     # no se filtran detalles internos
                return self._json({"error": "Error interno del aplicativo"}, 500)
            self._json({"error": "No encontrado"}, 404)

    srv = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    srv.daemon_threads = True
    srv.aplicativo = app
    return srv


def ejecutar(puerto=8765, abrir=True):
    srv = crear_servidor(puerto)
    url = f"http://127.0.0.1:{puerto}/"
    print(f"Cuaderno de Campo en {url}  (Ctrl+C para cerrar)")
    if abrir:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
