#!/usr/bin/env python3
"""Auditoría de filtros, evidencia continua, FDR y fragilidad de rejillas exactas."""
import argparse
import csv
import hashlib
import itertools
import json
import runpy
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, false_discovery_control

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=Path(__file__).with_name('31_protocolo_auditoria_checks.json')
M=runpy.run_path(str(ROOT/'analisis/30_repartos_sencillos.py'),run_name='checks31_shares')
LOADER=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='checks31_loader')
SEED=2026112931
DATA=ROOT/'recursos/equipo/notas/datos'


def read_csv(path):
    with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))


def adjusted(rows,pfield='p_raw'):
    p=np.array([float(r[pfield]) for r in rows])
    h=LOADER['holm'](p);bh=false_discovery_control(p,method='bh');by=false_discovery_control(p,method='by')
    return [dict(r,p_raw=float(v),p_holm=float(x),p_bh=float(y),p_by=float(z)) for r,v,x,y,z in zip(rows,p,h,bh,by)]


def mc_interval(p,b):
    k=int(round(p*(b+1)))-1
    if k<0 or k>b or abs((k+1)/(b+1)-p)>1e-9:raise ValueError('p incompatible con B y corrección+1')
    ci=binomtest(k,b).proportion_ci(confidence_level=.95,method='exact')
    return dict(mc_exceedances=k,mc_replicates=b,mc_tail_low=ci.low,mc_tail_high=ci.high)


def contrast_audit():
    first=read_csv(ROOT/'recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/datos/resumen_multiplicidad_154.csv')
    if len(first)!=154:raise ValueError('Se esperan154 contrastes auditados')
    first=[dict(r,p_raw=float(r['p_raw_refined'])) for r in first]
    recent=[]
    for path in [DATA/'consulta-millares/contrastes_conjuntos_24.csv',DATA/'bloques-contiguos/28_contrastes.csv',DATA/'repartos-sencillos/30_contrastes_primera_definicion.csv',DATA/'repartos-sencillos/30_contrastes.csv']:
        recent.extend(dict(r,source=path.name) for r in read_csv(path))
    if len(recent)!=216:raise ValueError('Se esperan216 contrastes recientes')
    output=[];summary=[]
    for name,rows in [('bootcamp154',first),('consultas216',recent)]:
        revised=adjusted(rows)
        for r in revised:
            r['audit_family']=name
            b=int(float(r.get('B') or r.get('b_refined') or 4999))
            r.update(mc_interval(r['p_raw'],b))
        for method in ['p_raw','p_holm','p_bh','p_by']:
            for alpha in [.05,.10]:summary.append(dict(family=name,method=method,threshold=alpha,n=len(rows),selected=sum(r[method]<=alpha for r in revised)))
        output.extend(revised)
    return output,summary


def local_records():
    """Auditoría secundaria: no relaja la máscara de las cuerdas individuales."""
    baseline,_,ns=LOADER['load_records']();keys={(r['q'],r['record']) for r in baseline}
    med=ns['connect_ro'](ns['MED_DB']);large=ns['connect_ro'](ns['LRG_DB'])
    med.execute('PRAGMA query_only=ON');large.execute('PRAGMA query_only=ON')
    cache=ns['preload_large_cache'](large);rows=[];counts=Counter();records=[]
    for rec in ns['load_medium_records'](med):
        raw=sorted(rec['l1'],key=lambda c:(c['recorded_order'],c['cord_id']))
        rec['l1']=raw;n=len(raw);physical=[cache['ocord'].get(c['cord_id']) for c in raw]
        missing=sum(p is None for p in physical)
        bad=sum(p is not None and not LOADER['usable_termination'](p['TERMINATION']) for p in physical)
        st=ns['analyze_record_full'](rec,cache)
        artifact=rec['quipu_id'] in LOADER['EXCLUDE'] or st['coding_artifact_flag']
        reason='short' if n<12 else 'artifact' if artifact else 'unlinked' if missing else 'integrity_B_unknown' if bad/n>.25 else 'included'
        key=(rec['quipu_id'],rec['record_index']);assert (reason=='included')==(key in keys)
        counts[reason]+=1
        rows.append(dict(q=key[0],record=key[1],reason=reason,n_L1=n,missing_links=missing,bad_terminations=bad,artifact=bool(artifact)))
        if artifact or n<4:continue
        index={c['cord_id']:i for i,c in enumerate(raw)}
        groups=[[index[c['cord_id']] for c in group] for _,group in itertools.groupby(raw,key=lambda c:c['okr_group_id'])]
        valid=[g for g in groups if raw[g[0]]['okr_group_id'] is not None and raw[g[0]]['okr_group_id']>0]
        values=np.array([c['total_value'] if c['total_value'] is not None and p is not None and LOADER['usable_termination'](p['TERMINATION']) else np.nan for c,p in zip(raw,physical)],float)
        records.append(dict(q=key[0],record=key[1],raw=raw,values=values,groups=groups,valid_groups=valid,n=n,reason=reason))
    med.close();large.close()
    return baseline,records,rows,counts,ns


