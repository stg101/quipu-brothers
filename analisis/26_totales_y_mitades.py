#!/usr/bin/env python3
"""Censo descriptivo y mitades contiguas; sin identificar funciones históricas.

Reutiliza la cohorte conservadora del módulo21, sin tocar el corpus. Selección
de todos los cortes repetida en cada permutación. Detalle privado en /tmp.
"""
import argparse
import csv
import hashlib
import itertools
import json
import runpy
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SEED = 2026112926
TOLERANCES = (0., .05, .10)
TARGETS = (1000,2000,3000,4000,5000,10000)


def best_balance(values, sizes):
    """Todas las fronteras de grupos; >=2 grupos y >=4 cuerdas por lado.

    Entradas: réplicas×grupos; sumas completas, no negativos ni NULL.
    Cada lado debe sumar >=100. Error simétrico 2|A-B|/(A+B).
    """
    values, sizes = np.asarray(values,float), np.asarray(sizes,int)
    if values.ndim != 2 or sizes.shape != values.shape or not np.isfinite(values).all() or (values<0).any():
        raise ValueError('Se requieren sumas completas no negativas y tamaños alineados')
    error = np.full(len(values),np.inf)
    cut = np.full(len(values),-1,int)
    if values.shape[1]<4:return error,cut
    left = values.cumsum(axis=1)[:,:-1]
    right = values.sum(axis=1)[:,None]-left
    nleft = sizes.cumsum(axis=1)[:,:-1]
    nright = sizes.sum(axis=1)[:,None]-nleft
    groups_left = np.arange(1,values.shape[1])[None,:]
    valid = (groups_left>=2)&(groups_left<=values.shape[1]-2)&(nleft>=4)&(nright>=4)&(left>=100)&(right>=100)
    errors = np.divide(2*np.abs(left-right),left+right,out=np.full_like(left,np.inf),where=valid)
    chosen = errors.argmin(axis=1)
    error = errors[np.arange(len(values)),chosen]
    cut = np.where(np.isfinite(error),chosen+1,-1)
    return error,cut


def write_csv(path, rows, columns):
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(rows)


