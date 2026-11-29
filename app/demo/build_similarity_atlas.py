"""Exporta PCoA y vecinos derivados de los vectores públicos. No lee el corpus.

Ejecutar desde la raíz: python3 app/demo/build_similarity_atlas.py
No vuelve a agrupar ni selecciona una proyección por su aspecto visual.
"""
import csv
import hashlib
import json
from pathlib import Path
import runpy

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'recursos/equipo/notas/datos/clusters-y-similares'
M = runpy.run_path(str(ROOT / 'analisis/36_clusters_y_vecinos.py'), run_name='atlas_public')


def supplementary_position(distances, training_distances, coordinates):
    """Ajuste suplementario con intercepto, usando solo anclas comparables.

    delta_j² - media_i(D_ij²) = intercepto - 2 * X_j · x.
    Con distancias completas recupera la proyección PCoA de una fila del ajuste.
    Con anclas parciales es orientativo: los modos omitidos pueden influir.
    Nunca rellena distancias ausentes ni recalcula los ejes.
    """
    valid = np.isfinite(distances)
    if valid.sum() < 3:
        raise ValueError('No hay suficientes anclas para ubicar la referencia')
    design = np.column_stack([np.ones(valid.sum()), -2 * coordinates[valid]])
    target = distances[valid]**2 - (training_distances**2).mean(axis=0)[valid]
    coefficients, _, rank, _ = np.linalg.lstsq(design, target, rcond=None)
    if rank != 3:
        raise ValueError('Las anclas no determinan una posición en dos ejes')
    residual = target - design @ coefficients
    return coefficients[1:], float(np.sqrt(np.mean(residual**2)))


def reference_vectors(features):
    """Recupera las medidas de referencia ya publicadas, no el corpus original."""
    contributions = M['read_csv'](OUT / '36_contribuciones_vecinos.csv')
    result = []
    for query, label in [('MODELO_base23', 'Huánuco · 23 servicios'), ('MODELO_csv26', 'Huánuco · registro de 26 cuerdas')]:
        values = {}
        for row in contributions:
            if row['query'] != query or row['feature'] not in features:
                continue
            value = float(row['query_scaled'])
            if row['feature'] in values and not np.isclose(values[row['feature']], value, atol=1e-12, rtol=0):
                raise ValueError('La referencia publicada contiene medidas contradictorias')
            values[row['feature']] = value
        result.append(dict(q=query, label=label, values=values))
    return result


def build():
    info = json.loads((OUT / '36_ejecucion.json').read_text())
    schema, rows, names, families, raw, fit, representatives = M['load_inputs']()
    if hashlib.sha256((M['SOURCE'] / '35_vectores_parciales.csv').read_bytes()).hexdigest() != info['source_sha256']:
        raise ValueError('Los vectores no corresponden a la corrida publicada')
    if hashlib.sha256(M['PROTOCOL'].read_bytes()).hexdigest() != info['protocol_sha256']:
        raise ValueError('El protocolo cambió respecto a la corrida publicada')
    core = [names.index(n) for n in M['CORE']]
    cohort = representatives[M['dense_cohort'](fit[representatives][:, core], M['CORE'], families)]
    members = M['read_csv'](OUT / '36_miembros.csv')
    result = dict(n=len(cohort), source_sha256=info['source_sha256'], method='PCoA de distancias completas; ejes positivos principales', views={})
    for view in ['estructura_exploratoria', 'con_construccion']:
        features = M['CORE'] + (['attachment_R_fraction', 'twist_S_fraction'] if view == 'con_construccion' else [])
        z = fit[cohort][:, [names.index(n) for n in features]]
        d, shared, shared_families = M['distances'](z, z, features, families)
        if not np.isfinite(d).all():
            raise ValueError('Hay distancias no comparables')
        center = np.eye(len(d)) - np.ones(d.shape) / len(d)
        vals, vecs = np.linalg.eigh(-.5 * center @ (d*d) @ center)
        ix = np.argsort(vals)[::-1]
        xy = vecs[:, ix[:2]] * np.sqrt(np.maximum(vals[ix[:2]], 0))
        positive = vals[vals > 0].sum()
        negative = -vals[vals < 0].sum()
        metadata = {(r['q'], r['record']): r for r in members if r['view'] == view}
        if set(metadata) != {(rows[i]['q'], rows[i]['record']) for i in cohort}:
            raise ValueError('La cohorte no coincide con los miembros publicados')
        points = []
        for j, i in enumerate(cohort):
            row = rows[i]
            meta = metadata[row['q'], row['record']]
            close = [k for k in np.argsort(d[j], kind='stable') if k != j][:3]
            points.append(dict(q=row['q'], record=int(row['record']), x=float(xy[j, 0]), y=float(xy[j, 1]),
                               cluster=int(meta['cluster']), catalog=meta['catalog'], site=meta['provenance'],
                               known=int(meta['known_features']), n_L1=int(meta['n_L1']),
                               features={name: float(z[j,k]) if np.isfinite(z[j,k]) else None for k,name in enumerate(features)},
                               nearest=[dict(q=rows[cohort[k]]['q'], distance=float(d[j,k]),
                                             shared=int(shared[j,k]), families=int(shared_families[j,k])) for k in close]))
        projection = dict(axes_positive_fraction=[float(max(vals[k],0)/positive) for k in ix[:2]],
                          two_axis_positive_fraction=float(np.maximum(vals[ix[:2]],0).sum()/positive),
                          negative_mass_fraction=float(negative/(positive+negative)))
        expected = info['projection_construction' if view == 'con_construccion' else 'projection_structure']
        if abs(projection['two_axis_positive_fraction']-expected['two_axis_positive_fraction']) > 1e-9:
            raise ValueError('La proyección no reproduce la corrida')
        references = []
        for ref in reference_vectors(features):
            vector = np.array([ref['values'].get(name, np.nan) for name in features])
            delta, count, n_families = M['distances'](vector[None, :], z, features, families, 6, 3)
            valid = np.flatnonzero(np.isfinite(delta[0]))
            position, residual = supplementary_position(delta[0], d, xy)
            nearest = sorted(valid, key=lambda j: (delta[0,j], -n_families[0,j], -count[0,j], rows[cohort[j]]['q']))[:3]
            references.append(dict(q=ref['q'], label=ref['label'], x=float(position[0]), y=float(position[1]),
                                   method='Ajuste lineal suplementario sobre ejes fijos y anclas comparables',
                                   n_comparable=len(valid), n_total=len(cohort), shared_min=int(count[0,valid].min()),
                                   shared_max=int(count[0,valid].max()), residual_rms=residual,
                                   features={name: ref['values'].get(name) for name in features},
                                   nearest=[dict(q=rows[cohort[j]]['q'], distance=float(delta[0,j]),
                                                 shared=int(count[0,j]), families=int(n_families[0,j])) for j in nearest]))
        result['views'][view] = dict(projection=projection, points=points, references=references)
    (OUT / '38_atlas.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':'), allow_nan=False)+'\n')
    print(f'Atlas reproducido: {len(cohort)} piezas ×2 vistas; solo rasgos y coordenadas derivados.')
    return result


if __name__ == '__main__':
    build()
