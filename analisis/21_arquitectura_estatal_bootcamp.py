#!/usr/bin/env python3
"""Auditoría Bootcamp: pares estatales, reserva y jerarquía espacial (solo lectura).

Protocolo fijado en 21_protocolo_arquitectura_estatal.json. Las salidas completas
contienen tramos privados y se escriben únicamente en /tmp por defecto.
"""
from __future__ import annotations
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import argparse
import hashlib
import itertools
import json
import math
import runpy
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = Path(__file__).with_name('21_protocolo_arquitectura_estatal.json')
EXCLUDE = {'QU0568','QU0420','QU0377','QU0136','QU0386','QU0376','QU0112','QU0113','QU0434'}
TOLERANCES = [0., .05, .10, .20]
KNOWN_TERMINATIONS = {'B','C','R','K','D','U','TT'}


def usable_termination(code):
    return code in KNOWN_TERMINATIONS and code != 'B'
SEED = 2026112821


def symmetric_error(a, b):
    denominator = np.abs(a) + np.abs(b)
    return np.divide(2*np.abs(a-b), denominator, out=np.full(np.broadcast_shapes(np.shape(a),np.shape(b)), np.inf), where=denominator > 0)


def state_hits(values):
    """N réplicas -> N×4 booleanos; toda selección se repite en cada réplica."""
    if values.shape[1] < 6:
        return np.zeros((len(values), len(TOLERANCES)), bool)
    windows = np.lib.stride_tricks.sliding_window_view(values, 6, axis=1)
    a = windows[:, :, 0::2]
    b = windows[:, :, 1::2]
    means = (a+b)/2
    valid = np.isfinite(windows).all(axis=2) & (windows >= 10).all(axis=2)
    # Tres magnitudes distintas: no confundir una corrida plana con tres pares.
    errors = np.stack([symmetric_error(means[:,:,0], means[:,:,1]),
                       symmetric_error(means[:,:,0], means[:,:,2]),
                       symmetric_error(means[:,:,1], means[:,:,2])], axis=2)
    valid &= (errors >= .10-1e-12).all(axis=2)
    maximum = symmetric_error(a, b).max(axis=2)
    return np.stack([(valid & (maximum <= t+1e-12)).any(axis=1) for t in TOLERANCES], axis=1)


def reserve_hits(values):
    if values.shape[1] < 2:
        return np.zeros((len(values), len(TOLERANCES)), bool)
    pairs = np.stack([values[:,:2], values[:,-2:]], axis=1)
    valid = np.isfinite(pairs).all(axis=2) & (pairs >= 10).all(axis=2)
    errors = symmetric_error(pairs[:,:,0], pairs[:,:,1])
    return np.stack([(valid & (errors <= t+1e-12)).any(axis=1) for t in TOLERANCES], axis=1)


def unique_top(gaps, count):
    if len(gaps) < count or not np.isfinite(gaps).all():
        return None
    order = np.argsort(-np.asarray(gaps, float), kind='stable')
    for k in range(count):
        if gaps[order[k]] <= 0:
            return None
        if k+1 < len(order) and abs(gaps[order[k]]-gaps[order[k+1]]) <= 1e-9:
            return None
    return order[:count]


def geometry_layout(gaps):
    top = unique_top(gaps, 1)
    if top is None:
        return dict(balance=None, hierarchy=None)
    first = int(top[0])+1
    top2 = unique_top(gaps, 2)
    layout = dict(balance=first, hierarchy=None)
    if top2 is not None:
        second = int(top2[1])+1
        # Índices de hojas [inicio, fin), sin mirar los valores numéricos.
        if second < first:
            layout['hierarchy'] = [(0,second),(second,first),(first,len(gaps)+1)]
        else:
            layout['hierarchy'] = [(first,second),(second,len(gaps)+1),(0,first)]
    return layout


def geometry_scores(group_values, layout):
    """Puntuaciones escala-invariantes; no ajustar geometría a las cantidades."""
    output = np.full((len(group_values),3), np.nan)
    if layout['balance'] is None:
        return output
    split = layout['balance']
    left, right = group_values[:,:split].sum(axis=1), group_values[:,split:].sum(axis=1)
    good = (left>0)&(right>0)&np.isfinite(left)&np.isfinite(right)
    output[:,0] = 0.
    output[good,0] = np.exp(-np.abs(np.log(left[good]/right[good])))
    if layout['hierarchy'] is not None:
        amounts = [group_values[:,a:b].sum(axis=1) for a,b in layout['hierarchy']]
        a,b,r = amounts
        good = (a>0)&(b>0)&(r>0)&np.isfinite(a)&np.isfinite(b)&np.isfinite(r)
        output[:,1:] = 0.
        output[good,1] = np.exp(-np.abs(np.log(a[good]/b[good])))
        output[good,2] = output[good,1]*np.exp(-np.abs(np.log(3*r[good]/(a[good]+b[good]))))
    return output