def continuous_pair(record):
    values=record['values'][None,:]
    error,choice=M['select_balanced'](record,values)
    if not np.isfinite(error[0]):return None
    a,c,e=choice[0];left=np.zeros(values.shape,bool);right=left.copy();left[:,a:c]=True;right[:,c:e]=True
    ref=values.sum(axis=1) if np.isfinite(values).all() else None
    metrics=M['simple_metrics'](values,left|right,500,200,ref)
    side_fractions=[];near_fractions=[]
    safe=max(int(metrics['budget'][0]),1)
    percentages=100*np.nan_to_num(values)/safe
    distance=np.abs(percentages-np.round(percentages/.5)*.5)
    for mask in [left,right]:
        positive=metrics['positive']&mask;count=int(positive.sum())
        side_fractions.append(float((metrics['on_grid']&positive).sum()/max(count,1)))
        near_fractions.append(float(((distance<=.05+1e-12)&positive).sum()/max(count,1)))
    reference_total=float(ref[0]) if ref is not None else float(metrics['total'][0])
    return dict(q=record['q'],record=record['record'],reason=record.get('reason','included'),left_first=record['raw'][a]['recorded_order'],right_first=record['raw'][c]['recorded_order'],last=record['raw'][e-1]['recorded_order'],left=float(values[0,a:c].sum()),right=float(values[0,c:e].sum()),balance_error=float(error[0]),reference_scope='L1_completas' if ref is not None else 'suma_bloques',budget=int(metrics['budget'][0]),reference_gap=abs(reference_total-safe)/safe,fraction_left=side_fractions[0],fraction_right=side_fractions[1],near_fraction_left=near_fractions[0],near_fraction_right=near_fractions[1],mean_grid_distance_pp=float(distance[metrics['positive']].mean()),positive_left=int((metrics['positive']&left).sum()),positive_right=int((metrics['positive']&right).sum()),distinct=int(metrics['distinct'][0]),missing_L1=int((~np.isfinite(values)).sum()))


def threshold_counts(continuous):
    """Sensibilidad descriptiva del mismo testigo; no se calculan nuevas p."""
    base=[r for r in continuous if r['reason']=='included' and r['reference_gap']<=.05+1e-12 and min(r['positive_left'],r['positive_right'])>=4 and r['distinct']>=3]
    return [dict(method=method,balance_tolerance=tolerance,minimum_fraction=fraction,step=500,grid_percent=.5,matches=sum(r['balance_error']<=tolerance+1e-12 and min(r[prefix+'fraction_left'],r[prefix+'fraction_right'])>=fraction-1e-12 for r in base)) for method,prefix in [('exact',''),('near_005pp','near_')] for tolerance in [.05,.10,.20] for fraction in [.5,.6,.75]]


