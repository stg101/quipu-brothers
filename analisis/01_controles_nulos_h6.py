"""Ronda 2 antiartefactos. Solo lee SQLite; todos los artefactos van a /tmp."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import sqlite3,itertools,json,hashlib,math
from pathlib import Path
import numpy as np
import scipy
from scipy.stats import rankdata,poisson,chi2,binomtest
from scipy.optimize import minimize
B=1999; SEED=2026112802
rng=np.random.default_rng(SEED)
REPO_ROOT=Path(__file__).resolve().parent.parent
OUT_DIR=Path(os.environ.get('QUIPU_OUT_DIR','/tmp/quipu-analisis')); OUT_DIR.mkdir(parents=True,exist_ok=True)
DB=REPO_ROOT/'recursos/oficiales/data/medium/quipus.sqlite'
c=sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True); c.execute('PRAGMA query_only=ON')
H=np.array([360,440,240,180,40,120.])
HA=np.array([90,220,240,45,40,40.])
rows=c.execute('SELECT quipu_id,record_index,recorded_order,cord_id,total_value,color_pattern,color_status,okr_group_id,group_spacing_cm FROM cord WHERE okr_level=1 ORDER BY quipu_id,record_index,recorded_order,cord_id').fetchall()
subs={(q,r):n for q,r,n in c.execute('SELECT quipu_id,record_index,count(*) FROM cord WHERE okr_level>1 GROUP BY quipu_id,record_index')}
negative=dict(c.execute('SELECT okr_level,count(*) FROM cord WHERE okr_level<0 GROUP BY okr_level'))
aliases=dict(c.execute('SELECT quipu_id,alias FROM quipu'))
def serialize(x):
 if isinstance(x,np.ndarray): return x.tolist()
 if isinstance(x,np.generic): return x.item()
 raise TypeError(str(type(x)))
def pvalue(null,obs): return (1+int(np.sum(null>=obs-1e-12)))/(len(null)+1)
def blocks(rs,h):
 ids=[r[7] if h=='1A' else (r[5] if r[5] and r[5].strip() and r[6]!='absent' else None) for r in rs]
 groups=[list(g) for _,g in itertools.groupby(range(len(rs)),lambda i:ids[i])]
 colors={x:i+1 for i,x in enumerate(dict.fromkeys(ids)) if x is not None} if h=='1B' else {}
 attributes=[]; notes=[]
 for g in groups:
  vv=[rs[i][4] for i in g if rs[i][4] is not None]
  key=ids[g[0]]
  code=int(key is not None and key>0) if h=='1A' else colors.get(key,0)
  attributes.append([sum(vv),len(g),len(vv),code])
  spaces={rs[i][8] for i in g if rs[i][8] is not None}
  notes.append(dict(code=key,order=[rs[g[0]][2],rs[g[-1]][2]],spacing=next(iter(spaces)) if len(spaces)==1 else None))
 return np.array(attributes,float),notes
def permutation_blocks(attrs,h,permutations):
 m=len(attrs); P=np.tile(np.arange(m),(permutations+1,1))
 positions=np.flatnonzero(attrs[:,3]>0)
 if len(positions)>1:
  P[1:,positions]=positions[np.argsort(rng.random((permutations,len(positions))),axis=1)]
 S,N,K,C=[attrs[:,i][P] for i in range(4)]
 if h=='1B':
  boundary=np.ones_like(C,dtype=bool)
  boundary[:,1:]=(C[:,1:]!=C[:,:-1]) | (C[:,1:]==0)
  gid=np.cumsum(boundary,axis=1)-1+np.arange(permutations+1)[:,None]*m
  def aggregate(x): return np.bincount(gid.ravel(),weights=x.ravel(),minlength=(permutations+1)*m).reshape(permutations+1,m)
  S,N,K,C=aggregate(S),aggregate(N),aggregate(K),aggregate((C>0).astype(float))
 return S,N,K,C
def evaluate(S,N,K,C,h):
 if S.shape[1]<6: return None
 W,V,Z,Q=[np.lib.stride_tricks.sliding_window_view(x,6,axis=1) for x in [S,N,K,C]]
 valid=(W>0).all(axis=2)&(Z>0).all(axis=2)&(Q>0).all(axis=2)
 if h=='1A': valid&=(Z.sum(axis=2)*5>=V.sum(axis=2)*4)
 else: valid&=(V.sum(axis=2)>=8)&(V.sum(axis=2)<=35)
 M=np.divide(W,Z,out=np.zeros_like(W),where=Z>0)
 profiles={}
 for name,values,target in [('sum_Hsum',W,H),('mean_Havg',M,HA),('mean_Hsum',M,H)]:
  norm=np.linalg.norm(values,axis=2)
  score=np.maximum(values@(target/np.linalg.norm(target)),values@(target[::-1]/np.linalg.norm(target)))/np.maximum(norm,1e-300)
  profiles[name]=np.where(valid,score,-1.)
 return W,V,Z,valid,profiles
files=[]; original={h:[] for h in ['1A','1B']}
nulls={h:{p:np.zeros((B,2),int) for p in ['sum_Hsum','mean_Havg','mean_Hsum']} for h in original}
observed={h:{p:np.zeros(2,int) for p in nulls[h]} for h in original}
evaluated={h:0 for h in original}
for idx,(key,it) in enumerate(itertools.groupby(rows,lambda r:r[:2])):
 rs=list(it); n=len(rs)
 vals=[r[4] for r in rs]; pos=[v for v in vals if v is not None and v>0]
 a,an=blocks(rs,'1A'); b,bn=blocks(rs,'1B')
 ng=len({r[7] for r in rs if r[7] and r[7]>0})
 f=dict(quipu_id=key[0],record_index=key[1],alias=aliases.get(key[0]),n_l1=n,n_groups=ng,n_color_runs=int(np.sum(b[:,3]>0)),group_sizes=[int(x[1]) for x in a if x[3]>0],subs=subs.get(key,0),n_positive=len(pos),coverage=sum(v is not None for v in vals)/n)
 quota=[v%10==0 or v%100 in [33,34,66,67] for v in pos]
 f['quota_fraction']=float(np.mean(quota)) if pos else None
 f['mult10_fraction']=float(np.mean([v%10==0 for v in pos])) if pos else None
 f['third_fraction']=float(np.mean([v%100 in [33,34,66,67] for v in pos])) if pos else None
 adj=[vals[i]==vals[i+1] for i in range(n-1) if vals[i] is not None and vals[i+1] is not None and vals[i]>0 and vals[i+1]>0]
 mir=[vals[i]==vals[-i-1] for i in range(n//2) if vals[i] is not None and vals[-i-1] is not None and vals[i]>0 and vals[-i-1]>0]
 f['adjacent_equal_fraction']=float(np.mean(adj)) if adj else 0.
 f['mirror_equal_fraction']=float(np.mean(mir)) if mir else 0.
 pair=max(f['adjacent_equal_fraction'],f['mirror_equal_fraction'])
 f['planning_score']=.7*(f['quota_fraction'] or 0)+.2*pair+.1*min(1,f['subs']/n)
 f['best']={}
 if key[0]=='QU0552': f['whole_OKR_groups']=[dict(sum_observed=int(g[0]),size=int(g[1]),known=int(g[2]),note=note) for g,note in zip(a,an) if g[3]>0]
 for h,attrs,notes in [('1A',a,an),('1B',b,bn)]:
  if len(attrs)<6: continue
  # Universe = all structurally possible fichas, not a selection on observed cosines.
  S,N,K,C=permutation_blocks(attrs,h,B)
  result=evaluate(S,N,K,C,h)
  if result is None: continue
  W,V,Z,valid,profiles=result
  evaluated[h]+=1
  for profile,scores in profiles.items():
   for t,threshold in enumerate([.92,.95]):
    observed[h][profile][t]+=int(np.any(scores[0]>=threshold))
    nulls[h][profile][:,t]+=np.any(scores[1:]>=threshold,axis=1)
  for j in np.flatnonzero(valid[0]):
   v=W[0,j]; rec=dict(quipu_id=key[0],record_index=key[1],vector=v,lengths=V[0,j],known=Z[0,j],notes=notes[j:j+6],index=j)
   original[h].append(rec)
  if valid[0].any():
   best=int(np.argmax(profiles['sum_Hsum'][0])); score=float(profiles['sum_Hsum'][0,best])
   raw=W[0,best]; forward=float(raw@H); reverse=float(raw@H[::-1])
   f['best'][h]=dict(cosine=score,direction='fwd' if forward>=reverse else 'rev',vector=raw if forward>=reverse else raw[::-1],order=[notes[best]['order'][0],notes[best+5]['order'][1]],coverage=float(Z[0,best].sum()/V[0,best].sum()))
 files.append(f)
 if (idx+1)%100==0: print('Fichas procesadas',idx+1,flush=True)
assert len(files)==587
assert observed['1A']['sum_Hsum'].tolist()==[94,52],observed['1A']
assert observed['1B']['sum_Hsum'].tolist()==[80,45],observed['1B']
print('2.2 completo; recuentos observados replican ronda 1',flush=True)
# 2.1: exact exhaustive reference-template control.
perms=sorted({min(p,p[::-1]) for p in itertools.permutations(H.tolist())})
assert len(perms)==360
templates=np.array(perms); canonical=tuple(min(H.tolist(),H[::-1].tolist())); trueidx=perms.index(canonical)
t21={}
for h,records in original.items():
 keys=list(dict.fromkeys((x['quipu_id'],x['record_index']) for x in records))
 sums=np.stack([r['vector'] for r in records])
 normalized=sums/np.linalg.norm(sums,axis=1,keepdims=True)
 unit=templates/np.linalg.norm(H)
 cos=np.maximum(normalized@unit.T,normalized[:,::-1]@unit.T)
 centered=rankdata(sums,axis=1)-3.5
 rnorm=np.linalg.norm(centered,axis=1,keepdims=True)
 normalizedrank=np.divide(centered,rnorm,out=np.zeros_like(centered),where=rnorm>0)
 ranktpl=rankdata(templates,axis=1)-3.5
 ranktpl/=np.linalg.norm(ranktpl,axis=1,keepdims=True)
 sp=np.maximum(normalizedrank@ranktpl.T,normalizedrank[:,::-1]@ranktpl.T)
 sp[rnorm[:,0]==0]=-np.inf
 maxcos=[]; maxsp=[]
 for key in keys:
  indices=[i for i,r in enumerate(records) if (r['quipu_id'],r['record_index'])==key]
  maxcos.append(cos[indices].max(axis=0)); maxsp.append(sp[indices].max(axis=0))
 maxcos=np.array(maxcos); maxsp=np.array(maxsp)
 counts92=(maxcos>=.92).sum(axis=0); counts95=(maxcos>=.95).sum(axis=0)
 scounts=(maxsp>=.85-1e-12).sum(axis=0); smean=np.nanmean(np.where(np.isfinite(maxsp),maxsp,np.nan),axis=0)
 metrics=dict(cos92=counts92,cos95=counts95,spearman85=scounts,spearman_mean=smean)
 ranks={}
 for label,v in metrics.items():
  x=v[trueidx]; greater=int(np.sum(v>x+1e-12)); ties=int(np.sum(np.isclose(v,x,atol=1e-12,rtol=0)))
  ranks[label]=dict(value=float(x),rank=greater+1,tie_last=greater+ties,ties=ties,percentile=100*(360-greater-ties/2)/360,template_tail_fraction=(greater+ties)/360,p_bonf8=min(1,8*(greater+ties)/360))
 table=[]
 for i in range(360):
  template=list(H) if i==trueidx else list(templates[i])
  table.append(dict(template=template,true_H6=i==trueidx,cos92=int(counts92[i]),cos95=int(counts95[i]),spearman85=int(scounts[i]),spearman_mean=float(smean[i])))
 table.sort(key=lambda x:(-x['cos95'],-x['cos92'],-x['spearman85']))
 t21[h]=dict(n_fichas=len(keys),n_windows=len(records),n_fichas_spearman_defined=int(np.sum(np.isfinite(maxsp[:,0]))),H6_ranks=ranks,templates=table)
# 2.2 summaries.
t22={}
for h in original:
 t22[h]={}
 for profile in nulls[h]:
  entries=[]
  for t,threshold in enumerate([.92,.95]):
   null=nulls[h][profile][:,t]; obs=int(observed[h][profile][t]); sd=float(null.std(ddof=1))
   exceed=int(np.sum(null>=obs)); mc=binomtest(exceed,B).proportion_ci(confidence_level=.95)
   entries.append(dict(MC_tail_CI95=[mc.low,mc.high],threshold=threshold,observed=obs,expected=float(null.mean()),null_CI95=np.quantile(null,[.025,.975]),p_global=pvalue(null,obs),z=(obs-float(null.mean()))/sd if sd else None,exceedances=int(np.sum(null>=obs))))
  t22[h][profile]=entries
# 2.3: smooth counts and cluster-aware local permutation.
features=['n_groups','group_sizes','n_color_runs']
t23={}
for feature in features:
 hist=np.zeros((len(files),max(15,max(max(f[feature]) if isinstance(f[feature],list) and f[feature] else (f[feature] if not isinstance(f[feature],list) else 0) for f in files))+1),int)
 for i,f in enumerate(files):
  v=f[feature] if isinstance(f[feature],list) else [f[feature]]
  for k in v: hist[i,k]+=1
 total=hist.sum(axis=0)
 tests=[]
 for k in [4,5,6,7,8]:
  triplet=hist[:,k-1:k+2]
  expected=float(triplet.sum()/3)
  shifts=rng.integers(0,3,(B,len(files)))
  null=triplet[np.arange(len(files))[None,:],shifts].sum(axis=1)
  obs=int(total[k])
  tests.append(dict(k=k,neighbors=[int(total[k-1]),int(total[k+1])],observed=obs,expected=expected,p=pvalue(null,obs),p_bonf18=min(1,18*pvalue(null,obs)),z=(obs-float(null.mean()))/float(null.std(ddof=1)) if null.std() else None))
 residue=np.zeros((len(files),3),int)
 for k in range(5,hist.shape[1]):
  if k%6 in [5,0,1]: residue[:,[5,0,1].index(k%6)]+=hist[:,k]
 null=residue[np.arange(len(files))[None,:],rng.integers(0,3,(B,len(files)))].sum(axis=1)
 multiples=dict(observed=int(residue[:,1].sum()),expected=float(residue.sum()/3),p=pvalue(null,residue[:,1].sum()),p_bonf18=min(1,18*pvalue(null,residue[:,1].sum())))
 # Smooth log quadratic Poisson fit excludes 6 and 12; exploratory model diagnostic.
 ks=np.arange(2,15); y=total[ks]; train=~np.isin(ks,[6,12])
 X=np.column_stack([np.ones(len(ks)),(ks-8)/6,((ks-8)/6)**2])
 def loss(beta):
  eta=np.clip(X[train]@beta,-30,30)
  return float(np.sum(np.exp(eta)-y[train]*eta))
 fit=minimize(loss,[math.log(max(1,float(y[train].mean()))),0,0],method='BFGS')
 mu=np.exp(X@fit.x)
 dev=float(2*np.sum(np.where(y[train]>0,y[train]*np.log(np.maximum(y[train],1)/mu[train]),0)-(y[train]-mu[train])))
 smooth=dict(observed_2_14=y,expected_2_14=mu,fit_success=bool(fit.success),training_deviance=dev,training_df=int(train.sum()-3),training_gof_p=float(chi2.sf(dev,train.sum()-3)),n6_expected=float(mu[4]),n6_poisson_tail=float(poisson.sf(y[4]-1,mu[4])),multiples6_12_observed=int(y[4]+y[10]),multiples6_12_expected=float(mu[4]+mu[10]),multiples6_12_poisson_tail=float(poisson.sf(y[4]+y[10]-1,mu[4]+mu[10])))
 t23[feature]=dict(hist_2_14=dict(zip(map(int,ks),map(int,y))),tests=tests,multiples6=multiples,smooth=smooth)
# 2.4: intersection, not a claim of decoded semantics.
cross=[]
for f in files:
 if not f['best'] or f['n_positive']<10: continue
 cos=max(v['cosine'] for v in f['best'].values())
 if cos<.92: continue
 f['best_cosine']=cos
 f['combined_score']=f['planning_score']*cos
 cross.append(f)
cross.sort(key=lambda x:(-x['combined_score'],-x['quota_fraction'],-x['best_cosine'],x['quipu_id'],x['record_index']))
eligible=[f for f in files if f['n_positive']>=10 and f['best']]
strata={}
for i,f in enumerate(eligible):
 stratum=int(np.digitize(f['n_l1'],[15,30,60,120,240]))
 strata.setdefault(stratum,[]).append(i)
strong=np.array([max(x['cosine'] for x in f['best'].values())>=.95 for f in eligible])
quota=np.array([f['quota_fraction']>=.8 for f in eligible])
obs=int(np.sum(strong&quota)); null=np.zeros(B,int)
for indices in strata.values():
 mask=quota[indices]
 perms=rng.random((B,len(indices))).argsort(axis=1)
 null+=np.sum(mask[perms]&strong[indices][None,:],axis=1)
cross_test=dict(n_eligible=len(eligible),strong_and_quota80_observed=obs,expected=float(null.mean()),p_size_stratified=pvalue(null,obs),null_CI95=np.quantile(null,[.025,.975]),strata_n_l1=[15,30,60,120,240])
control=[f for f in files if f['quipu_id']=='QU0552']
out=dict(database=str(DB),sha256=hashlib.sha256(DB.read_bytes()).hexdigest(),seed=SEED,permutations=B,n_fichas=len(files),negative_levels=negative,test21=t21,test22=t22,test23=t23,test24=dict(top10=cross[:10],intersection_test=cross_test,QU0552=control),all_cross_candidates=cross)
(OUT_DIR/'01_controles_nulos_h6.json').write_text(json.dumps(out,default=serialize,ensure_ascii=False,indent=2))
lines=['# Ronda 2 — controles antiartefacto de seis categorías','',
f'Solo lectura SQLite; {len(files)} fichas de nivel 1; {B} permutaciones; semilla {SEED}; SHA256 {out["sha256"]}.',
'','## Test 2.1 — especificidad de plantilla','',
'360 órdenes de los seis valores distintos, identificando cada orden con su reversa. Se escanean exactamente las ventanas positivas de Ronda 1; los recuentos de H6 replican 94/52 (1A) y 80/45 (1B). Cada ficha cuenta una sola vez. Se excluyen de Spearman los vectores constantes (correlación indefinida), sin excluirlos del coseno. La correlación de Spearman se maximiza independientemente sobre ventanas y dirección por ficha y plantilla; media sobre las fichas con algún vector positivo (no condicionada al umbral coseno). Percentil alto significa mayor frecuencia; puesto con empates = 1 + número de plantillas estrictamente mejores. La fracción de plantillas con resultado ≥H6 es un contraste exacto de especificidad relativa bajo una referencia uniforme de los 360 órdenes; no es un p causal ni demuestra que los órdenes fueran equiprobables históricamente.',
'',
'| Hipótesis | Métrica | H6 | Puesto–último empate /360 | Percentil | Fracción plantillas ≥ H6 | p Bonferroni8 |',
'|---|---|---:|---|---:|---:|---:|']
for h,x in t21.items():
 for label,r in x['H6_ranks'].items():
  lines.append(f'| {h} | {label} | {r["value"]:.5f} | {r["rank"]}–{r["tie_last"]} | {r["percentile"]:.2f} | {r["template_tail_fraction"]:.5f} | {r["p_bonf8"]:.5f} |')
for h,x in t21.items():
 lines.extend(['',f'### {h}: Top 10 órdenes por cos≥0,95 (desempate cos≥0,92 y Spearman)','',
 '| Plantilla (orden o su reversa) | cos≥.92 | cos≥.95 | Spearman≥.85 | Spearman media | Forma |',
 '|---|---:|---:|---:|---:|---|'])
 for t in x['templates'][:10]:
  v=t['template']; dif=np.diff(v)
  peaks=sum(v[i]>v[i-1] and v[i]>v[i+1] for i in range(1,5))
  shape='monótona' if (dif>0).all() or (dif<0).all() else ('máximo extremo' if int(np.argmax(v)) in [0,5] else 'máximo interior')+f'; {peaks} picos internos'
  lines.append(f'| {[int(z) for z in t["template"]]} | {t["cos92"]} | {t["cos95"]} | {t["spearman85"]} | {t["spearman_mean"]:.5f} | {shape} |')
lines.extend(['','## Test 2.2 — grupos intactos y medias','',
'Se permuta el orden de TODOS los grupos/bloques de cada ficha, transportando su suma observada, longitud y número de valores conocidos intactos. Los tramos de grupo OKR inválido o de color ausente quedan como barreras fijas. En 1B se vuelven a fusionar los bloques vecinos que tras la permutación tienen el mismo color, para que el nulo siga contando corridas reales; no se aceptan falsos límites cromáticos. Se vuelve a escanear todo el universo, incluyendo fichas que inicialmente no tenían ventana positiva. La cobertura ≥80% de 1A y las longitudes 8–35 de 1B se reevalúan en cada permutación.',
'',
'Promedio = suma de observados / número de cuerdas con valor conocido del bloque, jamás suma / longitud si hay NULL. H6_avg=[90,220,240,45,40,40]. Se muestran tanto medias vs H6_avg como medias vs H6_sum. Se conserva la distinción NULL/0 y se exige suma positiva en los seis componentes. No se afirma que una media basada en datos parciales sea el verdadero promedio completo.',
'',
'| Hipótesis | Perfil | Umbral | Fichas observadas | Esperadas | p global | IC95% cola MC | z |',
'|---|---|---:|---:|---:|---:|---|---:|'])
for h,profiles in t22.items():
 for profile,es in profiles.items():
  for e in es:
   lines.append(f'| {h} | {profile} | {e["threshold"]} | {e["observed"]} | {e["expected"]:.3f} | {e["p_global"]:.5f} | [{e["MC_tail_CI95"][0]:.5f}, {e["MC_tail_CI95"][1]:.5f}] | {e["z"]:.3f} |')
lines.extend(['','Son 12 comparaciones exploratorias en esta tabla: Bonferroni aislado de 2.2 requiere p≤0,05/12≈0,00417; no incluye la selección histórica de hipótesis entre rondas. p=(1+#nulos≥observado)/2000, mínimo 0,0005. La selección de ventanas y fwd/rev se repite dentro de cada realización.','',
'## Test 2.3 — ¿es especial el número seis?','',
'Se examinan n_groups por ficha (IDs positivos distintos), tamaños de tramos contiguos de grupos OKR y número de corridas cromáticas no vacías. La unidad de permutación es siempre la ficha: para cada k se rota aleatoriamente el triplete de sus conteos (k−1,k,k+1), conservando la dependencia interna entre grupos del mismo espécimen; esto contrasta preferencia local bajo intercambiabilidad aproximada de vecinos, no un mecanismo de producción de quipus. Se corrigen 18 contrastes: tres variables por cinco k y múltiplos de seis.',
'',
'Para múltiplos se comparan clases {5,11,17,…}, {6,12,18,…}, {7,13,19,…}, rotando los tres conteos conjuntamente por ficha. Una distribución descendente o multimodal puede invalidar la intercambiabilidad local; el ajuste suave adjunto sirve como diagnóstico y sus p Poisson NO son concluyentes si falla la bondad del ajuste o existe agrupación intra-ficha.',
'',
'| Variable | k | Observado | Vecinos | Esperado local | p | p Bonferroni18 |',
'|---|---|---:|---|---:|---:|---:|'])
for feature,s in t23.items():
 for t in s['tests']:
  lines.append(f'| {feature} | {t["k"]} | {t["observed"]} | {t["neighbors"]} | {t["expected"]:.3f} | {t["p"]:.5f} | {t["p_bonf18"]:.5f} |')
 t=s['multiples6']
 lines.append(f'| {feature} | múltiplos 6 | {t["observed"]} | clases 6m±1 | {t["expected"]:.3f} | {t["p"]:.5f} | {t["p_bonf18"]:.5f} |')
for feature,s in t23.items():
 lines.extend(['',f'### {feature}: distribución exacta k=2..14 y ajuste suave','',json.dumps(s['hist_2_14'],ensure_ascii=False),'',
 'Modelo Poisson log-cuadrático, ajustado a k=2..14 excluyendo 6 y 12; no trata las frecuencias del corpus como una muestra arqueológica aleatoria:',json.dumps(s['smooth'],default=serialize,ensure_ascii=False)])
lines.extend(['','## Test 2.4 — cruce con aritmética de planificación','',
'Indicador de cuotas solicitado: entre valores positivos, v%10==0 o v%100∈{33,34,66,67}; estos residuos son una heurística decimal, NO una demostración de tercios exactos ni de planificación. Se exigen al menos 10 valores positivos y cos≥0,92 en 1A o 1B. Pares = máximo de fracción de vecinos iguales y fracción de parejas espejo iguales, comparando solo parejas positivas conocidas y conservando posiciones.',
'',
'Ranking exploratorio declarado: planning_score=0,7·fracción_cuotas +0,2·pares +0,1·min(1,n_subs/n_l1); combined_score=planning_score·máximo_coseno. Subsidiarias = okr_level>1; niveles negativos se excluyen explícitamente. Los pesos son una convención para ordenar, sin p-valor intrínseco ni validación semántica.',
'',
'| quipu_id | record | n_l1 / grupos / positivos | cos 1A | cos 1B | cuotas / ×10 / residuos | vecinos / espejo | subsidiarias | score conjunto | notas |',
'|---|---:|---|---|---|---|---|---:|---:|---|'])
for f in cross[:10]:
 co=lambda h: f'{f["best"][h]["cosine"]:.6f}' if h in f['best'] else 'NA'
 note='; '.join(h+': '+str(b['order'])+' '+b['direction']+' cobertura='+f'{b["coverage"]:.3f}' for h,b in f['best'].items())
 lines.append('| '+' | '.join([f['quipu_id'],str(f['record_index']),f'{f["n_l1"]}/{f["n_groups"]}/{f["n_positive"]}',co('1A'),co('1B'),f'{f["quota_fraction"]:.3f}/{f["mult10_fraction"]:.3f}/{f["third_fraction"]:.3f}',f'{f["adjacent_equal_fraction"]:.3f}/{f["mirror_equal_fraction"]:.3f}',str(f['subs']),f'{f["combined_score"]:.6f}',note])+' |')
lines.extend(['','Contraste exploratorio de asociación entre cos≥0,95 y cuotas≥80%, permutando etiquetas de cuota entre fichas dentro de estratos de n_l1 (límites 15,30,60,120,240); no prueba por sí mismo los pares ni las subsidiarias:',json.dumps(cross_test,default=serialize,ensure_ascii=False),'',
'Control explícito QU0552 / PE037 (incluido aunque no entre en el Top 10):',json.dumps(control,default=serialize,ensure_ascii=False),'',
'## Interpretación para Pregunta 3','',

'No se verifica una firma Huánuco completa que supere TODOS los controles. Lo que permanece es una regularidad de ordenamiento de magnitudes en este corpus, especialmente en grupos OKR: las sumas y las medias contra H6_sum superan la permutación de grupos intactos (p=0,0005 en ambos umbrales). Aplicando incluso Bonferroni a los 39 contrastes primarios de esta ronda (8+12+18+1; umbral≈0,001282), permanecen estos contrastes de 1A, pero no los cromáticos de 1B; los p de ajustes suaves se usan solo como diagnósticos. Por tanto, el exceso de 1A no se explica únicamente por que los grupos largos sumen más; sí admite una explicación más general por jerarquías de valor y perfiles con máximos hacia un extremo.',
'',
'La plantilla monótona [440,360,240,180,120,40] o su reversa produce 61 fichas con cos≥0,95 en 1A, frente a 52 de H6. H6 queda en puestos 7–8 de 360 (cola exacta 8/360=0,02222); está favorecida, pero no es única y no conserva significación al corregir las ocho métricas de especificidad. En 1B, H6 ocupa puestos 31–37 (37/360=0,10278), sin especificidad clara. Es evidencia compatible con familias de perfiles jerárquicos, no una ley general inca demostrada ni una identificación de seis categorías tributarias.',
'',
'La predicción más fiel por cuerda, H6_avg, NO muestra exceso: 1A p=0,425/0,2955 y 1B p=0,5465/0,48. Aunque sum_Hsum y mean_Hsum cromáticos a cos≥0,95 sobreviven la corrección aislada de 12 contrastes (p=0,002/0,0025), no rescatan la especificidad de la plantilla ni el perfil medio del modelo.',
'',
'No aparece una preferencia robusta por seis: n_groups=6 p=0,178; group_size=6 p=0,1865 al preservar fichas como conglomerados; n_color_runs=6 p=0,6895. Los múltiplos de seis tampoco superan Bonferroni18. El aparente p Poisson diminuto para grupos de tamaño seis es un artefacto de un ajuste suave rechazado (bondad de ajuste ≈1,43e-13) y de ignorar la concentración de grupos dentro de piezas; no debe presentarse como hallazgo.',
'',
'La coincidencia fuerte con cuotas tampoco se enriquece: una ficha con cos≥0,95 y cuotas≥80%, frente a 2,651 esperadas (p=0,9585). QU0552 sí confirma por separado cuotas=100%, 26 cuerdas, seis grupos iniciales con suma 4586 y un grupo final de 10 cuerdas con suma 4733; el espaciado 9,3 está registrado en el sexto grupo (campo leído una vez por grupo), y su mejor coseno 1A=0,902328 no alcanza siquiera 0,92, por lo que esa evidencia de planificación no valida por sí misma la firma local H6.',
'',
'Para Pregunta 3, resultado defendible: se descarta un orden completamente intercambiable de grupos como explicación suficiente del exceso OKR, y se descarta atribuir todo a tamaños de grupos. Se mantienen como resultados negativos la singularidad estadística del seis, el perfil medio fiel de Huánuco, la especificidad exclusiva del orden exacto y el enriquecimiento combinado con cuotas. Probar un género de planificación requiere controles propios de cuotas/partición y validación externa; aquí no se ha demostrado.',
'',
'Los datos del corpus no constituyen un muestreo aleatorio de la población inca; hay fichas múltiples y dependencias entre piezas que no se deduplicaron más allá de (quipu_id,record_index). Estos controles permiten descartar explicaciones concretas dentro del corpus, pero no legitiman afirmar una ley general inca o una asignación de seis oficios tributarios sin evidencia independiente. Una regularidad que solo supera alguno de los controles debe presentarse como tal, sin declarar que supera todos.',
'',
'## Reproducción y transparencia','',
'python analisis/01_controles_nulos_h6.py','',
'El script se reproduce directamente desde SQLite, sin depender de los archivos temporales de Ronda 1; verifica por aserción los cuatro conteos originales. JSON completo: /tmp/quipu-analisis/01_controles_nulos_h6.json. Dependencias locales existentes: NumPy '+np.__version__+'; SciPy '+scipy.__version__+'. No se instaló nada ni se modificó el repositorio. Si se integra, declarar por componente en README: Codex · Ronda 2 antiartefacto, plantillas alternativas, nulos de grupos, frecuencia del seis y cruce de cuotas · diseño, ejecución y reporte.'])
(OUT_DIR/'01_controles_nulos_h6.md').write_text('\n'.join(lines)+'\n')
print('RESUMEN 2.1',json.dumps({h:x['H6_ranks'] for h,x in t21.items()},default=serialize),flush=True)
print('RESUMEN 2.2',json.dumps(t22,default=serialize),flush=True)
print('RESUMEN 2.3',json.dumps({h:dict(tests=x['tests'],multiples=x['multiples6']) for h,x in t23.items()},default=serialize),flush=True)
print('RESUMEN 2.4',json.dumps(cross_test,default=serialize),flush=True)
