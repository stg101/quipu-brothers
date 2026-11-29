#!/usr/bin/env python3
"""Repartos sencillos: propiedades del modelo a escala libre, sin copiar sus tasas."""
import argparse
import csv
import hashlib
import json
import runpy
import time
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=Path(__file__).with_name('30_protocolo_repartos_sencillos.json')
BLOCKS=runpy.run_path(str(ROOT/'analisis/28_bloques_contiguos_y_cierre.py'),run_name='simple_blocks')
STEPS=(1000,500)
GRIDS=(100,200,400)
SEED=2026112930


def simple_metrics(values,mask,step,grid,reference_total=None):
    """Matriz réplicas×cuerdas; solo partes positivas de una unidad completa."""
    values=np.asarray(values,float);mask=np.broadcast_to(np.asarray(mask,bool),values.shape)
    known=np.isfinite(values);complete=(known|~mask).all(axis=1)
    positive=mask&known&(values>0)
    integers=np.where(known,values,0).astype(np.int64)
    total=np.where(mask,integers,0).sum(axis=1)
    reference_total=total if reference_total is None else np.asarray(reference_total,dtype=np.int64)
    budget=((reference_total+step//2)//step)*step
    safe=np.maximum(budget,1)
    hit=positive&((integers*grid)%safe[:,None]==0)
    count=positive.sum(axis=1)
    fraction=hit.sum(axis=1)/np.maximum(count,1)
    ordered=np.sort(np.where(positive,values,np.inf),axis=1)
    distinct=((ordered[:,1:]!=ordered[:,:-1])&np.isfinite(ordered[:,1:])).sum(axis=1)+np.isfinite(ordered[:,0])
    eligible=complete&(count>=4)&(distinct>=3)&(budget>=1000)&(np.abs(reference_total-budget)<=.05*safe+1e-9)
    return dict(total=total,budget=budget,positive=positive,on_grid=hit,fraction=fraction,eligible=eligible,hit=eligible&(fraction>=.6-1e-12),distinct=distinct)


def select_balanced(record,values):
    """Testigo por réplica: mismo criterio y orden de búsqueda que el28."""
    best=np.full(len(values),np.inf);selected=np.full((len(values),3),-1,int)
    for run in BLOCKS['prepare'](record)['runs']:
        sums=np.stack([values[:,g].sum(axis=1) for g in run],axis=1)
        prefix=np.pad(sums.cumsum(axis=1),((0,0),(1,0)))
        sizes=np.array([len(g) for g in run]);cords=np.r_[0,sizes.cumsum()]
        m=len(run)
        for cut in range(1,m):
            starts=np.flatnonzero(cords[cut]-cords[:cut]>=4)
            ends=np.flatnonzero(cords[cut+1:]-cords[cut]>=4)+cut+1
            if not len(starts) or not len(ends):continue
            left=prefix[:,cut,None]-prefix[:,starts]
            right=prefix[:,ends]-prefix[:,cut,None]
            insertion=BLOCKS['lower_bound'](right,np.maximum(left,1000))
            for indices in (insertion,insertion-1):
                valid=(indices>=0)&(indices<len(ends));safe=np.clip(indices,0,len(ends)-1)
                candidate=np.take_along_axis(right,safe,axis=1)
                scores=np.where(valid&(left>=1000)&(candidate>=1000),BLOCKS['error'](left,candidate),np.inf)
                j=scores.argmin(axis=1);local=scores[np.arange(len(values)),j]
                update=np.flatnonzero(local<best)
                if len(update):
                    begin=starts[j[update]];end=ends[safe[update,j[update]]]
                    selected[update]=np.array([[run[s][0],run[cut][0],run[e-1][-1]+1] for s,e in zip(begin,end)])
                best=np.minimum(best,local)
    return best,selected


def scan(record,values,definition='contextual_10'):
    """Dos familias; conserva coincidencias por réplica, no mezcla sus indicadores."""
    n=len(values);hits=np.zeros((n,2,len(STEPS),len(GRIDS)),bool)
    witnesses={};groups=[g for run in BLOCKS['usable_runs'](record) for g in run if len(g)>=4]
    for g in groups:
        subset=values[:,g]
        for si,step in enumerate(STEPS):
            for gi,grid in enumerate(GRIDS):
                metrics=simple_metrics(subset,np.ones(len(g),bool),step,grid)
                hits[:,0,si,gi]|=metrics['hit']
                if metrics['hit'][0] and (0,si,gi) not in witnesses:
                    witnesses[0,si,gi]=dict(scope='grupo',first=record['raw'][g[0]]['recorded_order'],last=record['raw'][g[-1]]['recorded_order'],total=int(metrics['total'][0]),budget=int(metrics['budget'][0]),fraction=float(metrics['fraction'][0]),distinct=int(metrics['distinct'][0]))
    if not BLOCKS['prepare'](record)['runs']:return hits,witnesses,(bool(groups),False)
    error,chosen=select_balanced(record,values)
    positions=np.arange(values.shape[1])[None,:]
    left=(positions>=chosen[:,0,None])&(positions<chosen[:,1,None])
    right=(positions>=chosen[:,1,None])&(positions<chosen[:,2,None])
    use_full=definition=='contextual_10' and np.isfinite(record['values']).all()
    reference_total=values.sum(axis=1) if use_full else None
    balance_tolerance=.10 if definition=='contextual_10' else .05
    for si,step in enumerate(STEPS):
        for gi,grid in enumerate(GRIDS):
            metrics=simple_metrics(values,left|right,step,grid,reference_total)
            fractions=[];counts=[]
            for side in (left,right):
                count=(metrics['positive']&side).sum(axis=1)
                fractions.append((metrics['on_grid']&side).sum(axis=1)/np.maximum(count,1));counts.append(count)
            good=metrics['eligible']&(error<=balance_tolerance+1e-12)&(counts[0]>=4)&(counts[1]>=4)&(fractions[0]>=.6-1e-12)&(fractions[1]>=.6-1e-12)
            hits[:,1,si,gi]=good
            if good[0]:
                a,c,e=chosen[0]
                witnesses[1,si,gi]=dict(scope='dos_bloques',reference_scope='L1_completas' if use_full else 'suma_bloques',first=record['raw'][a]['recorded_order'],cut=record['raw'][c]['recorded_order'],last=record['raw'][e-1]['recorded_order'],left=int(np.nansum(values[0,a:c])),right=int(np.nansum(values[0,c:e])),error=float(error[0]),budget=int(metrics['budget'][0]),fraction_left=float(fractions[0][0]),fraction_right=float(fractions[1][0]),distinct=int(metrics['distinct'][0]))
    return hits,witnesses,(bool(groups),bool(BLOCKS['prepare'](record)['runs']))


def boundary_metrics(record,witness,clusters):
    """Inspección física local descriptiva; el resto de la pieza puede estar incompleto."""
    gaps=[];cut_gap=None;complete=True
    for before,after in zip(record['groups'],record['groups'][1:]):
        first=record['raw'][after[0]]['recorded_order']
        previous=record['raw'][before[0]]['recorded_order']
        if previous<witness['first'] or first>witness['last']:continue
        a=clusters.get(record['raw'][before[0]]['okr_group_id'])
        z=clusters.get(record['raw'][after[0]]['okr_group_id'])
        try:gap=float(z['START_POSITION'])-float(a['END_POSITION'])
        except (TypeError,KeyError,ValueError):gap=np.nan
        if not np.isfinite(gap) or gap<0:complete=False;continue
        gaps.append(gap)
        if first==witness['cut']:cut_gap=gap
    unique='NE'
    if complete and cut_gap is not None and gaps:
        unique='SI' if np.isclose(cut_gap,max(gaps),rtol=0,atol=1e-8) and sum(np.isclose(g,cut_gap,rtol=0,atol=1e-8) for g in gaps)==1 else 'NO'
    return dict(cut_gap_cm=cut_gap,cut_unique_largest=unique,n_known_internal_boundaries=len(gaps))


def run(output,b=4999,definition='contextual_10'):
    if b<999:raise ValueError('B mínimo999')
    protocol=json.loads(PROTOCOL.read_text())
    assert tuple(protocol['referencias_pasos'])==STEPS and tuple(protocol['rejillas_denominadores'])==GRIDS
    module=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='simple_loader')
    records,_,ns=module['load_records']();rng=np.random.default_rng(SEED)
    totals={};profiles=[];began=time.monotonic()
    for i,record in enumerate(records):
        known=record['values'][np.isfinite(record['values'])]
        if (known<0).any() or (known!=np.round(known)).any():raise ValueError('Cantidades enteras no negativas requeridas')
        row=dict(q=record['q'],record=record['record'],missing_L1=int((~np.isfinite(record['values'])).sum()))
        for null in ('valores_cuerdas','grupos_compatibles'):
            values=BLOCKS['permute'](record,null,b,rng)
            hits,witnesses,elig=scan(record,values,definition)
            for fi,family in enumerate(('grupos','bloques_reparto_conjunto')):
                for si,step in enumerate(STEPS):
                    for gi,grid in enumerate(GRIDS):
                        label=f'{family}_step{step}_grid{grid}'
                        if null=='valores_cuerdas':
                            row[label]='SI' if hits[0,fi,si,gi] else 'NO' if elig[fi] else 'NE'
                            if (fi,si,gi) in witnesses:row[label+'_witness']=witnesses[fi,si,gi]
                        key=(family,step,grid,null)
                        if key not in totals:totals[key]=dict(n=0,counts=np.zeros(b+1,int),invariant=0)
                        if elig[fi]:
                            flags=hits[:,fi,si,gi];item=totals[key]
                            item['n']+=1;item['counts']+=flags;item['invariant']+=int(np.all(flags==flags[0]))
        profiles.append(row)
        if i%30==0:print(f'{i+1}/{len(records)} fichas; {time.monotonic()-began:.1f}s',flush=True)
    comparisons=[]
    for (family,step,grid,null),item in totals.items():
        counts=item['counts'];observed=int(counts[0])
        comparisons.append(dict(definition=definition,family=family,step=step,grid_percent=100/grid,null=null,n=item['n'],observed=observed,expected=float(counts[1:].mean()),p_raw=float((1+(counts[1:]>=observed).sum())/(b+1)),invariant=item['invariant'],B=b))
    for row,p in zip(comparisons,module['holm']([r['p_raw'] for r in comparisons])):row['p_holm24']=float(p)
    # Inspección descriptiva posterior: no interviene en selección ni p-valores.
    connection=ns['connect_ro'](ns['LRG_DB']);connection.execute('PRAGMA query_only=ON')
    cache=ns['preload_large_cache'](connection)
    for profile,record in zip(profiles,records):
        clusters={c['CLUSTER_ID']:c for c in cache['clusters'].get(record['q'],[])}
        for label,witness in profile.items():
            if label.endswith('_witness') and witness['scope']=='dos_bloques':witness.update(boundary_metrics(record,witness,clusters))
    connection.close()
    result=dict(definition=definition,seed=SEED,B=b,cohort=len(records),comparisons=comparisons,profiles=profiles,protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),sha256_medium=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest(),seconds=time.monotonic()-began)
    output.mkdir(parents=True,exist_ok=True)
    (output/'30_repartos_privados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(comparisons=comparisons,seconds=result['seconds']),indent=2),flush=True)
    return result


def publish(result,output,prior28=None,prior24=None,prior30=None):
    output.mkdir(parents=True,exist_ok=True);rows=[dict(r) for r in result['comparisons']]
    old=[]
    holm=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'))['holm']
    if prior30 and prior30.exists():
        with prior30.open() as f:old=list(csv.DictReader(f))
        if len(old)!=24:raise ValueError('Se esperan24 pruebas de la primera definición')
        adjusted=holm([r['p_raw'] for r in rows]+[float(r['p_raw']) for r in old])
        for r,p in zip(rows,adjusted):r['p_holm48']=float(p)
    if prior28 and prior24:
        with prior28.open() as f:a=list(csv.DictReader(f))
        with prior24.open() as f:b=list(csv.DictReader(f))
        if len(a)!=144 or len(b)!=24:raise ValueError('Se esperan144+24 contrastes anteriores')
        adjusted=holm([r['p_raw'] for r in rows]+[float(r['p_raw']) for r in a+b+old])
        for r,p in zip(rows,adjusted):r['p_holm216' if old else 'p_holm192']=float(p)
    fields=['definition','family','step','grid_percent','null','n','observed','expected','p_raw','invariant','B','p_holm24','p_holm48','p_holm192','p_holm216']
    with (output/'30_contrastes.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows({k:r.get(k,'') for k in fields} for r in rows)
    examples=[]
    allowed=['q','record','family','step','grid_percent','scope','reference_scope','first','cut','last','total','left','right','error','budget','fraction','fraction_left','fraction_right','distinct','missing_L1','cut_gap_cm','cut_unique_largest','n_known_internal_boundaries']
    for profile in result['profiles']:
        for family in ('grupos','bloques_reparto_conjunto'):
            for step in STEPS:
                for grid in GRIDS:
                    witness=profile.get(f'{family}_step{step}_grid{grid}_witness')
                    if witness:examples.append(dict(q=profile['q'],record=profile['record'],missing_L1=profile['missing_L1'],family=family,step=step,grid_percent=100/grid,**{k:witness[k] for k in allowed if k in witness}))
    with (output/'30_candidatos.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=allowed);writer.writeheader();writer.writerows({k:r.get(k,'') for k in allowed} for r in examples)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/quipu-repartos-sencillos'))
    parser.add_argument('--permutations',type=int,default=4999)
    parser.add_argument('--summary-dir',type=Path)
    parser.add_argument('--definition',choices=('local_5','contextual_10'),default='contextual_10')
    parser.add_argument('--prior30',type=Path,default=ROOT/'recursos/equipo/notas/datos/repartos-sencillos/30_contrastes_primera_definicion.csv')
    parser.add_argument('--prior28',type=Path,default=ROOT/'recursos/equipo/notas/datos/bloques-contiguos/28_contrastes.csv')
    parser.add_argument('--prior24',type=Path,default=ROOT/'recursos/equipo/notas/datos/consulta-millares/contrastes_conjuntos_24.csv')
    args=parser.parse_args();result=run(args.output,args.permutations,args.definition)
    if args.summary_dir:publish(result,args.summary_dir,args.prior28,args.prior24,args.prior30 if args.definition=='contextual_10' else None)
