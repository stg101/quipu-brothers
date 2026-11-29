"""Contrato del acceso privado: sesión real, rutas cerradas y corpus solo lectura."""
import http.client
import io
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from infra import server


class AccessPrimitivesTest(unittest.TestCase):
    def setUp(self):
        self.config = server.AccessConfig('test-only-' + 'x' * 48, 20000, 3600)

    def test_session_expiry_tampering_and_rotation(self):
        token, lifetime = server.make_session(self.config, 17000)
        cookie = f'{server.COOKIE_NAME}={token}'
        self.assertEqual(lifetime, 3000)
        self.assertTrue(server.valid_session(self.config, cookie, 18000))
        self.assertFalse(server.valid_session(self.config, cookie, 20000))
        self.assertFalse(server.valid_session(self.config, cookie + 'bad', 18000))
        rotated = server.AccessConfig('test-only-' + 'y' * 48, 20000)
        self.assertFalse(server.valid_session(rotated, cookie, 18000))
        for malformed in ('', 'other=value', f'{server.COOKIE_NAME}=invalido', f'{server.COOKIE_NAME}=20000.á'):
            self.assertFalse(server.valid_session(self.config, malformed, 18000))

    def test_config_requires_strong_token_and_timezone(self):
        with self.assertRaises(ValueError):
            server.AccessConfig('short', 20000)
        with self.assertRaises(ValueError):
            server.expiry_timestamp('2026-11-30T23:59:59')
        self.assertEqual(server.expiry_timestamp('2026-11-30T23:59:59Z'), 1796083199)

    def test_static_allowlist_rejects_traversal_and_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            web = root / 'web'
            (web / 'assets').mkdir(parents=True)
            (web / 'index.html').write_text('frontend')
            (web / 'reto.html').write_text('presentacion independiente')
            (web / 'slides.html').write_text('presentacion de tres minutos')
            (web / 'recorrido.html').write_text('recorrido original')
            (web / 'metodologia.html').write_text('metodologia de desarrollo')
            (web / 'assets/app.js').write_text('javascript')
            (root / 'private.sqlite').write_text('private')
            (web / 'assets/linked').symlink_to(root / 'private.sqlite')
            for route in server.HISTORICAL_ASSETS:
                resource = web / route.lstrip('/')
                resource.parent.mkdir(parents=True, exist_ok=True)
                resource.write_bytes(b'presentation asset')
                self.assertEqual(server.static_file(web, route), resource)
            self.assertEqual(server.static_file(web, '/historia/'), web / 'historia/index.html')
            for route in ('/historia/README.md', '/historia/private.sqlite', '/historia/../private.sqlite', '/historia/fonts/../../private.sqlite'):
                self.assertIsNone(server.static_file(web, route))

            self.assertEqual(server.static_file(web, '/'), web / 'index.html')
            self.assertEqual(server.static_file(web, '/reto.html'), web / 'reto.html')
            self.assertEqual(server.static_file(web, '/slides.html'), web / 'slides.html')
            self.assertEqual(server.static_file(web, '/recorrido.html'), web / 'recorrido.html')
            self.assertEqual(server.static_file(web, '/metodologia.html'), web / 'metodologia.html')
            self.assertEqual(server.static_file(web, '/assets/app.js'), web / 'assets/app.js')
            for path in ('/recursos/oficiales/data/medium/quipus.sqlite', '/assets/../../private.sqlite',
                         '/assets/%2e%2e/%2e%2e/private.sqlite', '/assets/linked', '/assets/%5cprivate', '/assets/%00'):
                self.assertIsNone(server.static_file(web, path), path)

    def test_corpus_copy_preserves_source_and_can_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory) / 'source', Path(directory) / 'copy'
            for name in server.CORPUS_FILES:
                file = source / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(name.encode())
            server.prepare_corpus(source, target)
            server.prepare_corpus(source, target)
            for name in server.CORPUS_FILES:
                self.assertEqual((source / name).read_bytes(), (target / name).read_bytes())
                self.assertEqual((target / name).stat().st_mode & 0o222, 0)
            with self.assertRaises(ValueError):
                server.prepare_corpus(source, source)


class PrivateHTTPTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        web = Path(self.directory.name)
        (web / 'assets').mkdir()
        (web / 'index.html').write_text('<html><head></head><body>DEMO PRIVADA</body></html>')
        (web / 'reto.html').write_text('<html><head></head><body>RETO INDEPENDIENTE</body></html>')
        (web / 'slides.html').write_text('<html><head></head><body>SLIDES DE TRES MINUTOS</body></html>')
        (web / 'recorrido.html').write_text('<html><head></head><body>RECORRIDO ORIGINAL</body></html>')
        (web / 'metodologia.html').write_text('<html><head></head><body>METODOLOGIA DE DESARROLLO</body></html>')
        (web / 'assets/app.js').write_text('FRONTEND PRIVADO')
        self.config = server.AccessConfig('test-only-' + 'x' * 48, int(time.time()) + 3600)
        self.httpd = server.PrivateDemoServer(('127.0.0.1', 0), self.config, web)
        self.logs = io.StringIO()
        self.log_patch = patch('sys.stderr', self.logs)
        self.log_patch.start()
        self.worker = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.worker.start()
        self.addCleanup(self.close_server)

    def close_server(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.worker.join(timeout=3)
        self.log_patch.stop()

    def request(self, path, *, method='GET', payload=None, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.httpd.server_port, timeout=3)
        body = None if payload is None else json.dumps(payload)
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        data, response_headers = response.read(), dict(response.getheaders())
        status = response.status
        connection.close()
        return status, data, response_headers

    def login(self):
        status, _, headers = self.request('/auth/session', method='POST', payload={'token': self.config.token})
        self.assertEqual(status, 200)
        cookie = headers['Set-Cookie']
        for attribute in ('HttpOnly', 'Secure', 'SameSite=Lax', 'Path=/'):
            self.assertIn(attribute, cookie)
        return cookie.split(';', 1)[0]

    def test_anonymous_page_assets_and_api_are_protected(self):
        with patch.object(server.demo, 'research') as research:
            for path in ('/', '/reto.html', '/slides.html', '/recorrido.html', '/metodologia.html', '/assets/app.js', '/api/research', '/api/journey', '/api/similarity-story', '/api/network-examples', '/api/findings/BOOTCAMP', '/api/findings/SIMILARES', '/api/findings/METODOLOGIA'):
                status, body, headers = self.request(path)
                self.assertEqual(status, 401, path)
                self.assertNotIn(b'DEMO PRIVADA', body)
                self.assertNotIn(b'FRONTEND PRIVADO', body)
                self.assertIn('no-store', headers['Cache-Control'])
            research.assert_not_called()
        self.assertEqual(self.request('/healthz')[:2], (200, b'ok'))
        self.assertEqual(self.request('/auth/bootstrap.js')[0], 200)

    def test_session_opens_page_and_api_but_never_corpus_files(self):
        cookie = self.login()
        status, body, _ = self.request('/', headers={'Cookie': cookie})
        self.assertEqual(status, 200)
        self.assertIn(b'DEMO PRIVADA', body)
        self.assertIn(b'/auth/bootstrap.js', body)
        status, body, _ = self.request('/reto.html', headers={'Cookie': cookie})
        self.assertEqual(status, 200)
        self.assertIn(b'RETO INDEPENDIENTE', body)
        self.assertIn(b'/auth/bootstrap.js', body)
        status, body, _ = self.request('/slides.html', headers={'Cookie': cookie})
        self.assertEqual(status, 200)
        self.assertIn(b'SLIDES DE TRES MINUTOS', body)
        self.assertIn(b'/auth/bootstrap.js', body)
        for path, marker in [('/recorrido.html', b'RECORRIDO ORIGINAL'), ('/metodologia.html', b'METODOLOGIA DE DESARROLLO')]:
            status, body, _ = self.request(path, headers={'Cookie': cookie})
            self.assertEqual(status, 200)
            self.assertIn(marker, body)
            self.assertIn(b'/auth/bootstrap.js', body)
        self.assertEqual(self.request('/assets/app.js', headers={'Cookie': cookie})[0], 200)
        with patch.object(server.demo, 'research', return_value={'protected': True}):
            status, body, _ = self.request('/api/research', headers={'Cookie': cookie})
            self.assertEqual(status, 200)
            self.assertTrue(json.loads(body)['protected'])
        with patch.object(server.demo, 'similarity_story', return_value={'n_vectors': 576}):
            status, body, _ = self.request('/api/similarity-story', headers={'Cookie': cookie})
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(body)['n_vectors'], 576)
        for path in ('/recursos/oficiales/data/medium/quipus.sqlite', '/assets/%2e%2e/%2e%2e/private'):
            self.assertEqual(self.request(path, headers={'Cookie': cookie})[0], 404)

    def test_wrong_origin_token_and_query_do_not_open_session_or_leak_logs(self):
        status, _, _ = self.request('/auth/session', method='POST', payload={'token': self.config.token},
                                    headers={'Origin': 'https://otro-sitio.example'})
        self.assertEqual(status, 403)
        self.assertEqual(self.request('/auth/session', method='POST', payload={'token': 'incorrecto'})[0], 401)
        self.assertEqual(self.request('/?token=' + self.config.token)[0], 401)
        self.assertNotIn(self.config.token, self.logs.getvalue())


