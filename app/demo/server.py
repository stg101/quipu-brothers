"""Demo local. Lee el corpus sin modificarlo ni copiarlo a los archivos web."""
import argparse
import csv
import itertools
import json
import math
import re
import sqlite3
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
WEB = Path(__file__).resolve().parent
DATA = ROOT / 'recursos/oficiales/data'
RANGES = [(7, 10), (11, 12), (13, 13), (14, 17), (18, 18), (19, 21)]
FINDINGS = ROOT / 'recursos/equipo/hallazgos'
NOTES = ROOT / 'recursos/equipo/notas'
STORY_DOCUMENTS = {
    'SIMILARES': 'clusters-y-similares-ejecutados.md',
    'REPARTOS': 'catalogo-de-compatibilidad-con-el-modelo.md',
    'PARCIALES': 'perfiles-parciales-y-datos-danados.md',
    'COBERTURA': 'cobertura-integral-del-modelo.md',
    'SEPARADORES': 'separadores-y-pareja-final.md',
    'METODOLOGIA': 'metodologia-de-trabajo.md',
}
PROJECT_DOCUMENTS = {'BASES': ROOT / 'BASES.md', 'README': ROOT / 'README.md',
                     'GUIA': ROOT / 'AGENTS.md', 'REGISTRO': FINDINGS / 'README.md',
                     'PLANTILLA': FINDINGS / 'PLANTILLA.md'}


def finding_path(identifier):
    if identifier in PROJECT_DOCUMENTS:
        return PROJECT_DOCUMENTS[identifier]
    if identifier in STORY_DOCUMENTS:
        return NOTES / STORY_DOCUMENTS[identifier]
    if identifier == 'BOOTCAMP':
        return ROOT / 'recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md'
    if not re.fullmatch(r'H-0(?:0[1-9]|1[0-7])', identifier):
        raise FileNotFoundError('Hallazgo no disponible')
    return next(FINDINGS.glob(f'{identifier}-*/README.md'))


@lru_cache(maxsize=1)
def similarity_story():
    """Solo tablas derivadas públicas; no accede a inventarios ni JSON privados."""
    def rows(folder, name):
        with (NOTES / 'datos' / folder / name).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f))
    folder = 'clusters-y-similares'
    execution = json.loads((NOTES / 'datos' / folder / '36_ejecucion.json').read_text(encoding='utf-8'))
    return dict(
        execution=execution,
        atlas=json.loads((NOTES / 'datos' / folder / '38_atlas.json').read_text(encoding='utf-8')),
        distributions=rows(folder, '36_distribuciones.csv'),
        grid=rows(folder, '36_grid.csv'),
        robustness=rows(folder, '36_sensibilidad.csv'),
        coverage=rows('vectores-parciales', '35_cobertura.csv'),
        repartition_tests=rows('busqueda-ampliada', '32_contrastes.csv'),
        repartition_profiles=rows('busqueda-ampliada', '32_perfiles.csv'),
        simulation=rows('busqueda-ampliada', '33_simulacion.csv'),
        categories=rows(folder, '37_resumen.csv'),
        examples=[r for r in rows(folder, '37_ejemplos.csv') if int(r['rank']) <= 3],
        profiles=rows(folder, '36_perfiles.csv'),
        members=[{k: r[k] for k in ('q', 'view', 'cluster')} for r in rows(folder, '36_miembros.csv')
                 if r['view'] != 'estructura'],
        neighbors=[r for r in rows(folder, '36_vecinos.csv') if int(r['rank']) <= 5],
        blocks=[r for r in rows('busqueda-ampliada', '33_catalogo.csv')
                if r['q'] in ('QU0120', 'QU0168') and r['family'] == 'reparto'],
        sensitivity=[r for r in rows('busqueda-ampliada', '33_sensibilidad_testigos.csv')
                     if r['q'] == 'QU0184' and r['family'] == 'reparto' and float(r['balance_tolerance']) == .2],
        separators=[r for r in rows('busqueda-ampliada', '34_separadores_y_cierre.csv')
                    if r['q'] in ('QU0120', 'QU0168') and r['family'] == 'reparto' and r['origin'] == 'catalogo10'],
    )