def null_values(values, groups, mode, b, rng):
    output = np.tile(values, (b+1,1))
    if mode == 'valores_ficha':
        blocks = [np.flatnonzero(np.isfinite(values))]
    elif mode == 'valores_intragrupo':
        blocks = [np.asarray(g, int)[np.isfinite(values[g])] for g in groups]
    elif mode == 'grupos_compatibles':
        buckets = defaultdict(list)
        for g in groups:
            buckets[(len(g),tuple(np.isfinite(values[g]).tolist()))].append(g)
        for compatible in buckets.values():
            if len(compatible) <= 1:
                continue
            g = np.asarray(compatible, int)
            permutations = np.argsort(rng.random((b,len(g))),axis=1)
            output[1:,g.ravel()] = values[g[permutations]].reshape(b,-1)
        return output
    else:
        raise ValueError(mode)
    for positions in blocks:
        if len(positions) > 1:
            permutation = np.argsort(rng.random((b,len(positions))),axis=1)
            output[1:,positions] = values[positions[permutation]]
    return output


def holm(pvalues):
    order = np.argsort(pvalues)
    out = np.empty(len(pvalues),float)
    previous = 0.
    for i,index in enumerate(order):
        previous = max(previous,min(1.,(len(pvalues)-i)*pvalues[index]))
        out[index] = previous
    return out


