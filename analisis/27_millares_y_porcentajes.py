#!/usr/bin/env python3
"""Presupuestos tentativos redondeados, sin modificar valores ni atribuir funciones.

Hipótesis de la consulta: redondear T al millar más cercano y comprobar sus
partes. La misma selección se repite en el nulo. Solo lectura; detalle en /tmp.
"""
import argparse
import csv
import json
import runpy
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SEED=2026112927
TOLERANCES=(.02,.05,.10)
GRIDS=(100,400)  # porcentajes enteros o cuartos de punto porcentual


def budget_metrics(values):
    """Último eje: cantidades positivas. Conserva íntegramente los originales."""
    values=np.asarray(values)
    if values.shape[-1]<4 or not np.isfinite(values).all() or (values<=0).any() or (values!=np.round(values)).any():
        raise ValueError('Se requieren >=4 cantidades positivas enteras observadas')
    values=values.astype(np.int64)
    total=values.sum(axis=-1)
    budget=((total+500)//1000)*1000
    safe=np.maximum(budget,1)
    difference=np.abs(total-budget)/safe
    distinct=1+(np.diff(np.sort(values,axis=-1),axis=-1)!=0).sum(axis=-1)
    fractions={k:((values*k)%safe[...,None]==0).mean(axis=-1) for k in GRIDS}
    return total,budget,difference,distinct,fractions


def equal_partitions(parts, sizes):
    """Particiones EXACTAS contiguas de T observado; nunca del total redondeado.

    Fronteras de grupos para L1, de cuerdas para un grupo. >=2 cuerdas por tramo.
    Devuelve ejemplos descriptivos, sin búsqueda de subconjuntos arbitrarios.
    """
    parts=np.asarray(parts,dtype=np.int64);sizes=np.asarray(sizes,dtype=np.int64)
    if parts.shape!=sizes.shape or (parts<0).any() or (sizes<=0).any():raise ValueError('Partes y tamaños inválidos')
    total=int(parts.sum());prefix=np.cumsum(parts);cords=np.cumsum(sizes);result=[]
    if total<=0:return result
    for k in (2,3,4,5,6,8,10):
        if len(parts)<k or total%k or sizes.sum()<2*k:continue
        cuts=[];previous=0;previous_cords=0
        for j in range(1,k):
            candidates=[i+1 for i in range(previous,len(parts)-1) if prefix[i]==j*(total//k) and cords[i]-previous_cords>=2 and sizes.sum()-cords[i]>=2*(k-j) and len(parts)-(i+1)>=k-j]
            if not candidates:break
            previous=candidates[0];previous_cords=cords[previous-1];cuts.append(previous)
        if len(cuts)==k-1 and sizes.sum()-previous_cords>=2:
            result.append(dict(k=k,each=total//k,cuts=cuts))
    return result


def run(output,b=4999):
    if b<999:raise ValueError('B mínimo999')
    output.mkdir(parents=True,exist_ok=True)
    module=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='rounded_readonly')
    records,_,_=module['load_records']();units=[]
    for r in records:
        values=r['values'];q=r['q']
        known=values[np.isfinite(values)]
        if (known<0).any() or (known!=np.round(known)).any():raise ValueError('El análisis requiere cantidades enteras no negativas')
        if np.isfinite(values).all() and (values>0).sum()>=4:
            parts=[int(values[g].sum()) for g in r['groups']] if len(r['groups'])==len(r['valid_groups']) else []
            sizes=[len(g) for g in r['groups']] if parts else []
            units.append(dict(scope='L1_completas',q=q,record=r['record'],group=None,values=values[values>0].astype(int).tolist(),partitions=equal_partitions(parts,sizes) if parts else []))
        for i,g in enumerate(r['groups']):
            v=values[g]
            if g not in r['valid_groups'] or not np.isfinite(v).all() or (v>0).sum()<4:continue
            units.append(dict(scope='grupos_completos',q=q,record=r['record'],group=i+1,values=v[v>0].astype(int).tolist(),partitions=equal_partitions(v,np.ones(len(v),int))))
    rng=np.random.default_rng(SEED);comparisons=[];descriptive=[]
    for scope in ('L1_completas','grupos_completos'):
        sample=[u for u in units if u['scope']==scope]
        ids=sorted({u['q'] for u in sample});qindex={q:i for i,q in enumerate(ids)}
        counters={(t,k):np.zeros((b+1,len(ids)),bool) for t in TOLERANCES for k in GRIDS}
        buckets=defaultdict(list)
        for unit in sample:
            median=float(np.median(unit['values']))
            buckets[len(unit['values']),int(np.floor(np.log10(median)))].append(unit)
        for members in buckets.values():
            original=np.array([u['values'] for u in members],dtype=np.int64)
            if len(members)==1:
                matrices=original[None,:,:]  # métricas invariantes a permutar un único bloque
            else:
                order=np.argsort(rng.random((b,original.size)),axis=1)
                matrices=np.concatenate([original[None,:,:],original.ravel()[order].reshape(b,*original.shape)],axis=0)
            total,budget,error,distinct,fractions=budget_metrics(matrices)
            for tolerance in TOLERANCES:
                eligible=(budget>=1000)&(error<=tolerance+1e-12)&(distinct>=3)
                for k in GRIDS:
                    hits=eligible&(fractions[k]>=.6-1e-12)
                    for j,u in enumerate(members):counters[tolerance,k][:,qindex[u['q']]]|=hits[:,j]
            for j,u in enumerate(members):
                u.update(total=int(total[0,j]),budget=int(budget[0,j]),relative_gap=float(error[0,j]),distinct=int(distinct[0,j]),fraction_integer=float(fractions[100][0,j]),fraction_quarter=float(fractions[400][0,j]),exchangeable_units=len(members),exchangeable_quipus=len({m['q'] for m in members}))
        for tolerance,k in counters:
            counts=counters[tolerance,k].sum(axis=1)
            comparisons.append(dict(scope=scope,tolerance=tolerance,grid_percent=100/k,n_quipus=len(ids),n_units=len(sample),observed=int(counts[0]),expected=float(counts[1:].mean()),p_raw=float((1+(counts[1:]>=counts[0]).sum())/(b+1)),B=b))
            eligible=[u for u in sample if u['budget']>=1000 and u['relative_gap']<=tolerance+1e-12 and u['distinct']>=3]
            field='fraction_integer' if k==100 else 'fraction_quarter'
            descriptive.append(dict(scope=scope,tolerance=tolerance,grid_percent=100/k,n_units=len(sample),eligible_units=len(eligible),eligible_quipus=len({u['q'] for u in eligible}),hit_units=sum(u[field]>=.6-1e-12 for u in eligible),hit_quipus=len({u['q'] for u in eligible if u[field]>=.6-1e-12}),units_without_between_quipu_exchange=sum(u['exchangeable_quipus']==1 for u in sample)))
    for row,p in zip(comparisons,module['holm']([r['p_raw'] for r in comparisons])):row['p_holm_12']=float(p)
    result=dict(seed=SEED,B=b,comparisons=comparisons,descriptive=descriptive,private_units=units)
    (output/'27_detalle_privado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    for filename,rows in [('27_redondeo_controles.csv',comparisons),('27_cobertura_redondeo.csv',descriptive)]:
        with (output/filename).open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(dict(comparisons=comparisons,descriptive=descriptive,partition_counts={scope:len({u['q'] for u in units if u['scope']==scope and u['partitions']}) for scope in ('L1_completas','grupos_completos')}),ensure_ascii=False,indent=2),flush=True)
    return result


def publish_aggregates(balances, rounded, output):
    """Exportación opcional y acotada: solo conteos/contrastes, nunca inventarios."""
    module=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='joint_totals_readonly')
    rows=[dict(module='26_mitades',**r) for r in balances['comparisons']]+[dict(module='27_millares',**r) for r in rounded['comparisons']]
    for r,p in zip(rows,module['holm']([r['p_raw'] for r in rows])):r['p_holm_joint24']=float(p)
    frequencies=[]
    for scope in ('L1_completas','grupos_completos_2_cuerdas'):
        frequencies.extend([r for r in balances['frequencies'] if r['scope']==scope][:20])
    output.mkdir(parents=True,exist_ok=True)
    tables=[
        ('contrastes_conjuntos_24.csv',rows,['module','cohort','scope','null','tolerance','grid_percent','n','n_quipus','n_units','observed','expected','p_raw','B','p_holm_joint24']),
        ('27_cobertura_redondeo.csv',rounded['descriptive'],['scope','tolerance','grid_percent','n_units','eligible_units','eligible_quipus','hit_units','hit_quipus','units_without_between_quipu_exchange']),
        ('26_referencias_millares.csv',balances['targets'],['target','scope','n','exact','within_5pct']),
        ('frecuencias_primeras_20.csv',frequencies,['scope','total','count']),
    ]
    for filename,records,fields in tables:
        with (output/filename).open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
            writer.writerows({k:r.get(k,'') for k in fields} for r in records)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/quipu-millares-porcentajes'))
    parser.add_argument('--permutations',type=int,default=4999)
    parser.add_argument('--summary-dir',type=Path,help='Exportar únicamente tablas agregadas de26+27')
    parser.add_argument('--balances',type=Path,default=Path('/tmp/quipu-totales-mitades/26_detalle_privado.json'))
    args=parser.parse_args();result=run(args.output,args.permutations)
    if args.summary_dir:publish_aggregates(json.loads(args.balances.read_text(encoding='utf-8')),result,args.summary_dir)