def run(output, b=4999):
    if b<999:raise ValueError('B mínimo:999')
    output.mkdir(parents=True,exist_ok=True)
    module=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='totals_readonly')
    records,exclusions,ns=module['load_records']()
    rng=np.random.default_rng(SEED)
    complete=[r for r in records if np.isfinite(r['values']).all()]
    total_frequencies=Counter(int(r['values'].sum()) for r in complete)
    group_frequencies=Counter()
    for r in records:
        for group in r['valid_groups']:
            values=r['values'][group]
            if len(group)>=2 and np.isfinite(values).all():group_frequencies[int(values.sum())]+=1
    frequencies=[dict(scope=scope,total=total,count=count) for scope,counter in [('L1_completas',total_frequencies),('grupos_completos_2_cuerdas',group_frequencies)] for total,count in sorted(counter.items(),key=lambda item:(-item[1],item[0]))]
    targets=[dict(target=t,scope=scope,n=len(sample),exact=sum(v==t for v in sample),within_5pct=sum(abs(v-t)<=.05*t for v in sample)) for scope,sample in [
        ('L1_completas',[int(r['values'].sum()) for r in complete]),
        ('grupos_completos_2_cuerdas',list(group_frequencies.elements()))] for t in TARGETS]
    aggregation={};details=[]
    for r in complete:
        if len(r['valid_groups'])!=len(r['groups']) or len(r['groups'])<4:continue
        sizes=np.array([len(g) for g in r['groups']])
        sums=np.array([r['values'][g].sum() for g in r['groups']])
        cord_cuts=sizes.cumsum()[:-1]
        group_cuts=np.arange(1,len(sums))
        if sums.sum()<200 or not ((group_cuts>=2)&(group_cuts<=len(sums)-2)&(cord_cuts>=4)&(sizes.sum()-cord_cuts>=4)).any():continue
        observed,cut=best_balance(sums[None,:],sizes[None,:])
        position=np.cumsum(sizes)[:-1]
        cohorts=['todas_completas']+(['protocolos_completos'] if r['arch']=='protocolo_multibloque' else [])
        cut=int(cut[0]);left=int(sums[:cut].sum()) if cut>=0 else None;right=int(sums[cut:].sum()) if cut>=0 else None
        detail=dict(q=r['q'],record=r['record'],arch=r['arch'],total=int(sums.sum()),cut_after_group=cut if cut>=0 else None,left=left,right=right,error=float(observed[0]) if cut>=0 else None)
        for null in ('orden_grupos_compatibles','valores_cuerdas'):
            if null=='orden_grupos_compatibles':
                shuffled=np.tile(sums,(b,1));shuffled_sizes=np.broadcast_to(sizes,shuffled.shape)
                for size in set(sizes):
                    indices=np.flatnonzero(sizes==size)
                    order=np.argsort(rng.random((b,len(indices))),axis=1)
                    shuffled[:,indices]=sums[indices[order]]
            else:
                order=np.argsort(rng.random((b,len(r['values']))),axis=1)
                shuffled=np.add.reduceat(r['values'][order],np.r_[0,position],axis=1)
                shuffled_sizes=np.broadcast_to(sizes,shuffled.shape)
            errors,_=best_balance(shuffled,shuffled_sizes)
            detail['p_exploratory_'+null]=float((1+(errors<=observed[0]+1e-12).sum())/(b+1)) if cut>=0 else 1.
            for cohort,tolerance in itertools.product(cohorts,TOLERANCES):
                key=cohort,null,tolerance
                if key not in aggregation:aggregation[key]=dict(observed=0,null=np.zeros(b,int),n=0)
                entry=aggregation[key];entry['n']+=1
                entry['observed']+=int(observed[0]<=tolerance+1e-12)
                entry['null']+=(errors<=tolerance+1e-12)
        details.append(detail)
    comparisons=[]
    for (cohort,null,tolerance),entry in aggregation.items():
        comparisons.append(dict(cohort=cohort,null=null,tolerance=tolerance,n=entry['n'],observed=entry['observed'],expected=float(entry['null'].mean()),p_raw=float((1+(entry['null']>=entry['observed']).sum())/(b+1)),B=b))
    adjusted=module['holm']([r['p_raw'] for r in comparisons])
    for row,p in zip(comparisons,adjusted):row['p_holm_joint']=float(p)
    reference_path=ns['HUANUCO_CORDS']
    with reference_path.open(encoding='utf-8-sig') as stream:
        reference=[int(r['total_value']) for r in csv.DictReader(stream) if r['okr_level']=='1' and (1<=int(r['recorded_order'])<=21 or 25<=int(r['recorded_order'])<=26)]
    reference_audit=dict(n=len(reference),literal_total=sum(reference),budget=4000,integer_percentages=sum((100*v)%4000==0 for v in reference),quarter_percentages=sum((400*v)%4000==0 for v in reference),multiples_40=sum(v%40==0 for v in reference),multiples_10=sum(v%10==0 for v in reference))
    coverage=dict(clean=len(records),unique_clean=len({r['q'] for r in records}),complete_L1=len(complete),incomplete_L1=len(records)-len(complete),complete_groups=sum(group_frequencies.values()),balance_evaluable=len(details),complete_summation_arch=sum(r['arch']=='sumacion' for r in complete))
    result=dict(seed=SEED,B=b,coverage=coverage,exclusions=exclusions,reference=reference_audit,comparisons=comparisons,frequencies=frequencies,targets=targets,private_details=details,sha256_medium=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest())
    (output/'26_detalle_privado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    write_csv(output/'26_balances_agregados.csv',comparisons,['cohort','null','tolerance','n','observed','expected','p_raw','B','p_holm_joint'])
    write_csv(output/'26_frecuencias_totales.csv',frequencies,['scope','total','count'])
    write_csv(output/'26_referencias_millares.csv',targets,['target','scope','n','exact','within_5pct'])
    print(json.dumps(dict(coverage=coverage,reference=reference_audit,comparisons=comparisons,most_common=frequencies[:12],targets=targets),ensure_ascii=False,indent=2),flush=True)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/quipu-totales-mitades'))
    parser.add_argument('--permutations',type=int,default=4999)
    args=parser.parse_args();run(args.output,args.permutations)
