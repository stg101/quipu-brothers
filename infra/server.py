"""Servidor de la demo completa: frontend compilado, API existente y sesión por enlace.

El secreto solo se recibe por POST; el enlace lo transporta en un fragmento URL,
que el navegador no envía a Cloud Run. El corpus nunca se sirve como archivo.
"""
from __future__ import annotations

import hashlib
import hmac
import importlib.util
import json
import mimetypes
import os
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime
from http.cookies import CookieError, SimpleCookie
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
_api_spec = importlib.util.spec_from_file_location('quipu_demo_api', ROOT / 'app/demo/server.py')
demo = importlib.util.module_from_spec(_api_spec)
_api_spec.loader.exec_module(demo)

COOKIE_NAME = '__Host-quipu_session'
CORPUS_FILES = ('medium/quipus.sqlite', 'modelo-huanuco/cords.csv')
LOGIN_PAGE = b'''<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Acceso privado | Quipu Brothers</title>
<style>body{font:18px/1.7 system-ui,sans-serif;color:#283128;background:#faf9f6;margin:0;padding:12vh 8vw}main{max-width:650px;margin:auto}h1{font-size:42px;line-height:1.2;font-weight:500}p{color:#53624a}small{color:#9b4930}</style>
<main><small>QUIPU BROTHERS</small><h1>Una pista nos lleva a la siguiente.</h1>
<p id="access-message" role="status">Esta demo tiene acceso privado. Abre el enlace de acceso que te compartio el equipo.</p></main>
<script src="/auth/bootstrap.js" defer></script></html>'''


@dataclass(frozen=True)
class AccessConfig:
    token: str
    expires_at: int
    session_seconds: int = 21600
    secure_cookie: bool = True

    def __post_init__(self):
        if len(self.token) < 32:
            raise ValueError('QUIPU_ACCESS_TOKEN debe tener al menos 32 caracteres.')
        if self.expires_at <= 0 or not 60 <= self.session_seconds <= 43200:
            raise ValueError('Vencimiento o duración de sesión no válidos.')


def expiry_timestamp(value: str) -> int:
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('El vencimiento debe incluir zona horaria.')
    return int(parsed.timestamp())


def session_signature(config: AccessConfig, deadline: int) -> str:
    return hmac.new(config.token.encode(), f'quipu-session-v1:{deadline}'.encode(), hashlib.sha256).hexdigest()


def cookie_name(config: AccessConfig) -> str:
    return COOKIE_NAME if config.secure_cookie else 'quipu_session_local'


def make_session(config: AccessConfig, now: int) -> tuple[str, int]:
    deadline = min(config.expires_at, now + config.session_seconds)
    return f'{deadline}.{session_signature(config, deadline)}', max(0, deadline - now)


def valid_session(config: AccessConfig, cookie_header: str, now: int) -> bool:
    if now >= config.expires_at:
        return False
    try:
        cookies = SimpleCookie(cookie_header)
        value = cookies[cookie_name(config)].value
        raw_deadline, signature = value.split('.', 1)
        deadline = int(raw_deadline)
        return now < deadline <= config.expires_at and hmac.compare_digest(signature, session_signature(config, deadline))
    except (CookieError, KeyError, ValueError, TypeError, OverflowError):
        return False


HISTORICAL_ASSETS = frozenset({
    '/historia/index.html', '/historia/evidencia.html', '/historia/personajes.js',
    '/historia/evidencia-datos.js', '/historia/presentacion.js', '/historia/cuadro.js',
    '/historia/fuentes.css', '/historia/fonts/bricolage-grotesque-latin-wght-normal.woff2',
    '/historia/fonts/ibm-plex-mono-latin-400-normal.woff2',
    '/historia/fonts/ibm-plex-mono-latin-500-normal.woff2',
    '/historia/fonts/bricolage-OFL.txt', '/historia/fonts/ibm-plex-mono-OFL.txt',
})


