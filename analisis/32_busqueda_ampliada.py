#!/usr/bin/env python3
"""Todos los bloques contiguos, referencias y repartos aproximados: selección conjunta."""
import argparse
import csv
import hashlib
import json
import runpy
import time
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path

import numpy as np
from scipy.stats import rankdata,false_discovery_control

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=Path(__file__).with_name('32_protocolo_busqueda_ampliada.json')
M=runpy.run_path(str(ROOT/'analisis/30_repartos_sencillos.py'),run_name='expanded32_base')
L=runpy.run_path(str(ROOT/'analisis/21_arquitectura_estatal_bootcamp.py'),run_name='expanded32_loader')
SEED=2026112932
VARIANTS=[(ref,step,grid) for ref in ['por_bloque','suma_bloques','L1_completas'] for step in [1000,500] for grid in [100,200,400]]
FAMILIES=['reparto','reparto_con_motivo_localizado']
H6=np.array([360,440,240,180,40,120])


def prefix(array):
    return np.pad(np.cumsum(array,axis=1),((0,0),(1,0)))


def motif_prefixes(record,values,run):
    """Recalcula motivos en cada réplica; ventanas de cuerdas y grupos separadas."""
    n=values.shape[1];r=len(values);out={}
    within={width:np.zeros(max(n-width+1,0),bool) for width in [3,4]}
    for group in run:
        for width in within:
            for i in range(int(group[0]),int(group[-1])-width+2):within[width][i]=True
    for width in [3,4,6]:
        if n<width:continue
        windows=np.lib.stride_tricks.sliding_window_view(values,width,axis=1)
        valid=np.isfinite(windows).all(axis=2)&(windows>=10).all(axis=2)
        if width==3:
            good=valid&within[3][None,:]&(windows.max(axis=2)<=1.10*windows.min(axis=2)+1e-9)
            out['trio']=(width,prefix(good))
        elif width==4:
            a=windows[:,:,:3];b=windows[:,:,1:]
            direct=(a.max(axis=2)<=1.10*a.min(axis=2)+1e-9)&(windows[:,:,3]>=1.25*a.mean(axis=2))
            reverse=(b.max(axis=2)<=1.10*b.min(axis=2)+1e-9)&(windows[:,:,0]>=1.25*b.mean(axis=2))
            out['trio_mayor']=(width,prefix(valid&within[4][None,:]&(direct|reverse)))
        else:
            a=windows[:,:,::2];b=windows[:,:,1::2];means=(a+b)/2
            distinct=np.ones(valid.shape,bool)
            for i,j in [(0,1),(0,2),(1,2)]:distinct&=M['BLOCKS']['error'](means[:,:,i],means[:,:,j])>=.10-1e-12
            good=valid&distinct&(M['BLOCKS']['error'](a,b).max(axis=2)<=.20+1e-12)
            out['tres_pares']=(width,prefix(good))
    if len(run)>=6:
        sums=np.stack([values[:,g].sum(axis=1) for g in run],axis=1)
        windows=np.lib.stride_tricks.sliding_window_view(sums,6,axis=1)
        ranked=rankdata(windows,axis=2)-3.5;norm=np.linalg.norm(ranked,axis=2)
        target=rankdata(H6)-3.5;target=target/np.linalg.norm(target)
        fwd=np.divide(ranked@target,norm,out=np.zeros_like(norm),where=norm>0)
        rev=np.divide(ranked@target[::-1],norm,out=np.zeros_like(norm),where=norm>0)
        out['H6']=(6,prefix((norm>0)&(np.maximum(fwd,rev)>=.85-1e-12)))
    return out


def query_motifs(features,a,e,s,t):
    result={}
    for name,(width,p) in features.items():
        lo,hi=(s,t) if name=='H6' else (a,e)
        result[name]=(p[:,hi-width+1]-p[:,lo]>0) if hi-lo>=width else np.zeros(len(p),bool)
    return result


