#!/usr/bin/env python3
"""Indicador descriptivo de dos separadores y pareja final; sin atribución semántica."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
M=runpy.run_path(str(ROOT/'analisis/32_busqueda_ampliada.py'),run_name='separators34')


def conjunction(states):
    return 'NO' if 'NO' in states else 'SI' if all(s=='SI' for s in states) else 'NE'


def boundary_gaps(record,clusters):
    result={}
    for before,after in zip(record['groups'],record['groups'][1:]):
        a=clusters.get(record['raw'][before[0]]['okr_group_id']);z=clusters.get(record['raw'][after[0]]['okr_group_id'])
        try:gap=float(z['START_POSITION'])-float(a['END_POSITION'])
        except (TypeError,ValueError,KeyError):gap=np.nan
        result[int(after[0])]=gap if np.isfinite(gap) and gap>=0 else None
    return result


def evaluate(record,witness,gaps):
    a,c,e=[witness[k] for k in ['start_index','cut_index','end_index']]
    final_start=len(record['values'])-2;pair=record['values'][-2:]
    pair_known=bool(len(pair)==2 and np.isfinite(pair).all())
    pair_eligible=pair_known and bool((pair>=10).all())
    pair_error=float(M['M']['BLOCKS']['error'](*pair)) if pair_known and pair.sum()>0 else None
    pair_state='NE' if not pair_known else 'SI' if pair_eligible and pair_error<=.10+1e-12 else 'NO'
    cut_gap=gaps.get(c);tail_gap=gaps.get(final_start)
    other_indices=[i for i in gaps if a<i<e and i not in [c,final_start]]
    others=[gaps[i] for i in other_indices if gaps[i] is not None]
    complete=bool(other_indices) and len(others)==len(other_indices)
    median=float(np.median(others)) if others else None
    hierarchy='NE'
    if complete and cut_gap is not None and tail_gap is not None:
        hierarchy='SI' if tail_gap>cut_gap+1e-9 and cut_gap>median+1e-9 else 'NO'
    aligned='SI' if e==final_start else 'NO'
    spatial=conjunction([hierarchy,aligned,pair_state])
    numeric='SI' if witness['coverage']>=.6-1e-12 else 'NO'
    return dict(gap_AB_cm=cut_gap,gap_before_final_pair_cm=tail_gap,other_gaps_known=len(others),other_gaps_expected=len(other_indices),other_gaps_median_cm=median,cut_to_median_ratio=cut_gap/median if cut_gap is not None and median is not None and median>0 else None,tail_to_cut_ratio=tail_gap/cut_gap if tail_gap is not None and cut_gap is not None and cut_gap>0 else None,hierarchy=hierarchy,final_pair_known=pair_known,final_pair_error=pair_error,final_pair_similar10=pair_state,blocks_end_at_final_pair=aligned,final_pair_disjoint=e<=final_start,spatial_and_final_pair=spatial,numeric_match=numeric,combined=conjunction([spatial,numeric]))


def run(source,output,report):
    catalog=json.loads(source.read_text());records,_,ns=M['L']['load_records']()
    for key,path in [('sha256_medium',ns['MED_DB']),('sha256_large',ns['LRG_DB'])]:
        if catalog[key]!=hashlib.sha256(path.read_bytes()).hexdigest():raise ValueError('Corpus distinto del catálogo33')
    index={(r['q'],r['record']):r for r in records}
    con=ns['connect_ro'](ns['LRG_DB']);con.execute('PRAGMA query_only=ON');cache=ns['preload_large_cache'](con)
    rows=[];cases=[dict(r,origin='catalogo10') for r in catalog['catalog']]
    primaries={(r['q'],r['record']) for r in catalog['catalog'] if r['candidate']}
    cases += [dict(r,origin='sensibilidad20') for r in catalog['sensitivity_examples'] if r['balance_tolerance']==.20 and r['coverage']>=.6 and (r['q'],r['record']) not in primaries]
    for w in cases:
        record=index[w['q'],w['record']];clusters={c['CLUSTER_ID']:c for c in cache['clusters'].get(record['q'],[])}
        rows.append(dict(q=w['q'],record=w['record'],family=w['family'],origin=w['origin'],first=w['first'],cut=w['cut'],last=w['last'],coverage=w['coverage'],**evaluate(record,w,boundary_gaps(record,clusters))))
    con.close();output.mkdir(parents=True,exist_ok=True)
    fields=['q','record','family','origin','first','cut','last','coverage','gap_AB_cm','gap_before_final_pair_cm','other_gaps_known','other_gaps_expected','other_gaps_median_cm','cut_to_median_ratio','tail_to_cut_ratio','hierarchy','final_pair_known','final_pair_error','final_pair_similar10','blocks_end_at_final_pair','final_pair_disjoint','spatial_and_final_pair','numeric_match','combined']
    M['write_csv'](output/'34_separadores_y_cierre.csv',rows,fields)
    lines=['# Separadores físicos y pareja final: indicador complementario','',
      'Codex (OpenAI), 29 de noviembre de 2026; implementación, revisión y documentación declaradas por componente. Indicador descriptivo, sin nuevo p-valor.','',
      'La referencia de Huánuco propone una jerarquía: huecos menores entre categorías, uno intermedio entre los bloques estatal y local y el mayor antes del cierre 500/500. El espaciado del modelo es didáctico; no se utiliza como medición física positiva. En piezas arqueológicas se consultan límites reales de clústeres.','',
      'Ya se habían evaluado la pareja terminal y la jerarquía de dos mayores huecos en el módulo 21, y la adyacencia numérica de bloques y pareja final en el 28. El catálogo 33 publicaba el hueco del corte y el cierre por separado. Este módulo reúne esas pistas en cada testigo, sin atribuir nombres administrativos.','',
      '## Indicadores que se muestran','',
      '- **Pareja final semejante:** últimas dos L1 conocidas, cada una ≥10 y error simétrico ≤10 %. No exige 500 ni sustituye un extremo desconocido por otro interior. Se conserva el error continuo.','- **Separadores:** hueco en el corte A/B y antes de la primera cuerda de la pareja final, medidos como START_POSITION − END_POSITION entre clústeres. Si una frontera cae dentro de un clúster, no hay medición equivalente y se marca NE. No se usa SPACING ni cero como sustituto.','- **Jerarquía relativa:** hueco de cierre > hueco A/B > mediana de los demás huecos del tramo. Se publican tamaños, cocientes y cobertura. No exige que los dos sean máximos únicos de toda la pieza. Si falta un hueco pertinente, queda NE.','- **Alineación:** el bloque B debe terminar exactamente antes de las dos últimas cuerdas. Una pareja situada más lejos es coexistencia, no esta arquitectura contigua.','- **Combinación:** reparto numérico + jerarquía + alineación + pareja semejante. Es una etiqueta descriptiva, no votos independientes ni una nueva validación estadística.','',
      'SI significa que ese testigo cumple la definición; NO, que alguna condición observada no la cumple; NE, que falta información necesaria. Un NO no refuta que otro tramo o un registro mejor conserve una estructura semejante.','',
      '## Testigos numéricos principales','',
      '| Pieza | Hueco A/B | Hueco antes del cierre | Pareja final | B pegado al cierre | Jerarquía | Combinación |','| --- | --- | --- | --- | --- | --- | --- |']
    selected=[r for r in rows if r['origin']=='catalogo10' and r['family']=='reparto' and r['numeric_match']=='SI']
    for r in selected:
        show=lambda v:'NE' if v is None else f'{v:g} cm'
        lines.append(f'| {r["q"]} | {show(r["gap_AB_cm"])} | {show(r["gap_before_final_pair_cm"])} | {r["final_pair_similar10"]} | {r["blocks_end_at_final_pair"]} | {r["hierarchy"]} | {r["combined"]} |')
    lines+=['','La tabla completa conserva también comparaciones y sensibilidad al 20 %. La combinación no aparece en los testigos principales actuales. En QU0120 el cierre numérico no es evaluable; en QU0168 la pareja final observada difiere mucho más del margen. Ninguno de los bloques seleccionados termina justo antes de la pareja final. Estas limitaciones no eliminan su parecido de reparto.','',
      'Este análisis no repite toda la búsqueda del corpus ni añade significación por buscar geometrías favorables: utiliza los testigos ya seleccionados. Para validar un nuevo detector que elija segmentos por esta combinación habría que repetir también esa elección física/numeral en los controles. El módulo 21 tenía además cobertura limitada (15/7 casos geométricos), y exigir pieza completa y máximos únicos no es lo mismo que esta inspección local.','',
      '```sh','python3 -m unittest discover -s analisis -p \'test_34_*.py\'','python3 analisis/34_separadores_y_cierre.py','```','',
      'La salida es [una tabla derivada](./datos/busqueda-ampliada/34_separadores_y_cierre.csv), sin inventarios de cuerdas. Requiere el catálogo privado 33 y el corpus oficial local, cuyo hash se verifica. [Catálogo principal](./catalogo-de-compatibilidad-con-el-modelo.md).']
    report.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(rows=len(rows),primary=[{k:r[k] for k in ['q','hierarchy','final_pair_similar10','blocks_end_at_final_pair','combined']} for r in selected]),ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=Path('/tmp/quipu-catalogo-compatibilidad/33_catalogo_privado.json'))
    parser.add_argument('--summary-dir',type=Path,default=ROOT/'recursos/equipo/notas/datos/busqueda-ampliada')
    parser.add_argument('--report',type=Path,default=ROOT/'recursos/equipo/notas/separadores-y-pareja-final.md')
    args=parser.parse_args();run(args.source,args.summary_dir,args.report)