def static_file(directory: Path, request_path: str) -> Path | None:
    try:
        path = unquote(request_path, errors='strict')
        if '\\' in path or '\x00' in path:
            return None
        # La aplicación usa anclas: no necesita servir index.html para rutas arbitrarias.
        if path == '/historia/':
            candidate = directory / 'historia/index.html'
        elif path in ('/', '/index.html'):
            candidate = directory / 'index.html'
        elif path in ('/reto.html', '/slides.html', '/recorrido.html', '/metodologia.html'):
            candidate = directory / path.lstrip('/')
        elif path in HISTORICAL_ASSETS:
            candidate = directory / path.lstrip('/')
        elif path.startswith('/assets/'):
            candidate = directory / path.lstrip('/')
        else:
            return None
        candidate = candidate.resolve()
        if directory.resolve() not in candidate.parents or not candidate.is_file():
            return None
        return candidate
    except (ValueError, OSError, UnicodeError):
        return None


class PrivateDemoServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, config: AccessConfig, web_dir: Path, public_presentation=False):
        self.access_config = config
        self.web_dir = web_dir.resolve()
        self.public_presentation = public_presentation
        super().__init__(address, Handler)


class Handler(demo.Handler):
    server_version = 'QuipuDemo'
    sys_version = ''

    def end_headers(self):
        self.send_header('Cache-Control', 'private, no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('X-Robots-Tag', 'noindex, nofollow, noarchive')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        super().end_headers()

    def log_request(self, code='-', size='-'):
        # No registrar URL, cookies, cabeceras o cuerpos que puedan llevar credenciales.
        sys.stderr.write(f'{self.command} status={code} bytes={size}\n')

    def respond(self, status, body, mime, cookie=None):
        try:
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(body)))
            if cookie:
                self.send_header('Set-Cookie', cookie)
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/healthz':
            self.respond(200, b'ok', 'text/plain; charset=utf-8')
            return
        if path == '/auth/bootstrap.js':
            self.respond(200, (ROOT / 'infra/auth-bootstrap.js').read_bytes(), 'text/javascript; charset=utf-8')
            return
        config = self.server.access_config
        public = self.server.public_presentation
        if not public and not valid_session(config, self.headers.get('Cookie', ''), int(time.time())):
            if path.startswith('/api/'):
                self.respond(401, b'{"error":"Acceso privado. Abre el enlace del equipo."}', 'application/json')
            else:
                self.respond(401, LOGIN_PAGE, 'text/html; charset=utf-8')
            return
        if public and path in ('/api/research', '/api/network-examples'):
            name = 'research.json' if path == '/api/research' else 'network.json'
            summary = ROOT / 'recursos/equipo/notas/datos/presentacion-publica' / name
            try:
                self.respond(200, summary.read_bytes(), 'application/json; charset=utf-8')
            except OSError:
                self.respond(503, b'{"error":"Resumen no disponible"}', 'application/json')
            return
        if path.startswith('/api/'):
            if public and path not in ('/api/journey', '/api/similarity-story') and not path.startswith('/api/findings/'):
                self.respond(404, b'{}', 'application/json')
                return
            super().do_GET()
            return
        resource = static_file(self.server.web_dir, path)
        if resource is None:
            self.respond(404, b'No disponible', 'text/plain; charset=utf-8')
            return
        content_type = mimetypes.guess_type(resource.name)[0] or 'application/octet-stream'
        content = resource.read_bytes()
        if not public and resource.name in ('index.html', 'reto.html', 'slides.html', 'recorrido.html', 'metodologia.html'):
            # También consume un enlace nuevo si el visitante ya tenía otra sesión.
            content = content.replace(b'</head>', b'<script src="/auth/bootstrap.js" defer></script></head>')
        self.respond(200, content, content_type)

    def do_POST(self):
        if self.server.public_presentation:
            self.respond(404, b'{}', 'application/json')
            return
        if urlsplit(self.path).path != '/auth/session':
            self.respond(404, b'{}', 'application/json')
            return
        origin = self.headers.get('Origin')
        if origin:
            parsed = urlsplit(origin)
            if parsed.scheme not in ('http', 'https') or parsed.netloc != self.headers.get('Host'):
                self.respond(403, b'{"error":"Origen no permitido."}', 'application/json')
                return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 1 <= size <= 4096 or self.headers.get('Transfer-Encoding'):
                raise ValueError()
            payload = json.loads(self.rfile.read(size))
            token = payload.get('token') if isinstance(payload, dict) else None
        except (ValueError, UnicodeError):
            self.respond(400, b'{"error":"Solicitud no valida."}', 'application/json')
            return
        config = self.server.access_config
        now = int(time.time())
        if now >= config.expires_at or not isinstance(token, str) or not hmac.compare_digest(token.encode(), config.token.encode()):
            self.respond(401, b'{"error":"Enlace no valido o vencido."}', 'application/json')
            return
        session, max_age = make_session(config, now)
        cookie = f'{cookie_name(config)}={session}; Path=/; Max-Age={max_age}; HttpOnly; SameSite=Lax'
        if config.secure_cookie:
            cookie += '; Secure'
        self.respond(200, b'{"ok":true}', 'application/json', cookie=cookie)