def numeric(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (ValueError,TypeError):
        return None


def load_records():
    ns = runpy.run_path(str(ROOT/'analisis/03_taxonomia_y_auditoria_large.py'),run_name='state_bootcamp_readonly')
    med, large = ns['connect_ro'](ns['MED_DB']), ns['connect_ro'](ns['LRG_DB'])
    med.execute('PRAGMA query_only=ON'); large.execute('PRAGMA query_only=ON')
    cache = ns['preload_large_cache'](large)
    records = ns['load_medium_records'](med)
    exclusions = Counter(); output=[]
    for rec in records:
        rec['l1'].sort(key=lambda cord:(cord['recorded_order'],cord['cord_id']))
        n=len(rec['l1']); physical=[cache['ocord'].get(c['cord_id']) for c in rec['l1']]
        missing=sum(c is None for c in physical)
        bad=sum(c is not None and not usable_termination(c['TERMINATION']) for c in physical)
        st=ns['analyze_record_full'](rec,cache)
        reason = ('short' if n<12 else 'artifact' if rec['quipu_id'] in EXCLUDE or st['coding_artifact_flag'] else 'unlinked' if missing else 'integrity_B_unknown' if bad/n>.25 else None)
        if reason:
            exclusions[reason]+=1; continue
        arch=ns['classify_record'](ns['detect_summation'](rec),ns['detect_color_periodicity'](rec),st)
        values=np.asarray([c['total_value'] if c['total_value'] is not None and p is not None and usable_termination(p['TERMINATION']) else np.nan for c,p in zip(rec['l1'],physical)],float)
        cord_index={c['cord_id']:i for i,c in enumerate(rec['l1'])}
        rawgroups=[list(group) for _,group in itertools.groupby(rec['l1'],lambda c:c['okr_group_id'])]
        groups=[[cord_index[c['cord_id']] for c in group] for group in rawgroups]
        # Los ID inválidos no se permutan juntos como un grupo real.
        valid_groups=[g for g,raw in zip(groups,rawgroups) if raw[0]['okr_group_id'] is not None and raw[0]['okr_group_id']>0]
        clusters={c['CLUSTER_ID']:c for c in cache['clusters'].get(rec['quipu_id'],[])}
        geometry_reason = None; gaps=[]
        if len(rawgroups)<3:
            geometry_reason='less_than_three_groups'
        elif len(valid_groups)!=len(groups):
            geometry_reason='invalid_group_id'
        elif not np.isfinite(values).all():
            geometry_reason='incomplete_or_damaged_values'
        else:
            for before,after in zip(rawgroups,rawgroups[1:]):
                a=clusters.get(before[0]['okr_group_id']);z=clusters.get(after[0]['okr_group_id'])
                start=numeric(z['START_POSITION']) if z else None
                end=numeric(a['END_POSITION']) if a else None
                if start is None or end is None or start-end<0:
                    geometry_reason='missing_or_negative_real_boundary';break
                gaps.append(start-end)
        layout=geometry_layout(gaps) if geometry_reason is None else dict(balance=None,hierarchy=None)
        output.append(dict(q=rec['quipu_id'],record=rec['record_index'],alias=rec['alias'],provenance=rec['provenance'],arch=arch,n=n,values=values,groups=groups,valid_groups=valid_groups,raw=rec['l1'],bad=bad,
                           geometry_reason=geometry_reason,gaps=gaps,layout=layout))
    med.close(); large.close()
    return output,dict(exclusions),ns


def serialize(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,Path):return str(value)
    raise TypeError(type(value).__name__)


def run(b=None, output_dir=Path('/tmp/quipu-bootcamp-audit/state')):
    began=time.monotonic(); protocol=json.loads(PROTOCOL.read_text())
    protocol_b=int(protocol['permutations'])
    b=protocol_b if b is None else int(b)
    if b < protocol_b:
        raise ValueError('No reducir las permutaciones por debajo del protocolo congelado')
    mc_refinement=(b != protocol_b)
    output_dir.mkdir(parents=True,exist_ok=True)
    records,exclusions,ns=load_records(); rng=np.random.default_rng(SEED)
    totals={}; availability=Counter(); examples=[]
    def aggregate(cohort,family,null,metric,stats,eligible):
        if not eligible:return
        stats=np.asarray(stats,float)
        key=(cohort,family,null,metric)
        if key not in totals:totals[key]=dict(values=np.zeros(b+1),n=0,invariant_files=0)
        entry=totals[key]; entry['values']+=stats;entry['n']+=1
        entry['invariant_files']+=int(np.all(np.abs(stats[1:]-stats[0])<=1e-12))
    for index,record in enumerate(records):
        groups=record['groups'];values=record['values']
        cohorts=['todas_limpias']+(['protocolo_multibloque'] if record['arch']=='protocolo_multibloque' else [])
        observed_state=state_hits(values[None,:])[0];observed_reserve=reserve_hits(values[None,:])[0]
        possible_state=any(np.isfinite(values[i:i+6]).all() for i in range(len(values)-5))
        possible_reserve=any(np.isfinite(pair).all() for pair in [values[:2],values[-2:]])
        for cohort in cohorts:
            availability[(cohort,'fichas_limpias')]+=1
            availability[(cohort,'motivo_estatal_evaluable')]+=possible_state
            availability[(cohort,'reserva_evaluable')]+=possible_reserve
            availability[(cohort,'geometria_'+str(record['geometry_reason'] or 'limpia'))]+=1
            if record['geometry_reason'] is None:
                availability[(cohort,'mayor_hueco_unico')]+=record['layout']['balance'] is not None
                availability[(cohort,'dos_huecos_mayores_unicos')]+=record['layout']['hierarchy'] is not None
        details={}
        for tolerance in TOLERANCES:
            windows=[]
            for start in range(len(values)-5):
                window=values[start:start+6]
                if state_hits(window[None,:])[0,TOLERANCES.index(tolerance)]:
                    windows.append(dict(orders=[cord['recorded_order'] for cord in record['raw'][start:start+6]],values=window.tolist()))
            if windows:details[str(tolerance)]=windows
        reserve_details=[]
        for label,positions in [('inicio',[0,1]),('final',[len(values)-2,len(values)-1])]:
            pair=values[positions]
            if np.isfinite(pair).all() and (pair>=10).all():
                reserve_details.append(dict(end=label,orders=[record['raw'][i]['recorded_order'] for i in positions],values=pair.tolist(),relative_error=float(symmetric_error(*pair))))
        examples.append(dict(q=record['q'],record=record['record'],alias=record['alias'],provenance=record['provenance'],archetype=record['arch'],n_l1=record['n'],state_matches=dict(zip(map(str,TOLERANCES),observed_state.tolist())),reserve_matches=dict(zip(map(str,TOLERANCES),observed_reserve.tolist())),state_windows=details,reserve_endpoints=reserve_details,geometry_reason=record['geometry_reason'],gaps=record['gaps'],layout=record['layout']))
        for mode in ['valores_ficha','valores_intragrupo']:
            V=null_values(values,record['valid_groups'],mode,b,rng)
            assert np.array_equal(np.isfinite(V),np.broadcast_to(np.isfinite(values),V.shape))
            state,reserve=state_hits(V),reserve_hits(V)
            for cohort in cohorts:
                for j,tol in enumerate(TOLERANCES):
                    # La máscara evaluable depende solo de posiciones intactas, no del resultado.
                    aggregate(cohort,'tres_pares_estatales',mode,str(tol),state[:,j],possible_state)
                    aggregate(cohort,'reserva_pareada_terminal',mode,str(tol),reserve[:,j],possible_reserve)
        if record['geometry_reason'] is None and record['layout']['balance'] is not None:
            for mode in ['valores_ficha','grupos_compatibles']:
                V=null_values(values,groups,mode,b,rng)
                G=np.stack([V[:,g].sum(axis=1) for g in groups],axis=1)
                stats=geometry_scores(G,record['layout'])
                if mode=='valores_ficha':
                    examples[-1]['geometry_scores']=dict(zip(['balance_mayor_hueco','balance_dos_ramas','proporcion_3_3_2'],[None if not np.isfinite(x) else float(x) for x in stats[0]]))
                    if record['layout']['hierarchy'] is not None:
                        examples[-1]['leaf_group_sums']=[float(G[0,a:z].sum()) for a,z in record['layout']['hierarchy']]
                for cohort in cohorts:
                    for j,name in enumerate(['balance_mayor_hueco','balance_dos_ramas','proporcion_3_3_2']):
                        # Puntuación geométrica evaluable solo si las tres sumas son positivas.
                        eligible=np.isfinite(stats[:,j]).all()
                        aggregate(cohort,'jerarquia_espacial',mode,name,np.nan_to_num(stats[:,j]),eligible)
        if (index+1)%50==0:print(f'Procesadas {index+1}/{len(records)}',flush=True)
    results=[]
    for (cohort,family,null,metric),entry in totals.items():
        stats=entry['values'];obs=stats[0];p=(1+int(np.sum(stats[1:]>=obs-1e-12)))/(b+1)
        constant=bool(np.all(np.abs(stats[1:]-obs)<=1e-12))
        results.append(dict(cohort=cohort,family=family,null=null,metric=metric,N=entry['n'],observed=float(obs),expected=float(stats[1:].mean()),null_ci95=np.quantile(stats[1:],[.025,.975]).tolist(),p=p,invariant_files=entry['invariant_files'],null_invariant=constant,null_role='orden_interior_no_composicion' if null=='valores_intragrupo' else 'asociacion_espacial_no_composicion' if null=='grupos_compatibles' else 'organizacion_numerica',status='control_sin_variacion_en_replicas' if constant else 'evaluado'))
    adjusted=holm([row['p'] for row in results])
    for row,p in zip(results,adjusted):row['p_holm_all_tests']=float(p)
    model=ns['load_huanuco']();model_values=np.asarray([c['total_value'] for c in model['l1']],float)
    reference_check=dict(state_first_six=state_hits(model_values[:6][None,:])[0].tolist(),reserve_last_pair=reserve_hits(model_values[-2:][None,:])[0].tolist(),spacing_is_illustrative=True)
    assert all(reference_check['state_first_six']) and all(reference_check['reserve_last_pair'])
    hash_paths=[ns['MED_DB'],ns['LRG_DB'],ns['HUANUCO_CORDS'],ns['HUANUCO_SPACING'],PROTOCOL,Path(__file__).resolve(),ROOT/'analisis/03_taxonomia_y_auditoria_large.py',ROOT/'recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md']
    output=dict(reference_check=reference_check,protocol=protocol,protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),B=b,protocol_B=protocol_b,monte_carlo_refinement=mc_refinement,seed=SEED,elapsed_seconds=time.monotonic()-began,clean_records=len(records),exclusions=exclusions,coverage=[dict(cohort=c,measure=m,N=n) for (c,m),n in availability.items()],tests=results,examples=examples,hashes={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in hash_paths},interpretation=['Los p globales no identifican semántica estatal o reserva militar.','Los controles invariantes no refutan composición; cambian la pregunta hacia orden interior o asociación espacial.','Una ficha no evaluable por falta de huecos/valores no cuenta como un resultado negativo.','Las tolerancias y los dos universos se corrigen conjuntamente; ejemplos son exploratorios, no significación individual.'])
    (output_dir/'21_arquitectura_estatal_bootcamp.json').write_text(json.dumps(output,ensure_ascii=False,indent=2,default=serialize,allow_nan=False))
    lines=['# Auditoría Bootcamp: categoría estatal y jerarquía espacial','',f'B={b}; semilla={SEED}; fichas limpias={len(records)}; tiempo={output["elapsed_seconds"]:.1f}s.','', 'Protocolo congelado: '+output['protocol_sha256'],'','## Cobertura','', '| Universo | Medida | N |','|---|---|---:|']
    lines.extend(f'| {r["cohort"]} | {r["measure"]} | {r["N"]} |' for r in output['coverage'])
    lines.extend(['','## Pruebas agregadas','', '| Universo | Familia | Control | Métrica/tolerancia | N | Observado | Esperado | p | Holm conjunto | Fichas invariantes |','|---|---|---|---|---:|---:|---:|---:|---:|---:|'])
    for row in results:lines.append(f'| {row["cohort"]} | {row["family"]} | {row["null"]} | {row["metric"]} | {row["N"]} | {row["observed"]:.4f} | {row["expected"]:.4f} | {row["p"]:.4f} | {row["p_holm_all_tests"]:.4f} | {row["invariant_files"]} |')
    lines.extend(['','## Límites','']+['- '+text for text in output['interpretation']])
    (output_dir/'21_arquitectura_estatal_bootcamp.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(dict(clean_records=len(records),tests=len(results),significant_holm=[row for row in results if row['p_holm_all_tests']<=.05],output=str(output_dir),elapsed_seconds=output['elapsed_seconds']),ensure_ascii=False,default=serialize),flush=True)
    return output


def self_test():
    samples=np.asarray([[400,400,150,150,200,200],[800,800,300,300,400,400],[400,410,150,151,200,201],[400,150,200,400,150,200],[400,400,np.nan,150,200,200],[40,40,40,40,40,40]],float)
    hits=state_hits(samples)
    assert hits[0].all() and hits[1].all()
    assert not hits[2,0] and hits[2,1:].all()
    assert not hits[3:].any()
    assert reserve_hits(np.asarray([[1,2,500,500],[500,500,1,2],[500,np.nan,1,2]],float))[:,0].tolist()==[True,True,False]
    groups=[[0,1],[2,3]];v=np.asarray([2,np.nan,10,11.])
    for mode in ['valores_ficha','valores_intragrupo','grupos_compatibles']:
        V=null_values(v,groups,mode,19,np.random.default_rng(1))
        assert np.array_equal(np.isfinite(V),np.broadcast_to(np.isfinite(v),V.shape))
        assert all(sorted(row[np.isfinite(row)])==[2.,10.,11.] for row in V)
    G=np.asarray([[800,700,800,700,500,500]],float);gaps=[1.,5.,1.,10.,1.]
    layout=geometry_layout(gaps);score=geometry_scores(G,layout)
    assert np.allclose(score[0,1:],[1,1])
    assert np.allclose(geometry_scores(G[:,::-1],geometry_layout(gaps[::-1]))[0,1:],[1,1])
    assert geometry_layout([1.,10.,10.])['balance'] is None
    assert geometry_layout([1.,10.,5.,5.])['hierarchy'] is None
    atomic=null_values(np.asarray([10.,11.,20.,21.]),[[0,1],[2,3]],'grupos_compatibles',19,np.random.default_rng(3))
    assert any(not np.array_equal(row,atomic[0]) for row in atomic[1:])
    assert all(tuple(row[:2]) in {(10.,11.),(20.,21.)} and tuple(row[2:]) in {(10.,11.),(20.,21.)} for row in atomic)
    assert np.allclose(holm([.01,.03,.4]),[.03,.06,.4])
    assert usable_termination('U') and not usable_termination('B') and not usable_termination(None) and not usable_termination('unexpected')
    print('Controles sintéticos: OK',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--permutations',type=int,default=None,help='Refinamiento Monte Carlo >= B del protocolo (conserva protocolo, tolerancias y semilla)')
    parser.add_argument('--out-dir',type=Path,default=Path('/tmp/quipu-bootcamp-audit/state'))
    args=parser.parse_args();self_test()
    if not args.self_test:run(b=args.permutations,output_dir=args.out_dir)
