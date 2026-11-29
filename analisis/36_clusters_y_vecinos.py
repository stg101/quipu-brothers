#!/usr/bin/env python3
"""Clusters descriptivos y vecinos por familias con datos faltantes explícitos."""
import argparse
from collections import Counter,defaultdict
import csv
import hashlib
import json
from pathlib import Path
import runpy
import time

import numpy as np
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform,pdist
from sklearn.metrics import silhouette_score,adjusted_rand_score

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=Path(__file__).with_name('36_protocolo_clusters.json')
P=json.loads(PROTOCOL.read_text());SEED=P['seed'];CORE=P['primary_features']
SOURCE=ROOT/'recursos/equipo/notas/datos/vectores-parciales'
M=runpy.run_path(str(ROOT/'analisis/35_vectores_parciales.py'),run_name='clusters36_vectors')


def read_csv(path):
    with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))


def transform(value,name):
    if value is None:return np.nan
    x=float(value)
    if name=='subsidiaries_per_L1_recorded':return x/(1+x)
    if name=='observed_gap_max_over_median':
        z=np.log(max(x,1));return z/(1+z)
    if name.endswith('_pair_error'):return x/2
    if name.startswith('H6_'):return (x+1)/2
    return x


def enough_support(name,support):
    count=int(support.get('eligible') or 0)
    if name=='parent_L2_equal_fraction':return count>=2
    if name=='observed_gap_max_over_median':return count>=3
    if name in ['mult10_fraction','compound_color_fraction','attachment_R_fraction','twist_S_fraction','subsidiaries_per_L1_recorded']:return count>=4
    return count>=3


def distances(x,y,names,families,min_features=1,min_families=1):
    """Distancia por familias;no sustituye los desconocidos por cero."""
    numerator=np.zeros((len(x),len(y)));denominator=np.zeros_like(numerator)
    shared=np.zeros_like(numerator,int)
    for family in dict.fromkeys(families[name] for name in names):
        cols=[i for i,name in enumerate(names) if families[name]==family]
        total=np.zeros_like(numerator);count=np.zeros_like(shared)
        for j in cols:
            valid=np.isfinite(x[:,j,None])&np.isfinite(y[None,:,j])
            count+=valid;shared+=valid
            total+=np.where(valid,np.abs(x[:,j,None]-y[None,:,j]),0)
        present=count>0
        numerator+=np.divide(total,count,out=np.zeros_like(total),where=present)
        denominator+=present
    d=np.divide(numerator,denominator,out=np.full_like(numerator,np.nan),where=denominator>0)
    d[(shared<min_features)|(denominator<min_families)]=np.nan
    return d,shared,denominator.astype(int)


def dense_cohort(x,names,families):
    observed=np.isfinite(x);family_count=np.zeros(len(x),int)
    for family in set(families[name] for name in names):
        cols=[i for i,name in enumerate(names) if families[name]==family]
        family_count+=observed[:,cols].any(axis=1)
    ix=np.flatnonzero((observed.sum(axis=1)>=7)&(family_count>=4))
    if not len(ix):return ix
    d,_,_=distances(x[ix],x[ix],names,families,6,3);bad=~np.isfinite(d);np.fill_diagonal(bad,False)
    active=list(range(len(ix)))
    while active:
        counts=bad[np.ix_(active,active)].sum(axis=1)
        if counts.max()==0:break
        candidates=[active[j] for j in np.flatnonzero(counts==counts.max())]
        remove=min(candidates,key=lambda j:(observed[ix[j]].sum(),-int(ix[j])))
        active.remove(remove)
    return ix[active]


def partition(d,min_size=8):
    if len(d)<16:return [],None,np.zeros(len(d),int)
    if not np.isfinite(d).all():raise ValueError('No se puede agrupar distancias no comparables')
    grid=[];labels=[]
    for method in ['average','complete']:
        tree=linkage(squareform(d,checks=False),method=method)
        for k in range(2,min(8,len(d)-1)+1):
            y=fcluster(tree,k,criterion='maxclust');unique,counts=np.unique(y,return_counts=True)
            if len(unique)<2:continue
            score=float(silhouette_score(d,y,metric='precomputed'))
            grid.append(dict(method=method,K_requested=k,K=len(unique),silhouette=score,min_size=int(counts.min()),admissible=int(counts.min())>=min_size))
            labels.append(y)
    admissible=[j for j,r in enumerate(grid) if r['admissible']]
    if not admissible:return grid,None,np.zeros(len(d),int)
    best=min(admissible,key=lambda j:(-grid[j]['silhouette'],grid[j]['K'],grid[j]['method']))
    return grid,grid[best],labels[best]


