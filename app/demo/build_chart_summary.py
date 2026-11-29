"""Extrae solo intervalos agregados de las corridas 20/21 para los gráficos de la demo.

No modifica ni recalcula pruebas. Verifica cada conteo contra la tabla Holm-154
publicada; nunca exporta ejemplos, inventarios ni valores por cuerda.
"""
import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FINDING = ROOT / 'recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/datos'
KEY_FIELDS = ('module', 'cohort', 'family', 'null', 'metric')


def key(module, cohort, family, null, metric):
    if metric in (None, 'sin_tolerancia'):
        metric = None
    else:
        try:
            metric = float(metric)
        except ValueError:
            pass  # Las puntuaciones geométricas tienen nombres, no tolerancias.
    return (module, cohort, family, null, metric)


def extract(local, state, published):
    if local['permutations'] != 4999 or state['B'] != 4999:
        raise ValueError('Los intervalos deben venir de las corridas homogéneas B=4999.')
    index = {}
    for module, records in [('20_local', local['results']), ('21_estatal', state['tests'])]:
        for r in records:
            is_local = module == '20_local'
            k = key(module, r['cohort'], r['pattern'] if is_local else r['family'], r['null'],
                    r['tolerance'] if is_local else r['metric'])
            if k in index:
                raise ValueError('Contraste duplicado en las fuentes.')
            index[k] = dict(
                n=int(r['n_eligible'] if is_local else r['N']),
                observed=float(r['observed']), expected=float(r['expected']),
                interval=r['null_interval_95'] if is_local else r['null_ci95'],
            )
    if len(index) != 154 or len(published) != 154:
        raise ValueError('Se esperan exactamente 154 contrastes.')
    output, seen = [], set()
    for r in published:
        k = key(*(r[f] for f in KEY_FIELDS))
        if k in seen:
            raise ValueError('Contraste duplicado en la tabla publicada.')
        seen.add(k)
        source = index[k]
        if int(r['n_eligible']) != source['n'] or any(
            not math.isclose(source[field], float(r[column]), rel_tol=0, abs_tol=1e-10)
            for field, column in [('observed', 'observed'), ('expected', 'expected_refined')]
        ):
            raise ValueError('La corrida no coincide con los conteos publicados.')
        lo, hi = map(float, source['interval'])
        if not (math.isfinite(lo) and math.isfinite(hi) and 0 <= lo <= hi <= source['n']):
            raise ValueError('Intervalo de conteos no válido.')
        output.append({**{f: r[f] for f in KEY_FIELDS}, 'lower_95': lo, 'upper_95': hi,
                       'permutations': 4999})
    if seen != set(index):
        raise ValueError('Las fuentes y la tabla publicada no cubren los mismos contrastes.')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local-json', type=Path, default=Path('/tmp/quipu-bootcamp-audit/local/20_categorias_locales_bootcamp.json'))
    parser.add_argument('--state-json', type=Path, default=Path('/tmp/quipu-bootcamp-audit/state-b4999/21_arquitectura_estatal_bootcamp.json'))
    parser.add_argument('--published-csv', type=Path, default=FINDING / 'resumen_multiplicidad_154.csv')
    parser.add_argument('--out-file', type=Path, default=FINDING / 'intervalos_controles_154.csv')
    args = parser.parse_args()
    with args.published_csv.open(newline='', encoding='utf-8') as handle:
        published = list(csv.DictReader(handle))
    rows = extract(json.loads(args.local_json.read_text()), json.loads(args.state_json.read_text()), published)
    args.out_file.parent.mkdir(parents=True, exist_ok=True)
    with args.out_file.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(f'{len(rows)} intervalos agregados verificados; sin ejemplos privados: {args.out_file}')


if __name__ == '__main__':
    main()
