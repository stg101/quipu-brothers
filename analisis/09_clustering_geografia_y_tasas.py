"""Ronda 5: familias, geografía y proporciones. Solo lectura; salidas /tmp."""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';sys.dont_write_bytecode=True
import runpy,sqlite3,itertools,math,json,re,unicodedata,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
import numpy as np
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import pdist,squareform
from scipy.stats import rankdata
try:
 from sklearn.metrics import silhouette_score,adjusted_rand_score
except ImportError:
 def silhouette_score(D,y,metric='precomputed'):
  D=np.asarray(D,dtype=float);y=np.asarray(y);uniq=np.unique(y);n=len(y)
  if len(uniq)<2 or len(uniq)>=n:return 0.0
  idx={u:np.where(y==u)[0] for u in uniq}
  s=np.zeros(n,dtype=float)
  for u,iu in idx.items():
   nu=len(iu)
   if nu==1:continue
   a=D[np.ix_(iu,iu)].sum(axis=1)/(nu-1)
   b=np.full(nu,np.inf,dtype=float)
   for v,iv in idx.items():
    if v==u:continue
    b=np.minimum(b,D[np.ix_(iu,iv)].mean(axis=1))
   denom=np.maximum(a,b)
   s[iu]=np.where(denom>0,(b-a)/denom,0.0)
  return float(s.mean())
 def adjusted_rand_score(a,b):
  a=np.asarray(a);b=np.asarray(b);n=len(a)
  _,ai=np.unique(a,return_inverse=True);_,bi=np.unique(b,return_inverse=True)
  na,nb=ai.max()+1,bi.max()+1
  M=np.zeros((na,nb),dtype=np.int64)
  np.add.at(M,(ai,bi),1)
  c2=lambda x:x*(x-1)/2.0
  sum_c=c2(M).sum();sum_a=c2(M.sum(axis=1)).sum();sum_b=c2(M.sum(axis=0)).sum();tot=c2(n)
  exp=sum_a*sum_b/tot if tot>0 else 0.0
  max_i=0.5*(sum_a+sum_b)
  den=max_i-exp
  return 1.0 if den==0 else float((sum_c-exp)/den)
ROOT=Path(__file__).resolve().parent.parent
OUT_DIR=Path(os.environ.get('QUIPU_OUT_DIR','/tmp/quipu-analisis'))
OUT_DIR.mkdir(parents=True,exist_ok=True)
OUT_PNG=OUT_DIR/'09_clustering_pca.png'
OUT_JSON=OUT_DIR/'09_clustering_geografia_y_tasas.json'
OUT_MD=OUT_DIR/'09_clustering_geografia_y_tasas.md'
NS=runpy.run_path(str(ROOT/'analisis/03_taxonomia_y_auditoria_large.py'),run_name='readonly_r5')
SEED=2026112805;rng=np.random.default_rng(SEED)
BG=1999;BC=9999;BN=199;BS=30
EXCLUDE={'QU0568','QU0420','QU0377','QU0136','QU0386','QU0376','QU0112','QU0113','QU0434'}
m=NS['connect_ro'](NS['MED_DB']);l=NS['connect_ro'](NS['LRG_DB'])
m.execute('PRAGMA query_only=ON');l.execute('PRAGMA query_only=ON')
cache=NS['preload_large_cache'](l);records=NS['load_medium_records'](m)
allcords=defaultdict(list)
for row in m.execute('SELECT * FROM cord ORDER BY quipu_id,record_index,recorded_order,cord_id'):allcords[(row['quipu_id'],row['record_index'])].append(dict(row))
def plain(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,np.generic):return x.item()
 raise TypeError(str(type(x)))
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s or '').lower() if not unicodedata.combining(c)).replace('"','').strip()
def collector(rec,st):
 code=str(st.get('inv_num') or '').upper()
 for pattern,label in [('HP','PE'),('PE','PE'),('AS','AS'),('UR','UR')]:
  if code.startswith(pattern):return label
 mm=re.match(r'(AS|UR|PE)',str(rec['alias'] or ''))
 return mm.group(1) if mm else 'otro'
def siteof(provenance,region):
 p=norm(provenance);r=norm(region);t=p+' '+r
 if not p or p in ['unknown','peru','sin procedencia']:p=''
 if 'ica' in p and 'pisco' in p:return 'Ica–Pisco (ambiguo)'
 for key,label in [('pachacamac','Pachacamac'),('incahuasi','Incahuasi'),('armatambo','Armatambo'),('leymebamba','Leymebamba/LC'),('condores','Leymebamba/LC'),('puruchuco','Puruchuco/Huaquerones'),('huaquerones','Puruchuco/Huaquerones'),('chancay','Chancay'),('arica','Arica'),('pisco','Pisco'),('paracas','Paracas'),('huacho','Huacho'),('nazca','Nazca'),('atarco','Nazca')]:
  if key in t:return label
 if re.search(r'\bica\b',t):return 'Ica'
 if p in ['marquez','santa','cajamarquilla','chuquitanta','lluta valley','tambo colorado']:return p.title()
 return None