def permute_families(x,names,families,rng):
    result=x.copy()
    for family in dict.fromkeys(families[name] for name in names):
        cols=[j for j,name in enumerate(names) if families[name]==family]
        buckets=defaultdict(list)
        for i,row in enumerate(x[:,cols]):buckets[tuple(np.isfinite(row))].append(i)
        for rows in buckets.values():
            shuffled=rng.permutation(rows)
            result[np.ix_(rows,cols)]=x[np.ix_(shuffled,cols)]
    return result


def load_inputs():
    schema=json.loads((SOURCE/'35_esquema.json').read_text())
    rows=read_csv(SOURCE/'35_vectores_parciales.csv');names=list(schema['features']);families={name:v['family'] for name,v in schema['features'].items()}
    support={(r['q'],r['record'],r['feature']):r for r in read_csv(SOURCE/'35_soporte.csv')}
    x=np.array([[transform(row[name] if row[name]!='' else None,name) for name in names] for row in rows])
    fit=x.copy()
    for i,row in enumerate(rows):
        for j,name in enumerate(names):
            if name in CORE or name in ['attachment_R_fraction','twist_S_fraction']:
                if not enough_support(name,support[row['q'],row['record'],name]):fit[i,j]=np.nan
    cols=[names.index(name) for name in CORE]
    representatives={}
    for i,row in enumerate(rows):
        known=np.isfinite(fit[i,cols]);fs=len({families[name] for name,ok in zip(CORE,known) if ok})
        quality=(fs,int(known.sum()),int(row['observed_L1'])/max(int(row['n_L1']),1),-int(row['record']))
        old=representatives.get(row['q'])
        if old is None or quality>old[0]:representatives[row['q']]=(quality,i)
    selected=np.array(sorted(v[1] for v in representatives.values()))
    return schema,rows,names,families,x,fit,selected


def references(ns,names):
    hu=ns['load_huanuco']();refs=[]
    for variant in ['base23','csv26']:
        raw=[dict(c) for c in hu['l1'] if variant=='csv26' or c['recorded_order'] not in [22,23,24]]
        index={c['cord_id']:i for i,c in enumerate(raw)}
        groups=[[index[c['cord_id']] for c in group] for _,group in __import__('itertools').groupby(raw,key=lambda c:c['okr_group_id'])]
        record=dict(raw=raw,values=np.array([c['total_value'] for c in raw],float),groups=groups,valid_groups=[g for g in groups if raw[g[0]]['okr_group_id'] is not None and raw[g[0]]['okr_group_id']>0])
        f,a,s=M['evaluate'](record)
        rec=dict(hu,l1=raw,l2=[c for c in hu['l2'] if c['parent_cord_id'] in index])
        extra,_,_=M['extra_features'](rec,record,dict(ocord={},clusters={}))
        f.update(extra)
        refs.append(dict(q='MODELO_'+variant,record='referencia',values=np.array([transform(f.get(name),name) for name in names]),scope='reconstruccion_didactica_sin_geometria_medida'))
    return refs