def grid_prefixes(values,total,step,grid):
    """Suficientes para cualquier corte de esta unidad; no redondea las partes."""
    budget=((np.asarray(total,dtype=np.int64)+step//2)//step)*step
    safe=np.maximum(budget,1)
    positive=values>0
    coordinate=values*grid/safe[:,None]
    residual=np.abs(coordinate-np.rint(coordinate))
    near=positive&(residual<=.10+1e-10)
    return dict(budget=budget,eligible=(budget>=1000)&(np.abs(total-budget)<=.05*safe+1e-9),near=prefix(near),distance=prefix(np.where(positive,residual,0)),positive=prefix(positive),exact=prefix(positive&(residual<=1e-10)))


def slice_metrics(g,lo,hi):
    n=g['positive'][:,hi]-g['positive'][:,lo]
    return (g['near'][:,hi]-g['near'][:,lo])/np.maximum(n,1),(g['distance'][:,hi]-g['distance'][:,lo])/np.maximum(n,1),n


def better(cov,dist,old_cov,old_dist):
    return (cov>old_cov)|((cov==old_cov)&(dist<old_dist))


def scan(record,values,balance=.10,collect=False):
    """El mismo óptimo para observados y nulos;18 variantes×2 familias."""
    r=len(values);best_cov=np.full((r,2),-1.);best_dist=np.ones((r,2))
    hits=np.zeros((r,len(VARIANTS),2),bool);witnesses={}
    full=np.isfinite(record['values']).all();fulltotal=values.sum(axis=1) if full else None
    for run in M['BLOCKS']['prepare'](record)['runs']:
        bounds=np.array([int(g[0]) for g in run]+[int(run[-1][-1])+1]);m=len(run)
        a0,e0=bounds[0],bounds[-1];v=values[:,a0:e0]
        sums=prefix(v);positive=prefix(v>0)
        features=motif_prefixes(record,values,run)
        local_cache={};full_cache={}
        if full:
            for step in [1000,500]:
                for grid in [100,200,400]:full_cache[step,grid]=grid_prefixes(v,fulltotal,step,grid)
        def local(s,t,step,grid):
            key=(s,t,step,grid)
            if key not in local_cache:
                x,z=bounds[s]-a0,bounds[t]-a0
                g=grid_prefixes(v[:,x:z],sums[:,z]-sums[:,x],step,grid)
                f,d,n=slice_metrics(g,0,z-x)
                local_cache[key]=(f,d,n,g['eligible'],g['budget'],g['exact'][:,-1]/np.maximum(n,1))
            return local_cache[key]
        for s in range(m-1):
            for t in range(s+2,m+1):
                a,e=int(bounds[s]),int(bounds[t]);x,z=a-a0,e-a0
                if e-a<8:continue
                unit=v[:,x:z];pos=unit>0
                lo=np.min(np.where(pos,unit,np.inf),axis=1);hi=np.max(unit,axis=1)
                distinct3=(pos&(unit>lo[:,None])&(unit<hi[:,None])).any(axis=1)
                local_flags=query_motifs(features,a,e,s,t)
                has_motif=np.logical_or.reduce(list(local_flags.values())) if local_flags else np.zeros(r,bool)
                shared={}
                for c in range(s+1,t):
                    cut=int(bounds[c]);y=cut-a0
                    if cut-a<4 or e-cut<4:continue
                    left=sums[:,y]-sums[:,x];right=sums[:,z]-sums[:,y]
                    nleft=positive[:,y]-positive[:,x];nright=positive[:,z]-positive[:,y]
                    error=M['BLOCKS']['error'](left,right)
                    base=distinct3&(left>=1000)&(right>=1000)&(nleft>=4)&(nright>=4)&(error<=balance+1e-12)
                    if not base.any():continue
                    for vi,(ref,step,grid) in enumerate(VARIANTS):
                        if ref=='L1_completas' and not full:continue
                        if ref=='por_bloque':
                            fl,dl,_,el,bl,exactl=local(s,c,step,grid)
                            fr,dr,_,er,br,exactr=local(c,t,step,grid)
                            eligible=base&el&er
                        else:
                            if ref=='L1_completas':g=full_cache[step,grid];u,w,j=x,z,y
                            else:
                                key=(step,grid)
                                if key not in shared:shared[key]=grid_prefixes(unit,left+right,step,grid)
                                g=shared[key];u,w,j=0,e-a,cut-a
                            fl,dl,_=slice_metrics(g,u,j);fr,dr,_=slice_metrics(g,j,w)
                            eligible=base&g['eligible'];bl=br=g['budget']
                            exactl=(g['exact'][:,j]-g['exact'][:,u])/np.maximum(nleft,1)
                            exactr=(g['exact'][:,w]-g['exact'][:,j])/np.maximum(nright,1)
                        coverage=np.round(np.minimum(fl,fr),12);distance=np.round((dl+dr)/2,12)
                        for fi in range(2):
                            valid=eligible if fi==0 else eligible&has_motif
                            cov=np.where(valid,coverage,-1.);dist=np.where(valid,distance,1.)
                            hits[:,vi,fi]|=valid&(coverage>=.60-1e-12)
                            improved=better(cov,dist,best_cov[:,fi],best_dist[:,fi])
                            best_cov[improved,fi]=cov[improved];best_dist[improved,fi]=dist[improved]
                            if collect and valid[0]:
                                key=(vi,fi);old=witnesses.get(key)
                                if old is None or better(cov[0],dist[0],old['coverage'],old['distance']):
                                    witnesses[key]=dict(variant=vi,family=FAMILIES[fi],reference=ref,step=step,grid_percent=100/grid,start_index=a,cut_index=cut,end_index=e,first=record['raw'][a]['recorded_order'],left_last=record['raw'][cut-1]['recorded_order'],cut=record['raw'][cut]['recorded_order'],last=record['raw'][e-1]['recorded_order'],left=int(left[0]),right=int(right[0]),balance_error=float(error[0]),budget_left=int(bl[0]),budget_right=int(br[0]),fraction_left=float(fl[0]),fraction_right=float(fr[0]),coverage=float(cov[0]),distance=float(dist[0]),exact_left=float(exactl[0]),exact_right=float(exactr[0]),positive_left=int(nleft[0]),positive_right=int(nright[0]),motifs=[name for name,flags in local_flags.items() if flags[0]])
    return best_cov,best_dist,hits,witnesses


def null_exceeds(cov,dist,observed_cov,observed_dist):
    return (cov>observed_cov)|((cov==observed_cov)&(dist<=observed_dist))


def evaluate_record(index,record,b,chunk):
    observed_cov,observed_dist,observed_hits,witnesses=scan(record,record['values'][None,:],collect=True)
    profiles=[];flags_by_null={}
    for ni,null in enumerate(['valores_cuerdas','grupos_compatibles']):
        rng=np.random.default_rng(np.random.SeedSequence([SEED,index,ni]))
        matrix=M['BLOCKS']['permute'](record,null,b,rng)
        covs=[observed_cov];dists=[observed_dist];hit_arrays=[observed_hits]
        for start in range(1,b+1,chunk):
            cov,dist,hits,_=scan(record,matrix[start:start+chunk])
            covs.append(cov);dists.append(dist);hit_arrays.append(hits)
        cov=np.concatenate(covs);dist=np.concatenate(dists);hits=np.concatenate(hit_arrays)
        flags_by_null[null]=hits
        for fi,family in enumerate(FAMILIES):
            p_ind=(1+int(null_exceeds(cov[1:,fi],dist[1:,fi],cov[0,fi],dist[0,fi]).sum()))/(b+1)
            profiles.append(dict(q=record['q'],record=record['record'],family=family,null=null,coverage=float(cov[0,fi]),distance=float(dist[0,fi]),candidate=bool(cov[0,fi]>=.6-1e-12),p_search=p_ind,B=b,invariant_score=bool(((cov[:,fi]==cov[0,fi])&(dist[:,fi]==dist[0,fi])).all())))
    detail=dict(q=record['q'],record=record['record'],missing_L1=int((~np.isfinite(record['values'])).sum()),witnesses=list(witnesses.values()))
    return profiles,detail,flags_by_null


def run(output,b=39999,chunk=1000,workers=4):
    if b<999:raise ValueError('B mínimo999')
    if chunk<1:raise ValueError('El bloque de réplicas debe ser positivo')
    p=json.loads(PROTOCOL.read_text());assert p['seed']==SEED and p['B']==39999
    records,_,ns=L['load_records']()
    totals={};profiles=[];details=[];began=time.monotonic()
    eligible_records=[r for r in records if M['BLOCKS']['prepare'](r)['runs']]
    for record in records:
        known=record['values'][np.isfinite(record['values'])]
        if (known<0).any() or (known!=np.round(known)).any():raise ValueError('Cantidades enteras no negativas requeridas')
    with ThreadPoolExecutor(max_workers=workers) as pool:
      pending={pool.submit(evaluate_record,i,record,b,chunk):i for i,record in enumerate(eligible_records)}
      for completed,future in enumerate(as_completed(pending),1):
        per_piece,detail,flag_sets=future.result();profiles.extend(per_piece);details.append(detail)
        print(f'{completed}/{len(eligible_records)} fichas; {time.monotonic()-began:.1f}s',flush=True)
        for null,hits in flag_sets.items():
            for fi in range(len(FAMILIES)):
                for vi in range(len(VARIANTS)+1):
                    flags=hits[:,vi,fi] if vi<len(VARIANTS) else hits[:,:,fi].any(axis=1)
                    key=(vi,fi,null)
                    if key not in totals:totals[key]=dict(counts=np.zeros(b+1,int),invariant=0)
                    totals[key]['counts']+=flags;totals[key]['invariant']+=int((flags==flags[0]).all())
    profiles.sort(key=lambda r:(r['q'],r['record'],r['family'],r['null']));details.sort(key=lambda r:(r['q'],r['record']))
    comparisons=[]
    for (vi,fi,null),item in sorted(totals.items()):
        counts=item['counts'];ref,step,grid=VARIANTS[vi] if vi<len(VARIANTS) else ('omnibus',0,0)
        comparisons.append(dict(family=FAMILIES[fi],reference=ref,step=step,grid_percent=100/grid if grid else 0,null=null,n=len(eligible_records),observed=int(counts[0]),expected=float(counts[1:].mean()),null_q025=float(np.quantile(counts[1:],.025)),null_q975=float(np.quantile(counts[1:],.975)),p_raw=float((1+(counts[1:]>=counts[0]).sum())/(b+1)),invariant=item['invariant'],B=b))
    for method,adjustment in [('p_holm76',L['holm']),('p_by76',lambda v:false_discovery_control(v,method='by'))]:
        for row,v in zip(comparisons,adjustment([r['p_raw'] for r in comparisons])):row[method]=float(v)
    for null in ['valores_cuerdas','grupos_compatibles']:
        rows=[r for r in profiles if r['null']==null]
        for method,adjustment in [('p_holm_candidates',L['holm']),('p_by_candidates',lambda v:false_discovery_control(v,method='by'))]:
            for row,v in zip(rows,adjustment([r['p_search'] for r in rows])):row[method]=float(v)
    result=dict(seed=SEED,B=b,n_eligible=len(eligible_records),comparisons=comparisons,profiles=profiles,details=details,seconds=time.monotonic()-began,protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),sha256_medium=hashlib.sha256(ns['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(ns['LRG_DB'].read_bytes()).hexdigest())
    output.mkdir(parents=True,exist_ok=True);(output/'32_busqueda_privada.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(n=len(eligible_records),seconds=result['seconds'],candidates=sorted({r['q'] for r in profiles if r['candidate']}),positives_holm=sum(r['p_holm76']<=.05 for r in comparisons),positives_by=sum(r['p_by76']<=.05 for r in comparisons)),ensure_ascii=False,indent=2),flush=True)
    return result


def write_csv(path,rows,fields):
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows({k:r.get(k,'') for k in fields} for r in rows)


def publish(result,output):
    output.mkdir(parents=True,exist_ok=True)
    previous=[]
    for name in ['consulta-millares/contrastes_conjuntos_24.csv','bloques-contiguos/28_contrastes.csv','repartos-sencillos/30_contrastes_primera_definicion.csv','repartos-sencillos/30_contrastes.csv']:
        with (ROOT/'recursos/equipo/notas/datos'/name).open() as f:previous.extend(list(csv.DictReader(f)))
    if len(previous)!=216:raise ValueError('Se esperan216 contrastes anteriores')
    rows=[dict(r) for r in result['comparisons']]
    for r,v in zip(rows,L['holm']([r['p_raw'] for r in rows]+[float(r['p_raw']) for r in previous])):r['p_holm292']=float(v)
    write_csv(output/'32_contrastes.csv',rows,['family','reference','step','grid_percent','null','n','observed','expected','null_q025','null_q975','p_raw','p_holm76','p_by76','p_holm292','invariant','B'])
    write_csv(output/'32_perfiles.csv',result['profiles'],['q','record','family','null','coverage','distance','candidate','p_search','p_holm_candidates','p_by_candidates','invariant_score','B'])
    examples=[]
    for item in result['details']:
        for w in item['witnesses']:
            if w['coverage']>=.6-1e-12:examples.append(dict(q=item['q'],record=item['record'],missing_L1=item['missing_L1'],**{**w,'motifs':' / '.join(w['motifs'])}))
    write_csv(output/'32_testigos.csv',examples,['q','record','family','reference','step','grid_percent','first','left_last','cut','last','start_index','cut_index','end_index','left','right','balance_error','budget_left','budget_right','fraction_left','fraction_right','coverage','distance','exact_left','exact_right','positive_left','positive_right','missing_L1','motifs'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('/tmp/quipu-busqueda-ampliada'))
    parser.add_argument('--permutations',type=int,default=39999)
    parser.add_argument('--chunk',type=int,default=1000)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--summary-dir',type=Path)
    args=parser.parse_args();result=run(args.output,args.permutations,args.chunk,args.workers)
    if args.summary_dir:publish(result,args.summary_dir)
