#!/usr/bin/env python3
"""Bloques internos grandes y semejantes; cierre terminal y arquitectura3:3:1:1.

Solo lectura. No exige una pieza completamente legible ni atraviesa grupos con
datos ausentes. Las búsquedas de todos los tramos se repiten en cada control.
"""
import argparse
import csv
import hashlib
import json
import runpy
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=Path(__file__).with_name('28_protocolo_bloques_contiguos.json')
SEED=2026112928
MINIMUMS=(500,1000,2000)
TOLERANCES=(0.,.05,.10)
FAMILIES=('bloques_internos','bloques_antes_pareja_final','arquitectura_3_3_1_1','bloques_mas_pareja_final_separada')


def error(a,b):
    denominator=np.abs(a)+np.abs(b)
    return np.divide(2*np.abs(a-b),denominator,out=np.full(np.broadcast_shapes(np.shape(a),np.shape(b)),np.inf),where=denominator>0)


def lower_bound(rows, targets):
    """searchsorted por fila; no requiere una matriz réplicas×inicios×finales."""
    lo=np.zeros(targets.shape,int);hi=np.full(targets.shape,rows.shape[1],int)
    for _ in range(rows.shape[1].bit_length()):
        middle=(lo+hi)//2
        values=np.take_along_axis(rows,np.minimum(middle,rows.shape[1]-1),axis=1)
        below=(middle<rows.shape[1])&(values<targets)
        lo=np.where(below,middle+1,lo);hi=np.where(below,hi,middle)
    return lo


def internal_scores(sums,sizes,minimums=MINIMUMS):
    """Mejor suma izquierda/derecha en todos los tramos y cortes contiguos."""
    sums=np.asarray(sums,float);sizes=np.asarray(sizes,int)
    if not np.isfinite(sums).all() or (sums<0).any():raise ValueError('Grupos completos no negativos requeridos')
    r,m=sums.shape;prefix=np.pad(sums.cumsum(axis=1),((0,0),(1,0)))
    cords=np.r_[0,np.cumsum(sizes)]
    best=np.full((r,len(minimums)),np.inf);witness=[None]*len(minimums)
    for cut in range(1,m):
        starts=np.flatnonzero(cords[cut]-cords[:cut]>=4)
        ends=np.flatnonzero(cords[cut+1:]-cords[cut]>=4)+cut+1
        if not len(starts) or not len(ends):continue
        left=prefix[:,cut,None]-prefix[:,starts]
        right=prefix[:,ends]-prefix[:,cut,None]
        for mi,minimum in enumerate(minimums):
            insertion=lower_bound(right,np.maximum(left,minimum))
            for indices in (insertion,insertion-1):
                valid_indices=(indices>=0)&(indices<len(ends))
                safe=np.clip(indices,0,len(ends)-1)
                candidate=np.take_along_axis(right,safe,axis=1)
                scores=np.where(valid_indices&(left>=minimum)&(candidate>=minimum),error(left,candidate),np.inf)
                local=scores.min(axis=1)
                if local[0]<best[0,mi]:
                    j=int(scores[0].argmin());end=int(ends[safe[0,j]])
                    witness[mi]=dict(start=int(starts[j]),cut=cut,end=end,left=float(left[0,j]),right=float(candidate[0,j]))
                best[:,mi]=np.minimum(best[:,mi],local)
    return best,witness


def terminal_scores(sums,sizes,pair,minimums=MINIMUMS):
    """Final de los bloques fijo justo antes de la pareja; inicio y corte libres."""
    r,m=sums.shape;prefix=np.pad(sums.cumsum(axis=1),((0,0),(1,0)));cords=np.r_[0,np.cumsum(sizes)]
    best=np.full((r,2,len(minimums)),np.inf);witness=[[None]*len(minimums) for _ in range(2)]
    pair_error=error(pair[:,0],pair[:,1]);pair_valid=np.isfinite(pair).all(axis=1)&(pair>=10).all(axis=1)
    target=3*pair.mean(axis=1)
    for cut in range(1,m):
        if cords[-1]-cords[cut]<4:continue
        starts=np.flatnonzero(cords[cut]-cords[:cut]>=4)
        if not len(starts):continue
        left=prefix[:,cut,None]-prefix[:,starts];right=prefix[:,-1,None]-prefix[:,cut,None]
        balance=np.maximum(error(left,right),pair_error[:,None])
        architecture=np.maximum(balance,np.maximum(error(left,target[:,None]),error(right,target[:,None])))
        for fi,scores in enumerate((balance,architecture)):
            for mi,minimum in enumerate(minimums):
                tested=np.where(pair_valid[:,None]&(left>=minimum)&(right>=minimum),scores,np.inf)
                local=tested.min(axis=1)
                if local[0]<best[0,fi,mi]:
                    j=int(tested[0].argmin());witness[fi][mi]=dict(start=int(starts[j]),cut=cut,end=m,left=float(left[0,j]),right=float(right[0,0]))
                best[:,fi,mi]=np.minimum(best[:,fi,mi],local)
    return best,witness


