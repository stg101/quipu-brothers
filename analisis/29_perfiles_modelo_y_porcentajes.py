#!/usr/bin/env python3
"""Cruce descriptivo de indicadores auditados; sin puntuación ni nueva inferencia."""
import argparse
import csv
import json
import hashlib
import runpy
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
MODEL_RATES=frozenset(Fraction(v,40) for v in (40,60,120,150,200,240,400,500))
PROPOSED_RATES=MODEL_RATES|{Fraction(5,2)}
TOP5=('QU0552','QU0184','QU0242','QU0051','QU0032')
PRIOR_INDICATORS=('H6_canonico','artesanos_tres_iguales_tol0','productores_tres_iguales_uno_mayor_tol10','tres_pares_estatales_tol20','reserva_terminal_tol10')


def percentage_fit(values,step=500,rates=MODEL_RATES,tolerance=Fraction(0)):
    """El catálogo se expresa en puntos porcentuales; comparación racional exacta."""
    if step not in (500,1000):raise ValueError('Pasos de referencia declarados:500/1000')
    if len(values)<4 or any(not np.isfinite(v) or v<=0 or v!=int(v) for v in values):raise ValueError('Cuatro cantidades positivas enteras observadas requeridas')
    values=[int(v) for v in values];total=sum(values);budget=((total+step//2)//step)*step
    if budget<1000 or Fraction(abs(total-budget),budget)>Fraction(1,20):return None
    percentages=[Fraction(100*v,budget) for v in values]
    closest=[min(rates,key=lambda rate:(abs(rate-p),rate)) for p in percentages]
    hits=[abs(p-r)<=tolerance for p,r in zip(percentages,closest)]
    found={r for r,hit in zip(closest,hits) if hit}
    fraction=Fraction(sum(hits),len(values))
    return dict(total=total,budget=budget,gap=float(Fraction(abs(total-budget),budget)),fraction=float(fraction),n_rates=len(found),rates=sorted(float(v) for v in found),hit=fraction>=Fraction(3,5) and len(found)>=3)


def inside_blocks(unit,witness,record):
    if witness is None:return False
    if 'positions' in unit:positions=unit['positions']
    elif unit['scope']=='L1_completas':positions=range(len(record['raw']))
    else:positions=record['groups'][unit['group']-1]
    def used(order):return witness['left_orders'][0]<=order<=witness['left_orders'][1] or witness['right_orders'][0]<=order<=witness['right_orders'][1]
    return all(used(record['raw'][i]['recorded_order']) for i in positions)


def block_units(record,witness):
    """Dos unidades completas del testigo28; nunca seleccionar solo sus tasas favorables."""
    if witness is None or witness['error']>.10+1e-12:return []
    result=[]
    for label,field in [('bloque_A','left_orders'),('bloque_B','right_orders')]:
        start,end=witness[field]
        positions=[i for i,r in enumerate(record['raw']) if start<=r['recorded_order']<=end]
        values=record['values'][positions]
        if not np.isfinite(values).all():raise ValueError('Bloque observado incompleto')
        positive=values[values>0]
        if len(positive)>=4:result.append(dict(scope=label,group=None,positions=positions,values=positive.tolist()))
    return result


def run(output,root_audit=Path('/tmp/quipu-bootcamp-audit')):
    loader=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='profile29_loader')
    records,_,ns=loader['load_records']();record_index={(r['q'],r['record']):r for r in records}
    cross=runpy.run_path(str(ROOT/'analisis/25_cruce_bootcamp_color_region_convergencia.py'),run_name='profile29_prior')
    old_records=cross['load_clean_records_and_geo']()[0]
    merged=cross['merge_prior_audits'](old_records,root_audit/'r6-corregida/14_patrones_modelo_huanuco_nulos.json',root_audit/'local/20_categorias_locales_bootcamp.json',root_audit/'state-b4999/21_arquitectura_estatal_bootcamp.json')
    old_index={(r['q'],r['rec']):r for r in merged}
    budgets=json.loads(Path('/tmp/quipu-millares-porcentajes/27_detalle_privado.json').read_text())
    blocks=json.loads(Path('/tmp/quipu-bloques-contiguos/28_detalle_privado.json').read_text())
    for field,path in [('sha256_medium',ns['MED_DB']),('sha256_large',ns['LRG_DB'])]:
        if hashlib.sha256(path.read_bytes()).hexdigest()!=blocks[field]:raise ValueError('El corpus cambió desde la corrida28')
    block_index={(r['q'],r['record']):r for r in blocks['private_details']}
    assert set(old_index)==set(record_index)
    units={key:[] for key in record_index}
    for unit in budgets['private_units']:
        record=record_index[unit['q'],unit['record']]
        values=record['values'] if unit['scope']=='L1_completas' else record['values'][record['groups'][unit['group']-1]]
        if not np.isfinite(values).all() or values[values>0].tolist()!=unit['values']:raise ValueError('Unidad porcentual desactualizada')
        units[unit['q'],unit['record']].append(unit)
    rows=[];private_details=[]
    for key,record in record_index.items():
        prior=old_index[key];body=block_index.get(key,{});tests=body.get('observed',{}).get('bloques_internos',[])
        witness=next((t['witness'] for t in tests if t['minimum']==1000),None)
        block_error=witness['error'] if witness else None
        percentage_units=units[key]+block_units(record,witness)
        row=dict(q=key[0],record=key[1],blocks5='SI' if block_error is not None and block_error<=.05+1e-12 else 'NO' if tests else 'NE',blocks10='SI' if block_error is not None and block_error<=.10+1e-12 else 'NO' if tests else 'NE',h6_rho=prior['h6_rho'] if prior['h6_rho'] is not None else '',missing_L1=int((~np.isfinite(record['values'])).sum()))
        for indicator in PRIOR_INDICATORS:row[indicator]='SI' if prior['hits'][indicator] else 'NO' if prior['elig'][indicator] else 'NE'
        integer_matches=[u for u in units[key] if u['scope']=='grupos_completos' and u['budget']>=1000 and u['relative_gap']<=.05+1e-12 and u['distinct']>=3 and u['fraction_integer']>=.6-1e-12]
        row['integer_percent_millar27']='SI' if integer_matches else 'NO' if units[key] else 'NE'
        details=[]
        for step in (1000,500):
            for catalog,rates in [('model',MODEL_RATES),('proposal_2_5',PROPOSED_RATES)]:
                for tolerance in (Fraction(0),Fraction(1,4)):
                    suffix=f'{catalog}_step{step}_pp{float(tolerance):g}'
                    candidates=[]
                    for u in percentage_units:
                        fit=percentage_fit(u['values'],step,rates,tolerance)
                        if fit is not None:candidates.append(dict(scope=u['scope'],group=u['group'],inside=bool(block_error is not None and block_error<=.10+1e-12 and inside_blocks(u,witness,record)),**fit))
                    hits=[c for c in candidates if c['hit']]
                    best=max(candidates,key=lambda c:(c['fraction'],c['n_rates'],-c['gap'])) if candidates else None
                    row[suffix]='SI' if hits else 'NO' if candidates else 'NE'
                    row[suffix+'_same_blocks']='SI' if any(c['inside'] for c in hits) else 'NO' if any(c['inside'] for c in candidates) else 'NE'
                    if step==500 and catalog=='model':
                        row[suffix+'_best_fraction']=best['fraction'] if best else ''
                        row[suffix+'_best_budget']=best['budget'] if best else ''
                        row[suffix+'_best_rates']=' / '.join(map(str,best['rates'])) if best else ''
                    details.append(dict(variant=suffix,best=best,hits=hits))
        rows.append(row);private_details.append(dict(q=key[0],record=key[1],variants=details))
    candidates=[r for r in rows if r['blocks10']=='SI' or r['q'] in TOP5]
    output.mkdir(parents=True,exist_ok=True)
    result=dict(kind='descriptivo_sin_clasificador_validado',rows=rows,candidates=candidates,private_details=private_details,model_rates=sorted(map(float,MODEL_RATES)),proposal_rates=sorted(map(float,PROPOSED_RATES)))
    (output/'29_perfiles_privados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(n=len(rows),candidates=len(candidates),model_rates=result['model_rates'],intersections={str(tol):[r['q'] for r in rows if r['blocks'+tol]=='SI' and r['integer_percent_millar27']=='SI'] for tol in ['5','10']},model_percentage_matches={k:[r['q'] for r in candidates if r[k]=='SI'] for k in ['model_step1000_pp0','model_step500_pp0','model_step500_pp0.25','proposal_2_5_step500_pp0','proposal_2_5_step500_pp0.25']}),ensure_ascii=False,indent=2),flush=True)
    return result


def publish(result,output):
    output.mkdir(parents=True,exist_ok=True)
    fields=['q','record','blocks5','blocks10','h6_rho','missing_L1',*PRIOR_INDICATORS,'integer_percent_millar27']
    for step in (1000,500):
        for catalog in ('model','proposal_2_5'):
            for tolerance in (0.,.25):
                name=f'{catalog}_step{step}_pp{tolerance:g}'
                fields.extend([name,name+'_same_blocks'])
                if step==500 and catalog=='model':fields.extend([name+'_best_fraction',name+'_best_budget',name+'_best_rates'])
    with (output/'29_perfiles_candidatos.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows({k:r.get(k,'') for k in fields} for r in result['candidates'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/quipu-perfiles-modelo'))
    parser.add_argument('--audit-root',type=Path,default=Path('/tmp/quipu-bootcamp-audit'))
    parser.add_argument('--summary-dir',type=Path)
    args=parser.parse_args();result=run(args.output,args.audit_root)
    if args.summary_dir:publish(result,args.summary_dir)