def run(output,private,b=499,stability=30):
    if b<199:raise ValueError('Al menos199 réplicas para diagnóstico de selección')
    schema,rows,names,families,x,fit,representatives=load_inputs()
    corecols=[names.index(name) for name in CORE]
    dense=dense_cohort(fit[representatives][:,corecols],CORE,families);cohort=representatives[dense]
    if len(cohort)<16:raise ValueError('Cobertura compartida insuficiente;no se puede ajustar esta partición')
    _,_,ns=M['M']['L']['load_records']()
    for field,path in [('sha256_medium',ns['MED_DB']),('sha256_large',ns['LRG_DB'])]:
        if schema[field]!=hashlib.sha256(path.read_bytes()).hexdigest():raise ValueError('Corpus distinto del35')
    print(f'576 fichas,{len(representatives)} representantes,{len(cohort)} en cohorte comparable',flush=True)
    rng=np.random.default_rng(SEED);views={};grid_rows=[];summaries=[];began=time.monotonic()
    for view,columns in [('estructura',CORE),('con_construccion',CORE+['attachment_R_fraction','twist_S_fraction'])]:
        indices=[names.index(name) for name in columns];z=fit[cohort][:,indices]
        d,_,_=distances(z,z,columns,families)
        grid,best,y=partition(d)
        for r in grid:grid_rows.append(dict(view=view,**r))
        null=[]
        for j in range(b):
            shuffled=permute_families(z,columns,families,rng)
            nd,_,_=distances(shuffled,shuffled,columns,families)
            _,nb,_=partition(nd);null.append(nb['silhouette'] if nb else -1)
            if j%100==0:print(f'{view}:nulo{j+1}/{b};{time.monotonic()-began:.1f}s',flush=True)
        aris=[]
        for j in range(stability):
            chosen=np.sort(rng.choice(len(z),int(.8*len(z)),replace=False))
            _,sb,sy=partition(d[np.ix_(chosen,chosen)])
            aris.append(float(adjusted_rand_score(y[chosen],sy)) if best and sb else 0.)
        maskd=squareform(pdist(np.isfinite(z).astype(float),metric='hamming'))
        maskscore=float(silhouette_score(maskd,y,metric='precomputed')) if best else 0.
        nullmask=[float(silhouette_score(maskd,rng.permutation(y),metric='precomputed')) if best else 0. for _ in range(199)]
        summary=dict(view=view,n=len(z),K=best['K'] if best else 1,method=best['method'] if best else 'sin_particion_admisible',silhouette=best['silhouette'] if best else None,p_selection=(1+sum(v>=best['silhouette'] for v in null))/(b+1) if best else 1.,null_silhouette_mean=float(np.mean(null)),ARI_mean=float(np.mean(aris)),ARI_q025=float(np.quantile(aris,.025)),ARI_q975=float(np.quantile(aris,.975)),mask_silhouette=maskscore,p_mask=(1+sum(v>=maskscore for v in nullmask))/200,B=b,stability_runs=stability)
        summaries.append(summary);views[view]=dict(labels=y,distance=d,matrix=z,features=columns,summary=summary,stability=aris,null=null)
    for row,p in zip(summaries,M['M']['L']['holm']([r['p_selection'] for r in summaries])):row['p_holm2']=float(p)
    sensitivity=[];primary_base=views['estructura'];base=primary_base
    exploratory={}
    if summaries[0]['K']==1:
        _,eb,ey=partition(primary_base['distance'],min_size=1)
        if eb:
            aris=[]
            for j in range(stability):
                chosen=np.sort(rng.choice(len(ey),int(.8*len(ey)),replace=False))
                _,sb,sy=partition(primary_base['distance'][np.ix_(chosen,chosen)],min_size=1)
                aris.append(float(adjusted_rand_score(ey[chosen],sy)) if sb else 0.)
            exploratory=dict(**eb,view='estructura_exploratoria',ARI_mean=float(np.mean(aris)),status='sin_corte_de_tamano_sin_p_nueva')
            views['estructura_exploratoria']=dict(labels=ey,distance=primary_base['distance'],matrix=primary_base['matrix'],features=CORE)
            base=views['estructura_exploratoria']
    sensitivity.append(dict(variant='agregar_construccion',ARI=float(adjusted_rand_score(base['labels'],views['con_construccion']['labels']))))
    for family in dict.fromkeys(families[name] for name in CORE):
        keep=[j for j,name in enumerate(CORE) if families[name]!=family];columns=[CORE[j] for j in keep]
        d,_,_=distances(base['matrix'][:,keep],base['matrix'][:,keep],columns,families)
        _,best,y=partition(d,min_size=1 if exploratory else 8)
        sensitivity.append(dict(variant='sin_'+family,ARI=float(adjusted_rand_score(base['labels'],y)),K=best['K'] if best else 1))
    for row in sensitivity:row['basis']='estructura_exploratoria' if exploratory else 'estructura'
    # Misma subcohorte con ambos campos constructivos observados:diagnóstico,sin p nueva.
    cv=views['con_construccion'];complete=np.flatnonzero(np.isfinite(cv['matrix'][:,-2:]).all(axis=1))
    construction_complete={}
    if len(complete)>=16:
        zd=base['matrix'][complete];zd2=cv['matrix'][complete]
        d1,_,_=distances(zd,zd,CORE,families);d2,_,_=distances(zd2,zd2,cv['features'],families)
        _,b1,y1=partition(d1,min_size=1);_,b2,y2=partition(d2,min_size=1)
        construction_complete=dict(n=len(complete),K_structure=b1['K'] if b1 else 1,K_construction=b2['K'] if b2 else 1,ARI=float(adjusted_rand_score(y1,y2)),status='misma_subcohorte_RV_y_TWIST_observados,sin_p_nueva')
    # Metadatos solo para describir resultados,no entran al ajuste.
    con=ns['connect_ro'](ns['LRG_DB']);con.execute('PRAGMA query_only=ON');cache=ns['preload_large_cache'](con);con.close()
    metadata={}
    for row in rows:
        main=cache['main'].get(row['q'],[{}])[0]
        metadata[row['q']]=dict(museum=main.get('MUSEUM_NAME') or 'sin_registro',catalog=(str(main.get('INVESTIGATOR_NUM') or '').split() or ['sin_registro'])[0][:2],provenance=main.get('PROVENANCE') or 'sin_registro')
    members=[];profiles=[]
    for view,data in views.items():
        y=data['labels'];d=data['distance'];z=data['matrix']
        for pos,i in enumerate(cohort):members.append(dict(q=rows[i]['q'],record=rows[i]['record'],view=view,cluster=int(y[pos]),n_L1=int(rows[i]['n_L1']),observed_L1=int(rows[i]['observed_L1']),known_features=int(np.isfinite(z[pos]).sum()),**metadata[rows[i]['q']]))
        for label in np.unique(y):
            ix=np.flatnonzero(y==label);medoid=int(ix[np.argmin(d[np.ix_(ix,ix)].mean(axis=1))])
            item=dict(view=view,cluster=int(label),n=len(ix),medoid=rows[cohort[medoid]]['q'],median_L1=float(np.median([int(rows[cohort[j]]['n_L1']) for j in ix])),catalogs=dict(Counter(metadata[rows[cohort[j]]['q']]['catalog'] for j in ix)))
            for j,name in enumerate(data['features']):
                known=z[ix,j][np.isfinite(z[ix,j])];item[name]=float(np.median(known)) if len(known) else None
            profiles.append(item)
    refs=references(ns,names)
    query=[dict(q=r['q'],record=r['record'],values=x[i],scope='ficha') for i,r in enumerate(rows) if i in set(representatives) and r['q'] in ['QU0168','QU0120','QU0184','QU0109','QU0552','QU0242','QU0032']]+refs
    neighbors=[];coverage=[];model_assignment=[];contributions=[]
    searches=[('combinada',CORE,6,3),('numerica',CORE[:5],3,2),('color',['color_switch_fraction','compound_color_fraction','color_ABAB4_fraction'],2,1),('construccion',['attachment_R_fraction','twist_S_fraction'],2,1),('jerarquia',['subsidiaries_per_L1_recorded','parent_L2_equal_fraction'],2,1),('geometria',['observed_gap_max_over_median'],1,1)]
    for q in query:
        for view,features,minimum,fam_min in searches:
            cols=[names.index(name) for name in features]
            d,shared,fams=distances(q['values'][None,cols],x[representatives][:,cols],features,families,minimum,fam_min)
            valid=[j for j,i in enumerate(representatives) if rows[i]['q']!=q['q'] and np.isfinite(d[0,j])]
            valid.sort(key=lambda j:(d[0,j],-fams[0,j],-shared[0,j],rows[representatives[j]]['q']))
            coverage.append(dict(query=q['q'],view=view,comparable=len(valid),status='evaluado' if valid else 'sin_cobertura_compartida'))
            for rank,j in enumerate(valid[:10],1):
                i=representatives[j];neighbors.append(dict(query=q['q'],view=view,rank=rank,q=rows[i]['q'],record=rows[i]['record'],distance=float(d[0,j]),shared_features=int(shared[0,j]),shared_families=int(fams[0,j]),n_tied=sum(abs(d[0,k]-d[0,j])<1e-12 for k in valid)))
                if rank<=3:
                    common=[k for k in cols if np.isfinite(q['values'][k]) and np.isfinite(x[i,k])]
                    counts=Counter(families[names[k]] for k in common)
                    for k in common:
                        delta=float(abs(q['values'][k]-x[i,k]));weight=1/(len(counts)*counts[families[names[k]]])
                        contributions.append(dict(query=q['q'],view=view,rank=rank,q=rows[i]['q'],feature=names[k],family=families[names[k]],query_scaled=float(q['values'][k]),candidate_scaled=float(x[i,k]),difference=delta,weighted_contribution=delta*weight))
        if q['q'].startswith('MODELO'):
            cols=[names.index(name) for name in CORE]
            d,shared,fams=distances(q['values'][None,cols],x[cohort][:,cols],CORE,families,6,3)
            valid=np.flatnonzero(np.isfinite(d[0]));nearest=min(valid,key=lambda j:d[0,j]) if len(valid) else None
            model_assignment.append(dict(query=q['q'],view='estructura_exploratoria' if exploratory else 'estructura',nearest=rows[cohort[nearest]]['q'] if nearest is not None else None,cluster=int(base['labels'][nearest]) if nearest is not None else None,distance=float(d[0,nearest]) if nearest is not None else None,rule='cluster_del_vecino_mas_cercano_tras_ajuste'))
    selection=[dict(q=r['q'],record=r['record'],representative=i in set(representatives),in_cluster_cohort=i in set(cohort),reason='incluida' if i in set(cohort) else 'registro_alternativo' if i not in set(representatives) else 'cobertura_comparabilidad_insuficiente') for i,r in enumerate(rows)]
    result=dict(seed=SEED,B=b,n_vectors=len(rows),n_representatives=len(representatives),n_cluster=len(cohort),summaries=summaries,exploratory=exploratory,construction_complete=construction_complete,grid=grid_rows,members=members,profiles=profiles,sensitivity=sensitivity,neighbors=neighbors,neighbor_coverage=coverage,neighbor_contributions=contributions,model_assignment=model_assignment,selection=selection,protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),source_sha256=hashlib.sha256((SOURCE/'35_vectores_parciales.csv').read_bytes()).hexdigest(),sha256_medium=schema['sha256_medium'],sha256_large=schema['sha256_large'])
    output.mkdir(parents=True,exist_ok=True);private.mkdir(parents=True,exist_ok=True)
    serial=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x)
    (private/'36_clusters_privados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=serial),encoding='utf-8')
    tables=[('36_resumen.csv',summaries,list(summaries[0])),('36_grid.csv',grid_rows,['view','method','K_requested','K','silhouette','min_size','admissible']),('36_exploratoria.csv',[exploratory] if exploratory else [],['view','method','K','silhouette','min_size','ARI_mean','status']),('36_miembros.csv',members,['q','record','view','cluster','n_L1','observed_L1','known_features','museum','catalog','provenance']),('36_perfiles.csv',profiles,['view','cluster','n','medoid','median_L1',*CORE,'attachment_R_fraction','twist_S_fraction']),('36_sensibilidad.csv',sensitivity,['variant','basis','ARI','K']),('36_vecinos.csv',neighbors,['query','view','rank','q','record','distance','shared_features','shared_families','n_tied']),('36_cobertura_vecinos.csv',coverage,['query','view','comparable','status']),('36_modelo_proyectado.csv',model_assignment,['query','view','nearest','cluster','distance','rule']),('36_seleccion.csv',selection,['q','record','representative','in_cluster_cohort','reason'])]
    for filename,values,fields in tables:M['M']['write_csv'](output/filename,values,fields)
    controls=[]
    for view in ['estructura','con_construccion']:
        for metric,key in [('null_silhouette','null'),('stability_ARI','stability')]:
            controls.extend(dict(view=view,metric=metric,replicate=i+1,value=float(v)) for i,v in enumerate(views[view][key]))
    M['M']['write_csv'](output/'36_distribuciones.csv',controls,['view','metric','replicate','value'])
    M['M']['write_csv'](output/'36_contribuciones_vecinos.csv',contributions,['query','view','rank','q','feature','family','query_scaled','candidate_scaled','difference','weighted_contribution'])
    result['projection_structure']=plot(base['distance'],base['labels'],output/'36_clusters.svg')
    result['projection_construction']=plot(views['con_construccion']['distance'],views['con_construccion']['labels'],output/'36_clusters_con_construccion.svg')
    plot_profiles(profiles,output/'36_perfiles.svg')
    (private/'36_clusters_privados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=serial),encoding='utf-8')
    public_keys=['seed','B','n_vectors','n_representatives','n_cluster','summaries','exploratory','construction_complete','sensitivity','model_assignment','protocol_sha256','source_sha256','sha256_medium','sha256_large','projection_structure','projection_construction']
    (output/'36_ejecucion.json').write_text(json.dumps({k:result[k] for k in public_keys},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(summaries=summaries,sensitivity=sensitivity,model_assignment=model_assignment),ensure_ascii=False,indent=2),flush=True)
    return result


def plot_profiles(profiles,path):
    import os
    os.environ.setdefault('MPLCONFIGDIR','/tmp/quipu-matplotlib36')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows=[r for r in profiles if r['view']=='con_construccion']
    features=['mult10_fraction','adjacent_pair_fraction','color_switch_fraction','compound_color_fraction']
    labels=['Cantidades múltiplos de 10','Pares vecinos semejantes','Cambios de color','Colores compuestos']
    fig,ax=plt.subplots(figsize=(9,4.8),facecolor='#faf9f5');ax.set_facecolor('#faf9f5')
    for j,row in enumerate(rows):
        ax.barh(np.arange(4)+(j-.5)*.32,[100*float(row[k]) for k in features],height=.3,color=['#344b35','#9c563b'][j],label=f'Grupo {row["cluster"]} · {row["n"]} piezas')
    ax.set_yticks(np.arange(4),labels);ax.invert_yaxis();ax.set_xlim(0,100)
    ax.set_xlabel('Mediana entre piezas con la característica observada (%)')
    ax.set_title('Qué distingue los grupos de 270 y 22 piezas');ax.legend(fontsize=8)
    ax.spines[['top','right']].set_visible(False)
    fig.tight_layout();fig.savefig(path);plt.close(fig)


def plot(d,y,path):
    import os
    os.environ.setdefault('MPLCONFIGDIR','/tmp/quipu-matplotlib36')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    h=np.eye(len(d))-np.ones(d.shape)/len(d);b=-.5*h@(d*d)@h
    vals,vecs=np.linalg.eigh(b);ix=np.argsort(vals)[::-1];coords=vecs[:,ix[:2]]*np.sqrt(np.maximum(vals[ix[:2]],0))
    fig,ax=plt.subplots(figsize=(8,5),facecolor='#faf9f5');ax.set_facecolor('#faf9f5')
    palette=['#344b35','#9c563b','#9aa884','#b58d56','#606d7c','#b1a090','#6b8057','#79565c']
    for i,label in enumerate(np.unique(y)):
        use=y==label;ax.scatter(coords[use,0],coords[use,1],s=22,c=palette[i%len(palette)],label=f'Grupo {label} · {use.sum()}',alpha=.8)
    ax.set_title('Agrupación descriptiva por características');ax.set_xlabel('Eje 1 de distancias');ax.set_ylabel('Eje 2 de distancias');ax.legend(fontsize=8)
    ax.spines[['top','right']].set_visible(False)
    fig.text(.12,.01,'Proyección de distancias: la separación visual no demuestra géneros históricos.',fontsize=8,color='#53634b')
    fig.tight_layout(rect=(0,.03,1,1));fig.savefig(path);plt.close(fig)
    positive=vals[vals>0].sum();negative=abs(vals[vals<0].sum())
    return dict(two_axis_positive_fraction=float(np.maximum(vals[ix[:2]],0).sum()/positive) if positive else 0.,negative_eigenvalue_mass_fraction=float(negative/(positive+negative)) if positive+negative else 0.,warning='ProyecciónPCoA,noPCAdevariables;distancias no necesariamente euclídeas')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'recursos/equipo/notas/datos/clusters-y-similares')
    p.add_argument('--private',type=Path,default=Path('/tmp/quipu-clusters36'))
    p.add_argument('--null-replicates',type=int,default=499)
    p.add_argument('--stability',type=int,default=30)
    args=p.parse_args();run(args.output,args.private,args.null_replicates,args.stability)
