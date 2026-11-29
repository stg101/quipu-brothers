#!/usr/bin/env python3
"""Audita las representaciones de Huánuco sin corregir ni redistribuir el corpus.

Las afirmaciones de la exposición son hipótesis de referencia, no etiquetas
arqueológicas. Las sumas comprobadas se mantienen separadas del total ideal.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OFFICIAL = ROOT / 'recursos/oficiales'
CATEGORIES = [
    ('extractores', 7, 10), ('tejedores', 11, 12), ('pastores', 13, 13),
    ('productores', 14, 17), ('cazadores', 18, 18), ('artesanos', 19, 21),
]
LEGACY_RANGES = [(7, 10), (11, 12), (13, 13), (14, 16), (17, 17), (18, 21)]


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def profile(rows, ranges):
    by_order = {int(row['recorded_order']): row for row in rows if int(row['okr_level']) == 1}
    result = []
    for first, last in ranges:
        members = [by_order.get(i) for i in range(first, last+1)]
        if any(row is None or not row['total_value'] for row in members):
            raise ValueError(f'Categoría {first}–{last}: falta una cuerda o un valor; no se imputa cero')
        result.append(sum(int(row['total_value']) for row in members))
    return result


def correlation(left, right):
    def ranks(values):
        # En las referencias de esta auditoría no hay empates.
        if len(set(values)) != len(values):
            raise ValueError('Esta comparación de referencias requiere rangos sin empates')
        ordered = sorted(values)
        return [ordered.index(value)+1 for value in values]
    x, y = ranks(left), ranks(right)
    xm, ym = sum(x)/len(x), sum(y)/len(y)
    return sum((a-xm)*(b-ym) for a,b in zip(x,y)) / math.sqrt(
        sum((a-xm)**2 for a in x) * sum((b-ym)**2 for b in y))


def audit(root=ROOT):
    official = root / 'recursos/oficiales'
    files = {
        'detalle': official / 'Algoritmo.Bootcamp/Algoritmo Detalle.md',
        'diapositivas_transcritas': official / 'Algoritmo.Bootcamp/Algoritmo.Bootcamp.md',
        'cords': official / 'data/modelo-huanuco/cords.csv',
        'spacing': official / 'data/modelo-huanuco/model_group_spacing.csv',
        'termination_dictionary': official / 'data/large/csv/okr_termination_dc.csv',
    }
    rows = read_csv(files['cords'])
    main = [r for r in rows if int(r['okr_level']) == 1]
    sub = [r for r in rows if int(r['okr_level']) > 1]
    by_order = {int(r['recorded_order']): r for r in main}
    categories = []
    for name, first, last in CATEGORIES:
        members = [by_order[i] for i in range(first, last+1)]
        parents = {row['cord_id'] for row in members}
        daughters = [r for r in sub if r['parent_cord_id'] in parents]
        categories.append(dict(category=name, orders=[first,last], n_cords=len(members),
            sum=profile(rows, [(first,last)])[0],
            n_subsidiaries_in_csv=len(daughters),
            interpretability='Patrón compatible; no etiqueta ocupacional identificada en el corpus'))
    canonical = [row['sum'] for row in categories]
    legacy = profile(rows, LEGACY_RANGES)
    state = profile(rows, [(1,2),(3,4),(5,6)])
    reserve = profile(rows, [(25,25),(26,26)])
    additions = profile(rows, [(22,24)])[0]
    state_total, local_total, reserve_total = sum(state), sum(canonical), sum(reserve)
    literal_base = state_total + local_total + reserve_total
    actual_main = sum(int(r['total_value']) for r in main)
    actual_sub = sum(int(r['total_value']) for r in sub)
    spacing = read_csv(files['spacing'])
    termination_dictionary = {r['TERM_CD']:dict(description=r['TERMINATION_DESCR'], notes=r['NOTES'])
                              for r in read_csv(files['termination_dictionary'])}
    if termination_dictionary.get('U', {}).get('description') != 'unfinished':
        raise ValueError('Revisar dominio U antes de interpretar integridad; el diccionario cambió')
    return {
        'sources': {key:dict(path=str(path.relative_to(root)), sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for key,path in files.items()},
        'model_identity': 'Reconstrucción didáctica de una exposición sobre la visita de 1549; no quipu arqueológico de control independiente',
        'termination_dictionary': termination_dictionary,
        'U_is_unknown_or_broken': False,
        'categories': categories,
        'canonical_local_profile': canonical,
        'legacy_script14_profile': legacy,
        'legacy_local_ranges': LEGACY_RANGES,
        'canonical_self_rank_correlation': correlation(canonical, canonical),
        'legacy_vs_canonical_rank_correlation': correlation(canonical, legacy),
        'state_pair_subtotals': state,
        'state_total': state_total,
        'local_total': local_total,
        'reserve_pair': reserve,
        'literal_23_service_base_total': literal_base,
        'ideal_total_declared_in_exposition': 4000,
        'ideal_minus_literal_base': 4000-literal_base,
        'added_L1_orders': [22,23,24],
        'added_L1_total': additions,
        'n_L1_csv': len(main), 'sum_L1_csv': actual_main,
        'n_subsidiaries_csv': len(sub), 'sum_subsidiaries_csv': actual_sub,
        'arithmetic_sum_L1_plus_subsidiaries_not_validated_as_census': actual_main+actual_sub,
        'closure_check_csv_equals_literal_base_plus_added_L1': actual_main==literal_base+additions,
        'n_physical_model_spacing_groups': len(spacing),
        'spacing_sources': sorted(set(r['spacing_source'] for r in spacing)),
        'physically_measured_model_spacing_groups': sum(r['spacing_source'] not in ['illustrative','not_applicable',''] for r in spacing),
        'limitations': [
            'El ideal 1500+1500+1000=4000 no coincide con la suma literal 1500+1380+1000=3880. No se añaden los 120 faltantes para hacer cerrar el modelo.',
            'El CSV completo y el modelo depurado son representaciones distintas; no se debe exigir al CSV que totalice 4000 ni elevar 3880 a 4000 por imputación.',
            'La suma de subsidiarias no puede agregarse al total como si fueran personas adicionales sin justificar su significado.',
            'Pastores y cazadores contienen una sola cuerda en el tramo canónico: un valor aislado no identifica una ocupación.',
            'El detalle interpreta variantes de pastores y sal como subsidiarias; el CSV no registra hijas en esas categorías. No se fabrica esa evidencia.',
            'La reserva de 1000 es una hipótesis del modelo de planificación. Su ausencia no descarta el género de ejecución local que la propia exposición distingue.',
            'El 98% de ejecución mencionado en la exposición no es una etiqueta observada en el corpus. Un índice de números redondos o Benford no valida ese porcentaje histórico ni identifica por sí solo planificación/ejecución.',
            'Los diez pasos constructivos se mencionan, pero este documento no enumera diez reglas computacionales completas; no se puede afirmar haber validado íntegramente el algoritmo.',
            'El espaciado del modelo es ilustrativo: no es evidencia métrica ni un control físico positivo.',
            'En el diccionario oficial, U significa unfinished, explícitamente no roto ni cortado. No debe imputarse como terminación desconocida; excluirlo es una restricción de acabado, no una corrección automática de integridad.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, default=Path('/tmp/quipu-bootcamp-audit/reference'))
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    result = audit()
    output = args.out_dir / '22_auditoria_referencia_bootcamp.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({key:result[key] for key in [
        'canonical_local_profile','legacy_script14_profile','legacy_vs_canonical_rank_correlation',
        'state_total','local_total','literal_23_service_base_total','ideal_minus_literal_base',
        'sum_L1_csv','sum_subsidiaries_csv','physically_measured_model_spacing_groups',
    ]}, ensure_ascii=False, indent=2))
    print(f'Reporte: {output}')


if __name__ == '__main__':
    main()