def toy_record():
    values=np.array([320,700,320,660,280,720,280,720,0,0,0,0],float)
    groups=[list(range(i,i+4)) for i in [0,4,8]]
    raw=[dict(recorded_order=i+1,okr_group_id=i//4+1) for i in range(12)]
    return dict(values=values,groups=groups,valid_groups=groups,raw=raw)


def wilson(k,n):
    ci=binomtest(int(k),n).proportion_ci(method='wilson')
    return dict(rate=float(k/n),low=ci.low,high=ci.high)


def simulation(n=2000):
    r=toy_record();rng=np.random.default_rng(SEED);results=[]
    for scenario in ['exact','jitter_1_unidad','jitter_1pct','jitter_5pct','null_multinomial']:
        values=np.tile(r['values'],(n,1))
        if scenario=='jitter_1_unidad':values[:,:8]+=rng.integers(-1,2,size=(n,8))
        elif scenario.startswith('jitter_'):
            amount=.01 if scenario=='jitter_1pct' else .05
            values[:,:8]=np.rint(values[:,:8]*(1+rng.uniform(-amount,amount,size=(n,8))))
        elif scenario=='null_multinomial':
            values[:,:4]=rng.multinomial(2000,[.25]*4,size=n);values[:,4:8]=rng.multinomial(2000,[.25]*4,size=n)
        hits,_,_=M['scan'](r,values)
        error,choice=M['select_balanced'](r,values)
        positions=np.arange(12)[None,:]
        left=(positions>=choice[:,0,None])&(positions<choice[:,1,None]);right=(positions>=choice[:,1,None])&(positions<choice[:,2,None])
        metrics=M['simple_metrics'](values,left|right,1000,200,values.sum(axis=1))
        distance=np.abs(100*values/np.maximum(metrics['budget'],1)[:,None]-np.rint(200*values/np.maximum(metrics['budget'],1)[:,None])*.5)
        near=(distance<=.05+1e-12)&metrics['positive']
        soft=metrics['eligible']&(error<=.10+1e-12)
        for side in [left,right]:
            positive=metrics['positive']&side;count=positive.sum(axis=1)
            soft&=(count>=4)&((near&side).sum(axis=1)>=.6*count-1e-12)
        for method,flags in [('exact_grid',hits[:,1,0,1]),('soft_005pp_diagnostic',soft)]:
            k=int(flags.sum());results.append(dict(scenario=scenario,method=method,n=n,detected=k,**wilson(k,n)))
    return results


def write_table(path,rows,fields):
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows({k:r.get(k,'') for k in fields} for r in rows)


def run(output,public):
    protocol=json.loads(PROTOCOL.read_text())
    if protocol['seed']!=SEED:raise ValueError('Semilla distinta del protocolo')
    contrasts,summary=contrast_audit();baseline,records,gates,counts,ns=local_records()
    secondary=[];continuous=[];coverage=Counter()
    for record in records:
        known=record['values'][np.isfinite(record['values'])]
        if (known<0).any() or (known!=np.round(known)).any():raise ValueError('Revisar cantidades no enteras/no negativas antes de evaluar tramos')
        hits,witnesses,eligible=M['scan'](record,record['values'][None,:])
        if record['reason']!='included':
            for fi,family in enumerate(['grupos','bloques']):
                if eligible[fi]:coverage[record['reason']+'__'+family]+=1
                for si,step in enumerate(M['STEPS']):
                    for gi,grid in enumerate(M['GRIDS']):
                        if hits[0,fi,si,gi]:secondary.append(dict(q=record['q'],record=record['record'],reason=record['reason'],family=family,step=step,grid_percent=100/grid,missing_L1=int((~np.isfinite(record['values'])).sum()),**witnesses[fi,si,gi]))
        pair=continuous_pair(record)
        if pair:continuous.append(pair)
    simulated=simulation();thresholds=threshold_counts(continuous)
    output.mkdir(parents=True,exist_ok=True);public.mkdir(parents=True,exist_ok=True)
    result=dict(seed=SEED,gate_counts=dict(counts),local_secondary_coverage=dict(coverage),contrasts=contrasts,summary=summary,gate_details=gates,secondary=secondary,continuous=continuous,thresholds=thresholds,simulation=simulated,protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),sha256_medium=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest())
    (output/'31_auditoria_privada.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    write_table(public/'31_metodos.csv',summary,['family','method','threshold','n','selected'])
    write_table(public/'31_contrastes.csv',contrasts,['audit_family','source','module','definition','cohort','family','null','metric','tolerance','step','grid_percent','observed','expected','expected_refined','p_raw','p_holm','p_bh','p_by','mc_exceedances','mc_replicates','mc_tail_low','mc_tail_high'])
    coverage_rows=[dict(reason=reason,n=n,local_groups=coverage[reason+'__grupos'],local_blocks=coverage[reason+'__bloques']) for reason,n in counts.items()]
    write_table(public/'31_cobertura.csv',coverage_rows,['reason','n','local_groups','local_blocks'])
    write_table(public/'31_candidatos_secundarios.csv',secondary,['q','record','reason','family','step','grid_percent','missing_L1','scope','reference_scope','first','cut','last','total','left','right','error','budget','fraction','fraction_left','fraction_right','distinct'])
    write_table(public/'31_perfiles_continuos.csv',continuous,['q','record','reason','left_first','right_first','last','left','right','balance_error','reference_scope','budget','reference_gap','fraction_left','fraction_right','near_fraction_left','near_fraction_right','mean_grid_distance_pp','positive_left','positive_right','distinct','missing_L1'])
    write_table(public/'31_sensibilidad_umbrales.csv',thresholds,['method','balance_tolerance','minimum_fraction','step','grid_percent','matches'])
    write_table(public/'31_simulacion.csv',simulated,['scenario','method','n','detected','rate','low','high'])
    print(json.dumps(dict(gate_counts=dict(counts),local_secondary_coverage=dict(coverage),secondary_quipus=sorted({r['q'] for r in secondary}),summary=summary,simulation=simulated),ensure_ascii=False,indent=2))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/quipu-auditoria-checks'))
    parser.add_argument('--summary-dir',type=Path,default=DATA/'auditoria-checks')
    args=parser.parse_args();run(args.output,args.summary_dir)