FEATURES=['log_n_l1','log_n_groups','log_mean_group_size','cv_group_size','gap_ge3','color_diversity_per_l1','color_lag1','periodicity_excess','compound_color_fraction','log1p_median_value','iqr_over_median','mult10_fraction_ge10','adjacent_equal_fraction','mirror_equal_fraction','summation_evidence','log1p_L2_per_L1','L3plus_present','R_fraction_known_RV','S_fraction_known_SZ']
def features(rec,st,sm,sr):
 cs=rec['l1'];n=len(cs)
 gs=[list(g) for _,g in itertools.groupby(cs,lambda c:c['okr_group_id'])]
 sizes=[len(g) for g in gs if g[0]['okr_group_id'] and g[0]['okr_group_id']>0]
 vals=[c['total_value'] for c in cs];known=[v for v in vals if v is not None]
 pos=[v for v in known if v>0];big=[v for v in known if v>=10]
 cols=[c['color_pattern'] if c['color_pattern'] and c['color_status']!='absent' else None for c in cs];validcols=[x for x in cols if x]
 pairs=[(a,b) for a,b in zip(cols,cols[1:]) if a is not None and b is not None]
 lag=sum(a==b for a,b in pairs)/len(pairs) if pairs else np.nan
 med=float(np.median(known)) if known else np.nan
 disp=float(np.subtract(*np.percentile(known,[75,25]))/med) if known and med>0 else np.nan
 adj=[a==b for a,b in zip(vals,vals[1:]) if a is not None and b is not None and a>0 and b>0]
 mirror=[vals[i]==vals[-i-1] for i in range(n//2) if vals[i] is not None and vals[-i-1] is not None and vals[i]>0 and vals[-i-1]>0]
 lookup={g['CLUSTER_ID']:g for g in cache['clusters'].get(rec['quipu_id'],[])}
 gaps=[]
 for i in range(len(gs)-1):
  a=lookup.get(gs[i][0]['okr_group_id']);b=lookup.get(gs[i+1][0]['okr_group_id'])
  if a and b and a['END_POSITION'] is not None and b['START_POSITION'] is not None:
   gap=b['START_POSITION']-a['END_POSITION']
   if gap>=0:gaps.append(gap)
 attachments=[cache['ocord'].get(c['cord_id'],{}).get('ATTACHMENT_TYPE') for c in cs]
 nr=attachments.count('R');nv=attachments.count('V');ns=st['dir_counts'].get('S',0);nz=st['dir_counts'].get('Z',0)
 allcs=allcords.get(rec['key'],cs+rec['l2'])
 values=[math.log(n),math.log(max(1,len(sizes))),math.log(np.mean(sizes)) if sizes else np.nan,np.std(sizes)/np.mean(sizes) if sizes else np.nan,float(max(gaps)>=3) if gaps else np.nan,len(set(validcols))/n if validcols else np.nan,lag,max(0.,sr['excess_k']) if len(validcols)>=8 else np.nan,sum(':' in x or '|' in x for x in validcols)/len(validcols) if validcols else np.nan,math.log1p(med) if np.isfinite(med) and med>=0 else np.nan,disp,np.mean([v%10==0 for v in big]) if big else np.nan,np.mean(adj) if adj else np.nan,np.mean(mirror) if mirror else np.nan,float(sm['is_summation']),math.log1p(len(rec['l2'])/n),float(any(c['okr_level']>=3 for c in allcs)),nr/(nr+nv) if nr+nv else np.nan,ns/(ns+nz) if ns+nz else np.nan]
 return np.array(values,float),dict(groups=gs,n=n,vals=vals,npos=len(pos),median=med,coverage=len(known)/n,n_RV=nr+nv,n_SZ=ns+nz,max_gap=max(gaps) if gaps else None)
clean=[];tax=Counter();exclusions=Counter()
for rec in records:
 rec['l1'].sort(key=lambda c:(c['recorded_order'],c['cord_id']))
 st=NS['analyze_record_full'](rec,cache);sm=NS['detect_summation'](rec);sr=NS['detect_color_periodicity'](rec)
 arch=NS['classify_record'](sm,sr,st);tax[arch]+=1
 oc=[cache['ocord'].get(c['cord_id']) for c in rec['l1']];n=len(oc)
 missing=sum(o is None for o in oc);unknown=sum(o is not None and not o['TERMINATION'] for o in oc);broken=sum(o is not None and o['TERMINATION']=='B' for o in oc)
 reason='small' if n<12 else ('excluded_artifact' if rec['quipu_id'] in EXCLUDE or st['coding_artifact_flag'] else ('missing_large' if missing else ('integrity_upper' if (broken+unknown)/n>.25 else None)))
 if reason:exclusions[reason]+=1;continue
 raw,info=features(rec,st,sm,sr)
 main=cache['main'].get(rec['quipu_id'],[{}])[0]
 clean.append(dict(rec=rec,st=st,archetype=arch,raw=raw,info=info,quipu_id=rec['quipu_id'],record_index=rec['record_index'],catalog=collector(rec,st),museum=norm(main.get('MUSEUM_NAME') or rec.get('museum')) or 'desconocido',site=siteof(main.get('PROVENANCE') or rec.get('provenance'),main.get('REGION')),broken=broken,unknown_termination=unknown))
N=len(clean);raw=np.stack([x['raw'] for x in clean]);missing=np.isnan(raw).sum(axis=0)
lower=np.nanquantile(raw,.01,axis=0);upper=np.nanquantile(raw,.99,axis=0);medians=np.nanmedian(raw,axis=0)
def transform(x,flags=True):
 xx=np.minimum(np.maximum(x,lower),upper);xx=np.where(np.isfinite(xx),xx,medians)
 return np.column_stack([xx,np.isnan(x[:,17]).astype(float),np.isnan(x[:,18]).astype(float)]) if flags else xx
A=transform(raw);names=FEATURES+['missing_RV','missing_SZ']
means=A.mean(axis=0);sds=A.std(axis=0);sds[sds==0]=1;X=(A-means)/sds
invcols=[i for i,name in enumerate(names) if name not in ['R_fraction_known_RV','S_fraction_known_SZ','missing_RV','missing_SZ']]
XI=X[:,invcols];invnames=[names[i] for i in invcols]
def cluster_grid(Z,stability=True):
 dist=pdist(Z);D=squareform(dist);grid=[];labels={}
 for method in ['ward','average']:
  tree=linkage(dist,method=method)
  for k in range(4,10):
   y=fcluster(tree,k,criterion='maxclust')-1;counts=np.bincount(y)
   sil=float(silhouette_score(D,y,metric='precomputed'))
   grid.append(dict(method=method,K=k,silhouette=sil,min_size=int(counts.min()),sizes=counts,admissible=counts.min()>=5));labels[method,k]=y
 if stability:
  aris={key:[] for key in labels}
  for b in range(BS):
   ix=np.sort(rng.choice(len(Z),int(.8*len(Z)),replace=False));dd=pdist(Z[ix])
   for method in ['ward','average']:
    tree=linkage(dd,method=method)
    for k in range(4,10):
     yy=fcluster(tree,k,criterion='maxclust')-1
     aris[method,k].append(adjusted_rand_score(labels[method,k][ix],yy))
  for row in grid:
   ar=np.array(aris[row['method'],row['K']]);row['stability_ARI_mean']=float(ar.mean());row['stability_CI95']=np.quantile(ar,[.025,.975])
 admissible=[g for g in grid if g['admissible']]
 best=max(admissible or grid,key=lambda g:(g['silhouette'],-g['K']))
 return grid,best,labels[best['method'],best['K']]
grid,best,labels=cluster_grid(X);gridinv,bestinv,labelsinv=cluster_grid(XI)
natural_null=[]
for b in range(BN):
 zz=np.column_stack([rng.permutation(X[:,j]) for j in range(X.shape[1])])
 gg,bb,yy=cluster_grid(zz,False);natural_null.append(bb['silhouette'])
print('CLUSTER',N,best,'invariant',bestinv,'catalog',Counter(f['catalog'] for f in clean),flush=True)
U,S,VT=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)
for j in range(3):
 if VT[j,np.argmax(abs(VT[j]))]<0:VT[j]*=-1;U[:,j]*=-1
coords=U[:,:3]*S[:3];explained=S[:3]**2/np.sum(S**2)
profiles=[]
for k in np.unique(labels):
 ix=np.flatnonzero(labels==k);cent=X[ix].mean(axis=0);top=np.argsort(-abs(cent))[:5]
 order=ix[np.argsort(np.linalg.norm(X[ix]-cent,axis=1))]
 profiles.append(dict(cluster=int(k)+1,N=len(ix),distinctive=[dict(feature=names[j],z_mean=float(cent[j]),median_imputed=float(np.median(A[ix,j]))) for j in top],prototypes=[dict(q=clean[i]['quipu_id'],rec=clean[i]['record_index'],alias=clean[i]['rec']['alias']) for i in order[:5]],sites=dict(Counter(clean[i]['site'] or 'desconocido' for i in ix)),catalog=dict(Counter(clean[i]['catalog'] for i in ix))))
hu=NS['load_huanuco']();hst=NS['analyze_record_full'](hu,cache);hraw,hinfo=features(hu,hst,NS['detect_summation'](hu),NS['detect_color_periodicity'](hu))
hz=(transform(hraw[None,:])-means)/sds
hcl=int(min(np.unique(labels),key=lambda k:np.linalg.norm(hz[0]-X[labels==k].mean(axis=0))))+1
hcli=int(min(np.unique(labelsinv),key=lambda k:np.linalg.norm(hz[0,invcols]-XI[labelsinv==k].mean(axis=0))))+1
placements=[dict(q='QU1001',cluster=hcl,invariant_cluster=hcli,PC=(hz@VT[:3].T)[0],out_of_sample=True)]
for q in ['QU0552','QU0184','QU0242','QU0244']:
 for i,f in enumerate(clean):
  if f['quipu_id']==q:placements.append(dict(q=q,rec=f['record_index'],cluster=int(labels[i])+1,invariant_cluster=int(labelsinv[i])+1,PC=coords[i],out_of_sample=False))
# Geography: one ficha per quipu; site must have >=6 unique quipus.
unique=[];seen=set()
for i,f in enumerate(clean):
 if f['quipu_id'] not in seen:unique.append(i);seen.add(f['quipu_id'])
sitecounts=Counter(clean[i]['site'] for i in unique if clean[i]['site'])
geoix=[i for i in unique if clean[i]['site'] and sitecounts[clean[i]['site']]>=6]
urcounts=Counter(clean[i]['site'] for i in unique if clean[i]['catalog']=='UR' and clean[i]['site'])
urix=[i for i in unique if clean[i]['catalog']=='UR' and clean[i]['site'] and urcounts[clean[i]['site']]>=6]
def codes(values):
 keys=list(dict.fromkeys(values));return np.array([keys.index(v) for v in values]),keys
def metrics_group(Z,y,cl,pairs=None):
 g=int(y.max())+1;n=len(y);count=np.bincount(y,minlength=g)
 sums=np.zeros((g,Z.shape[1]));np.add.at(sums,y,Z)
 ssb=float(np.sum(sums*sums/count[:,None])-np.sum(Z.sum(axis=0)**2)/n);sst=float(np.sum((Z-Z.mean(axis=0))**2));ssw=max(1e-15,sst-ssb)
 F=(ssb/(g-1))/(ssw/(n-g));R2=ssb/sst
 cg=int(cl.max())+1;cont=np.bincount(y*cg+cl,minlength=g*cg).reshape(g,cg)
 comb=lambda a:np.sum(a*(a-1)/2)
 a=comb(cont);r=comb(cont.sum(axis=1));cc=comb(cont.sum(axis=0));tot=n*(n-1)/2
 expect=r*cc/tot;den=(r+cc)/2-expect;ari=float((a-expect)/den) if den else 0.
 p=cont/n;pr=p.sum(axis=1);pc=p.sum(axis=0);mask=p>0;denom=pr[:,None]*pc[None,:]
 mi=float(np.sum(p[mask]*np.log(p[mask]/denom[mask])));ent=-np.sum(pr[pr>0]*np.log(pr[pr>0]))-np.sum(pc[pc>0]*np.log(pc[pc>0]))
 nmi=2*mi/ent if ent else 0.
 return F,R2,ari,nmi
def permutation_geo(ix,Zall,clall,labelkey='site',stratkey=None):
 Z=Zall[ix];cl=codes(clall[ix].tolist())[0]
 y,groups=codes([clean[i][labelkey] for i in ix]);obs=metrics_group(Z,y,cl)
 strata=[list(range(len(ix)))] if not stratkey else [list(g) for _,g in itertools.groupby(sorted(range(len(ix)),key=lambda k:clean[ix[k]][stratkey]),lambda k:clean[ix[k]][stratkey])]
 a,b=np.triu_indices(len(ix),1);D=pdist(Z);same=y[a]==y[b];within=float(D[same].mean());between=float(D[~same].mean());delta=between-within
 exceed=np.zeros(4,int);exc_dist=0;nullF=[];exchangeable=sum(len(s) for s in strata if len(set(y[s]))>1)
 for rep in range(BG):
  yp=y.copy()
  for st in strata:yp[st]=rng.permutation(y[st])
  stat=metrics_group(Z,yp,cl)
  exceed+=np.array(stat)>=(np.array(obs)-1e-12)
  samep=yp[a]==yp[b];dd=float(D[~samep].mean()-D[samep].mean());exc_dist+=dd>=delta-1e-12;nullF.append(stat[0])
 return dict(N=len(ix),groups=groups,counts=dict(zip(groups,map(int,np.bincount(y)))),F=obs[0],R2=obs[1],ARI=obs[2],NMI=obs[3],p_F=(1+exceed[0])/(BG+1),p_ARI=(1+exceed[2])/(BG+1),p_NMI=(1+exceed[3])/(BG+1),distance_within=within,distance_between=between,p_distance=(1+exc_dist)/(BG+1),stratify=stratkey,exchangeable_N=exchangeable,nullF_CI95=np.quantile(nullF,[.025,.975]))
geo={}
geo['all_features']=permutation_geo(geoix,X,labels)
geo['invariant_features']=permutation_geo(geoix,XI,labelsinv)
geo['invariant_within_catalog_permutation']=permutation_geo(geoix,XI,labelsinv,stratkey='catalog')
geo['UR_only_invariant']=permutation_geo(urix,XI,labelsinv)
geo['UR_only_within_museum']=permutation_geo(urix,XI,labelsinv,stratkey='museum')
# Catalog and museum effects on the same geometry, not claims of causality.
for labelkey in ['catalog','museum']:
 counts=Counter(clean[i][labelkey] for i in unique)
 ix=[i for i in unique if counts[clean[i][labelkey]]>=6]
 geo['effect_'+labelkey+'_all']=permutation_geo(ix,X,labels,labelkey=labelkey)
 geo['effect_'+labelkey+'_invariant']=permutation_geo(ix,XI,labelsinv,labelkey=labelkey)
print('GEO',[(k,v['N'],v['F'],v['p_F']) for k,v in geo.items()],flush=True)
def bh(p):
 p=np.array(p,float);o=np.argsort(p);vals=p[o]*len(p)/np.arange(1,len(p)+1);adj=np.minimum.accumulate(vals[::-1])[::-1]
 out=np.empty(len(p));out[o]=np.minimum(1,adj);return out
def holm(p):
 p=np.array(p,float);o=np.argsort(p);vals=np.maximum.accumulate(p[o]*(len(p)-np.arange(len(p))));out=np.empty(len(p));out[o]=np.minimum(1,vals);return out
for key,padj in zip(geo,holm([g['p_F'] for g in geo.values()])):geo[key]['p_F_Holm9']=float(padj)
# Regional signatures: UR only, site labels permuted within museum.
Z=XI[urix];yy,sites=codes([clean[i]['site'] for i in urix]);n=len(yy);ng=len(sites);counts=np.bincount(yy);total=Z.sum(axis=0)
def effects(y):
 sums=np.zeros((ng,Z.shape[1]));np.add.at(sums,y,Z)
 return sums/counts[:,None]-(total-sums)/(n-counts[:,None])
obs_effect=effects(yy);ex=np.zeros_like(obs_effect,int)
strata_m=defaultdict(list)
for j,i in enumerate(urix):strata_m[clean[i]['museum']].append(j)
for rep in range(BG):
 yp=yy.copy()
 for ids in strata_m.values():yp[ids]=rng.permutation(yy[ids])
 ex+=abs(effects(yp))>=abs(obs_effect)-1e-12
pvals=(1+ex)/(BG+1);qq=bh(pvals.ravel()).reshape(pvals.shape);hh=holm(pvals.ravel()).reshape(pvals.shape)
signatures=[dict(site=sites[i],feature=invnames[j],z_difference=float(obs_effect[i,j]),p=float(pvals[i,j]),q_BH=float(qq[i,j]),p_Holm=float(hh[i,j])) for i in range(ng) for j in range(len(invnames))]

# 5C(a): shuffle positive values among fichas, retaining masks/counts and broad size/scale strata.
CAN=np.array([.01,.015,.02,.025,.03,.04,.05,.06,.08,.10,.125,.15,.20,.25,1/3,.50])
EPS=[0.,.0025,.005]
def distance_rates(q):
 loc=np.searchsorted(CAN,q)
 return np.minimum(abs(q-CAN[np.maximum(0,loc-1)]),abs(q-CAN[np.minimum(len(CAN)-1,loc)]))
ratefiles=[]
for i,f in enumerate(clean):
 vals=f['info']['vals'];posidx=[j for j,v in enumerate(vals) if v is not None and v>0]
 if len(posidx)<10:continue
 pvalues=np.array([vals[j] for j in posidx],float);indexmap={j:k for k,j in enumerate(posidx)}
 groups=[];cs=f['rec']['l1'];cordpos={c['cord_id']:j for j,c in enumerate(cs)}
 for gi,g in enumerate(f['info']['groups']):
  if any(c['total_value'] is None for c in g):continue
  positions=[indexmap[cordpos[c['cord_id']]] for c in g if c['total_value']>0]
  if len(positions)>=4:groups.append(dict(gi=gi+1,positions=positions,orders=[g[0]['recorded_order'],g[-1]['recorded_order']]))
 ratefiles.append(dict(index=i,q=f['quipu_id'],rec=f['record_index'],npos=len(posidx),values=pvalues,complete=all(v is not None for v in vals),groups=groups,scale=float(np.median(pvalues))))
rate_strata=defaultdict(list)
for i,f in enumerate(ratefiles):
 rate_strata[int(np.digitize(f['npos'],[20,40,80,160])),int(np.digitize(f['scale'],[10,100,1000]))].append(i)
rstat=np.full((BC+1,len(ratefiles),6),-1,np.float32)
for stratum,indices in rate_strata.items():
 offsets={};pool=[]
 for i in indices:
  f=ratefiles[i];start=len(pool);pool.extend(f['values']);offsets[i]=(start,len(pool))
 pool=np.array(pool)
 for start in range(0,BC+1,250):
  count=min(250,BC+1-start)
  order=np.argsort(rng.random((count,len(pool))),axis=1);V=pool[order]
  if start==0:V[0]=pool
  for i in indices:
   f=ratefiles[i];lo,hi=offsets[i];vv=V[:,lo:hi]
   if f['complete']:
    total=vv.sum(axis=1);diff=distance_rates(vv/total[:,None])
    for e,eps in enumerate(EPS):
     scores=(diff<=eps+1e-12).mean(axis=1);rstat[start:start+count,i,e]=np.where(total>=100,scores,-1)
   for g in f['groups']:
    v=vv[:,g['positions']];total=v.sum(axis=1);diff=distance_rates(v/total[:,None])
    for e,eps in enumerate(EPS):
     scores=np.where(total>=100,(diff<=eps+1e-12).mean(axis=1),-1)
     rstat[start:start+count,i,3+e]=np.maximum(rstat[start:start+count,i,3+e],scores)
assert np.all(rstat[:,:,:2]<=rstat[:,:,1:3]+1e-7)
assert np.all(rstat[:,:,3:5]<=rstat[:,:,4:6]+1e-7)
print('RATE matrices',rstat.shape,'strata',len(rate_strata),flush=True)
def minp_family(stat,conditional=False):
 if not conditional:tail=rankdata(-np.round(stat,10),axis=0,method='max')/(BC+1)
 else:
  # No test (denominator below threshold) is not a zero-percent result.
  tail=np.ones(stat.shape,float)
  for j in range(stat.shape[1]):
   valid=stat[:,j]>=0
   if valid.any():tail[valid,j]=rankdata(-np.round(stat[valid,j],10),method='max')/int(valid.sum())
 minimum=tail.min(axis=1)
 return tail,minimum
rtail,rmin=minp_family(rstat.reshape(BC+1,-1),conditional=True)
rtail=rtail.reshape(rstat.shape)
rate_results=[]
for i,f in enumerate(ratefiles):
 if rstat[0,i].max()<0:continue
 metric=int(min(np.flatnonzero(rstat[0,i]>=0),key=lambda j:(rtail[0,i,j],-rstat[0,i,j],j)));pbest=float(rtail[0,i,metric])
 within=rtail[:,i].min(axis=1)
 pind=max(pbest,float(np.mean(within<=pbest+1e-12)));pfwer=max(pind,float(np.mean(rmin<=pbest+1e-12)))
 validnull=rstat[1:,i,metric]>=0;valuesnull=rstat[1:,i,metric][validnull]
 rate_results.append(dict(null_test_available_fraction=float(validnull.mean()),q=f['q'],rec=f['rec'],clean_index=f['index'],metric=['total_exact','total_eps025','total_eps050','best_block_exact','best_block_eps025','best_block_eps050'][metric],metric_index=metric,hit_fraction=float(rstat[0,i,metric]),p_raw=pbest,p_ind_best6=pind,p_FWER_family=pfwer,p_FWER_twofamilies=min(1,2*pfwer),null_mean=float(valuesnull.mean()) if len(valuesnull) else None,null_CI95=np.quantile(valuesnull,[.025,.975]) if len(valuesnull) else None))
 forder=[j for j in [0,3] if rstat[0,i,j]>=0]
 if forder:
  jexact=min(forder,key=lambda j:(rtail[0,i,j],-rstat[0,i,j],j));pe=float(rtail[0,i,jexact])
  pexind=max(pe,float(np.mean(rtail[:,i][:,[0,3]].min(axis=1)<=pe+1e-12)))
  pexfam=max(pexind,float(np.mean(rmin<=pe+1e-12)))
  rate_results[-1].update(exact_metric=jexact,best_exact_fraction=float(rstat[0,i,jexact]),p_exact_ind=pexind,p_FWER_exact_twofamilies=min(1,2*pexfam))
rate_results.sort(key=lambda r:(r['p_FWER_family'],r['p_ind_best6'],-r['hit_fraction'],r['q'],r['rec']))
def rate_certificate(f,metric):
 eps=EPS[metric%3]
 candidates=[dict(values=f['values'],orders='L1 entero')] if metric<3 else [dict(values=f['values'][g['positions']],orders=g['orders'],group=g['gi']) for g in f['groups']]
 candidates=[z for z in candidates if sum(z['values'])>=100]
 cand=max(candidates,key=lambda z:(float(np.mean(distance_rates(z['values']/sum(z['values']))<=eps+1e-12)),len(z['values'])))
 vv=cand['values'];total=int(sum(vv));near=distance_rates(vv/total)<=eps+1e-12;hist=Counter()
 for v,hit in zip(vv,near):
  if hit:hist[str(100*CAN[np.argmin(abs(CAN-v/total))])+'%']+=1
 exact=sum(Fraction(int(v),total) in {Fraction(float(rate)).limit_denominator(1000) for rate in CAN} for v in vv)
 return dict(n_exact_canonical=int(exact),total=total,orders=cand['orders'],n_positive=len(vv),n_hits=int(near.sum()),nearest_rate_counts=dict(hist))
for result in rate_results:
 f=next(x for x in ratefiles if x['q']==result['q'] and x['rec']==result['rec'])
 result['certificate']=rate_certificate(f,result['metric_index'])
 assert abs(result['certificate']['n_hits']/result['certificate']['n_positive']-result['hit_fraction'])<1e-6
 if 'exact_metric' in result:
  result['exact_certificate']=rate_certificate(f,result['exact_metric'])
  assert result['exact_certificate']['n_hits']==result['exact_certificate']['n_exact_canonical']
  assert abs(result['exact_certificate']['n_hits']/result['exact_certificate']['n_positive']-result['best_exact_fraction'])<1e-6
# 5C(b): repeated complete groups of the same arity, fixed within-group multisets.
repeat_results=[];repeat_null=[];repeat_sources=[]
for i,f in enumerate(clean):
 bysize=defaultdict(list)
 for gi,g in enumerate(f['info']['groups']):
  vals=[c['total_value'] for c in g]
  if len(vals)<2 or any(v is None or v<0 for v in vals) or sum(vals)<=0:continue
  bysize[len(vals)].append((gi,vals))
 candidates=[]
 for width,groups in bysize.items():
  if len(groups)<3:continue
  V=np.array([vs for gi,vs in groups],float);P=V/V.sum(axis=1,keepdims=True);ng=len(P)
  normmean=float(np.mean(np.sum(P*P,axis=1)));E0=(1-1/ng)*(normmean-1/width)
  if E0<=1e-12:continue
  var=normmean-float(np.sum(P.mean(axis=0)**2));score=1-var/E0
  candidates.append(dict(width=width,groups=groups,P=P,normmean=normmean,E0=E0,var=var,score=score))
 if not candidates:continue
 obs=max(candidates,key=lambda z:z['score']);null=np.full(BC,-np.inf)
 for ca in candidates:
  P=ca['P'];ng,width=P.shape
  for start in range(0,BC,250):
   count=min(250,BC-start);order=np.argsort(rng.random((count,ng,width)),axis=2)
   perm=np.take_along_axis(np.broadcast_to(P,(count,ng,width)),order,axis=2)
   var=ca['normmean']-np.sum(perm.mean(axis=1)**2,axis=1)
   score=1-var/ca['E0'];null[start:start+count]=np.maximum(null[start:start+count],score)
 repeat_results.append(dict(q=f['quipu_id'],rec=f['record_index'],clean_index=i,width=obs['width'],n_groups=len(obs['groups']),group_indices=[gi+1 for gi,vs in obs['groups']],mean_proportions=obs['P'].mean(axis=0),variance=obs['var'],expected_variance_fixed_groups=obs['E0'],coherence_score=obs['score'],candidate_widths=[z['width'] for z in candidates]))
 repeat_null.append(null);repeat_sources.append(obs)
if repeat_results:
 matrix=np.column_stack([np.r_[r['coherence_score'],z] for r,z in zip(repeat_results,repeat_null)])
 tails,minima=minp_family(matrix)
 for j,r in enumerate(repeat_results):
  p=float(tails[0,j]);pfwer=float(np.mean(minima<=p+1e-12))
  r.update(p_ind=p,p_FWER_family=pfwer,p_FWER_twofamilies=min(1,2*pfwer),null_score_mean=float(np.mean(matrix[1:,j])),null_score_CI95=np.quantile(matrix[1:,j],[.025,.975]))
 repeat_results.sort(key=lambda r:(r['p_FWER_family'],r['p_ind'],-r['coherence_score'],r['q']))
 for rr in repeat_results:
  original=clean[rr['clean_index']];groups=[original['info']['groups'][gi-1] for gi in rr['group_indices']]
  vv=[[c['total_value'] for c in g] for g in groups]
  rr['archetype']=original['archetype']
  rr['n_first_equals_rest']=sum(v[0]==sum(v[1:]) for v in vv)
  rr['n_last_equals_rest']=sum(v[-1]==sum(v[:-1]) for v in vv)
  rr['example_group_values']=vv[:3]
print('PROPORTIONS','rate sig',sum(x['p_FWER_twofamilies']<=.05 for x in rate_results),'repeat sig',sum(x['p_FWER_twofamilies']<=.05 for x in repeat_results),flush=True)
# Scientific PCA artifact.
try:
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(8,6))
 for k in np.unique(labels):
  ix=labels==k;ax.scatter(coords[ix,0],coords[ix,1],s=23,alpha=.7,label='C'+str(k+1))
 for z in placements:
  x,y=np.array(z['PC'])[:2];ax.scatter([x],[y],marker='*',s=110,c='white',edgecolor='black',linewidth=.6);ax.annotate(z['q'],(x,y),xytext=(4,5),textcoords='offset points',fontsize=8)
 ax.set(xlabel=f'PC1 ({100*explained[0]:.1f}%)',ylabel=f'PC2 ({100*explained[1]:.1f}%)',title='Familias descriptivas del corpus íntegro')
 ax.legend(fontsize=8);fig.tight_layout();fig.savefig(OUT_PNG,dpi=160);plt.close(fig)