class PublicPresentationHTTPTest(unittest.TestCase):
    close_server = PrivateHTTPTest.close_server
    request = PrivateHTTPTest.request

    def setUp(self):
        PrivateHTTPTest.setUp(self)
        self.httpd.public_presentation = True

    def test_historical_slides_assets_open_with_the_same_csp(self):
        for route in server.HISTORICAL_ASSETS:
            path = self.httpd.web_dir / route.lstrip('/')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'local asset')
            status, body, headers = self.request(route)
            self.assertEqual(status, 200, route)
            self.assertEqual(body, b'local asset')
            self.assertIn("script-src 'self';", headers['Content-Security-Policy'])
        self.assertEqual(self.request('/historia/')[0], 200)
        self.assertEqual(self.request('/historia/README.md')[0], 404)
        self.assertEqual(self.request('/historia/quipus.sqlite')[0], 404)

    def test_public_pages_and_summaries_never_read_corpus(self):
        with patch.object(server.demo, 'research', side_effect=AssertionError('raw corpus accessed')), patch.object(server.demo, 'network_examples', side_effect=AssertionError('raw corpus accessed')):
            for path in ('/', '/reto.html', '/slides.html', '/recorrido.html', '/metodologia.html'):
                status, body, _ = self.request(path)
                self.assertEqual(status, 200)
                self.assertNotIn(b'/auth/bootstrap.js', body)
            status, body, _ = self.request('/api/research')
            self.assertEqual(status, 200)
            data = json.loads(body)
            self.assertTrue(data['summary_only'])
            self.assertEqual(data['count'], len(data['matches']))
            for group in data['reference'] + [g for q in data['matches'] for g in q['groups']]:
                self.assertEqual(group['cords'], [])
                self.assertEqual(group['cord_count'], group['known'] + group['missing'])
            status, body, _ = self.request('/api/network-examples')
            self.assertEqual(status, 200)
            for row in json.loads(body):
                self.assertEqual(row['values'], [])
                self.assertTrue(row['summary_only'])
        for path in ('/recursos/oficiales/data/medium/quipus.sqlite', '/api/unknown', '/api/findings/../../.env'):
            self.assertEqual(self.request(path)[0], 404)
        self.assertEqual(self.request('/auth/session', method='POST', payload={})[0], 404)


if __name__ == '__main__':
    unittest.main()