@lru_cache(maxsize=1)
def journey():
    def rows(identifier, filename):
        path = finding_path(identifier).parent / 'datos' / filename
        with path.open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f))
    intervals = {tuple(r[k] for k in ('module', 'cohort', 'family', 'null', 'metric')): r
                 for r in rows('H-016', 'intervalos_controles_154.csv')}
    bootcamp = []
    for row in rows('H-016', 'resumen_multiplicidad_154.csv'):
        interval = intervals[tuple(row[k] for k in ('module', 'cohort', 'family', 'null', 'metric'))]
        bootcamp.append({**row, 'lower_95': interval['lower_95'], 'upper_95': interval['upper_95']})
    return dict(
        taxonomy=rows('H-002', 'taxonomia_corpus.csv'),
        artifacts=rows('H-002', 'artefactos_descartados_large.csv'),
        candidates=rows('H-003', 'sensibilidad_top5_ronda3.csv'),
        physics=rows('H-015', 'evidencia_constructiva_revalidada.csv'),
        bootcamp=bootcamp,
        physics_audit=rows('H-015', 'sensibilidad_fisica_alcance_y_u.csv'),
        color_checks=[r for r in rows('H-016', 'resumen_cruce_color_region_convergencia.csv')
                      if r['seccion'] == '1_color_dual'],
    )


def cosine(values, target):
    norm = math.sqrt(sum(v*v for v in values) * sum(v*v for v in target))
    return sum(a*b for a, b in zip(values, target)) / norm if norm else 0


def make_group(cords, key):
    known = [c['value'] for c in cords if c['value'] is not None]
    return dict(key=str(key), cords=cords, total=sum(known), known=len(known),
                missing=len(cords)-len(known))


@lru_cache(maxsize=1)
def research():
    with (DATA / 'modelo-huanuco/cords.csv').open(encoding='utf-8-sig', newline='') as f:
        original = list(csv.DictReader(f))
    cords = [dict(id=r['cord_id'], order=int(r['recorded_order']),
                  value=int(r['total_value']) if r['total_value'] else None,
                  color=r['color_pattern'], status=r['value_status'])
             for r in original if r['okr_level'] == '1']
    reference = [make_group([c for c in cords if lo <= c['order'] <= hi], i+1)
                 for i, (lo, hi) in enumerate(RANGES)]
    target = [g['total'] for g in reference]
    db = DATA / 'medium/quipus.sqlite'
    with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as connection:
        connection.row_factory = sqlite3.Row
        metadata = {r['quipu_id']: dict(r) for r in connection.execute(
            'SELECT quipu_id, alias, provenance, museum FROM quipu')}
        rows = connection.execute('''SELECT quipu_id, record_index, cord_id,
            recorded_order, total_value, color_pattern, value_status, okr_group_id
            FROM cord WHERE okr_level=1
            ORDER BY quipu_id, record_index, recorded_order, cord_id''').fetchall()
    matches = []
    for (qid, record), rs in itertools.groupby(rows, lambda r: (r['quipu_id'], r['record_index'])):
        groups = []
        for key, members in itertools.groupby(rs, lambda r: r['okr_group_id']):
            members = list(members)
            group = make_group([dict(id=r['cord_id'], order=r['recorded_order'],
                                     value=r['total_value'], color=r['color_pattern'],
                                     status=r['value_status']) for r in members], key)
            group['valid'] = key is not None and key > 0
            groups.append(group)
        best = None
        for start in range(len(groups)-5):
            window = groups[start:start+6]
            known = sum(g['known'] for g in window)
            size = sum(len(g['cords']) for g in window)
            if not all(g['valid'] and g['total'] > 0 and g['known'] > 0 for g in window):
                continue
            if known * 5 < size * 4:
                continue
            vector = [g['total'] for g in window]
            forward, reverse = cosine(vector, target), cosine(vector[::-1], target)
            score = max(forward, reverse)
            if best is None or score > best['score']:
                best = dict(score=score, groups=window if forward >= reverse else window[::-1],
                            reversed=reverse > forward, coverage=known/size)
        if best and best['score'] >= .95:
            matches.append(dict(**metadata[qid], record=record, **best))
    matches.sort(key=lambda q: (-q['score'], q['quipu_id'], q['record']))
    return dict(reference=reference, matches=matches, reference_cords=len(cords),
                source='Open Quipu Medium + modelo oficial de Huánuco · H-001',
                count=len(matches))