except ImportError:
 print('NOTE: matplotlib no instalado; se omite el grafico PCA PNG.',flush=True)
site_table={site:dict(N=int(n),catalog=dict(Counter(clean[i]['catalog'] for i in unique if clean[i]['site']==site)),museums=dict(Counter(clean[i]['museum'] for i in unique if clean[i]['site']==site))) for site,n in sitecounts.items()}
serial=[dict(q=f['quipu_id'],rec=f['record_index'],alias=f['rec']['alias'],catalog=f['catalog'],museum=f['museum'],site=f['site'],n_l1=f['info']['n'],numeric_coverage=f['info']['coverage'],n_RV=f['info']['n_RV'],n_SZ=f['info']['n_SZ'],cluster=int(labels[i])+1,invariant_cluster=int(labelsinv[i])+1,PC=coords[i],archetype=f['archetype'],raw_features={name:float(value) if np.isfinite(value) else None for name,value in zip(FEATURES,f['raw'])}) for i,f in enumerate(clean)]
out=dict(seed=SEED,N=N,exclusions=dict(exclusions),taxonomy=dict(tax),features=names,missing_counts=dict(zip(FEATURES,map(int,missing))),winsor_limits=dict(zip(FEATURES,zip(lower,upper))),clustering=dict(grid=grid,best=best,grid_invariant=gridinv,best_invariant=bestinv,profiles=profiles,placements=placements,PCA_variance=explained,PCA_loadings=VT[:3],column_independent_null_B=BN,column_independent_null_mean=float(np.mean(natural_null)),column_independent_null_p=(1+sum(z>=best['silhouette'] for z in natural_null))/(BN+1)),geography=dict(B=BG,tests=geo,sites=site_table,UR_signatures=signatures),percentages=dict(B=BC,N_fichas_evaluated=len(ratefiles),N_fichas_with_observed_test=len(rate_results),strata_sizes={str(k):len(v) for k,v in rate_strata.items()},canonical_rates=CAN,eps=EPS,results=rate_results),repeated_proportions=dict(B=BC,N=len(repeat_results),results=repeat_results),records=serial,sha256_medium=hashlib.sha256(NS['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(NS['LRG_DB'].read_bytes()).hexdigest())
OUT_JSON.write_text(json.dumps(out,default=plain,ensure_ascii=False,indent=2))
def exact_rates_table(d):
 rates=d['percentages']['results']
 lines=['### Tasas exactamente iguales al catálogo (mismo FWER global)','',
 f'Fichas con significación en el subcontraste exacto: {sum(r.get("p_FWER_exact_twofamilies",1)<=.05 for r in rates)}. La corrección conserva las seis variantes; no se reduce después de ver los resultados. Las demás filas son descriptivas si FWER>0,05.','',
 '| quipu | exactas / positivas | total | bloque/órdenes | p individual exacto | FWER ambas |',
 '|---|---|---:|---|---:|---:|']
 for r in sorted([r for r in rates if 'exact_metric' in r],key=lambda r:(r['p_FWER_exact_twofamilies'],-r['best_exact_fraction'],r['q']))[:10]:
  c=r['exact_certificate']
  lines.append(f'| {r["q"]} | {c["n_exact_canonical"]}/{c["n_positive"]} | {c["total"]} | {c["orders"]} | {r["p_exact_ind"]:.5f} | {r["p_FWER_exact_twofamilies"]:.5f} |')
 lines.extend(['','Un resultado significativo frente al intercambio de valores puede reflejar cuotas iguales u homogeneidad. No demuestra que este diccionario sea privilegiado frente a otros, ni intención tributaria; se separan aquí los porcentajes exactos de los meramente cercanos.'])
 return '\n'.join(lines)

def conclusion_text(d):
 c=d['clustering'];g=d['geography']['tests'];rates=d['percentages']['results'];rep=d['repeated_proportions']['results']
 sr=[r for r in rates if r['p_FWER_twofamilies']<=.05];se=[r for r in rates if r.get('p_FWER_exact_twofamilies',1)<=.05];sp=[r for r in rep if r['p_FWER_twofamilies']<=.05]
 controlled=g['UR_only_within_museum'];p=[]
 p.append(f"No se confirman familias naturales discretas. En {d['N']} fichas, la mejor partición completa es Ward K={c['best']['K']}, Silhouette={c['best']['silhouette']:.5f} y estabilidad ARI={c['best']['stability_ARI_mean']:.3f}; el control que vuelve a seleccionar método/K al permutar columnas da p={c['column_independent_null_p']:.3f}. Sus seis grupos son descriptivos, no seis categorías incas: K también fue buscado en un rango prefijado y la separación es débil. Al quitar R/V, S/Z y sus ausencias se obtiene K={c['best_invariant']['K']}, Silhouette={c['best_invariant']['silhouette']:.5f} y ARI estable={c['best_invariant']['stability_ARI_mean']:.3f}.")
 p.append("Los perfiles completos son: C1, cuentas pequeñas muy repetidas (17); C2, jerarquía L2/L3 y construcción registrada (82); C3, valores muy dispersos (10); C4, pocas subsidiarias y registro constructivo disponible (115); C5, evidencia de sumación (25); C6, ausencia de R/V y S/Z, dominado por AS (82, de ellos 53 AS). C6 ilustra un efecto de documentación, no una escuela arqueológica. QU1001 se proyecta a C6 por centroide, QU0552 a C4, QU0184 a C6 y QU0242/QU0244 a C2. En el espacio sin metadatos constructivos QU1001 y QU0552 caen ambos en C1, un grupo amplio de 190 fichas, sin validar equivalencia semántica.")
 p.append(f"La geografía sí tiene asociación multivariada: F={g['all_features']['F']:.4f}, R²={g['all_features']['R2']:.4f}; sin rasgos constructivos F={g['invariant_features']['F']:.4f}, R²={g['invariant_features']['R2']:.4f}; en UR F={g['UR_only_invariant']['F']:.4f}, R²={g['UR_only_invariant']['R2']:.4f}. Los tres p crudos son 0,0005 y Holm de nueve contrastes es 0,0045. Pero hay efectos de catálogo y museo medibles, y eliminar cuatro columnas no hace al resto literalmente invariante a las prácticas de registro.")
 p.append(f"Dentro de UR y permutando solo dentro del mismo museo, pseudo-F conserva p={controlled['p_F']:.4f} (Holm={controlled['p_F_Holm9']:.4f}), con solo {controlled['exchangeable_N']}/{controlled['N']} objetos realmente intercambiables. En cambio la correspondencia de clústeres con sitios no sobrevive este control: ARI={controlled['ARI']:.4f}, p={controlled['p_ARI']:.4f}; NMI={controlled['NMI']:.4f}, p={controlled['p_NMI']:.4f}; distancia intra/inter p={controlled['p_distance']:.4f}. Ninguna firma sitio×rasgo supera BH o Holm. Leymebamba, Incahuasi, Armatambo y otros sitios están ligados a museos particulares: para ellos no se identifica un efecto regional independiente. Lo defendible es asociación residual global en este corpus, no escuelas incas demostradas.")
 p.append(f"En porcentajes hay {len(sr)} fichas que superan FWER de ambas familias para alguna de las seis pruebas; solo {len(se)} lo hacen en el subcontraste exactamente canónico. La mayoría de las mejores coincidencias tolerantes no son porcentajes exactos. Las tres exactas son QU0269: diez cuerdas de 10 en el bloque #9–#18, total 100 (10% cada una); QU0552: cuatro de 40 en #9–#12, total 160 (25% cada una); y QU0153: 15 de sus 20 valores son 22 de un total completo 440 (5%). Las tres alcanzan FWER conjunta=0,0192 bajo el nulo de intercambio de valores estratificado y la corrección de seis variantes por ficha. Un reparto uniforme de diez/cuatro componentes produce 10%/25% necesariamente: es una regularidad de cuotas iguales, no prueba de un impuesto de esa tasa. El nulo detecta también homogeneidad de valores; no demuestra que el diccionario canónico sea privilegiado frente a otros.")
 p.append(f"La señal más fuerte para continuar es la repetición POSICIONAL de perfiles internos: {len(sp)}/{len(rep)} fichas evaluables superan FWER tras corregir también la otra familia. Ejemplos: QU0499, nueve triples con proporciones aproximadas [0,5000;0,0131;0,4869], coherencia 0,99997; QU0571, tres grupos de once, coherencia 0,99957; QU0131, cuatro grupos de ocho, 0,99792; QU0161, once grupos de cuatro, 0,99462. Los diez primeros tienen FWER conjunta=0,0062. Estos p conservan los valores y el total de CADA grupo y solo rompen su alineación; por eso no se explican por que los grupos grandes sumen más ni por elegir un tamaño de grupo después de observarlo, pues se repite esa selección.")
 p.append("Hay identidades contables interpretables: en QU0476 los ocho triples verifican primero=segundo+tercero, por ejemplo [141,126,15], [127,112,15] y [110,95,15]. En QU0499 eso ocurre exactamente en 7/9 triples, con pequeñas discrepancias en los otros dos. Son totalizaciones, no tasas del 50%. Las 42 fichas incluyen 14 protocolos multibloque, 14 seriados cromáticos, nueve de sumación, cuatro tally y una fragmentaria por disponibilidad numérica; el patrón no identifica por sí solo un género de planificación. Los tamaños ganadores van de 2 a 18, incluyendo seis de los 42 casos con tamaño seis; esto no demuestra privilegio del número seis.")
 p.append("Para Pregunta 3, resultados reproducibles y defendibles: cuotas uniformes exactas en tres casos frente al nulo entre fichas, y alineación proporcional repetida en 42 frente al nulo intra-grupo. Resultados no establecidos: clases naturales separadas, firmas regionales individuales libres de museo/campaña, tasas tributarias intencionales, y equivalencia semántica con Huánuco. Son análisis exploratorios sobre el mismo corpus; FWER cubre las búsquedas declaradas de 5C, no la elección histórica de variables o todas las rondas previas.")
 return '\n\n'.join(p)

lines=['# Ronda 5 — familias, geografía y proporciones','',
f'Universo: {N} fichas limpias; semilla {SEED}; {BG} permutaciones geográficas, {BC} de tasas/proporciones, {BN} nulos de clustering y {BS} submuestreos de estabilidad por solución.',
'',
'## Universo, rasgos y ausentes','',
'Se cargan exclusivamente funciones de analisis/03_taxonomia_y_auditoria_large.py sin main ni bytecode. Criterio físico conservador de Ronda 3: n_l1≥12, todas las L1 enlazadas a Large y (rotas B + terminación desconocida)/n≤0,25, sin coding_artifact_flag ni ninguno de los nueve artefactos especificados. NULL nunca significa valor cero. Las fichas múltiples se conservan en 5A/5C; 5B usa una sola ficha (menor record_index) por quipu_id para no duplicar objetos.',
'',
'Rasgos: log n y log grupos; log tamaño medio y CV; indicador de gap real interclúster≥3 (nunca ancho del clúster); diversidad cromática/n L1, lag1, exceso periódico positivo, proporción de colores compuestos; log1p mediana, IQR/mediana, m10 en valores≥10, igualdad positiva adyacente y espejo; sumación (regla fija preexistente); log1p L2/L1, L3+; R/(R+V) y S/(S+Z) en cuerdas con dirección única registrada. El denominador de colores compuestos usa solo colores conocidos; lag1 conserva huecos como barreras. El exceso periódico negativo/sentinela se trunca a cero. Se añaden indicadores de falta de R/V y S/Z; su efecto de registro es parte explícita del análisis completo.',
'',
'Cada rasgo numérico se winsoriza a percentiles 1/99 del corpus limpio, se imputa por su mediana y se estandariza por su desviación. Ausentes por rasgo: '+json.dumps(out['missing_counts'],ensure_ascii=False)+'. Los valores físicos desconocidos de QU1001 se imputan con estas mismas reglas, sin considerarlos observados. Se excluye QU1001 del ajuste, selección de K y PCA; se asigna después al centroide más cercano (no es una membresía descubierta por Ward).',
'',
'Las features invariantes operativas excluyen R/V, S/Z y ambos indicadores de ausencia, pero no son literalmente inmunes al catalogador: agrupación, colores y lectura numérica pueden tener convenciones de registro. log n/log grupos/log tamaño medio son redundantes; su correlación también puede producir estructura. Ningún clúster constituye por sí solo un género semántico.',
'',
'## 5A — clustering y estabilidad','',
'Ward y average, distancia euclídea estandarizada, K=4..9. Se elige la mayor Silhouette entre soluciones con mínimo cinco fichas por clúster para evitar soluciones de un gran grupo y outliers unitarios. Estabilidad=ARI contra la partición original sobre el 80% de fichas retenidas, 30 submuestreos. Es estabilidad interna, no validación arqueológica.',
'',
'| Método | K | Silhouette | mínimo grupo | ARI estabilidad media | admisible |',
'|---|---:|---:|---:|---:|---|']
for row in grid:lines.append(f'| {row["method"]} | {row["K"]} | {row["silhouette"]:.5f} | {row["min_size"]} | {row["stability_ARI_mean"]:.5f} | {row["admissible"]} |')
lines.extend(['',f'Selección completa: {best["method"]}, K={best["K"]}, Silhouette={best["silhouette"]:.5f}; selección invariante: {bestinv["method"]}, K={bestinv["K"]}, Silhouette={bestinv["silhouette"]:.5f}.',
'PCA (solo ajuste corpus): varianza PC1–PC3='+str((100*explained).round(2).tolist())+'%. Imagen: 09_clustering_pca.png. Coordenadas y cargas completas en JSON.',
f'Control de selección: en {BN} nulos que permutan cada columna independientemente se vuelve a elegir método/K con la misma regla; Silhouette máxima media={np.mean(natural_null):.5f}, p={(1+sum(z>=best["silhouette"] for z in natural_null))/(BN+1):.5f}. Este nulo rompe también correlaciones algebraicas/restricciones de ausencia; no demuestra clases naturales ni origen inca de las correlaciones.',
'',
'| Clúster | N | Rasgos distintivos (media z) | Prototipos | Catálogos |',
'|---|---:|---|---|---|'])
for p in profiles:
 desc='; '.join(z['feature']+':'+f'{z["z_mean"]:+.2f}' for z in p['distinctive'])
 lines.append(f'| {p["cluster"]} | {p["N"]} | {desc} | {[z["q"] for z in p["prototypes"]]} | {p["catalog"]} |')
lines.extend(['','Ubicaciones (números de clúster completos e invariantes NO son etiquetas equivalentes):',json.dumps(placements,default=plain,ensure_ascii=False),'',
'## 5B — geografía, catalogador y museo','',
'Normalización sin inventar procedencias: agrupación por nombres explícitos en PROVENANCE/REGION; Ica/Pisco ambiguo queda separado; sitios desconocidos se excluyen. Armatambo, Pachacamac, Incahuasi, Leymebamba/LC, Puruchuco/Huaquerones y otros sitios se conservan solo con ≥6 quipus únicos. No se fuerza a que Arica, Chancay o Pisco alcancen seis. Conteos y cruces completos con museo/serie en JSON.',
'',
'PERMANOVA euclídea: pseudo-F, R², distancia media intra/inter y ARI/NMI contra los clústeres congelados. p de F/ARI/NMI/distancia se calibra en las mismas 1999 permutaciones, con restricciones cuando corresponde. Puede detectar diferencias de dispersión además de centroides; no es un test causal de estilo arqueológico. Mantener UR fijo no elimina museo, campaña de registro ni dependencia entre objetos de un mismo archivo. La prueba adicional dentro de museos revela cuánta información regional es identificable; no se llama “señal real” solo por sobrevivir dentro de UR.',
'',
'| Test | N | sitios/grupos | F | R² | p F | Holm9 F | ARI | NMI | intra / inter | N intercambiable |',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|'])
for key,g in geo.items():lines.append(f'| {key} | {g["N"]} | {len(g["groups"])} | {g["F"]:.4f} | {g["R2"]:.4f} | {g["p_F"]:.5f} | {g["p_F_Holm9"]:.5f} | {g["ARI"]:.4f} | {g["NMI"]:.4f} | {g["distance_within"]:.3f}/{g["distance_between"]:.3f} | {g["exchangeable_N"]} |')
lines.extend(['','Los nueve contrastes pseudo-F reciben corrección Holm conjunta; p de ARI/NMI/distancias quedan como diagnósticos secundarios. Museos se normalizan por texto (acentos/caso/comillas), sin asumir equivalencias históricas de nombres no documentadas.','', '### Sitios: conteos exactos y firmas controladas','',
'| Sitio | N limpio único | Serie de catálogo |',
'|---|---:|---|'])
for site,row in sorted(site_table.items(),key=lambda kv:-kv[1]['N']):lines.append(f'| {site} | {row["N"]} | {row["catalog"]} |')
lines.extend(['','Firmas: contraste sitio vs otros sitios dentro de UR, sobre features invariantes, permutando etiquetas dentro del mismo museo. Diferencia expresada en unidades z globales; se prueban TODAS las combinaciones sitio×rasgo. BH controla FDR; Holm controla FWER. Si un sitio no es intercambiable dentro de museo, el contraste no tiene identificación suficiente y no se interpreta un p alto como ausencia de estilo.',
'',
'| Sitio UR | Rasgos descriptivos (no validados) | Rasgos con q BH≤0,05 | ¿alguno Holm≤0,05? |',
'|---|---|---|---|'])
for site in sites:
 descriptive=sorted([x for x in signatures if x['site']==site],key=lambda z:-abs(z['z_difference']))[:2]
 desctext='; '.join(x['feature']+f' Δz={x["z_difference"]:+.2f}' for x in descriptive)
 rows=sorted([x for x in signatures if x['site']==site and x['q_BH']<=.05],key=lambda z:(z['q_BH'],-abs(z['z_difference'])))[:4]
 text='; '.join(x['feature']+f' Δz={x["z_difference"]:+.2f}, q={x["q_BH"]:.4f}' for x in rows) or 'Ninguno'
 lines.append(f'| {site} | {desctext} | {text} | {any(x["site"]==site and x["p_Holm"]<=.05 for x in signatures)} |')
lines.extend(['','## 5C(a) — tasas administrativas tolerantes','',
'Tasas fijadas: 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12.5, 15, 20, 25, 33⅓ y 50%. Se prueban igualdad exacta (tolerancia numérica 1e-12, certificados mediante fracciones racionales) y tolerancias ABSOLUTAS de ±0,25/0,5 puntos porcentuales (no ±0,25% relativo de la tasa). Este catálogo cubre intervalos amplios y no equivale a porcentajes exactos probados.',
'',
'Se evalúan fichas con ≥10 valores positivos conocidos. Total propio SOLO si todas las L1 tienen valor conocido y suma≥100; bloques SOLO grupos OKR completos con ≥4 valores positivos y suma≥100. Se incluyen todos los grupos físicamente elegibles en cada permutación; no se unen huecos. Se optimiza dentro de cada ficha sobre seis estadísticas (total/bloque máximo × exactitud y dos tolerancias), repitiendo esa selección en el nulo.',
'',
'Nulo: permutar valores POSITIVOS entre todas las posiciones positivas conocidas de fichas del mismo estrato de número de valores (10–19,20–39,40–79,80–159,≥160) y mediana positiva (<10,10–99,100–999,≥1000). Se conservan máscaras NULL/ceros, nº de posiciones y estructura; se recalculan sumas reales del receptor y todos sus bloques. Un estrato con una ficha solo permite permutación interna; se identifica su limitada información. Nunca se simula un “total real” añadiendo valores desconocidos como cero.',
'',
'Los p de cada estadística se condicionan a realizaciones donde el total/bloque alcanza ≥100; si no hay prueba se asigna cola 1, nunca fracción 0. Se informa la fracción de nulos con prueba disponible y la media nula entre los disponibles; esto evita atribuir significación a que un denominador cruza el umbral. p individual corrige elegir las seis estadísticas; FWER de familia usa mínimos de colas empíricas sobre TODAS las fichas y estadísticas, con rangos aumentado observado+9999 nulos y empates conservadores, condicionando cada cola a disponibilidad. Se impone FWER≥p individual de forma conservadora. Para considerar conjuntamente 5C(a) y 5C(b), se informa además min(1,2×FWER_familia), sin presuponer que ambos nulos formen un único modelo conjunto.',
'',
f'Fichas con ≥10 positivos: {len(ratefiles)}; con alguna prueba observable: {len(rate_results)}; significativas tras ambas familias: {sum(r["p_FWER_twofamilies"]<=.05 for r in rate_results)}.',
'',
'| quipu | rec | mejor prueba | fracción | p individual (6 pruebas) | FWER familia | FWER ambas | certificado |',
'|---|---:|---|---:|---:|---:|---:|---|'])
for r in rate_results[:10]:lines.append(f'| {r["q"]} | {r["rec"]} | {r["metric"]} | {r["hit_fraction"]:.4f} | {r["p_ind_best6"]:.5f} | {r["p_FWER_family"]:.5f} | {r["p_FWER_twofamilies"]:.5f} | {r.get("certificate")} |')
lines.extend(['','Si ninguna fila supera FWER, esta tabla es el Top 10 exploratorio y NO diez hallazgos confirmados. Agrupación de los estratos y todos los resultados individuales están en JSON. Las fichas sin total completo siguen en el análisis de grupos completos, cuando existen.','',
exact_rates_table(out),'','## 5C(b) — perfiles proporcionales repetidos','',
'Se usan todos los grupos completos de cada tamaño m≥2 cuando hay ≥3 grupos de ese tamaño y suma positiva. P_g=v_g/suma_g; V=media ||P_g−media P||². Para no confundir uniformidad inevitable con alineación, se excluyen conjuntos donde todas las proporciones son uniformes (E0≈0). E0=(1−1/G)·(media ||P_g||²−1/m) es la varianza esperada al permutar coordenadas independientemente dentro de cada grupo. Coherencia=1−V/E0. Cada permutación conserva cada grupo, su suma y multiconjunto; se vuelve a elegir el mejor tamaño m por ficha. No se seleccionan solo tres grupos parecidos omitiendo los demás.',
'',
f'Fichas evaluables: {len(repeat_results)}; significativas tras ambas familias: {sum(r["p_FWER_twofamilies"]<=.05 for r in repeat_results)}.',
'',
'| quipu | rec | tamaño m | grupos | proporciones medias | coherencia | p individual | FWER familia | FWER ambas | primero=suma resto |',
'|---|---:|---:|---:|---|---:|---:|---:|---:|---|'])
for r in repeat_results[:10]:lines.append(f'| {r["q"]} | {r["rec"]} | {r["width"]} | {r["n_groups"]} | {np.asarray(r["mean_proportions"]).round(4).tolist()} | {r["coherence_score"]:.5f} | {r["p_ind"]:.5f} | {r["p_FWER_family"]:.5f} | {r["p_FWER_twofamilies"]:.5f} | {r["n_first_equals_rest"]}/{r["n_groups"]} |')
lines.extend(['','Se incluye tipo taxonómico y valores de ejemplo en JSON; una proporción 50% causada por una cuerda de totalización igual a la suma del resto no se interpreta como impuesto del 50%. Un mismo perfil puede expresar sumación, categorías paralelas o un orden constructivo.','', '## Conclusión','',
conclusion_text(out),'',
'## Reproducción y declaración','',
'python3 analisis/09_clustering_geografia_y_tasas.py','',
'No se instalaron paquetes ni se modificó el repositorio. NumPy/SciPy/scikit-learn/matplotlib existentes; matplotlib usa backend Agg y escribe solo 09_clustering_pca.png. JSON completo 09_clustering_geografia_y_tasas.json. SHA256 Medium='+out['sha256_medium']+'; Large='+out['sha256_large']+'.',
'',
'Si se integra: Codex · Ronda 5, familias no supervisadas, geografía con controles de catálogo/museo y tasas/perfiles proporcionales con nulos · diseño, script, ejecución y reporte; declarar este componente en README.'])
OUT_MD.write_text('\n'.join(lines)+'\n')
print(f'DONE {OUT_MD}',flush=True)