def prepare_corpus(source: Path, destination: Path):
    if destination.resolve() == source.resolve() or destination.resolve().is_relative_to(source.resolve()):
        raise ValueError('La copia efímera debe estar fuera del directorio fuente del corpus.')
    for relative in CORPUS_FILES:
        original = source / relative
        if not original.is_file():
            raise FileNotFoundError(f'Falta el recurso privado requerido: {relative}')
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        # Reemplazo atómico: permite reiniciar aunque la copia previa sea de solo lectura.
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
        try:
            shutil.copyfile(original, temporary_path)
            temporary_path.chmod(0o400)
            temporary_path.replace(target)
        finally:
            temporary_path.unlink(missing_ok=True)


def main():
    public = os.environ.get('QUIPU_PUBLIC_PRESENTATION', '0') == '1'
    config = AccessConfig(
        token='public-mode-no-session-key-required' if public else os.environ.get('QUIPU_ACCESS_TOKEN', ''),
        expires_at=expiry_timestamp(os.environ['QUIPU_ACCESS_EXPIRES_AT']),
        secure_cookie=os.environ.get('QUIPU_SECURE_COOKIES', '1') != '0',
    )
    if os.environ.get('K_SERVICE') and not config.secure_cookie:
        raise ValueError('Cloud Run requiere cookies Secure.')
    if not public and int(time.time()) >= config.expires_at:
        raise ValueError('El acceso a la demo ya venció.')
    web_dir = Path(os.environ.get('QUIPU_WEB_DIR', str(ROOT / 'app/dist')))
    if not (web_dir / 'index.html').is_file():
        raise FileNotFoundError('Falta el frontend compilado: ejecutar npm run build en app/.')
    source = Path(os.environ.get('QUIPU_CORPUS_SOURCE', str(demo.DATA)))
    data_dir = Path(os.environ.get('QUIPU_DATA_DIR', '/tmp/quipu-corpus'))
    # Copia local efímera: SQLite no depende del bloqueo o acceso aleatorio de GCS FUSE.
    if not public:
        prepare_corpus(source, data_dir)
        demo.DATA = data_dir
        demo.research.cache_clear()
    # Preparar una vez antes de aceptar concurrencia; evita cálculos duplicados en frío.
    if not public:
        demo.research()
    demo.journey()
    port = int(os.environ.get('PORT', '8080'))
    server = PrivateDemoServer(('0.0.0.0', port), config, web_dir, public_presentation=public)
    print(f'Demo {"publica de resultados derivados" if public else "privada"} preparada en puerto {port}.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