@lru_cache(maxsize=1)
def network_examples():
    """Cuatro ejemplos completos de H-012, cotejados con score_m2_pair del módulo17.

    Solo lee el corpus local; no exporta cuerdas al código ni repite la inferencia.
    """
    with sqlite3.connect((DATA / 'medium/quipus.sqlite').as_uri() + '?mode=ro', uri=True) as connection:
        connection.execute('PRAGMA query_only=ON')
        connection.row_factory = sqlite3.Row
        rows = connection.execute('''SELECT quipu_id, recorded_order, total_value, okr_group_id
            FROM cord WHERE quipu_id IN ('QU0502', 'QU0487', 'QU0499')
            AND record_index=1 AND okr_level=1 AND recorded_order>0
            ORDER BY quipu_id, recorded_order, cord_id''').fetchall()
    source = [r for r in rows if r['quipu_id'] == 'QU0502']
    groups = [list(g) for _, g in itertools.groupby(source, lambda r: r['okr_group_id'])]
    examples = []
    for target, cords in [('QU0487', (28,45)), ('QU0499', (7,21))]:
        for group, cord in zip((6,9), cords):
            values = [r['total_value'] for r in groups[group-1]]
            value = next(r['total_value'] for r in rows if r['quipu_id'] == target and r['recorded_order'] == cord)
            if not values or any(v is None for v in values) or value is None:
                raise ValueError('El ejemplo requiere valores completos')
            total = sum(values)
            if abs(total-value) > max(2, math.ceil(.005*total)):
                raise ValueError('La conexión no satisface el criterio publicado')
            examples.append(dict(target=target, group=group, cord=cord, values=values, total=total, value=value))
    return examples


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/api/network-examples':
            try:
                body = json.dumps(network_examples(), ensure_ascii=False).encode()
                self.respond(200, body, 'application/json; charset=utf-8')
            except (OSError, sqlite3.Error, ValueError, IndexError, StopIteration):
                self.respond(503, b'{"error":"Ejemplos no disponibles"}', 'application/json')
            return
        if path in ('/api/journey', '/api/similarity-story') or path.startswith('/api/findings/'):
            try:
                if path == '/api/similarity-story':
                    result = similarity_story()
                elif path == '/api/journey':
                    result = journey()
                else:
                    identifier = path.removeprefix('/api/findings/')
                    document = finding_path(identifier)
                    result = dict(id=identifier, path=str(document.relative_to(ROOT)),
                                  body=document.read_text(encoding='utf-8'))
                self.respond(200, json.dumps(result, ensure_ascii=False).encode(), 'application/json; charset=utf-8')
            except (OSError, StopIteration, ValueError):
                self.respond(404, b'{"error":"Evidencia no disponible"}', 'application/json')
            return
        if path == '/api/research':
            try:
                body = json.dumps(research(), ensure_ascii=False).encode()
            except (OSError, sqlite3.Error, ValueError) as exc:
                self.respond(503, json.dumps(dict(error='No se pudo leer el corpus local. '
                    'Revisa la descarga de Medium y modelo-huanuco.')).encode(), 'application/json')
                print(f'Error de datos: {exc}', flush=True)
                return
            self.respond(200, body, 'application/json; charset=utf-8')
            return
        # Vite sirve la interfaz. Este proceso expone únicamente la API local.
        self.send_error(404)

    def respond(self, status, body, mime):
        try:
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            # React puede cancelar una lectura al desmontar o recargar la vista.
            pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=5174)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'API local: http://127.0.0.1:{args.port}/api/research', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
