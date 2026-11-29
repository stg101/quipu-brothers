#!/usr/bin/env python3
"""Vectores descriptivos con cobertura por rasgo; piezas dañadas no se imputan."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import runpy

import numpy as np
from scipy.stats import rankdata

ROOT=Path(__file__).resolve().parents[1]
M=runpy.run_path(str(ROOT/'analisis/32_busqueda_ampliada.py'),run_name='partial35_base')
FEATURES={
 'adjacent_pair_fraction':('repeticion','Pares intragrupo,error simétrico<=10%,cantidades>=10'),
 'trio_fraction':('repeticion','Tríos intragrupo,max/min-1<=10%,cantidades>=10'),
 'trio_larger_fraction':('repeticion','Trío+mayor intragrupo,margen10%,cuarto>=1.25*media,en ambas orientaciones'),
 'state_pairs_fraction':('pares','Ventanas6 con tres pares distintos;regla21,tolerancia20%'),
 'state_order_fraction':('pares','Lo anterior y medias en orden mayor-menor-intermedio,o reversa;descriptivo sin contraste nuevo'),
 'start_pair_error':('extremos','Error simétrico de las dos primeras cuerdas registradas,conocidas>=10'),
 'final_pair_error':('extremos','Error simétrico de las dos últimas cuerdas registradas,conocidas>=10'),
 'mult10_fraction':('reparto','Fracción de cantidades observadas>=10 que son múltiplos10;no etiqueta planificación'),
 'H6_full_rho':('perfil','Máxima correlación ordinal de6sumas completas conH6,ambas orientaciones;no identifica categorías'),
 'H6_partial_rho':('perfil','Máxima correlación en4/5posiciones conocidas de una ventana6,faltantes preservan lugar;no comparable directamente al perfil completo'),
 'color_switch_fraction':('color','Cambios entre colores completos de cuerdas consecutivas;independiente del valor numérico'),
 'compound_color_fraction':('color','Fracción de códigos completos con: o -;no significado semántico del color'),
 'color_ABAB4_fraction':('color','Cuatro cuerdas consecutivas A-B-A-B con A!=B;descriptor sin contraste nuevo'),
 'attachment_R_fraction':('construccion','R/(R+V) entre amarres registrados;otros códigos no equivalen aV'),
 'twist_S_fraction':('construccion','S/(S+Z) del campoTWIST;no dirección de nudo'),
 'subsidiaries_per_L1_recorded':('jerarquia','Número deL2 registradas/L1;0significa ninguna registrada,no ausencia física probada'),
 'parent_L2_equal_fraction':('jerarquia','Padres observados iguales a suma de hijasL2 totalmente observadas/relaciones evaluables'),
 'observed_gap_max_over_median':('geometria','Máximo/mediana de>=2huecos medidos disponibles;subconjunto observado,no máximo real garantizado'),
}


def error(a,b):
    return 2*abs(a-b)/(abs(a)+abs(b)) if abs(a)+abs(b)>0 else None


def evaluate(record):
    values=record['values'];raw=record['raw'];n=len(values);features={};availability={};support={}
    def put(name,value,status='observado',**basis):
        features[name]=float(value) if value is not None else None
        availability[name]=status if value is None else 'observado'
        support[name]=basis
    def windows(width,within):
        starts=[]
        if within:
            for g in record['valid_groups']:
                starts.extend(range(int(g[0]),int(g[-1])-width+2))
        else:starts=list(range(max(n-width+1,0)))
        w=np.array([values[i:i+width] for i in starts],float).reshape(-1,width)
        known=np.isfinite(w).all(axis=1);eligible=known&(w>=10).all(axis=1)
        reason='no_aplica' if not starts else 'no_evaluable' if not known.any() else 'fuera_rango' if not eligible.any() else 'observado'
        return w[eligible],dict(possible=len(starts),observed=int(known.sum()),eligible=int(eligible.sum())),reason
    w,basis,reason=windows(2,True)
    put('adjacent_pair_fraction',np.mean(M['M']['BLOCKS']['error'](w[:,0],w[:,1])<=.1+1e-12) if len(w) else None,reason,**basis)
    w,basis,reason=windows(3,True)
    put('trio_fraction',np.mean(w.max(axis=1)<=1.1*w.min(axis=1)+1e-9) if len(w) else None,reason,**basis)
    w,basis,reason=windows(4,True)
    if len(w):
        a=w[:,:3];b=w[:,1:]
        hit=((a.max(axis=1)<=1.1*a.min(axis=1)+1e-9)&(w[:,3]>=1.25*a.mean(axis=1)))|((b.max(axis=1)<=1.1*b.min(axis=1)+1e-9)&(w[:,0]>=1.25*b.mean(axis=1)))
        fraction=float(hit.mean())
    else:fraction=None
    put('trio_larger_fraction',fraction,reason,**basis)
    w,basis,reason=windows(6,False)
    if len(w):
        a=w[:,::2];b=w[:,1::2];means=(a+b)/2
        distinct=np.ones(len(w),bool)
        for i,j in [(0,1),(0,2),(1,2)]:distinct&=M['M']['BLOCKS']['error'](means[:,i],means[:,j])>=.1-1e-12
        pairs=distinct&(M['M']['BLOCKS']['error'](a,b).max(axis=1)<=.2+1e-12)
        ranks=rankdata(means,axis=1)
        ordered=(ranks==[3,1,2]).all(axis=1)|(ranks==[2,1,3]).all(axis=1)
        fraction=float(pairs.mean());ordered_fraction=float((pairs&ordered).mean())
    else:fraction=ordered_fraction=None
    put('state_pairs_fraction',fraction,reason,**basis)
    put('state_order_fraction',ordered_fraction,reason,**basis)
    for name,indices in [('start_pair_error',range(2)),('final_pair_error',range(max(0,n-2),n))]:
        pair=values[list(indices)] if n>=2 else np.array([])
        known=len(pair)==2 and np.isfinite(pair).all();eligible=known and (pair>=10).all()
        put(name,error(*pair) if eligible else None,'no_aplica' if n<2 else 'no_evaluable' if not known else 'fuera_rango',possible=int(n>=2),observed=int(known),eligible=int(eligible))
    positive=values[np.isfinite(values)&(values>=10)]
    put('mult10_fraction',np.mean(positive%10==0) if len(positive) else None,'fuera_rango' if np.isfinite(values).any() else 'no_evaluable',possible=n,observed=int(np.isfinite(values).sum()),eligible=len(positive))
    group_sums=[];valid_ids=[]
    for g in record['groups']:
        v=values[g];group_sums.append(float(v.sum()) if np.isfinite(v).all() else np.nan)
        gid=raw[g[0]]['okr_group_id'];valid_ids.append(gid is not None and gid>0)
    group_sums=np.array(group_sums);best={'H6_full_rho':None,'H6_partial_rho':None};details={};counts={key:0 for key in best}
    for start in range(max(len(group_sums)-5,0)):
        if not all(valid_ids[start:start+6]):continue
        segment=group_sums[start:start+6];known=np.isfinite(segment);count=int(known.sum())
        if count<4:continue
        name='H6_full_rho' if count==6 else 'H6_partial_rho'
        ranks=rankdata(segment[known]);norm=np.linalg.norm(ranks-ranks.mean())
        if norm==0:continue
        scores=[]
        for reference in [M['H6'],M['H6'][::-1]]:
            target=rankdata(reference[known]);denom=norm*np.linalg.norm(target-target.mean())
            scores.append(float((ranks-ranks.mean())@(target-target.mean())/denom))
        rho=float(np.clip(max(scores),-1,1));counts[name]+=1
        if best[name] is None or rho>best[name]:
            best[name]=rho;details[name]=dict(first=raw[record['groups'][start][0]]['recorded_order'],last=raw[record['groups'][start+5][-1]]['recorded_order'],known_groups=count,known_positions='/'.join(str(i+1) for i in np.flatnonzero(known)))
    for name in best:put(name,best[name],'no_aplica' if len(group_sums)<6 else 'no_evaluable',evaluated_windows=counts[name],**details.get(name,{}))
    return features,availability,support


def extra_features(rec,record,cache):
    values={};availability={};support={};raw=record['raw'];n=len(raw)
    def put(name,value,status,**basis):
        values[name]=float(value) if value is not None else None
        availability[name]='observado' if value is not None else status;support[name]=basis
    colors=[c['color_pattern'].strip() if c['color_status']=='complete' and c['color_pattern'] and c['color_pattern'].strip() else None for c in raw]
    pairs=[(a,b) for a,b in zip(colors,colors[1:]) if a is not None and b is not None]
    put('color_switch_fraction',np.mean([a!=b for a,b in pairs]) if pairs else None,'no_evaluable',possible=max(n-1,0),observed=len(pairs),eligible=len(pairs))
    known=[c for c in colors if c is not None]
    put('compound_color_fraction',np.mean([':' in c or '-' in c for c in known]) if known else None,'no_evaluable',possible=n,observed=len(known),eligible=len(known))
    windows=[colors[i:i+4] for i in range(max(n-3,0)) if all(c is not None for c in colors[i:i+4])]
    put('color_ABAB4_fraction',np.mean([w[0]==w[2] and w[1]==w[3] and w[0]!=w[1] for w in windows]) if windows else None,'no_aplica' if n<4 else 'no_evaluable',possible=max(n-3,0),observed=len(windows),eligible=len(windows))
    physical=[cache['ocord'].get(c['cord_id'],{}) for c in raw]
    for name,field,choices in [('attachment_R_fraction','ATTACHMENT_TYPE',['R','V']),('twist_S_fraction','TWIST',['S','Z'])]:
        observed=[p[field] for p in physical if p.get(field) in choices]
        put(name,observed.count(choices[0])/len(observed) if observed else None,'no_evaluable',possible=n,observed=len(observed),eligible=len(observed))
    put('subsidiaries_per_L1_recorded',len(rec['l2'])/n if n else None,'no_aplica',possible=n,observed=len(rec['l2']),eligible=n)
    children={}
    for child in rec['l2']:children.setdefault(child['parent_cord_id'],[]).append(child)
    parent_index={c['cord_id']:i for i,c in enumerate(raw)};evaluable=equal=possible=0
    for parent,items in children.items():
        if parent not in parent_index:continue
        possible+=1;pv=record['values'][parent_index[parent]]
        if not np.isfinite(pv):continue
        usable=[]
        for child in items:
            p=cache['ocord'].get(child['cord_id']);v=child['total_value']
            if p is None or not M['L']['usable_termination'](p['TERMINATION']) or v is None or not np.isfinite(v) or v<0:break
            usable.append(v)
        if len(usable)!=len(items):continue
        evaluable+=1;equal+=int(sum(usable)==pv)
    put('parent_L2_equal_fraction',equal/evaluable if evaluable else None,'no_aplica' if not possible else 'no_evaluable',possible=possible,observed=evaluable,eligible=evaluable)
    clusters={g['CLUSTER_ID']:g for g in cache['clusters'].get(rec['quipu_id'],[])};gaps=[]
    for before,after in zip(record['groups'],record['groups'][1:]):
        a=clusters.get(raw[before[0]]['okr_group_id']);b=clusters.get(raw[after[0]]['okr_group_id'])
        try:gap=float(b['START_POSITION'])-float(a['END_POSITION'])
        except (TypeError,KeyError,ValueError):continue
        if np.isfinite(gap) and gap>=0:gaps.append(gap)
    median=float(np.median(gaps)) if len(gaps)>=2 else None
    put('observed_gap_max_over_median',max(gaps)/median if median is not None and median>0 else None,'base_nula' if median==0 else 'no_aplica' if len(record['groups'])<3 else 'no_evaluable',possible=max(len(record['groups'])-1,0),observed=len(gaps),eligible=len(gaps))
    return values,availability,support


def run(output):
    baseline,_,ns=M['L']['load_records']();primary={(r['q'],r['record']) for r in baseline}
    med=ns['connect_ro'](ns['MED_DB']);large=ns['connect_ro'](ns['LRG_DB'])
    med.execute('PRAGMA query_only=ON');large.execute('PRAGMA query_only=ON')
    cache=ns['preload_large_cache'](large);rows=[];masks=[];supports=[];excluded=0
    for rec in ns['load_medium_records'](med):
        rec['l1'].sort(key=lambda c:(c['recorded_order'],c['cord_id']))
        st=ns['analyze_record_full'](rec,cache)
        if rec['quipu_id'] in M['L']['EXCLUDE'] or st['coding_artifact_flag']:excluded+=1;continue
        raw=rec['l1'];index={c['cord_id']:i for i,c in enumerate(raw)}
        groups=[[index[c['cord_id']] for c in group] for _,group in itertools.groupby(raw,key=lambda c:c['okr_group_id'])]
        physical=[cache['ocord'].get(c['cord_id']) for c in raw];values=[]
        for c,p in zip(raw,physical):
            value=c['total_value']
            usable=p is not None and M['L']['usable_termination'](p['TERMINATION']) and value is not None and np.isfinite(value) and value>=0 and value==round(value)
            values.append(float(value) if usable else np.nan)
        record=dict(values=np.array(values),raw=raw,groups=groups,valid_groups=[g for g in groups if raw[g[0]]['okr_group_id'] is not None and raw[g[0]]['okr_group_id']>0])
        features,availability,basis=evaluate(record)
        extra,extra_availability,extra_basis=extra_features(rec,record,cache)
        features.update(extra);availability.update(extra_availability);basis.update(extra_basis)
        key=dict(q=rec['quipu_id'],record=rec['record_index'])
        meta=dict(**key,in_primary=(key['q'],key['record']) in primary,n_L1=len(raw),observed_L1=int(np.isfinite(record['values']).sum()),unobserved_L1=int((~np.isfinite(record['values'])).sum()))
        rows.append(dict(**meta,**features));masks.append(dict(**key,**availability))
        for name,detail in basis.items():supports.append(dict(**key,feature=name,availability=availability[name],**detail))
    med.close();large.close();output.mkdir(parents=True,exist_ok=True)
    M['write_csv'](output/'35_vectores_parciales.csv',rows,['q','record','in_primary','n_L1','observed_L1','unobserved_L1',*FEATURES])
    M['write_csv'](output/'35_disponibilidad.csv',masks,['q','record',*FEATURES])
    M['write_csv'](output/'35_soporte.csv',supports,['q','record','feature','availability','possible','observed','eligible','evaluated_windows','first','last','known_groups','known_positions'])
    summary=[]
    for name in FEATURES:
        eligible=[r for r in rows if r[name] is not None]
        summary.append(dict(feature=name,evaluable=len(eligible),primary=sum(r['in_primary'] for r in eligible),outside_primary=sum(not r['in_primary'] for r in eligible)))
    M['write_csv'](output/'35_cobertura.csv',summary,['feature','evaluable','primary','outside_primary'])
    schema=dict(status='Vectores descriptivos,no nuevos clusters ni pruebas de significación',features={name:dict(family=family,definition=definition) for name,(family,definition) in FEATURES.items()},missing='CSV vacío corresponde aNA;disponibilidad separa no_aplica/no_evaluable/fuera_rango de observado=0',warning='H6 parcial conserva posiciones pero con4grupos puede dar rho1 por azar con facilidad;no mezclar conH6 completo ni interpretar como categorías identificadas. p-valores anteriores no se transfieren.',rows=len(rows),artifact_excluded=excluded,sha256_medium=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest())
    (output/'35_esquema.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(rows=len(rows),artifact_excluded=excluded,coverage=summary),ensure_ascii=False,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--summary-dir',type=Path,default=ROOT/'recursos/equipo/notas/datos/vectores-parciales')
    args=p.parse_args();run(args.summary_dir)