def usable_runs(record,limit=None):
    """Grupos contiguos completos; grupos inválidos o ausentes son barreras."""
    limit=len(record['values']) if limit is None else limit
    runs=[];current=[]
    for group in record['groups']:
        indices=np.array([i for i in group if i<limit],int)
        if not len(indices):break
        gid=record['raw'][group[0]]['okr_group_id']
        valid=gid is not None and gid>0 and np.isfinite(record['values'][indices]).all()
        if valid:current.append(indices)
        else:
            if current:runs.append(current)
            current=[]
    if current:runs.append(current)
    return runs


def possible(run):
    if len(run)<2:return False
    counts=np.cumsum([len(g) for g in run])
    return bool(((counts[:-1]>=4)&(counts[-1]-counts[:-1]>=4)).any())


def prepare(record):
    runs=[run for run in usable_runs(record) if possible(run)]
    terminal=[]
    if len(record['values'])>=2 and np.isfinite(record['values'][-2:]).all():
        before=usable_runs(record,len(record['values'])-2)
        if before and before[-1][-1][-1]==len(record['values'])-3 and possible(before[-1]):terminal=before[-1]
    prefix_runs=[]
    if len(record['values'])>=2 and np.isfinite(record['values'][-2:]).all():
        prefix_runs=[run for run in usable_runs(record,len(record['values'])-2) if possible(run)]
    return dict(runs=runs,terminal=terminal,prefix_runs=prefix_runs)


def describe(record,run,witness,score):
    if witness is None:return None
    s,c,e=witness['start'],witness['cut'],witness['end']
    def orders(a,b):return [record['raw'][run[a][0]]['recorded_order'],record['raw'][run[b-1][-1]]['recorded_order']]
    left_indices=np.concatenate(run[s:c]);right_indices=np.concatenate(run[c:e])
    return dict(left=witness['left'],right=witness['right'],error=float(score),left_orders=orders(s,c),right_orders=orders(c,e),left_cords=len(left_indices),right_cords=len(right_indices),left_groups=c-s,right_groups=e-c,distinct_positive_values=len(set(record['values'][np.r_[left_indices,right_indices]])-{0}))


def scan(record,layout,values):
    best=np.full((len(values),len(FAMILIES),len(MINIMUMS)),np.inf)
    witnesses=[[None]*len(MINIMUMS) for _ in FAMILIES]
    for run in layout['runs']:
        sums=np.stack([values[:,g].sum(axis=1) for g in run],axis=1);sizes=[len(g) for g in run]
        scores,examples=internal_scores(sums,sizes)
        for mi in range(len(MINIMUMS)):
            if scores[0,mi]<best[0,0,mi]:witnesses[0][mi]=describe(record,run,examples[mi],scores[0,mi])
        best[:,0,:]=np.minimum(best[:,0,:],scores)
    if layout['terminal']:
        run=layout['terminal'];sums=np.stack([values[:,g].sum(axis=1) for g in run],axis=1)
        scores,examples=terminal_scores(sums,[len(g) for g in run],values[:,-2:])
        best[:,1:3,:]=scores
        for fi in range(2):
            for mi in range(len(MINIMUMS)):
                witnesses[fi+1][mi]=describe(record,run,examples[fi][mi],scores[0,fi,mi])
    # Coexistencia sin reutilizar las dos cuerdas de cierre dentro de los bloques.
    pair=values[:,-2:];pair_error=error(pair[:,0],pair[:,1]);pair_valid=np.isfinite(pair).all(axis=1)&(pair>=10).all(axis=1)
    prefix_best=np.full((len(values),len(MINIMUMS)),np.inf)
    for run in layout.get('prefix_runs',[]):
        sums=np.stack([values[:,g].sum(axis=1) for g in run],axis=1)
        scores,examples=internal_scores(sums,[len(g) for g in run])
        for mi in range(len(MINIMUMS)):
            if scores[0,mi]<prefix_best[0,mi] and pair_valid[0]:
                witness=describe(record,run,examples[mi],scores[0,mi])
                if witness:
                    witness.update(block_error=witness['error'],pair_error=float(pair_error[0]),error=float(max(witness['error'],pair_error[0])))
                witnesses[3][mi]=witness
        prefix_best=np.minimum(prefix_best,scores)
    best[:,3,:]=np.where(pair_valid[:,None],np.maximum(prefix_best,pair_error[:,None]),np.inf)
    return best,witnesses


