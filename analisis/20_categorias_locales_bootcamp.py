#!/usr/bin/env python3
"""Auditoría local del Bootcamp: semejanza relacional ≠ identificación ocupacional.

Solo lee Medium/Large. Salidas completas y valores por ventana quedan en /tmp.
Los criterios y las dos preguntas nulas se fijan en el JSON junto al script.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path
import runpy
import sys
import time

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
sys.dont_write_bytecode = True
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL_PATH = Path(__file__).with_name('20_protocolo_categorias_locales.json')
PROTOCOL = json.loads(PROTOCOL_PATH.read_text())
TOLS = PROTOCOL['relative_spread_tolerances']
EXCLUDE = {'QU0568', 'QU0420', 'QU0377', 'QU0136', 'QU0386', 'QU0376', 'QU0112', 'QU0113', 'QU0434'}
BAD_TERMS = {'B', '', None}
COHORTS = PROTOCOL['cohorts']
WINDOW_FAMILIES = [
    ('extractores_2_1_repetido', 4), ('extractores_relacion_repetida', 4),
    ('tejedores_10_1', 2), ('productores_1_1_1_1_5', 4),
    ('productores_tres_iguales_uno_mayor', 4), ('artesanos_tres_iguales', 3),
]
WINDOW_TESTS = [dict(pattern=name, width=width, tolerance=tol) for name, width in WINDOW_FAMILIES for tol in TOLS]
WINDOW_TESTS.append(dict(pattern='tejedores_dominante_subordinado', width=2, tolerance=None))
SUB_TESTS = [dict(pattern='pastores_proxy_subsidiaria_1_6', width=1, tolerance=tol) for tol in TOLS]
SUB_TESTS.append(dict(pattern='pastores_proxy_subsidiaria_pequena', width=1, tolerance=None))


def clean_json(obj):
    if isinstance(obj, np.ndarray): return clean_json(obj.tolist())
    if isinstance(obj, np.generic): return clean_json(obj.item())
    if isinstance(obj, dict): return {k: clean_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)): return [clean_json(v) for v in obj]
    if isinstance(obj, float) and not np.isfinite(obj): return None
    return obj


def holm(values):
    order = np.argsort(values)
    adjusted = np.empty(len(values))
    previous = 0.
    for position, index in enumerate(order):
        previous = max(previous, float(values[index]) * (len(values)-position))
        adjusted[index] = min(1., previous)
    return adjusted


def template_error(windows, target):
    """Scale free; tolerance is spread of value/target, not absolute difference."""
    target = np.asarray(target, dtype=float)
    with np.errstate(divide='ignore', invalid='ignore'):
        direct = windows / target
        reverse = windows / target[::-1]
        return np.minimum(direct.max(axis=-1)/direct.min(axis=-1)-1,
                          reverse.max(axis=-1)/reverse.min(axis=-1)-1)


def error_matrices(values, starts):
    """Return per-window errors for every declared relational motif."""
    result = {}
    for width in [2, 3, 4]:
        indices = starts[width]
        if not len(indices):
            w = np.empty((len(values), 0, width))
        else:
            w = np.lib.stride_tricks.sliding_window_view(values, width, axis=1)[:, indices]
        valid = np.isfinite(w).all(axis=-1) & (w >= 10).all(axis=-1)
        with np.errstate(divide='ignore', invalid='ignore'):
            if width == 2:
                ratio = w.max(axis=-1)/w.min(axis=-1)
                result['tejedores_10_1'] = np.where(valid, np.maximum(ratio/10, 10/ratio)-1, np.inf)
                result['tejedores_dominante_subordinado'] = np.where(valid & (ratio >= 2), 0., np.inf)
            elif width == 3:
                result['artesanos_tres_iguales'] = np.where(valid, w.max(axis=-1)/w.min(axis=-1)-1, np.inf)
            else:
                result['extractores_2_1_repetido'] = np.where(valid, template_error(w, [2, 1, 2, 1]), np.inf)
                r1, r2 = w[..., 0]/w[..., 1], w[..., 2]/w[..., 3]
                oriented = ((r1 >= 1.5) & (r2 >= 1.5)) | ((r1 <= 1/1.5) & (r2 <= 1/1.5))
                error = np.maximum(r1/r2, r2/r1)-1
                result['extractores_relacion_repetida'] = np.where(valid & oriented, error, np.inf)
                result['productores_1_1_1_1_5'] = np.where(valid, template_error(w, [1, 1, 1, 1.5]), np.inf)
                direct = w[..., :3]
                reverse = w[..., 1:]
                direct_error = direct.max(axis=-1)/direct.min(axis=-1)-1
                reverse_error = reverse.max(axis=-1)/reverse.min(axis=-1)-1
                e1 = np.where(w[..., 3] >= 1.25*direct.mean(axis=-1), direct_error, np.inf)
                e2 = np.where(w[..., 0] >= 1.25*reverse.mean(axis=-1), reverse_error, np.inf)
                result['productores_tres_iguales_uno_mayor'] = np.where(valid, np.minimum(e1, e2), np.inf)
    return result


def window_hits(values, starts):
    errors = error_matrices(values, starts)
    hits = np.zeros((len(values), len(WINDOW_TESTS)), dtype=bool)
    for index, test in enumerate(WINDOW_TESTS):
        tolerance = test['tolerance'] or 0.
        hits[:, index] = np.any(errors[test['pattern']] <= tolerance+1e-12, axis=1)
    return hits


def subsidiary_hits(children, parents):
    with np.errstate(divide='ignore', invalid='ignore'):
        ratio = children/parents
        err = np.maximum(ratio/(1/6), (1/6)/ratio)-1
    valid = np.isfinite(ratio) & (children > 0) & (parents >= 10)
    hits = np.zeros((len(children), len(SUB_TESTS)), dtype=bool)
    for index, test in enumerate(SUB_TESTS):
        if test['tolerance'] is None:
            match = valid & (ratio <= .3)
        else:
            match = valid & (err <= test['tolerance']+1e-12)
        hits[:, index] = match.any(axis=1)
    return hits


def permutation_values(values, groups, count, rng, within_group):
    output = np.tile(values, (count, 1))
    index_sets = groups if within_group else [np.arange(len(values))]
    for indices in index_sets:
        indices = np.asarray(indices, int)
        indices = indices[np.isfinite(values[indices])]
        if len(indices) > 1:
            orders = np.argsort(rng.random((count, len(indices))), axis=1)
            output[:, indices] = values[indices][orders]
    return output


def prepare_record(rec, cache, ns):
    rec['l1'].sort(key=lambda c: (c['recorded_order'], c['cord_id']))
    n = len(rec['l1'])
    original = [cache['ocord'].get(c['cord_id']) for c in rec['l1']]
    missing = sum(o is None for o in original)
    bad = sum(o is not None and o['TERMINATION'] in BAD_TERMS for o in original)
    st = ns['analyze_record_full'](rec, cache)
    if n < 12: return None, 'menos_12_l1'
    if missing: return None, 'sin_enlace_large'
    if rec['quipu_id'] in EXCLUDE or st['coding_artifact_flag']: return None, 'artefacto'
    if bad/n > .25: return None, 'rotura_o_integridad_desconocida_mayor_25pct'
    archetype = ns['classify_record'](ns['detect_summation'](rec), ns['detect_color_periodicity'](rec), st)
    values = np.array([c['total_value'] if c['total_value'] is not None and o['TERMINATION'] not in BAD_TERMS else np.nan
                       for c, o in zip(rec['l1'], original)], dtype=float)
    positions = {c['cord_id']: i for i, c in enumerate(rec['l1'])}
    groups, validgroups = [], []
    for gid, members in itertools.groupby(rec['l1'], lambda c: c['okr_group_id']):
        indices = np.array([positions[c['cord_id']] for c in members], int)
        groups.append(indices)
        if gid is not None and gid > 0: validgroups.append(indices)
    starts = {}
    for width in [2, 3, 4]:
        starts[width] = np.array([int(indices[j]) for indices in validgroups for j in range(len(indices)-width+1)
                                  if np.isfinite(values[indices[j:j+width]]).all()], int)
    parents = {c['cord_id']: (c, o) for c, o in zip(rec['l1'], original)}
    child_values, parent_values, sub_notes = [], [], []
    for child in rec['l2']:
        parent_pair = parents.get(child['parent_cord_id'])
        child_raw = cache['ocord'].get(child['cord_id'])
        if parent_pair is None or child_raw is None: continue
        parent, parent_raw = parent_pair
        if parent_raw['TERMINATION'] in BAD_TERMS or child_raw['TERMINATION'] in BAD_TERMS: continue
        pv, cv = parent['total_value'], child['total_value']
        if pv is None or cv is None or pv < 10: continue
        parent_values.append(pv); child_values.append(cv)
        sub_notes.append(dict(parent_order=parent['recorded_order'], parent_value=pv, child_value=cv))
    return dict(q=rec['quipu_id'], rec=rec['record_index'], alias=rec['alias'], archetype=archetype,
                n_l1=n, bad_terminations=bad, values=values, groups=groups, starts=starts,
                parent_values=np.array(parent_values, float), child_values=np.array(child_values, float),
                subsidiary_notes=sub_notes, raw=rec), None


def synthetic_tests():
    def detected(vals, family, tol=0.):
        v = np.array(vals, float)[None, :]
        starts = {w: np.arange(max(0, len(vals)-w+1)) for w in [2,3,4]}
        hits = window_hits(v, starts)[0]
        return bool(next(hits[i] for i, t in enumerate(WINDOW_TESTS) if t['pattern']==family and t['tolerance']==tol))
    cases = 0
    for scale in [1, 3, 17]:
        for vals, family in [([120,60,120,60], 'extractores_2_1_repetido'),
                             ([400,40], 'tejedores_10_1'),
                             ([40,40,40,60], 'productores_1_1_1_1_5'),
                             ([40,40,40], 'artesanos_tres_iguales')]:
            assert detected([v*scale for v in vals], family)
            assert detected([v*scale for v in vals[::-1]], family)
            cases += 2
    assert detected([120,60,240,120], 'extractores_relacion_repetida')
    assert not detected([120,60,240,120], 'extractores_2_1_repetido')
    assert detected([40,41,39,61], 'productores_tres_iguales_uno_mayor', .1)
    assert not detected([40,41,39,61], 'productores_tres_iguales_uno_mayor', 0.)
    for vals in [[120,np.nan,120,60], [0,0,0,0], [1,1,1,1], [40,40,40,40]]:
        assert not detected(vals, 'extractores_2_1_repetido', .2)
        cases += 1
    assert not detected([40,40,40,40], 'productores_tres_iguales_uno_mayor', .2)
    assert subsidiary_hits(np.array([[40.]]), np.array([240.]))[0, 0]
    assert not subsidiary_hits(np.array([[0.]]), np.array([240.]))[0].any()
    assert 'U' not in BAD_TERMS  # U = unfinished, not unknown (official domain).
    assert not detected([40, np.nan, 40, 40], 'artesanos_tres_iguales', .2)
    values = np.array([40.,40.,40.,np.nan,10.,20.])
    groups = [np.array([0,1,2]), np.array([3,4,5])]
    perm = permutation_values(values, groups, 30, np.random.default_rng(1), True)
    assert np.isnan(perm[:, 3]).all()
    assert (perm[:, :3] == 40).all()  # Composition is preserved: not evidence against that motif.
    assert all(sorted(row[np.isfinite(row)]) == sorted(values[np.isfinite(values)]) for row in perm)
    return cases+12


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--permutations', type=int, default=PROTOCOL['permutations_default'])
    parser.add_argument('--batch-size', type=int, default=250)
    parser.add_argument('--output', type=Path, default=Path('/tmp/quipu-bootcamp-audit/local'))
    parser.add_argument('--tests-only', action='store_true')
    args = parser.parse_args()
    tests_passed = synthetic_tests()
    print(f'Controles sintéticos: {tests_passed} comprobaciones correctas', flush=True)
    if args.tests_only: return
    if args.permutations < 4999:
        raise ValueError('Esta familia de contrastes requiere >=4999 permutaciones; no escoger tolerancia después del resultado.')
    started = time.monotonic()
    ns = runpy.run_path(str(ROOT/'analisis/03_taxonomia_y_auditoria_large.py'), run_name='bootcamp20_readonly')
    medium, large = ns['connect_ro'](ns['MED_DB']), ns['connect_ro'](ns['LRG_DB'])
    medium.execute('PRAGMA query_only=ON'); large.execute('PRAGMA query_only=ON')
    domain = large.execute('SELECT TERM_CD, TERMINATION_DESCR FROM okr_termination_dc').fetchall()
    # Fail loudly if the official domain no longer defines U as unfinished.
    assert any(row['TERM_CD'] == 'U' and row['TERMINATION_DESCR'] == 'unfinished' for row in domain)
    cache = ns['preload_large_cache'](large)
    records = ns['load_medium_records'](medium)
    files, excluded = [], Counter()
    for record in records:
        item, reason = prepare_record(record, cache, ns)
        if item is None: excluded[reason] += 1
        else: files.append(item)
    medium.close(); large.close()
    b = args.permutations
    rng = np.random.default_rng(PROTOCOL['seed'])
    tests = []
    for cohort in COHORTS:
        for branch in ['agrupacion', 'orden_intragrupo']:
            for item in WINDOW_TESTS: tests.append(dict(cohort=cohort, null=branch, **item))
        for item in SUB_TESTS: tests.append(dict(cohort=cohort, null='subsidiarias', **item))
    totals = np.zeros((b+1, len(tests)), dtype=np.int32)
    eligible = np.zeros(len(tests), int)
    invariant = np.zeros(len(tests), int)
    positive_invariant = np.zeros(len(tests), int)
    examples = {i: [] for i in range(len(tests))}
    per_file = []
    for file_index, f in enumerate(files):
        sample_hits = {}
        observed = window_hits(f['values'][None, :], f['starts'])
        for branch in ['agrupacion', 'orden_intragrupo']:
            hits = np.empty((b+1, len(WINDOW_TESTS)), bool)
            hits[0] = observed[0]
            for start in range(1, b+1, args.batch_size):
                count = min(args.batch_size, b+1-start)
                vp = permutation_values(f['values'], f['groups'], count, rng, branch=='orden_intragrupo')
                hits[start:start+count] = window_hits(vp, f['starts'])
            sample_hits[branch] = hits
        subhits = np.zeros((b+1, len(SUB_TESTS)), bool)
        if len(f['child_values']):
            subhits[0] = subsidiary_hits(f['child_values'][None, :], f['parent_values'])[0]
            for start in range(1, b+1, args.batch_size):
                count = min(args.batch_size, b+1-start)
                permutations = permutation_values(f['child_values'], [], count, rng, False)
                subhits[start:start+count] = subsidiary_hits(permutations, f['parent_values'])
        sample_hits['subsidiarias'] = subhits
        cohorts = ['integras_conservadoras'] + (['protocolo_multibloque'] if f['archetype']=='protocolo_multibloque' else [])
        for ti, test in enumerate(tests):
            if test['cohort'] not in cohorts: continue
            base = SUB_TESTS if test['null']=='subsidiarias' else WINDOW_TESTS
            mi = next(i for i, definition in enumerate(base) if definition['pattern']==test['pattern'] and definition['tolerance']==test['tolerance'])
            is_eligible = len(f['child_values'])>0 if test['null']=='subsidiarias' else len(f['starts'][test['width']])>0
            if not is_eligible: continue
            vector = sample_hits[test['null']][:, mi]
            totals[:, ti] += vector
            eligible[ti] += 1
            fixed = bool(np.all(vector==vector[0]))
            invariant[ti] += fixed
            positive_invariant[ti] += fixed and bool(vector[0])
            if vector[0]: examples[ti].append(dict(q=f['q'],rec=f['rec'],alias=f['alias'],archetype=f['archetype']))
        per_file.append(dict(q=f['q'], rec=f['rec'], alias=f['alias'], archetype=f['archetype'], n_l1=f['n_l1'],
                             intact_known=int(np.isfinite(f['values']).sum()), bad_terminations=f['bad_terminations'],
                             motifs={definition['pattern']+'@'+str(definition['tolerance']):bool(observed[0,i]) for i,definition in enumerate(WINDOW_TESTS)},
                             subsidiaries=f['subsidiary_notes']))
        # Descriptive exemplars only; kept in the private output, never in source.
        errors = error_matrices(f['values'][None, :], f['starts'])
        observed_windows = {}
        for definition in WINDOW_TESTS:
            pattern, tolerance, width = definition['pattern'], definition['tolerance'], definition['width']
            locations = np.flatnonzero(errors[pattern][0] <= (tolerance or 0.)+1e-12)
            if not len(locations): continue
            observed_windows[pattern+'@'+str(tolerance)] = [
                dict(orders=[f['raw']['l1'][int(start)+j]['recorded_order'] for j in range(width)],
                     group=f['raw']['l1'][int(start)]['okr_group_id'],
                     whole_group=any(len(group)==width and int(group[0])==int(start) for group in f['groups']),
                     values=f['values'][int(start):int(start)+width].tolist())
                for start in f['starts'][width][locations[:3]]
            ]
        per_file[-1]['observed_windows'] = observed_windows
        if (file_index+1)%25==0: print(f'Fichas {file_index+1}/{len(files)} · {time.monotonic()-started:.1f}s',flush=True)
    pvalues = (1+(totals[1:]>=totals[0]).sum(axis=0))/(b+1)
    corrected = holm(pvalues)
    summary = []
    for i, test in enumerate(tests):
        summary.append(dict(**test, n_eligible=int(eligible[i]), observed=int(totals[0,i]), expected=float(totals[1:,i].mean()),
                            null_interval_95=np.quantile(totals[1:,i],[.025,.975]).tolist(), p_raw=float(pvalues[i]), p_holm_all=float(corrected[i]),
                            invariant_files=int(invariant[i]), matched_invariant_files=int(positive_invariant[i]),
                            null_entirely_invariant=bool(np.all(totals[:,i]==totals[0,i])), examples=examples[i]))
    output = dict(protocol=PROTOCOL, protocol_sha256=hashlib.sha256(PROTOCOL_PATH.read_bytes()).hexdigest(),
                  source_sha256=hashlib.sha256((ROOT/PROTOCOL['reference']).read_bytes()).hexdigest(),
                  medium_sha256=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),
                  large_sha256=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest(),
                  permutations=b, seed=PROTOCOL['seed'], synthetic_checks=tests_passed,
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  loader_sha256=hashlib.sha256((ROOT/'analisis/03_taxonomia_y_auditoria_large.py').read_bytes()).hexdigest(),
                  n_files=len(files), n_protocols=sum(f['archetype']=='protocolo_multibloque' for f in files), exclusions=dict(excluded),
                  comparison_count=len(tests), elapsed_seconds=time.monotonic()-started, results=summary, inventory=per_file,
                  non_identifiable=['Cazadores: cuerda única sin firma relacional distintiva.',
                                    'Pastores: cuerda única tampoco identifica ocupación; se prueban solo proxies de subsidiaria.',
                                    'Ninguna coincidencia individual se presenta como ocupación identificada ni como significación por pieza.'])
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/'20_categorias_locales_bootcamp.json').write_text(json.dumps(clean_json(output),ensure_ascii=False,indent=2,allow_nan=False))
    keys = [key for key in summary[0] if key!='examples']
    with (args.output/'20_resumen_categorias.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=keys);writer.writeheader();writer.writerows([{key:row[key] for key in keys} for row in summary])
    lines=['# Auditoría de categorías locales del Bootcamp','',f'{len(files)} fichas íntegras conservadoras; {output["n_protocols"]} protocolos. {b} permutaciones, semilla {PROTOCOL["seed"]}, {len(tests)} contrastes corregidos conjuntamente por Holm. Tiempo {output["elapsed_seconds"]:.1f}s.',
           '', 'Las tolerancias son 0, 5, 10 y 20 % de dispersión relativa. Todas se muestran; ninguna se elige después de observar los resultados.',
           '', '**Agrupación y orden son preguntas distintas.** Una permutación intragrupo conserva por construcción una pareja 10:1 si el grupo solo tiene dos cuerdas, o un triple uniforme si tiene tres. Ese control no puede refutar su composición. Se informa como invariante, no como ausencia de patrón.',
           '', '| Cohorte | Patrón | Tol. | Nulo | N | Obs. | Esp. | p | Holm conjunto | Invariantes con match |','|---|---|---:|---|---:|---:|---:|---:|---:|---:|']
    for row in summary:
        lines.append(f'| {row["cohort"]} | {row["pattern"]} | {row["tolerance"]} | {row["null"]} | {row["n_eligible"]} | {row["observed"]} | {row["expected"]:.3f} | {row["p_raw"]:.5f} | {row["p_holm_all"]:.5f} | {row["matched_invariant_files"]} |')
    lines += ['', '## Alcance', '', '- Las ventanas se buscan dentro de grupos físicos registrados, no como valores aislados ni saltando huecos.',
              '- Pastores y cazadores no tienen por sí solos una firma ocupacional identificable. El proxy padre–hija no prueba ajuste estacional.',
              '- Los dos nulos mantienen el multiconjunto exacto por ficha; uno además lo mantiene por grupo. No se exige que una hipótesis composicional sobreviva ambos.',
              '- Los ejemplos por ficha del JSON son candidatos descriptivos, no hallazgos individuales corregidos. Una ventana puede ocupar parte de un grupo más largo: no equivale necesariamente a una categoría completa.',
              '- La corrección cubre los 110 contrastes de este protocolo, no toda la selección histórica de hipótesis ni una validación fuera de muestra.',
              '- El documento describe una subsidiaria pastoral de 40 sobre 240, pero esa hija no está en el CSV oficial de #13; no se modifica ni se rellena el modelo.',
              '', '## Reproducción', '', '```sh', 'python3 analisis/20_categorias_locales_bootcamp.py', '```']
    (args.output/'20_categorias_locales_bootcamp.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(dict(n_files=len(files), n_protocols=output['n_protocols'], tests=len(tests), significant_holm=sum(r['p_holm_all']<=.05 for r in summary),elapsed_seconds=output['elapsed_seconds'],output=str(args.output)),ensure_ascii=False),flush=True)
    for row in summary:
        if row['p_holm_all']<=.05:
            print('SIGNAL',json.dumps({key:row[key] for key in ['cohort','pattern','tolerance','null','observed','expected','p_raw','p_holm_all']},ensure_ascii=False),flush=True)


if __name__=='__main__': main()
