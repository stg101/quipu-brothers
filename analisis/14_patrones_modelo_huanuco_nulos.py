"""Ronda 6A. Patrones de posición/valores/colores, nulos exactos en estructura; solo lectura."""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';sys.dont_write_bytecode=True
import runpy,math,json,re,itertools,hashlib,warnings,csv
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import rankdata,fisher_exact,spearmanr
ROOT=Path(__file__).resolve().parent.parent
OUT_DIR=Path(os.environ.get('QUIPU_OUT_DIR','/tmp/quipu-analisis'))
OUT_DIR.mkdir(parents=True,exist_ok=True)
OUT_JSON=OUT_DIR/'14_patrones_modelo_huanuco_nulos.json'
OUT_MD=OUT_DIR/'14_patrones_modelo_huanuco_nulos.md'
NS=runpy.run_path(str(ROOT/'analisis/03_taxonomia_y_auditoria_large.py'),run_name='readonly_r6')
SEED=2026112806;B=1999;N_FAMILIES=6;rng=np.random.default_rng(SEED)
EXCLUDE={'QU0568','QU0420','QU0377','QU0136','QU0386','QU0376','QU0112','QU0113','QU0434'}
CORE=[2,5,10];EXT=[2,3,4,5,6,10]
LOCAL_RANGES=[(7,10),(11,12),(13,13),(14,17),(18,18),(19,21)]
LEGACY_LOCAL_REFERENCE=[360,440,240,120,60,160]
LEGACY_LOCAL_RANGES=[(7,10),(11,12),(13,13),(14,16),(17,17),(18,21)]
EXCLUDE_UNFINISHED=os.environ.get('QUIPU_EXCLUDE_UNFINISHED','0')=='1'
def local_profile_from_csv(path):
 with Path(path).open(encoding='utf-8-sig',newline='') as stream:
  rows=[row for row in csv.DictReader(stream) if int(row['okr_level'])==1]
 profile=[]
 for start,end in LOCAL_RANGES:
  selected=[row for row in rows if start<=int(row['recorded_order'])<=end]
  if sorted(int(row['recorded_order']) for row in selected)!=list(range(start,end+1)) or any(not row['total_value'] for row in selected):
   raise ValueError('Referencia local incompleta: no se imputan cuerdas ni valores')
  profile.append(sum(int(row['total_value']) for row in selected))
 return profile
CANONICAL_LOCAL_REFERENCE=local_profile_from_csv(NS['HUANUCO_CORDS'])
assert CANONICAL_LOCAL_REFERENCE==[360,440,240,180,40,120],CANONICAL_LOCAL_REFERENCE
assert float(spearmanr(CANONICAL_LOCAL_REFERENCE,CANONICAL_LOCAL_REFERENCE).statistic)==1.0
REFS={'local_declarado':CANONICAL_LOCAL_REFERENCE,'bloques_declarados':[800,700,800,580,148,1000],'control_monotono':[6,5,4,3,2,1]}
REFERENCE_CORRECTION=dict(previous_reference=LEGACY_LOCAL_REFERENCE,previous_ranges=LEGACY_LOCAL_RANGES,
 corrected_reference=CANONICAL_LOCAL_REFERENCE,corrected_ranges=LOCAL_RANGES,
 source='recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md, categorías 1–6; contrastado con cords.csv',
 reason='La versión anterior dividía productores en #14–16 y #17 y desplazaba cazadores/artesanos; probaba otro perfil numérico.',
 scope='La corrección cambia el objetivo de orden local y su auditoría; conserva semilla, nulos, métricas y familia de corrección.',
 semantic_limit='El orden de magnitudes de seis sumas no identifica ocupaciones ni prueba una norma administrativa universal.',
 positive_control_spearman=1.0)

m=NS['connect_ro'](NS['MED_DB']);l=NS['connect_ro'](NS['LRG_DB']);m.execute('PRAGMA query_only=ON');l.execute('PRAGMA query_only=ON')
cache=NS['preload_large_cache'](l);records=NS['load_medium_records'](m)
termination_dictionary={row['TERM_CD']:dict(row) for row in l.execute('SELECT * FROM okr_termination_dc')}
assert termination_dictionary['U']['TERMINATION_DESCR']=='unfinished'
def plain(v):
 if isinstance(v,np.ndarray):return v.tolist()
 if isinstance(v,np.generic):return v.item()
 raise TypeError(str(type(v)))