def permute(record,null,b,rng):
    values=record['values'];result=np.tile(values,(b+1,1))
    if null=='valores_cuerdas':
        indices=np.flatnonzero(np.isfinite(values))
        order=np.argsort(rng.random((b,len(indices))),axis=1)
        result[1:,indices]=values[indices[order]]
    else:
        buckets=defaultdict(list)
        for g in record['valid_groups']:buckets[len(g),tuple(np.isfinite(values[g]))].append(g)
        for groups in buckets.values():
            if len(groups)<2:continue
            indices=np.array(groups,int);order=np.argsort(rng.random((b,len(groups))),axis=1)
            result[1:,indices.ravel()]=values[indices[order]].reshape(b,-1)
    return result


def run(output,b=4999):
    if b<999:raise ValueError('B mínimo999')
    protocol=json.loads(PROTOCOL.read_text(encoding='utf-8'))
    assert tuple(protocol['minimum_sum_each_block'])==MINIMUMS and tuple(protocol['tolerances_relative_symmetric'])==TOLERANCES
    module=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='blocks_readonly')
    records,exclusions,ns=module['load_records']();rng=np.random.default_rng(SEED);totals={};details=[];coverage=defaultdict(int)
    began=time.monotonic()
    for index,record in enumerate(records):
        values=record['values']
        if (values[np.isfinite(values)]<0).any():raise ValueError('Valores negativos impiden búsqueda monótona')
        layout=prepare(record);eligible=[bool(layout['runs']),bool(layout['terminal']),bool(layout['terminal']),bool(layout['prefix_runs'])]
        if not any(eligible):continue
        cohorts=['todas_limpias']+(['protocolo_multibloque'] if record['arch']=='protocolo_multibloque' else [])
        item=dict(q=record['q'],record=record['record'],arch=record['arch'],observed={},terminal_pair=values[-2:].tolist() if np.isfinite(values[-2:]).all() else None)
        for null in ('valores_cuerdas','grupos_compatibles'):
            matrix=permute(record,null,b,rng);scores,witnesses=scan(record,layout,matrix)
            for fi,family in enumerate(FAMILIES):
                if not eligible[fi]:continue
                if null=='valores_cuerdas':item['observed'][family]=[dict(minimum=minimum,witness=witnesses[fi][mi]) for mi,minimum in enumerate(MINIMUMS)]
                for mi,minimum in enumerate(MINIMUMS):
                    for tolerance in TOLERANCES:
                        hits=scores[:,fi,mi]<=tolerance+1e-12
                        for cohort in cohorts:
                            key=(cohort,family,null,minimum,tolerance)
                            if key not in totals:totals[key]=dict(n=0,counts=np.zeros(b+1,int),invariant=0)
                            entry=totals[key];entry['n']+=1;entry['counts']+=hits;entry['invariant']+=int(np.all(hits==hits[0]))
        for fi,family in enumerate(FAMILIES):
            if eligible[fi]:
                for cohort in cohorts:coverage[cohort+'__'+family]+=1
        details.append(item)
        if index%20==0:print(f'{index+1}/{len(records)} fichas; {time.monotonic()-began:.1f}s',flush=True)
    rows=[]
    for (cohort,family,null,minimum,tolerance),entry in totals.items():
        counts=entry['counts'];observed=int(counts[0])
        rows.append(dict(cohort=cohort,family=family,null=null,minimum=minimum,tolerance=tolerance,n=entry['n'],observed=observed,expected=float(counts[1:].mean()),p_raw=float((1+(counts[1:]>=observed).sum())/(b+1)),invariant=entry['invariant'],B=b))
    primary=[r for r in rows if r['family']!=FAMILIES[3]]
    for row,p in zip(primary,module['holm']([r['p_raw'] for r in primary])):row['p_holm_primary108']=float(p)
    for row,p in zip(rows,module['holm']([r['p_raw'] for r in rows])):
        row['p_holm_144']=float(p)
        row.setdefault('p_holm_primary108','')
    output.mkdir(parents=True,exist_ok=True)
    result=dict(seed=SEED,B=b,cohort=len(records),coverage=dict(coverage),exclusions=exclusions,comparisons=rows,private_details=details,seconds=time.monotonic()-began,protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),sha256_medium=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest())
    (output/'28_detalle_privado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    with (output/'28_resumen_agregado.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(dict(coverage=dict(coverage),n_tests=len(rows),positives=sum(r['p_holm_144']<=.05 for r in rows),seconds=result['seconds']),ensure_ascii=False,indent=2),flush=True)
    return result