def sanitize(v):
 if isinstance(v,np.ndarray):return sanitize(v.tolist())
 if isinstance(v,np.generic):return sanitize(v.item())
 if isinstance(v,dict):return {k:sanitize(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [sanitize(x) for x in v]
 if isinstance(v,float) and not math.isfinite(v):return None
 return v
def catalog(rec,st):
 code=str(st.get('inv_num') or '').upper()
 for prefix,out in [('HP','PE'),('PE','PE'),('AS','AS'),('UR','UR')]:
  if code.startswith(prefix):return out
 mm=re.match(r'(AS|UR|PE)',str(rec.get('alias') or ''));return mm.group(1) if mm else 'otro'
def prepare(rec,st,arch):
 cs=rec['l1'];n=len(cs);groups=[list(g) for _,g in itertools.groupby(cs,lambda c:c['okr_group_id'])]
 values=np.array([c['total_value'] if c['total_value'] is not None else np.nan for c in cs],float)
 colors=[c['color_pattern'] if c['color_pattern'] and c['color_status']!='absent' else None for c in cs]
 labels={c:i+1 for i,c in enumerate(dict.fromkeys(x for x in colors if x is not None))}
 cids=np.array([labels.get(c,0) for c in colors],int)
 cord_index={c['cord_id']:i for i,c in enumerate(cs)}
 ixgroups=[[cord_index[c['cord_id']] for c in g] for g in groups]
 validgroup=np.array([bool(g[0]['okr_group_id'] and g[0]['okr_group_id']>0) for g in groups])
 gsum=np.array([sum(c['total_value'] for c in g) if validgroup[j] and all(c['total_value'] is not None for c in g) else np.nan for j,g in enumerate(groups)],float)
 within=np.array([cs[i]['okr_group_id']==cs[i+1]['okr_group_id'] and bool(cs[i]['okr_group_id'] and cs[i]['okr_group_id']>0) for i in range(n-1)])
 colorpairknown=(cids[:-1]>0)&(cids[1:]>0);samecolor=colorpairknown&(cids[:-1]==cids[1:])
 lookup={cl['CLUSTER_ID']:cl for cl in cache['clusters'].get(rec['quipu_id'],[])}
 gaps=[]
 for i in range(len(groups)-1):
  a=lookup.get(groups[i][0]['okr_group_id']);bb=lookup.get(groups[i+1][0]['okr_group_id'])
  if a and bb and a['END_POSITION'] is not None and bb['START_POSITION'] is not None:
   gap=bb['START_POSITION']-a['END_POSITION']
   if gap>=0:gaps.append(float(gap))
 knowncols=[c for c in colors if c is not None];coverage=len(knowncols)/n
 top2=sum(v for c,v in Counter(knowncols).most_common(2));dom=coverage>=.8 and top2/n>=.8
 runs=[(col,len(list(it))) for col,it in itertools.groupby(colors)]
 triples=sum(runs[i][0] is not None and runs[i+1][0] is not None and runs[i][0]!=runs[i+1][0] and runs[i][1]==runs[i+1][1]==3 for i in range(len(runs)-1))
 spaced=len(groups)>=2 and any(g>0 for g in gaps)
 economy=bool((dom and spaced) or triples>0) if coverage>=.8 else None
 big=[]
 for c in cs:
  o=cache['ocord'].get(c['cord_id'])
  if o and o['TERMINATION'] and o['TERMINATION']!='B' and (not EXCLUDE_UNFINISHED or o['TERMINATION']!='U') and c['total_value'] is not None and c['total_value']>=10:big.append(c['total_value'])
 roundquota=(sum(v%10==0 for v in big)/len(big)>=.6) if len(big)>=10 else None
 pos=values[np.isfinite(values)&(values>0)]
 return dict(rec=rec,st=st,arch=arch,q=rec['quipu_id'],rec_index=rec['record_index'],n=n,catalog=catalog(rec,st),values=values,colors=colors,cids=cids,groups=groups,ixgroups=ixgroups,validgroup=validgroup,gsum=gsum,within=within,colorpairknown=colorpairknown,samecolor=samecolor,npos=len(pos),flat=len(set(pos))<=1,n_complete_groups=int(np.isfinite(gsum).sum()),color_coverage=coverage,n_colors=len(set(knowncols)),top2_fraction=top2/n if knowncols else None,dominant2=bool(dom),spaced=spaced,AAA_BBB_exact_runs=int(triples),economy=economy,high_diversity=len(set(knowncols))>=5 if coverage>=.8 else None,round_quota=roundquota)
files=[];exclusions=Counter();tax=Counter();termination_audit=[]
for rec in records:
 rec['l1'].sort(key=lambda c:(c['recorded_order'],c['cord_id']))
 st=NS['analyze_record_full'](rec,cache);sm=NS['detect_summation'](rec);sr=NS['detect_color_periodicity'](rec)
 arch=NS['classify_record'](sm,sr,st);tax[arch]+=1
 oc=[cache['ocord'].get(c['cord_id']) for c in rec['l1']];n=len(oc);broken=sum(o is not None and o['TERMINATION']=='B' for o in oc);unknown_empty=sum(o is not None and not o['TERMINATION'] for o in oc);explicit_U=sum(o is not None and o['TERMINATION']=='U' for o in oc);unknown=unknown_empty
 reason='small' if n<12 else ('artifact' if rec['quipu_id'] in EXCLUDE or st['coding_artifact_flag'] else ('unlinked' if any(o is None for o in oc) else ('integrity' if (broken+unknown+(explicit_U if EXCLUDE_UNFINISHED else 0))/n>.25 else None)))
 termination_audit.append(dict(q=rec['quipu_id'],rec=rec['record_index'],n=n,broken=broken,unknown_empty=unknown_empty,explicit_U=explicit_U,selected=reason is None,legacy_integrity_fraction=(broken+unknown_empty)/n,restriction_fraction_including_U=(broken+unknown_empty+explicit_U)/n))
 if reason:exclusions[reason]+=1;continue
 f=prepare(rec,st,arch);f['broken']=broken;f['unknown_termination']=unknown;files.append(f)
FAMILY_METRICS={
 '6A1_cuerdas':['pares_disjuntos_multiescala','escalas_distintas','adyacencias_multiescala'],
 '6A1_grupos':['pares_exactos_multiescala','escalas_exactas','pares_1pct_multiescala','escalas_1pct'],
 '6A2_ratios':['core_count','extended_count','core_same_color','extended_same_color'],
 '6A3_orden':['rho_'+key for key in REFS],
 '6A4_U':['log_min_end_vs_mid','log_mean_end_vs_mid','mirror_group_color_sequence','mirror_2cords_high_different_scales']}
observations={name:[] for name in FAMILY_METRICS};statlists={name:[] for name in FAMILY_METRICS}
def distinct_rows(a,relative=None):
 if not a.shape[1]:return np.zeros(a.shape[0],int)
 z=np.sort(a,axis=1);valid=z>=0;fresh=np.ones(z.shape,bool)
 if relative is None:fresh[:,1:]=z[:,1:]!=z[:,:-1]
 else:fresh[:,1:]=z[:,1:]>z[:,:-1]*(1+relative)+1e-12
 return (valid&fresh).sum(axis=1)
def symmetric_values(V,f):
 eq=(V[:,:-1]==V[:,1:])&(V[:,:-1]>=10)&f['within'][None,:]
 scales=distinct_rows(np.where(eq,V[:,:-1],-1))
 raw=eq.sum(axis=1);dis=np.zeros(len(V),int);last=np.zeros(len(V),bool)
 for j in range(eq.shape[1]):
  take=eq[:,j]&~last;dis+=take;last=take
 gate=scales>=2
 return np.column_stack([np.where(gate,dis,0),np.where(gate,scales,0),np.where(gate,raw,0)]),eq
def ratios_values(V,f):
 a=V[:,:-1];b=V[:,1:];lo=np.minimum(a,b);hi=np.maximum(a,b)
 valid=(lo>=10)&f['within'][None,:]&(hi>lo)
 ratio=np.divide(hi,lo,out=np.zeros_like(hi),where=valid)
 core=valid&np.isin(ratio,CORE);ext=valid&np.isin(ratio,EXT)
 return np.column_stack([core.sum(axis=1),ext.sum(axis=1),(core&f['samecolor']).sum(axis=1),(ext&f['samecolor']).sum(axis=1)]),ratio,core,ext
def group_permutations(f):
 ng=len(f['groups']);P=np.tile(np.arange(ng),(B+1,1));positions=np.flatnonzero(f['validgroup'])
 if len(positions)>1:P[1:,positions]=positions[np.argsort(rng.random((B,len(positions))),axis=1)]
 return P,f['gsum'][P]
def group_symmetric(G):
 a=G[:,:-1];b=G[:,1:];valid=np.isfinite(a)&np.isfinite(b)&(a>0)&(b>0)
 exact=valid&(a==b);near=valid&(abs(a-b)<=.01*(a+b)/2+1e-12)
 escale=distinct_rows(np.where(exact,a,-1));nscale=distinct_rows(np.where(near,a+b,-1),relative=.01)
 return np.column_stack([np.where(escale>=2,exact.sum(axis=1),0),np.where(escale>=2,escale,0),np.where(nscale>=2,near.sum(axis=1),0),np.where(nscale>=2,nscale,0)])
def rank_windows(G):
 W=np.lib.stride_tricks.sliding_window_view(G,6,axis=1)
 valid=np.isfinite(W).all(axis=2)&(W>=0).all(axis=2)
 R=rankdata(W,axis=2)-3.5;norms=np.linalg.norm(R,axis=2);valid&=norms>0
 out=[];detail={}
 for key,target in REFS.items():
  T=rankdata(target)-3.5;T=T/np.linalg.norm(T)
  fwd=np.divide(R@T,norms,out=np.zeros_like(norms),where=norms>0)
  rev=np.divide(R@T[::-1],norms,out=np.zeros_like(norms),where=norms>0)
  score=np.where(valid,np.maximum(fwd,rev),-2)
  best=score.max(axis=1);out.append(np.where(best>=-1,best,np.nan))
  if best[0]>=-1:
   j=int(np.argmax(score[0]));direction='fwd' if fwd[0,j]>=rev[0,j] else 'rev'
   detail[key]=dict(start_group=j+1,direction=direction,vector=W[0,j].tolist() if direction=='fwd' else W[0,j,::-1].tolist(),rho=float(best[0]))
 return np.column_stack(out),detail
def U_architecture(G,P,f):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning);med=np.nanmedian(G[:,1:-1],axis=1)
 a=G[:,0];b=G[:,-1];valid=np.isfinite(a)&np.isfinite(b)&(a>0)&(b>0)&np.isfinite(med)&(med>0)
 out=np.full((len(G),4),np.nan)
 out[valid,0]=np.log(np.minimum(a[valid],b[valid])/med[valid]);out[valid,1]=np.log((a[valid]+b[valid])/2/med[valid])
 seq=[]
 for ids in f['ixgroups']:
  cc=f['cids'][ids];seq.append(tuple(cc) if np.all(cc>0) else None)
 C=np.full((len(seq),len(seq)),np.nan)
 for i,x in enumerate(seq):
  for j,y in enumerate(seq):
   if x is not None and y is not None:C[i,j]=float(x==y or x==y[::-1])
 out[:,2]=C[P[:,0],P[:,-1]]
 sizes=np.array([len(g) for g in f['ixgroups']]);v=f['values'];c=f['cids']
 first=np.array([v[ids[0]] for ids in f['ixgroups']]);second=np.array([v[ids[1]] if len(ids)>1 else np.nan for ids in f['ixgroups']])
 last=np.array([v[ids[-1]] for ids in f['ixgroups']]);pen=np.array([v[ids[-2]] if len(ids)>1 else np.nan for ids in f['ixgroups']])
 fc=np.array([c[ids[0]] for ids in f['ixgroups']]);sc=np.array([c[ids[1]] if len(ids)>1 else 0 for ids in f['ixgroups']])
 lc=np.array([c[ids[-1]] for ids in f['ixgroups']]);pc=np.array([c[ids[-2]] if len(ids)>1 else 0 for ids in f['ixgroups']])
 aa=first[P[:,0]];ab=np.where(sizes[P[:,0]]>=2,second[P[:,0]],first[P[:,1]])
 za=np.where(sizes[P[:,-1]]>=2,pen[P[:,-1]],last[P[:,-2]]);zb=last[P[:,-1]]
 ca=fc[P[:,0]];cb=np.where(sizes[P[:,0]]>=2,sc[P[:,0]],fc[P[:,1]])
 cz=np.where(sizes[P[:,-1]]>=2,pc[P[:,-1]],lc[P[:,-2]]);cd=lc[P[:,-1]]
 known=np.isfinite(aa)&np.isfinite(ab)&np.isfinite(za)&np.isfinite(zb)&(ca>0)&(cb>0)&(cz>0)&(cd>0)
 globalmedian=float(np.nanmedian(v))
 mirror=((ca==cz)&(cb==cd))|((ca==cd)&(cb==cz))
 hit=(aa==ab)&(za==zb)&(aa>=10)&(za>=10)&(aa!=za)&(np.minimum(aa,za)>globalmedian)&(ca!=cb)&mirror
 out[known,3]=hit[known]
 return out,dict(median_complete_interior=float(med[0]) if np.isfinite(med[0]) else None,first_sum=float(a[0]) if np.isfinite(a[0]) else None,last_sum=float(b[0]) if np.isfinite(b[0]) else None,min_end_ratio=float(np.exp(out[0,0])) if np.isfinite(out[0,0]) else None,mean_end_ratio=float(np.exp(out[0,1])) if np.isfinite(out[0,1]) else None,all_groups_complete=bool(np.isfinite(f['gsum']).all()),first_last_complete=bool(np.isfinite(a[0]) and np.isfinite(b[0])),mirror_group=out[0,2],mirror_2cords=out[0,3])
for idx,f in enumerate(files):
 known=np.flatnonzero(np.isfinite(f['values']))
 if f['npos']>=10:
  V=np.tile(f['values'],(B+1,1))
  if len(known)>1:V[1:,known]=f['values'][known][np.argsort(rng.random((B,len(known))),axis=1)]
  if not f['flat']:
   stats,eq=symmetric_values(V,f);observations['6A1_cuerdas'].append(idx);statlists['6A1_cuerdas'].append(stats)
   f['symmetric_pairs']=[dict(orders=[f['rec']['l1'][j]['recorded_order'],f['rec']['l1'][j+1]['recorded_order']],value=int(f['values'][j]),same_color=bool(f['samecolor'][j])) for j in np.flatnonzero(eq[0])]
  rs,rat,core,ext=ratios_values(V,f);observations['6A2_ratios'].append(idx);statlists['6A2_ratios'].append(rs)
  f['ratio_pairs']=[dict(orders=[f['rec']['l1'][j]['recorded_order'],f['rec']['l1'][j+1]['recorded_order']],values=[int(f['values'][j]),int(f['values'][j+1])],ratio=int(rat[0,j]),core=bool(core[0,j]),colors=[f['colors'][j],f['colors'][j+1]],same_color=bool(f['samecolor'][j]) if f['colorpairknown'][j] else None) for j in np.flatnonzero(ext[0])]
 ng=len(f['groups'])
 if f['n_complete_groups']>=4:
  P,G=group_permutations(f)
  if not f['flat'] and f['npos']>=10:
   stats=group_symmetric(G)
   pairs=[]
   for j in range(len(f['gsum'])-1):
    a,b=f['gsum'][j:j+2]
    if np.isfinite(a) and np.isfinite(b) and a>0 and b>0 and abs(a-b)<=.01*(a+b)/2+1e-12:
     pairs.append(dict(sizes=[len(g) for g in f['groups'][j:j+2]],groups=[j+1,j+2],sums=[float(a),float(b)],exact=bool(a==b),orders=[[g[0]['recorded_order'],g[-1]['recorded_order']] for g in f['groups'][j:j+2]]))
   f['group_symmetric_pairs']=pairs
   observations['6A1_grupos'].append(idx);statlists['6A1_grupos'].append(stats)
  if f['n_complete_groups']>=6:
   stats,detail=rank_windows(G);observations['6A3_orden'].append(idx);statlists['6A3_orden'].append(stats);f['rank_details']=detail
  if f['n_complete_groups']>=5:
   stats,detail=U_architecture(G,P,f);observations['6A4_U'].append(idx);statlists['6A4_U'].append(stats);f['U_details']=detail
 if (idx+1)%75==0:print('Fichas',idx+1,flush=True)
def holm(p):
 p=np.array(p,float);o=np.argsort(p);v=np.maximum.accumulate(p[o]*(len(p)-np.arange(len(p))));r=np.empty(len(p));r[o]=np.minimum(1,v);return r
def family_calibrate(name,alternative=None):
 cube=np.stack(statlists[name] if alternative is None else alternative,axis=1).astype(float);tails=np.ones(cube.shape,float)
 for i in range(cube.shape[1]):
  for j in range(cube.shape[2]):
   valid=np.isfinite(cube[:,i,j])
   if valid.any():tails[valid,i,j]=rankdata(-np.round(cube[valid,i,j],10),method='max')/int(valid.sum())
 minimum=tails.reshape(B+1,-1).min(axis=1);rows=[]
 for i,index in enumerate(observations[name]):
  valid=np.flatnonzero(np.isfinite(cube[0,i]))
  if not len(valid):continue
  j=int(min(valid,key=lambda k:(tails[0,i,k],k)));praw=float(tails[0,i,j]);within=tails[:,i].min(axis=1)
  pind=max(praw,float(np.mean(within<=praw+1e-12)));pfwer=max(pind,float(np.mean(minimum<=praw+1e-12)))
  f=files[index];null=cube[1:,i,j];available=np.isfinite(null)
  rows.append(dict(q=f['q'],rec=f['rec_index'],alias=f['rec']['alias'],n_l1=f['n'],n_groups=len(f['groups']),n_complete_groups=f['n_complete_groups'],metric=FAMILY_METRICS[name][j],all_statistics={key:float(value) if np.isfinite(value) else None for key,value in zip(FAMILY_METRICS[name],cube[0,i])},p_raw=praw,p_ind=pind,p_FWER_family=pfwer,p_FWER_round6=min(1,2*N_FAMILIES*pfwer),metric_pvalues={key:float(tails[0,i,jj]) if np.isfinite(cube[0,i,jj]) else None for jj,key in enumerate(FAMILY_METRICS[name])},null_available_fraction=float(available.mean()),null_mean=float(null[available].mean()) if available.any() else None,null_CI95=np.quantile(null[available],[.025,.975]) if available.any() else None,file_index=index))
 rows.sort(key=lambda r:(r['p_FWER_family'],r['p_ind'],r['q'],r['rec']))
 return dict(N_structural=len(observations[name]),N_observed=len(rows),metrics=FAMILY_METRICS[name],significant_family=sum(r['p_FWER_family']<=.05 for r in rows),significant_round6=sum(r['p_FWER_round6']<=.05 for r in rows),results=rows),cube
families={};cubes={}
for name in FAMILY_METRICS:families[name],cubes[name]=family_calibrate(name)
# Corpus-level count or total tests, separate from inference on individual fichas.
globaltests={}
def aggregate_test(null,obs,label):
 return dict(metric=label,observed=float(obs),expected=float(np.mean(null)),null_CI95=np.quantile(null,[.025,.975]),p=(1+int(np.sum(null>=obs-1e-12)))/(B+1))
c=cubes['6A1_cuerdas'];g=(c[:,:,1]>=2).sum(axis=1);globaltests['6A1_cuerdas']=[aggregate_test(g[1:],g[0],'fichas_con_2_escalas')]
c=cubes['6A1_grupos'];globaltests['6A1_grupos']=[]
for col,label in [(1,'fichas_2_escalas_exactas'),(3,'fichas_2_escalas_tol1pct')]:
 g=(c[:,:,col]>=2).sum(axis=1);globaltests['6A1_grupos'].append(aggregate_test(g[1:],g[0],label))
c=cubes['6A2_ratios'];globaltests['6A2_ratios']=[]
for j,label in enumerate(FAMILY_METRICS['6A2_ratios']):
 g=c[:,:,j].sum(axis=1);globaltests['6A2_ratios'].append(aggregate_test(g[1:],g[0],'suma_'+label))
c=cubes['6A3_orden'];globaltests['6A3_orden']=[]
for j,key in enumerate(REFS):
 for threshold in [.85,.95]:
  g=(c[:,:,j]>=threshold-1e-12).sum(axis=1);globaltests['6A3_orden'].append(aggregate_test(g[1:],g[0],key+'_rho>='+str(threshold)))
c=cubes['6A4_U'];strict=[i for i,idx in enumerate(observations['6A4_U']) if np.isfinite(files[idx]['gsum']).all() and np.all(files[idx]['gsum']>0)]
globaltests['6A4_U']=[]
if strict:
 g=(c[:,strict,0]>0).sum(axis=1);globaltests['6A4_U'].append(aggregate_test(g[1:],g[0],'n_U_entre_fichas_todos_grupos_completos_positivos'))
 g=c[:,strict,1].mean(axis=1);globaltests['6A4_U'].append(aggregate_test(g[1:],g[0],'media_log_mean_end_vs_mid_fichas_completas'))
for name,tests in globaltests.items():
 for row,adj in zip(tests,holm([r['p'] for r in tests])):row['p_Holm_family']=float(adj);row['p_round6']=min(1,2*N_FAMILIES*float(adj))
for row in globaltests['6A4_U']:row['N_fixed_complete_positive']=len(strict)

# Stricter sensitivity: preserve the numeric-completeness slots of every group.
mask_rng=np.random.default_rng(SEED)
masked_lists={name:[] for name in ['6A1_grupos','6A3_orden','6A4_U']}
masked_members={name:set(observations[name]) for name in masked_lists}
for idx,f in enumerate(files):
 if not any(idx in members for members in masked_members.values()):continue
 ng=len(f['groups']);P=np.tile(np.arange(ng),(B+1,1))
 for state in [True,False]:
  positions=np.flatnonzero(f['validgroup']&(np.isfinite(f['gsum'])==state))
  if len(positions)>1:P[1:,positions]=positions[np.argsort(mask_rng.random((B,len(positions))),axis=1)]
 G=f['gsum'][P]
 assert np.array_equal(np.isfinite(G),np.broadcast_to(np.isfinite(f['gsum']),G.shape))
 if idx in masked_members['6A1_grupos']:masked_lists['6A1_grupos'].append(group_symmetric(G))
 if idx in masked_members['6A3_orden']:masked_lists['6A3_orden'].append(rank_windows(G)[0])
 if idx in masked_members['6A4_U']:masked_lists['6A4_U'].append(U_architecture(G,P,f)[0])
masked_families={};masked_cubes={}
for name,lists in masked_lists.items():masked_families[name],masked_cubes[name]=family_calibrate(name,lists)
masked_global={}
c=masked_cubes['6A1_grupos'];masked_global['6A1_grupos']=[]
for col,label in [(1,'fichas_2_escalas_exactas'),(3,'fichas_2_escalas_tol1pct')]:
 g=(c[:,:,col]>=2).sum(axis=1);masked_global['6A1_grupos'].append(aggregate_test(g[1:],g[0],label))
c=masked_cubes['6A3_orden'];masked_global['6A3_orden']=[]
for j,key in enumerate(REFS):
 for threshold in [.85,.95]:
  g=(c[:,:,j]>=threshold-1e-12).sum(axis=1);masked_global['6A3_orden'].append(aggregate_test(g[1:],g[0],key+'_rho>='+str(threshold)))
c=masked_cubes['6A4_U'];masked_global['6A4_U']=[]
if strict:
 g=(c[:,strict,0]>0).sum(axis=1);masked_global['6A4_U'].append(aggregate_test(g[1:],g[0],'n_U_entre_fichas_todos_grupos_completos_positivos'))
 g=c[:,strict,1].mean(axis=1);masked_global['6A4_U'].append(aggregate_test(g[1:],g[0],'media_log_mean_end_vs_mid_fichas_completas'))
for name,tests in masked_global.items():
 lookup_mask={(r['q'],r['rec']):r for r in masked_families[name]['results']}
 for r in families[name]['results']:
  alt=lookup_mask.get((r['q'],r['rec']))
  r['p_FWER_round6_masked']=alt['p_FWER_round6'] if alt else 1.
  r['p_FWER_round6_robust']=max(r['p_FWER_round6'],r['p_FWER_round6_masked'])
 families[name]['significant_robust']=sum(r['p_FWER_round6_robust']<=.05 for r in families[name]['results'])
 for r,adj,primary in zip(tests,holm([r['p'] for r in tests]),globaltests[name]):
  r['p_Holm_family']=float(adj);r['p_round6']=min(1,2*N_FAMILIES*float(adj));primary['p_round6_masked']=r['p_round6'];primary['p_round6_robust']=max(primary['p_round6'],r['p_round6'])
print('MASKED robust',[(name,res['significant_robust']) for name,res in families.items() if 'significant_robust' in res],flush=True)

# 6A3 descriptive economy and associations, each unknown handled as unavailable.
economy={}
for label,subset in [('all',files),('protocolo_multibloque',[f for f in files if f['arch']=='protocolo_multibloque'])]:
 available=[f for f in subset if f['economy'] is not None]
 economy[label]=dict(N=len(subset),N_color_available=len(available),economy=sum(f['economy'] for f in available),dominant2_spaced=sum(f['dominant2'] and f['spaced'] for f in available),AAA_BBB=sum(f['AAA_BBB_exact_runs']>0 for f in available),high_diversity=sum(f['high_diversity'] for f in available))
associations=[]
for outcome in ['protocol','quota']:
 for nonflat in [False,True]:
  fs=[f for f in files if f['economy'] is not None and (outcome!='quota' or f['round_quota'] is not None) and (not nonflat or not f['flat'])]
  e=np.array([f['economy'] for f in fs]);y=np.array([f['arch']=='protocolo_multibloque' if outcome=='protocol' else f['round_quota'] for f in fs])
  tab=np.array([[np.sum(e&y),np.sum(e&~y)],[np.sum(~e&y),np.sum(~e&~y)]])
  odds,pf=fisher_exact(tab)
  def effect(ee):return float(y[ee].mean()-y[~ee].mean()) if ee.any() and (~ee).any() else 0.
  obs=effect(e);strata=defaultdict(list)
  for i,f in enumerate(fs):strata[int(np.digitize(f['n'],[20,35,65,120])),f['catalog']].append(i)
  null=[]
  for b in range(B):
   ep=e.copy()
   for ix in strata.values():ep[ix]=rng.permutation(e[ix])
   null.append(effect(ep))
  p=(1+sum(abs(z)>=abs(obs)-1e-12 for z in null))/(B+1)
  associations.append(dict(outcome=outcome,nonflat=nonflat,N=len(fs),table=tab,odds_ratio=float(odds),p_Fisher=float(pf),effect=obs,p_permutation=p,n_exchangeable=sum(len(ix) for ix in strata.values() if len(set(e[ix]))>1)))
for row,adj in zip(associations,holm([r['p_permutation'] for r in associations])):row['p_Holm']=float(adj);row['p_round6']=min(1,N_FAMILIES*float(adj))
# Reference audit: distinguish physical CSV groups from stated conceptual groupings.
hu=NS['load_huanuco']();hst=NS['analyze_record_full'](hu,cache);hf=prepare(hu,hst,'referencia')
hV=hf['values'][None,:];hs,heq=symmetric_values(hV,hf);globalhf=dict(hf,within=np.ones(hf['n']-1,bool));hsglobal,hglobal_eq=symmetric_values(hV,globalhf)
hr,hratio,hcore,hext=ratios_values(hV,hf)
hP=np.arange(len(hf['groups']))[None,:];hU,hUd=U_architecture(hf['gsum'][None,:],hP,hf)
hp_local=LOCAL_RANGES
hpart=[sum(c['total_value'] for c in hu['l1'] if a<=c['recorded_order']<=bb) for a,bb in hp_local]
audit=dict(color_counts=dict(Counter(hf['colors'])),n_color_patterns=hf['n_colors'],top2_color_fraction=hf['top2_fraction'],total_L1=float(np.sum(hf['values'])),CSV_n_groups=len(hf['groups']),CSV_group_sums=hf['gsum'],conceptual_6blocks=REFS['bloques_declarados'],local_ranges_inferred=hp_local,local_sums_from_ranges=hpart,local_color_counts=dict(Counter(hf['colors'][6:21])),CSV_contains_category_labels=False,symmetry_within_groups=dict(zip(FAMILY_METRICS['6A1_cuerdas'],hs[0])),symmetry_global_adjacency=dict(zip(FAMILY_METRICS['6A1_cuerdas'],hsglobal[0])),equal_pairs_global=[dict(order=i+1,value=int(hf['values'][i])) for i in np.flatnonzero(hglobal_eq[0])],ratios_within_groups=dict(zip(FAMILY_METRICS['6A2_ratios'],hr[0])),ratio_pairs=[dict(orders=[i+1,i+2],ratio=int(hratio[0,i]),colors=hf['colors'][i:i+2]) for i in np.flatnonzero(hext[0])],U_official_7groups=hUd,U_declared6blocks=dict(min_over_middle=min(800,1000)/np.median([700,800,580,148]),mean_over_middle=np.mean([800,1000])/np.median([700,800,580,148])))
# Candidate diagnostics, no ranked semantics inferred from these p-values.
special=[]
for q in ['QU0552','QU0184','QU0242','QU0051','QU0032']:
 f=next((z for z in files if z['q']==q),None)
 if f is None:
  special.append(dict(q=q,excluded=True,reason='Fuera del universo seleccionado en esta corrida; no se imputan resultados'))
  continue
 special.append(dict(q=q,n_l1=f['n'],group_sums=[float(x) if np.isfinite(x) else None for x in f['gsum']],n_complete=f['n_complete_groups'],U=f.get('U_details'),rank=f.get('rank_details'),symmetric_pairs=f.get('symmetric_pairs'),ratio_pairs=f.get('ratio_pairs'),inference={name:next((rr for rr in res['results'] if rr['q']==q and rr['rec']==f['rec_index']),None) for name,res in families.items()}))
inventory=[dict(q=f['q'],rec=f['rec_index'],alias=f['rec']['alias'],archetype=f['arch'],n_l1=f['n'],n_groups=len(f['groups']),n_complete=f['n_complete_groups'],npos=f['npos'],flat=f['flat'],color_coverage=f['color_coverage'],n_colors=f['n_colors'],top2_fraction=f['top2_fraction'],spaced=f['spaced'],economy=f['economy'],AAA_BBB=f['AAA_BBB_exact_runs'],round_quota=f['round_quota'],group_symmetric_pairs=f.get('group_symmetric_pairs'),group_sums=[float(x) if np.isfinite(x) else None for x in f['gsum']],symmetric_pairs=f.get('symmetric_pairs'),ratio_pairs=f.get('ratio_pairs'),rank=f.get('rank_details'),U=f.get('U_details')) for f in files]
out=dict(reference_correction=REFERENCE_CORRECTION,integrity_mode='sensitivity_exclude_unfinished_U' if EXCLUDE_UNFINISHED else 'reference_correction_only_U_unfinished_included',termination_dictionary=termination_dictionary,termination_audit=termination_audit,SEED=SEED,ratio_histogram=dict(Counter(p['ratio'] for f in files for p in f.get('ratio_pairs',[]))),B=B,N=len(files),exclusions=dict(exclusions),taxonomy=dict(tax),N_FWER_families=N_FAMILIES,numeric_branches_per_family=2,families=families,masked_group_order_families=masked_families,masked_globaltests=masked_global,globaltests=globaltests,economy=economy,associations=associations,model_audit=audit,special_Top5=special,inventory=inventory,sha256_model_cords=hashlib.sha256(NS['HUANUCO_CORDS'].read_bytes()).hexdigest(),sha256_medium=hashlib.sha256(NS['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(NS['LRG_DB'].read_bytes()).hexdigest())
OUT_JSON.write_text(json.dumps(sanitize(out),ensure_ascii=False,indent=2,allow_nan=False))
def conclusion_text(d):
 p=[];fam=d['families'];mg=d['masked_globaltests'];sym=d['globaltests']['6A1_cuerdas'][0]
 p.append(f"La simetría intragrupo se evalúa en {fam['6A1_cuerdas']['N_structural']} fichas: {int(sym['observed'])} tienen pares iguales en al menos dos valores numéricos distintos, frente a {sym['expected']:.3f} esperadas (p={sym['p']:.4f}, corrección de ronda={sym['p_round6']:.4f}). El resultado no identifica por sí solo una función tributaria ni ocupaciones históricas. Candidatos individuales robustos de esa familia: {fam['6A1_cuerdas']['significant_round6']}.")
 for key,title in [('6A1_grupos','Simetría entre grupos'),('6A2_ratios','Ratios exactos'),('6A4_U','Arquitectura de extremos')]:
  values=[]
  for row in d['globaltests'][key]:
   masked=next((z for z in mg.get(key,[]) if z['metric']==row['metric']),None)
   values.append(f"{row['metric']}: observado={row['observed']:.4f}, esperado={row['expected']:.4f}, p={row['p']:.4f}, ronda={row['p_round6']:.4f}"+(f", ronda con máscara fija={masked['p_round6']:.4f}" if masked else ''))
  p.append(title+': '+ '; '.join(values)+f". Fichas individuales robustas en esta familia: {fam[key].get('significant_robust',fam[key]['significant_round6'])}.")
 local=[];monotone=[]
 for row in d['globaltests']['6A3_orden']:
  masked=next(z for z in mg['6A3_orden'] if z['metric']==row['metric'])
  text=f"{row['metric']}: {int(row['observed'])} observadas; esperadas libre/máscara={row['expected']:.3f}/{masked['expected']:.3f}; p libre/máscara={row['p']:.4f}/{masked['p']:.4f}; corrección completa libre/máscara={row['p_round6']:.4f}/{masked['p_round6']:.4f}"
  (monotone if row['metric'].startswith('control_monotono') else local).append(text)
 p.append('Perfiles de orden, con referencia local corregida a '+str(d['reference_correction']['corrected_reference'])+': '+'; '.join(local)+'. El resultado anterior referido a otro vector no puede citarse como prueba de estas seis categorías.')
 p.append('Control monótono: '+'; '.join(monotone)+f". Fichas de orden robustas tras toda la corrección: {fam['6A3_orden'].get('significant_robust',0)}. Estas pruebas observan rangos numéricos entre grupos OKR, no etiquetas de oficios: semejanza o falta de exceso del perfil no valida ni refuta por sí sola el orden semántico del modelo.")
 e=d['economy']['all'];pr=d['economy']['protocolo_multibloque']
 p.append(f"Economía cromática mínima según el criterio operativo: {e['economy']}/{e['N_color_available']} en el corpus y {pr['economy']}/{pr['N_color_available']} en protocolos. Este criterio de dominancia y espaciado no equivale a un diccionario de colores ni a la alternancia de las seis categorías; consultar sus asociaciones corregidas en la tabla.")
 p.append(f"El CSV del modelo suma {d['model_audit']['total_L1']:.0f} en L1; sus siete grupos físicos no equivalen automáticamente a las seis categorías locales. Los rangos corregidos producen {d['model_audit']['local_sums_from_ranges']}; no se completan los 120 que separan el subtotal local 1380 del ideal 1500. El cierre 500/500 cruza dos grupos singleton. Una prueba U de sumas o un espejo exacto es una operacionalización particular, no todo el algoritmo constructivo descrito en el Bootcamp.")
 p.append('El diccionario oficial define U como unfinished: no anudada al extremo, no rota y no cortada. Por tanto no se corrige U como si fuera una terminación desconocida. Si se excluye en una sensibilidad por acabado, cambia la población y no demuestra mejor integridad. Los códigos vacíos/NULL se cuentan aparte como no registrados.')
 p.append('Alcance: las correcciones cubren las familias declaradas y las búsquedas repetidas dentro de sus nulos, no toda la selección exploratoria histórica. Un resultado agregado sin exceso no demuestra ausencia de un género raro, y una plantilla monótona más frecuente no demuestra que un perfil menos frecuente sea imposible. Las coincidencias concretas siguen siendo candidatos para inspección física y semántica, sin convertirlas en traducciones probadas.')
 return '\n\n'.join(p)
lines=['# Ronda 6A — patrones explícitos, invariancia de escala y nulos','',
f'Universo limpio: {len(files)} fichas; B={B}; SEED={SEED}; seis familias inferenciales. Bases SQLite mode=ro + query_only; no se modifica el repositorio.',
'',
'## Auditoría de referencias y alcance','',json.dumps(REFERENCE_CORRECTION,ensure_ascii=False),'',f'Modo de integridad: {out["integrity_mode"]}. La corrida principal conserva U, cuyo significado oficial es unfinished (no rota, no cortada), y el universo histórico. QUIPU_EXCLUDE_UNFINISHED=1 ejecuta por separado una restricción por acabado, no una corrección de terminaciones desconocidas.','',
'La referencia local se corrigió contrastando Algoritmo Detalle.md con cords.csv; se conserva en JSON el vector anterior y el alcance de la corrección. Se leen también presentacion-resumen.md y model_group_spacing.csv. El resumen es interpretativo: el CSV no tiene etiquetas de categorías. Los rangos contiguos que reproducen el vector local solicitado son #7–10/#11–12/#13/#14–17/#18/#19–21. Se usa esa hipótesis declarada, sin atribuirle validación semántica.',
'',
'El CSV tiene SIETE grupos con sumas [800,700,800,580,148,500,500]; el perfil de seis bloques solicitado fusiona los dos grupos finales. Los espaciamientos del modelo se declaran illustrative. No se fusionan automáticamente grupos arqueológicos para fabricar esa arquitectura.',
'',
'En QU1001 hay diez adyacencias iguales en toda la secuencia, a cinco escalas (40,150,200,400,500); nueve dentro de grupos, a cuatro escalas. Hay ocho pares disjuntos globales y siete intragrupo. La lista de cinco pares de la consigna es ilustrativa, no un conteo exhaustivo. En ratios 2:1 hay tres adyacencias AB (7–8,8–9,9–10), aunque dos son los pares disjuntos 120–60. Esta diferencia de solapamiento se conserva en las pruebas.',
'',
json.dumps(sanitize(audit),ensure_ascii=False),'',
'## Definiciones preespecificadas y corrección','',
'- Integridad estándar conservadora: n_l1≥12, todas las L1 enlazadas a Large, (B rotas + terminaciones desconocidas)/n≤0,25, sin nueve artefactos ni coding_artifact_flag. Se reutilizan funciones del script 03 sin ejecutar main y sin bytecode. NULL se mantiene como hueco y jamás como cero.',
'- 6A1 cuerdas: ≥10 positivos conocidos y al menos dos valores positivos distintos; adyacencias estrictamente dentro del mismo grupo OKR positivo. Se exigen ≥2 escalas de pares ≥10, y se prueban pares disjuntos por corrida, número de escalas y adyacencias totales. El cierre 500/500 de QU1001 cruza dos grupos singleton y solo aparece en el diagnóstico global, no se hace una excepción arqueológica.',
'- Nulo de posiciones: se barajan todos los valores conocidos (incluidos ceros explícitos) entre todas las posiciones conocidas de una ficha; NULL y estructura quedan fijos. Se preserva el multiconjunto EXACTO. Así uniformidad por sí sola no puede producir evidencia; los registros planos se excluyen de simetría heterogénea.',
'- 6A1 grupos: se transportan suma, integridad y posición de cada grupo completo/incompleto. Grupos inválidos ID≤0 quedan como barreras fijas; los positivos se permutan sin descartar incompletos. Dos escalas exactas requieren sumas distintas; en la tolerancia 1% se agrupan escalas de medias próximas a ≤1%. Error relativo simétrico=|a−b|/((a+b)/2). Se exige ≥4 grupos completos.',
'- 6A2: ≥10 positivos conocidos; cada pareja intragrupo con ambos valores≥10 y razón entera en {2,5,10} o {2,3,4,5,6,10}, cualquiera de las direcciones. Se excluye 1:1. Se prueban también recuentos conjuntos ratio+igualdad cromática, con colores fijos y valores barajados, sin imponer códigos literales. Un color ausente no cuenta como igualdad.',
'- 6A3 orden: ≥6 grupos completos en la ficha, pero cada ventana de seis debe ser CONTIGUA y completa; no se unen grupos a través de NULL. Spearman máximo sobre ventanas y fwd/rev, para el vector local declarado, los seis bloques declarados y un control monótono de seis rangos. Cada permutación repite toda esa selección. Se excluyen ventanas de seis sumas constantes (rango indefinido).',
'- 6A4 U: ≥5 grupos completos; se conservan los verdaderos grupos primero/último, sin sustituirlos por los primeros/últimos conocidos. Mediana de interiores completos disponibles; se declara si el registro entero es completo. Las razones solo son evaluables con extremos y mediana positivos. Se prueban log min/extremos/mediana y log media/extremos/mediana, identidad cromática de secuencias de grupo (admitiendo inversión), y un espejo secundario de dos cuerdas en cada extremo: pares numéricos iguales a dos escalas distintas, ≥10 y por encima de la mediana global conocida de la ficha, con el mismo patrón bicolor en los extremos. Este último evita depender de fusionar singleton y no se confunde con U de sumas de grupo.',
'- p individuales corrigen elegir métricas dentro de cada ficha; FWER de familia usa mínimo de colas empíricas del conjunto aumentado observado+1999 nulos sobre TODAS las fichas/métricas de esa familia, con empates conservadores. Las colas se condicionan a realizaciones con prueba disponible cuando faltan extremos/ventanas; si no hay prueba se asigna cola 1. Se impone FWER≥p individual. Se divide además cada una de las cinco familias numéricas entre sus dos ramas (candidatos individuales y contraste agregado): para una conclusión que abarque toda Ronda 6A se usa min(1,12×FWER_familia) en candidatos y 12×Holm en agregados; las seis familias son simetría de cuerdas, simetría de grupos, ratios, orden, arquitectura y asociación cromática.',
'- Conteos agregados del corpus son contrastes separados de candidatos individuales: p unilateral por permutaciones, Holm dentro de su rama y factor doce (seis familias ×dos ramas) en las pruebas numéricas; las cuatro asociaciones cromáticas se ajustan por Holm y factor seis. Se informan aunque ningún candidato individual supere FWER. FWER no incluye la elección histórica de variables entre rondas ni valida semántica tributaria.',
'',
'## Resultados agregados del corpus','',
'| Familia | Métrica | Observado | Esperado nulo | p | Holm familia | Corrección ronda (×12) |',
'|---|---|---:|---:|---:|---:|---:|']
for name,tests in globaltests.items():
 for r in tests:lines.append(f'| {name} | {r["metric"]} | {r["observed"]:.4f} | {r["expected"]:.4f} | {r["p"]:.5f} | {r["p_Holm_family"]:.5f} | {r["p_round6"]:.5f} |')

lines.extend(['','## Control estricto: posiciones de grupos incompletos fijas','',
'La permutación libre transporta grupos incompletos y puede cambiar el número de ventanas evaluables o de adyacencias conocidas. Se repiten 6A1-grupos, 6A3-orden y 6A4-U permutando completos solo entre slots completos e incompletos solo entre slots incompletos (mismo SEED en generador separado). Se conserva EXACTAMENTE la máscara de completitud de grupos. Para declarar robustez se exige superar ambos modelos: p robusto=max(p libre,p máscara fija), nunca el menor.',
'',
'| Rama agregada | Métrica | Esperado máscara fija | p | R6A máscara fija | R6A robusto (ambos nulos) |',
'|---|---|---:|---:|---:|---:|'])
for name,tests in masked_global.items():
 for rr,primary in zip(tests,globaltests[name]):
  lines.append(f'| {name} | {rr["metric"]} | {rr["expected"]:.4f} | {rr["p"]:.5f} | {rr["p_round6"]:.5f} | {primary["p_round6_robust"]:.5f} |')
lines.extend(['','| Candidato simetría de grupos | FWER R6A libre | FWER R6A máscara fija | FWER robusto |','|---|---:|---:|---:|'])
for rr in families['6A1_grupos']['results'][:10]:
 lines.append(f'| {rr["q"]} | {rr["p_FWER_round6"]:.5f} | {rr["p_FWER_round6_masked"]:.5f} | {rr["p_FWER_round6_robust"]:.5f} |')

for name,res in families.items():
 lines.extend(['',f'## {name}: candidatos','',f'Fichas estructuralmente elegibles={res["N_structural"]}; con estadístico observado={res["N_observed"]}; significativas FWER familia={res["significant_family"]}; significativas R6A con nulo libre={res["significant_round6"]}; robustas a máscara fija={res.get("significant_robust",res["significant_round6"])}.',
'',
'| quipu | rec | n_l1 | grupos completos/total | mejor métrica | p individual | FWER familia | FWER R6A | estadísticos |',
'|---|---:|---:|---|---|---:|---:|---:|---|'])
 for r in res['results'][:10]:
  lines.append(f'| {r["q"]} | {r["rec"]} | {r["n_l1"]} | {r["n_complete_groups"]}/{r["n_groups"]} | {r["metric"]} | {r["p_ind"]:.5f} | {r["p_FWER_family"]:.5f} | {r["p_FWER_round6"]:.5f} | {r["all_statistics"]} |')
 if name=='6A1_grupos':
  lines.extend(['','Pares contiguos observados de los primeros cinco candidatos:'])
  for r in res['results'][:5]:lines.extend(['',r['q']+': '+json.dumps(files[r['file_index']].get('group_symmetric_pairs'),default=plain,ensure_ascii=False)])
 if name=='6A2_ratios':
  lines.extend(['','Pares de los primeros cinco candidatos (todas las ocurrencias y colores en JSON):'])
  for r in res['results'][:5]:
   f=files[r['file_index']];lines.extend(['',r['q']+': '+json.dumps(f.get('ratio_pairs',[]),default=plain,ensure_ascii=False)])
 if name=='6A3_orden':
  lines.extend(['','Ventanas de los primeros cinco candidatos:'])
  for r in res['results'][:5]:lines.extend(['',r['q']+': '+json.dumps(files[r['file_index']].get('rank_details'),default=plain,ensure_ascii=False)])
lines.extend(['','## 6A3 economía cromática','',
'Se requiere cobertura cromática≥80%. Dominancia mínima = los dos códigos de color más frecuentes cubren≥80% de TODAS las L1 y existen ≥2 grupos con al menos un intervalo interclúster real positivo en Large. Alternativa AAA–BBB = dos corridas máximas adyacentes de longitud exactamente tres (no extraer tres posiciones de corridas largas). Economía es la unión de ambos criterios. ≥5 códigos de color es alta diversidad, que puede solaparse con dominancia de dos códigos; no se fuerzan categorías excluyentes. Los patrones compuestos cuentan como códigos registrados, sin inferir cantidad de pigmentos físicos.',
'',
'| Universo | N | color disponible | economía mínima | dominante2+espacios | AAA–BBB | diversidad≥5 |',
'|---|---:|---:|---:|---:|---:|---:|'])
for key,r in economy.items():lines.append(f'| {key} | {r["N"]} | {r["N_color_available"]} | {r["economy"]} | {r["dominant2_spaced"]} | {r["AAA_BBB"]} | {r["high_diversity"]} |')
lines.extend(['','Asociación con protocolo y cuotas redondas: cuota=≥60% m10 entre≥10 valores≥10 de L1 con terminación conocida no B. Nulos estratificados por tamaño (límites 20,35,65,120) y serie de catálogo AS/UR/PE; contraste bilateral de diferencia de proporciones. Se muestra con y sin excluir positivos planos; Holm corrige las cuatro asociaciones, luego factor seis. Fisher es descriptivo sin esos controles. La taxonomía protocolo_multibloque ya usa color/seriación/agrupación: su asociación cromática no es una validación independiente ni causal.',
'',
'| Resultado | sin planos | N | tabla [[eco&sí,eco&no],[noeco&sí,noeco&no]] | OR | Δ proporción | p perm | Holm4 | R6A |',
'|---|---|---:|---|---:|---:|---:|---:|---:|'])
for r in associations:lines.append(f'| {r["outcome"]} | {r["nonflat"]} | {r["N"]} | {r["table"].tolist()} | {r["odds_ratio"]:.3f} | {r["effect"]:+.4f} | {r["p_permutation"]:.5f} | {r["p_Holm"]:.5f} | {r["p_round6"]:.5f} |')
lines.extend(['','## Verificación específica Top 5','',
'| quipu | completos/total | min extremos/mediana | media extremos/mediana | p simple U mínima | FWER familia U/espejo | FWER R6A |',
'|---|---|---|---|---|---|']
)
for z in special:
 if z.get('excluded'):
  lines.append(f'| {z["q"]} | excluido de este universo | NA | NA | NA | NA | NA |')
  continue
 u=z['U'];inf=z['inference']['6A4_U'];fmt=lambda x:'NA' if x is None or not np.isfinite(x) else f'{x:.5f}'
 lines.append(f'| {z["q"]} | {z["n_complete"]}/{len(z["group_sums"])} | {fmt(u["min_end_ratio"] if u else None)} | {fmt(u["mean_end_ratio"] if u else None)} | {fmt(inf["metric_pvalues"]["log_min_end_vs_mid"] if inf else None)} | {fmt(inf["p_FWER_family"] if inf else None)} | {fmt(inf["p_FWER_round6"] if inf else None)} |')
lines.extend(['','Diagnóstico completo de Top 5 (incluye datos ausentes y pares):',json.dumps(sanitize(special),ensure_ascii=False),'',
'## Conclusión','',
conclusion_text(out),'',
'## Reproducción','',
'python3 analisis/14_patrones_modelo_huanuco_nulos.py','',
'Dependencias locales existentes: Python, NumPy y SciPy; no se instalaron paquetes ni se escribieron archivos del repositorio. Se reutiliza solo lectura el script taxonómico 03. JSON completo 14_patrones_modelo_huanuco_nulos.json; semilla 2026112806; 1999 permutaciones por ficha y familia. SHA256 Medium='+out['sha256_medium']+'; Large='+out['sha256_large']+'.',
'',
'Si se integra: Codex · Ronda 6A, simetría multiescala, ratios vecinos, economía cromática, perfiles de rangos y apertura/cierre con controles nulos FWER · diseño, script, ejecución y reporte; declarar por componente en README.'])
OUT_MD.write_text('\n'.join(lines)+'\n')
print('DONE',len(files),'family/signif_robust',[(name,r.get('significant_robust',r['significant_round6'])) for name,r in families.items()],flush=True)