def publish_aggregates(result,output,previous=None):
    """Solo resultados agregados y síntesis de tramos; sin vectores de cuerdas."""
    module=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='blocks_joint')
    rows=[dict(r) for r in result['comparisons']]
    previous_rows=[]
    if previous is not None and previous.exists():
        with previous.open(encoding='utf-8',newline='') as stream:previous_rows=list(csv.DictReader(stream))
        if len(previous_rows)!=24:raise ValueError('Se esperan24 contrastes anteriores')
        adjusted=module['holm']([r['p_raw'] for r in rows]+[float(r['p_raw']) for r in previous_rows])
        for row,p in zip(rows,adjusted[:len(rows)]):row['p_holm_joint168']=float(p)
    coverage=[]
    for key,n in result['coverage'].items():
        cohort,family=key.split('__',1);coverage.append(dict(cohort=cohort,family=family,n=n))
    examples=[]
    for item in result['private_details']:
        for family,tests in item['observed'].items():
            for test in tests:
                w=test['witness']
                if test['minimum']!=1000 or w is None or w['error']>.10+1e-12:continue
                examples.append(dict(q=item['q'],record=item['record'],family=family,minimum=1000,left=w['left'],right=w['right'],error=w['error'],left_first_order=w['left_orders'][0],left_last_order=w['left_orders'][1],right_first_order=w['right_orders'][0],right_last_order=w['right_orders'][1],left_cords=w['left_cords'],right_cords=w['right_cords'],block_error=w.get('block_error',w['error']),pair_error=w.get('pair_error','')))
    output.mkdir(parents=True,exist_ok=True)
    tables=[
        ('28_contrastes.csv',rows,['cohort','family','null','minimum','tolerance','n','observed','expected','p_raw','invariant','B','p_holm_primary108','p_holm_144','p_holm_joint168']),
        ('28_cobertura.csv',coverage,['cohort','family','n']),
        ('28_ejemplos_descriptivos.csv',examples,['q','record','family','minimum','left','right','error','left_first_order','left_last_order','right_first_order','right_last_order','left_cords','right_cords','block_error','pair_error']),
    ]
    for filename,data,fields in tables:
        with (output/filename).open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows({k:r.get(k,'') for k in fields} for r in data)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/quipu-bloques-contiguos'))
    parser.add_argument('--permutations',type=int,default=4999)
    parser.add_argument('--summary-dir',type=Path,help='Exportar tablas acotadas de conteos y síntesis de ejemplos')
    parser.add_argument('--previous-summary',type=Path,default=ROOT/'recursos/equipo/notas/datos/consulta-millares/contrastes_conjuntos_24.csv')
    args=parser.parse_args();result=run(args.output,args.permutations)
    if args.summary_dir:publish_aggregates(result,args.summary_dir,args.previous_summary)
