import os
"""Ronda 4. Archivo Leymebamba vs lotes externos. Solo lectura; salidas /tmp."""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import sqlite3,itertools,json,math,re,hashlib,unicodedata
from pathlib import Path
from collections import Counter
from fractions import Fraction
import numpy as np
from scipy.stats import rankdata,spearmanr
ROOT=Path(__file__).resolve().parent.parent
OUT_DIR=Path(os.environ.get('QUIPU_OUT_DIR','/tmp/quipu-analisis')); OUT_DIR.mkdir(parents=True,exist_ok=True)
MED=ROOT/'recursos/oficiales/data/medium/quipus.sqlite';LRG=ROOT/'recursos/oficiales/data/large/quipus.sqlite'
B=1000;SEED=2026112804;rng=np.random.default_rng(SEED)
m=sqlite3.connect(MED.as_uri()+'?mode=ro',uri=True);m.row_factory=sqlite3.Row;m.execute('PRAGMA query_only=ON')
l=sqlite3.connect(LRG.as_uri()+'?mode=ro',uri=True);l.row_factory=sqlite3.Row;l.execute('PRAGMA query_only=ON')
A=['QU0240','QU0231','QU0241','QU0242','QU0243','QU0244']
L109=['QU0246','QU0247','QU0239','QU0234','QU0248','QU0236','QU0237','QU0249']
def plain(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,np.generic):return x.item()
 if isinstance(x,set):return list(x)
 raise TypeError(str(type(x)))
def normalized(s):return ''.join(c for c in unicodedata.normalize('NFKD',s or '').lower() if not unicodedata.combining(c))
meta={r['quipu_id']:dict(r) for r in m.execute('SELECT * FROM quipu')}
largemeta={}
for row in l.execute('SELECT quipu_id,MUSEUM_NAME,MUSEUM_NUM,PROVENANCE,INVESTIGATOR_NUM,NOTES FROM okr_khipu_main'):
 largemeta.setdefault(row['quipu_id'],[]).append(dict(row))
ocord={'okr:cord:'+str(r['CORD_ID']):dict(r) for r in l.execute('SELECT CORD_ID,TERMINATION,ATTACHMENT_TYPE,CLUSTER_ID FROM okr_cord')}
byfile={}
for row in m.execute('SELECT * FROM cord ORDER BY quipu_id,record_index,recorded_order,cord_id'):
 d=dict(row);byfile.setdefault((d['quipu_id'],d['record_index']),[]).append(d)
def sumdetail(cords):
 values=[c['total_value'] for c in cords]
 return dict(sum_observed=sum(v for v in values if v is not None),n=len(values),n_known=sum(v is not None for v in values),complete=all(v is not None for v in values))
def canon(t):return min(tuple(t),tuple(reversed(t)))
def sig(t):
 labels={};return tuple(labels.setdefault(x,len(labels)) for x in t)
def seqkeys(seq,k,scaled=False,relational=False):
 out={}
 for i in range(len(seq)-k+1):
  t=seq[i:i+k]
  if any(x is None for x in t) or len(set(t))<2:continue
  if relational:key=min(sig(t),sig(t[::-1]))
  else:
   if any(x<=0 for x in t):continue
   g=math.gcd(*t) if scaled else 1;key=canon([x//g for x in t])
  out.setdefault(key,[]).append(i)
 return out
def node(amount,kind,orders,complete=True):return dict(value=int(amount),kind=kind,orders=orders,complete=complete)
def packnodes(nodes):
 mapping={}
 priority={'total_L1':0,'total_L1L2':1,'group':2,'attachment_block':3,'cord':4,'group_subblock_2_6':5,'cord_subblock_4_12':6,'partial_total_L1':7,'partial_total_L1L2':8}
 for z in nodes:
  if z['value']<20:continue
  old=mapping.get(z['value'])
  if old is None or priority[z['kind']]<priority[old['kind']]:mapping[z['value']]=z
 return np.array(sorted(mapping),dtype=np.int64),mapping
files=[]
for key,allcords in sorted(byfile.items()):
 cs=[c for c in allcords if c['okr_level']==1]
 if not cs:continue
 gs=[list(g) for _,g in itertools.groupby(cs,lambda c:c['okr_group_id'])]
 gvalid=[g for g in gs if g[0]['okr_group_id'] and g[0]['okr_group_id']>0]
 v=[c['total_value'] for c in cs]
 colors=[c['color_pattern'] if c['color_pattern'] and c['color_status']!='absent' else None for c in cs]
 at=[ocord.get(c['cord_id'],{}).get('ATTACHMENT_TYPE') for c in cs]
 total1=sumdetail(cs);l2=[c for c in allcords if c['okr_level']==2];total2=sumdetail(cs+l2)
 totalnodes=[];partial=[]
 for d,kind in [(total1,'L1'),(total2,'L1L2')]:
  z=node(d['sum_observed'],'total_'+kind if d['complete'] else 'partial_total_'+kind,[cs[0]['recorded_order'],cs[-1]['recorded_order']],d['complete'])
  if d['complete']:totalnodes.append(z)
  else:partial.append(z)
 groupnodes=[];gvalues=[];sizes=[]
 for g in gs:
  if not g[0]['okr_group_id'] or g[0]['okr_group_id']<=0:gvalues.append(None);sizes.append(None);continue
  d=sumdetail(g);gvalues.append(d['sum_observed'] if d['complete'] else None);sizes.append(len(g))
  if d['complete']:groupnodes.append(node(d['sum_observed'],'group',[g[0]['recorded_order'],g[-1]['recorded_order']]))
 attachmentnodes=[]
 for typ,indices in itertools.groupby(range(len(cs)),lambda i:at[i]):
  ix=list(indices)
  if typ not in ['R','V']:continue
  d=sumdetail([cs[i] for i in ix])
  if d['complete']:attachmentnodes.append(node(d['sum_observed'],'attachment_block',[cs[ix[0]]['recorded_order'],cs[ix[-1]]['recorded_order']]))
 cordsnodes=[node(c['total_value'],'cord',[c['recorded_order'],c['recorded_order']]) for c in cs if c['total_value'] is not None]
 subnodes=[]
 for width in range(2,7):
  for j in range(len(gs)-width+1):
   vv=gvalues[j:j+width]
   if all(x is not None for x in vv):subnodes.append(node(sum(vv),'group_subblock_2_6',[gs[j][0]['recorded_order'],gs[j+width-1][-1]['recorded_order']]))
 for width in range(4,13):
  for j in range(len(cs)-width+1):
   vv=v[j:j+width]
   if all(x is not None for x in vv):subnodes.append(node(sum(vv),'cord_subblock_4_12',[cs[j]['recorded_order'],cs[j+width-1]['recorded_order']]))
 source=packnodes(totalnodes+groupnodes+attachmentnodes)
 strict=packnodes(cordsnodes+groupnodes+attachmentnodes)
 loose=packnodes(cordsnodes+groupnodes+attachmentnodes+subnodes)
 text=normalized(json.dumps(meta.get(key[0],{}),ensure_ascii=False)+json.dumps(largemeta.get(key[0],[]),ensure_ascii=False))
 ley=any(z in text for z in ['leymebamba','leym e','condores','chachapoyas','lc1-','lc1 '])
 matched=sum(c['cord_id'] in ocord for c in cs)/len(cs)
 info=dict(index=len(files),key=key,quipu_id=key[0],record_index=key[1],alias=meta.get(key[0],{}).get('alias'),n=len(cs),coverage=total1['n_known']/len(cs),n_groups=len(gvalid),is_leymebamba=ley,large_match=matched,totals=dict(L1=total1,L1L2=total2,L2=sumdetail(l2),L3=sumdetail([c for c in allcords if c['okr_level']==3])),notes=largemeta.get(key[0],[]),cords=cs,allcords=allcords,groups=gs,v=v,gvalues=gvalues,sizes=sizes,colors=colors,attachments=at,src=source,dst=strict,loose=loose,groups_only=packnodes(groupnodes),total=packnodes(totalnodes),partial=packnodes(partial),vset=set(x for x in v if x is not None and x>=10),v4=seqkeys(v,4),vs4=seqkeys(v,4,scaled=True),g4=seqkeys(gvalues,4),gs4=seqkeys(gvalues,4,scaled=True),col8=seqkeys(colors,8,relational=True),size4=seqkeys(sizes,4),histcolor=Counter(x for x in colors if x),histsize=Counter(x for x in sizes if x))
 files.append(info)
assert len(files)==587
lookup={f['key']:f for f in files}
def byq(q):return lookup[(q,1)]
METRICS=['suma_estructural_exacta','suma_estructural_1pct','suma_estructural_2pct','suma_subbloque_exacta','suma_subbloque_1pct','suma_subbloque_2pct','subtotal_parcial_L1_L1L2_exacto','subtotal_parcial_L1_L1L2_1pct','subtotal_parcial_L1_L1L2_2pct','total_completo_L1_L1L2_exacto','total_completo_L1_L1L2_1pct','total_completo_L1_L1L2_2pct','valores_L1_compartidos','vectores_L1_4_exactos','vectores_L1_4_proporcionales','vectores_grupos_4_exactos','vectores_grupos_4_proporcionales','coseno_paleta','jaccard_color_relacional_8','coseno_hist_tamanos_grupo','jaccard_secuencia_tamanos_4','EXPLORATORIO_min_error_subtotal_a_grupo']
def matchmetric(src,dst):
 a=src[0];b=dst[0]
 if not len(a) or not len(b):return np.zeros(3)
 loc=np.searchsorted(b,a)
 lo=b[np.maximum(0,loc-1)];hi=b[np.minimum(len(b)-1,loc)]
 diff=np.minimum(np.abs(a-lo),np.abs(a-hi))
 rel=diff/a
 return np.array([np.sum(diff==0),np.sum(rel<=.01+1e-12),np.sum(rel<=.02+1e-12)],float)
def cosine(a,b):
 dot=sum(v*b.get(k,0) for k,v in a.items())
 den=math.sqrt(sum(v*v for v in a.values())*sum(v*v for v in b.values()))
 return dot/den if den else 0.
def jaccard(a,b):
 if not a or not b:return 0.
 return len(a.keys()&b.keys())/len(a.keys()|b.keys())
def proximity(src,dst):
 a=src[0];b=dst[0]
 if not len(a) or not len(b):return 0.
 loc=np.searchsorted(b,a)
 diff=np.minimum(abs(a-b[np.maximum(0,loc-1)]),abs(a-b[np.minimum(len(b)-1,loc)]))/a
 return float(-math.log10(max(1e-12,min(1.,float(diff.min())))))
cachepairs={}
def pairmetric(f,g):
 key=tuple(sorted([f['index'],g['index']]))
 if key in cachepairs:return cachepairs[key]
 r=np.zeros(len(METRICS))
 r[:3]=matchmetric(f['src'],g['dst'])+matchmetric(g['src'],f['dst'])
 r[3:6]=matchmetric(f['src'],g['loose'])+matchmetric(g['src'],f['loose'])
 r[6:9]=matchmetric(f['partial'],g['loose'])+matchmetric(g['partial'],f['loose'])
 r[9:12]=matchmetric(f['total'],g['loose'])+matchmetric(g['total'],f['loose'])
 r[12]=len(f['vset']&g['vset'])
 for j,k in enumerate(['v4','vs4','g4','gs4'],13):r[j]=len(f[k].keys()&g[k].keys())
 r[17]=cosine(f['histcolor'],g['histcolor'])
 r[18]=jaccard(f['col8'],g['col8'])
 r[19]=cosine(f['histsize'],g['histsize'])
 r[20]=jaccard(f['size4'],g['size4'])
 r[21]=max(proximity(f['partial'],g['groups_only']),proximity(g['partial'],f['groups_only']))
 cachepairs[key]=r
 return r
def lotmetric(fs):
 pairs=list(itertools.combinations(fs,2))
 r=sum((pairmetric(f,g) for f,g in pairs),np.zeros(len(METRICS)))
 if pairs:r[17:21]/=len(pairs)
 r[21]=max((pairmetric(f,g)[21] for f,g in pairs),default=0.)
 return r
outside=[f for f in files if not f['is_leymebamba'] and f['large_match']>=.8 and f['quipu_id'] not in ['QU0568','QU0420','QU0112','QU0113','QU0434']]
def candidate_pool(target):
 factor=.75;upper=1.34;tol=.12
 pool=[f for f in outside if factor*target['n']<=f['n']<=upper*target['n'] and abs(f['coverage']-target['coverage'])<=tol]
 relaxed=False
 if len(pool)<12:
  relaxed=True;factor=.65;upper=1.55;tol=.20
  pool=[f for f in outside if factor*target['n']<=f['n']<=upper*target['n'] and abs(f['coverage']-target['coverage'])<=tol]
 if len(pool)<6:raise RuntimeError('Pool insuficiente '+target['quipu_id']+': '+str(len(pool)))
 return pool,dict(q=target['quipu_id'],target_n=target['n'],target_coverage=target['coverage'],pool_N=len(pool),n_range=[factor*target['n'],upper*target['n']],coverage_tolerance=tol,relaxed=relaxed)
def samplelot(pools):
 result=[];used=set()
 for pool in pools:
  choices=[f for f in pool if f['quipu_id'] not in used]
  if not choices:raise RuntimeError('No hay selección sin duplicar quipus')
  f=choices[int(rng.integers(len(choices)))];result.append(f);used.add(f['quipu_id'])
 return result
cohorts={'LC1-257':[byq(q) for q in A],'LC1-109':[byq(q) for q in L109],'LC1-257_CDF_atados':[byq(q) for q in ['QU0241','QU0242','QU0244']]}
obs={name:lotmetric(fs) for name,fs in cohorts.items()}
null={name:np.zeros((B,len(METRICS))) for name in cohorts}
pooldocs={};sampled_lots={}
for name,qs in [('LC1-257',A),('LC1-109',L109)]:
 pools=[];docs=[]
 for q in qs:
  p,doc=candidate_pool(byq(q));pools.append(p);docs.append(doc)
 pooldocs[name]=docs;sampled_lots[name]=[]
 for b in range(B):
  fs=samplelot(pools);sampled_lots[name].append([f['key'] for f in fs]);null[name][b]=lotmetric(fs)
  if name=='LC1-257':null['LC1-257_CDF_atados'][b]=lotmetric([fs[A.index(q)] for q in ['QU0241','QU0242','QU0244']])
  if (b+1)%250==0:print(name,b+1,'pares cache',len(cachepairs),flush=True)
# Family correction uses augmented ranks: observed + 1000 nulls treated symmetrically.
allmat=np.round(np.column_stack([np.vstack([obs[name],null[name]]) for name in cohorts]),12)
tails=rankdata(-allmat,axis=0,method='max')/(B+1)
maxstat=(-np.log(tails)).max(axis=1)
results={}
for ci,(name,fs) in enumerate(cohorts.items()):
 records=[]
 for j,metric in enumerate(METRICS):
  x=float(obs[name][j]);z=null[name][:,j];p=float(tails[0,ci*len(METRICS)+j])
  st=-math.log(float(tails[0,ci*len(METRICS)+j]))
  fwer=int(np.sum(maxstat>=st-1e-12))/(B+1)
  records.append(dict(metric=metric,observed=x,expected=float(z.mean()),null_CI95=np.quantile(z,[.025,.975]),p=p,p_FWER_all_66=fwer,p_Bonf_66=min(1,66*p)))
 results[name]=records
# Exhaustive relationship exemplars: one closest target per source amount and directed pair.
def exemplars(fs):
 out=[]
 for f,g in itertools.permutations(fs,2):
  for label,sources in [('estructural_completo',f['src']),('total_completo',f['total']),('subtotal_PARCIAL',f['partial'])]:
   for value,src in sources[1].items():
    targets=g['loose'][1]
    if not targets:continue
    amount=min(targets,key=lambda z:abs(z-value))
    err=abs(amount-value)/value
    if err<=.02+1e-12:
     out.append(dict(source=f['quipu_id'],target=g['quipu_id'],source_class=label,source_node=src,target_node=targets[amount],relative_error=err))
 out.sort(key=lambda z:(z['source_class']=='subtotal_PARCIAL',z['relative_error'],-z['source_node']['value'],z['source'],z['target']))
 return out
def shared_exemplars(fs):
 out=[]
 for f,g in itertools.combinations(fs,2):
  for kind,seqkey,mapkey in [('L1 exacto','v','v4'),('L1 proporcional','v','vs4'),('sumas_grupo exactas','gvalues','g4'),('sumas_grupo proporcionales','gvalues','gs4')]:
   for key in f[mapkey].keys()&g[mapkey].keys():
    a=f[mapkey][key][0];b=g[mapkey][key][0];va=f[seqkey][a:a+4];vb=g[seqkey][b:b+4]
    def prop(t):return tuple(x//math.gcd(*t) for x in t)
    comparable=(prop(va)==prop(vb)) if 'proporcional' in kind else (va==vb)
    if not comparable:vb=vb[::-1]
    scale=Fraction(va[0],vb[0])
    out.append(dict(source=f['quipu_id'],target=g['quipu_id'],kind=kind,source_index_1based=a+1,target_index_1based=b+1,source_vector=va,target_vector_oriented=vb,scale_source_over_target=str(scale)))
 return out
# Context model and hierarchy, based only on complete six-group windows.
H=np.array([360,440,240,180,40,120.]);HN=H/np.linalg.norm(H)
diagnostics=[]
for q in A:
 f=byq(q);values=f['v'];groups=f['groups']
 groupinfo=[]
 for i,g in enumerate(groups):
  d=sumdetail(g)
  groupinfo.append(dict(group_index=i+1,group_id=g[0]['okr_group_id'],orders=[g[0]['recorded_order'],g[-1]['recorded_order']],size=len(g),**d))
 known=[(i,x) for i,x in enumerate(f['gvalues']) if x is not None]
 trend=float(spearmanr([i for i,x in known],[x for i,x in known])[0]) if len(known)>=3 and len(set(x for i,x in known))>1 else None
 best=None;mono=None;nwindows=0;best_partial=None
 for j in range(len(groups)-5):
  vv=f['gvalues'][j:j+6]
  partial=[g['sum_observed'] for g in groupinfo[j:j+6]]
  if min(partial)>0:
   pp=np.array(partial,float);pco=max(pp@HN,pp[::-1]@HN)/np.linalg.norm(pp)
   if best_partial is None or pco>best_partial['cosine']:best_partial=dict(start_group=j+1,cosine=float(pco),vector=partial,complete=all(x is not None for x in vv))
  if any(x is None or x<=0 for x in vv):continue
  nwindows+=1;a=np.array(vv,float)
  cf=float(a@HN/np.linalg.norm(a));cr=float(a[::-1]@HN/np.linalg.norm(a))
  co=max(cf,cr)
  if best is None or co>best['cosine']:best=dict(start_group=j+1,cosine=co,vector=vv if cf>=cr else vv[::-1],direction='fwd' if cf>=cr else 'rev')
  ht=np.sort(H);cm=float(max(a@ht,a[::-1]@ht)/(np.linalg.norm(a)*np.linalg.norm(ht)))
  if mono is None or cm>mono['cosine']:mono=dict(start_group=j+1,cosine=cm)
 # Direct children L2 and L3: only parents and entire child set with known values give exact equality.
 allbyid={c['cord_id']:c for c in f['allcords']};children={}
 for child in f['allcords']:
  if child['okr_level'] in [2,3] and child['parent_cord_id']:
   children.setdefault(child['parent_cord_id'],[]).append(child)
 relations=[];summary={}
 for level in [2,3]:
  complete=equal=near=adjustments=0;small=0;eligible_child=0;complete_multi=equal_multi=0
  for pid,kids in children.items():
   if kids[0]['okr_level']!=level:continue
   parent=allbyid.get(pid)
   if not parent or parent['total_value'] is None or parent['total_value']<=0:continue
   pv=parent['total_value']
   kvals=[x['total_value'] for x in kids]
   for v in kvals:
    if v is not None and v>0:
     eligible_child+=1;small+=0<v/pv<=.3
   if any(v is None for v in kvals):continue
   complete+=1;s=sum(kvals);err=abs(s-pv)/pv
   equal+=s==pv;near+=err<=.02
   complete_multi+=sum(v>0 for v in kvals)>=2
   equal_multi+=(s==pv and sum(v>0 for v in kvals)>=2)
   if s==pv or err<=.02 or (0<s/pv<=.3):relations.append(dict(level=level,parent_order=parent['recorded_order'],parent_id=pid,parent_value=pv,child_values=kvals,sum_children=s,relative_error=err))
  summary['L'+str(level)]=dict(n_child_values_positive_known=eligible_child,n_small_child_ratios=small,n_parent_childsets_complete=complete,n_equal_parent=equal,n_within2pct=near,n_parent_sets_complete_ge2children=complete_multi,n_equal_parent_ge2children=equal_multi)
 diagnostics.append(dict(quipu_id=q,n_l1=f['n'],coverage=f['coverage'],n_groups=f['n_groups'],multiple_of6=f['n_groups']%6==0,totals=f['totals'],group_info=groupinfo,spearman_order_vs_complete_group_sum=None if trend is None else float(trend),n_complete_6windows=nwindows,best_H6=best,best_monotone=mono,best_H6_partial_EXPLORATORY=best_partial,subs_summary=summary,subs_examples=relations))
examples={name:exemplars(fs) for name,fs in cohorts.items()}
shared={name:shared_exemplars(fs) for name,fs in cohorts.items()}
summaryrows=[]
for name,fs in cohorts.items():
 for f in fs:
  summaryrows.append(dict(lot=name,quipu_id=f['quipu_id'],record_index=f['record_index'],alias=f['alias'],n_l1=f['n'],n_groups=f['n_groups'],coverage=f['coverage'],totals=f['totals'],notes=f['notes']))
out=dict(B=B,seed=SEED,sha256_medium=hashlib.sha256(MED.read_bytes()).hexdigest(),sha256_large=hashlib.sha256(LRG.read_bytes()).hexdigest(),outside_pool_N=len(outside),excluded_leymebamba_N=sum(f['is_leymebamba'] for f in files),pooldocs=pooldocs,sampled_lots=sampled_lots,metrics=METRICS,results=results,null_statistics=null,relationships=examples,shared_vectors=shared,diagnostics257=diagnostics,inventory=summaryrows)
(OUT_DIR/'07_leymebamba_nulo_interquipu.json').write_text(json.dumps(out,default=plain,ensure_ascii=False,indent=2))
lines=['# Ronda 4 — archivo Leymebamba y nulo inter-quipu','',
f'587 fichas L1; {B} lotes nulos de 6 piezas y {B} de 8 piezas; semilla {SEED}. Se conserva también el sublote físicamente vinculado C/D/F dentro de cada lote nulo de seis.',
'',
'## Alcance y reglas fijadas','',
'- No se da por probado un archivo contable porque las piezas estén juntas o atadas: el vínculo físico de C/D/F sí está documentado en la nota de QU0242; no se extrapola a que las seis LC1-257 estén anudadas entre sí. LC1-109A/B se encontraron junto al grupo .1–.6, explícitamente NO anudados a él según la nota de QU0246.',
'- Todos los valores NULL se conservan como ausentes. Un total o bloque solo es completo si todos sus componentes son conocidos; las sumas observadas parciales se contrastan en métricas EXPLORATORIAS separadas. L1+L2 es una representación solicitada, no un total económico independiente: sumar niveles puede contar el mismo contenido dos veces si hay desgloses.',
'- Fuentes de suma estricta: total L1 o L1+L2 completo, grupo OKR contiguo completo y bloque contiguo de anclaje R/V completo. Destinos estructurales: cuerda L1 conocida, grupo completo o bloque R/V completo. Solo cantidades≥20; un valor menor no aporta evidencia contable robusta en este contraste.',
'- Búsqueda ampliada de destinos: subbloques de 2–6 grupos completos y ventanas de 4–12 cuerdas L1 conocidas. Se calibra toda esta búsqueda dentro de cada lote nulo. Cada cantidad fuente distinta cuenta como máximo una vez por par dirigido; coincidencias con ventanas superpuestas no se cuentan como observaciones independientes.',
'- Coincidencia exacta o error relativo≤1%/2% respecto de la cantidad fuente. Vectores de cuatro cuerdas o cuatro sumas de grupos: todos los valores positivos y conocidos, al menos dos distintos; inversión de orden permitida. Los proporcionales se normalizan por gcd e incluyen escala 1. No se unen tramos a través de NULL.',
'- Color: coseno de frecuencias de códigos, y Jaccard de patrones relacionales de ocho cuerdas (etiquetas recodificadas por primera aparición, inversión permitida, sin colores ausentes). Tamaños: coseno de histograma y Jaccard de ventanas de cuatro grupos. Se promedian las cuatro similitudes sobre pares del lote.',
'- Nulo empírico: piezas fuera de Leymebamba/Chachapoyas/Laguna de los Cóndores/LC1, ≥80% de L1 vinculadas a Large, excluyendo los artefactos explícitos QU0568/QU0420/QU0112/QU0113/QU0434. Cada slot se empareja por n_l1 (0,75–1,34×) y cobertura de valores (±0,12); si hay <12 controles se relaja a 0,65–1,55× y ±0,20. No se repiten quipu_id en un lote. Las fichas control pueden reutilizarse entre lotes.',
'- p unilateral=(1+#lotes nulos con estadístico≥observado)/1001. FWER conjunta de 66 métricas (22 por dos lotes y C/D/F): rangos de cola del conjunto aumentado observado+1000 nulos, empates conservadores, máximo de −log cola; así se conserva la dependencia entre pruebas y entre LC1-257 y su sublote. Se informa también Bonferroni66. La resolución mínima es 1/1001; no se reportan ceros.',
'- Este nulo controla tamaño y ausencia de valores, pero no procedencia, fuente de catalogación, escala numérica de los valores ni integridad física detallada: una similitud cromática significativa podría reflejar estilo regional/de catalogación; no se interpreta como equivalencia semántica ni como relación jerárquica contable.',
'',
'La métrica EXPLORATORIO_min_error_subtotal_a_grupo se añadió después de detectar el candidato 2019↔2018: es −log10 del menor error relativo, buscando TODOS los subtotales parciales L1/L1+L2 contra TODOS los grupos completos del lote (cap 12 para exactos). Se controla junto a las demás 66 pruebas; el carácter posterior de elegir esa familia de búsqueda sigue declarado. No se interpreta como cierre contable válido con NULL.','', '## Inventario y completitud de sumas','',
'| lote | quipu | n_l1 | grupos | valores conocidos | suma L1 observada | suma L1+L2 observada | total completo |',
'|---|---|---:|---:|---|---:|---:|---|']
for name in ['LC1-257','LC1-109']:
 for f in cohorts[name]:
  t=f['totals'];lines.append(f'| {name} | {f["quipu_id"]} | {f["n"]} | {f["n_groups"]} | {t["L1"]["n_known"]}/{f["n"]} | {t["L1"]["sum_observed"]} | {t["L1L2"]["sum_observed"]} | {t["L1"]["complete"]}/{t["L1L2"]["complete"]} |')
lines.extend(['','## Tests 4.1–4.2 — resultado por lote',''])
for name,stats in results.items():
 lines.extend([f'### {name}','',
 '| Métrica | Observado | Esperado nulo | IC95% nulo | p | FWER66 |',
 '|---|---:|---:|---|---:|---:|'])
 for s in stats:
  lines.append(f'| {s["metric"]} | {s["observed"]:.5f} | {s["expected"]:.5f} | {np.asarray(s["null_CI95"]).round(5).tolist()} | {s["p"]:.6f} | {s["p_FWER_all_66"]:.6f} |')
 lines.extend(['','Ejemplos de coincidencias (cada uno es un resultado de búsqueda, NO una prueba individual independiente):','',
 '| origen → destino | cantidad fuente | clase / órdenes fuente | cantidad destino | clase / órdenes destino | error relativo |',
 '|---|---:|---|---:|---|---:|'])
 for z in examples[name][:20]:
  a=z['source_node'];b=z['target_node'];lines.append(f'| {z["source"]} → {z["target"]} | {a["value"]} | {z["source_class"]}/{a["kind"]} {a["orders"]} | {b["value"]} | {b["kind"]} {b["orders"]} | {z["relative_error"]:.6f} |')
 lines.extend(['','Vectores compartidos (primeros 20, lista completa JSON):',json.dumps(shared[name][:20],default=plain,ensure_ascii=False),''])
lines.extend(['## Test 4.3 — comparación con Huánuco y H-001','',
'Los cosenos se calculan en ventanas de seis grupos positivos COMPLETOS, fwd/rev, contra H6=[360,440,240,180,40,120] y contra una plantilla monótona de los mismos valores. El mejor ajuste sobre sumas parciales se muestra separado: no valida el perfil verdadero. No se usa el número de grupos múltiplo de seis como evidencia estadística (H-001 no encontró exceso robusto del seis). Correlación de orden vs suma usa solo grupos completos y no resuelve los ausentes.',
'',
'| quipu | n / grupos | múltiplo 6 | ventanas completas | mejor cos H6 | mejor cos monótono | Spearman orden/suma |',
'|---|---|---|---:|---|---|---|'])
for f in diagnostics:
 fmt=lambda x:'NA' if x is None else f'{x["cosine"]:.6f}'
 lines.append(f'| {f["quipu_id"]} | {f["n_l1"]}/{f["n_groups"]} | {f["multiple_of6"]} | {f["n_complete_6windows"]} | {fmt(f["best_H6"])} | {fmt(f["best_monotone"])} | {f["spearman_order_vs_complete_group_sum"]} |')
lines.extend(['','### Resumen de relaciones padre–subsidiarias','',
'| quipu | L2 pequeñas / conocidas positivas | L2 conjuntos completos | L2 suma=padre, ≥2 hijos positivos | L3 pequeñas / conocidas positivas | L3 suma=padre, ≥2 hijos positivos |',
'|---|---|---:|---:|---|---:|'])
for f in diagnostics:
 a=f['subs_summary']['L2'];b=f['subs_summary']['L3']
 lines.append(f'| {f["quipu_id"]} | {a["n_small_child_ratios"]}/{a["n_child_values_positive_known"]} | {a["n_parent_childsets_complete"]} | {a["n_equal_parent_ge2children"]} | {b["n_small_child_ratios"]}/{b["n_child_values_positive_known"]} | {b["n_equal_parent_ge2children"]} |')
for f in diagnostics:
 lines.extend(['',f'### {f["quipu_id"]}: grupos y subsidiarias','',json.dumps(f,default=plain,ensure_ascii=False)])
lines.extend(['','## Conclusión','',
'No se detecta una relación contable inter-quipu que supere el nulo al 5% tras corregir la familia de 66 pruebas. No equivale a demostrar que las piezas carezcan de vínculos administrativos: el vínculo material C/D/F sí está documentado, las sumas enteras están incompletas y los nulos tienen resolución limitada.',
'',
'En LC1-257 hay 14 coincidencias estructurales exactas frente a 8,309 esperadas (p=0,167832; FWER≈0,985), y 28 al permitir subbloques frente a 26,85 (p=0,389610). Los excesos a ±1%/2% no sobreviven la búsqueda múltiple (FWER≥0,4805 para las sumas estructurales/ampliadas). En el trío atado C/D/F hay solo una coincidencia estructural exacta frente a 1,158 (p=0,490509), o cinco incluyendo subbloques frente a 3,689 (p=0,303696). Esa única coincidencia estricta del trío es 41↔41 entre dos cuerdas (una también delimitada como bloque R/V de longitud uno), no una agregación de varias partidas. No se obtiene un cierre jerárquico tipo resumen/desglose entre las piezas atadas.',
'',
'La observación más precisa para seguir investigando es C→F: 2019 (39/50 valores L1 conocidos de QU0241) frente a 2018 (grupo completo QU0244 #40–#43). Error=1/2019=0,049529%. La métrica exploratoria que busca el mejor error parcial→grupo en TODO C/D/F da p=0,019980, pero FWER=0,434565; en todo LC1-257 p=0,097902. El subtotal D L1+L2=630 también aparece en una cuerda F (#40), pero D tiene ocho valores L1 ausentes. Son candidatos de correspondencia, no totales confirmados ni pruebas individuales independientes.',
'',
'Las coincidencias amplias también aparecen a distancias largas: A grupo #66–#70=5546 coincide con F #44–#54; F grupo #44–#51=2761 coincide con B #16–#23. Estas ventanas se eligieron buscando muchos destinos posibles: los 28 aciertos exactos ampliados del lote se esperan aproximadamente igual de a menudo por azar. No hay vectores contiguos diversos de ≥4 valores conocidos ni de cuatro sumas completas de grupos, exactos o proporcionales, entre piezas de ninguno de los lotes; esta afirmación excluye expresamente vectores constantes y tramos que contienen NULL.',
'',
'LC1-109 muestra un exceso nominal: 43 coincidencias estructurales exactas frente a 12,719 (p=0,009990), 69 a ±1% frente a 17,723 (p=0,001998), y 108 exactas ampliadas frente a 34,382 (p=0,005994). Sus FWER son 0,249750, 0,053946 y 0,153846 respectivamente: no cruzan 0,05 bajo la familia declarada. A/B de este lote no estaban anudados con .1–.6 según el registro; tratar las ocho como una sola unidad física sería incorrecto.',
'',
'La señal estructural más sugerente es el histograma de tamaños de grupos: coseno medio 0,564894 en LC1-257 frente a 0,189024 nulo; 0,765440 en C/D/F frente a 0,197821; y 0,483245 en LC1-109 frente a 0,212551. Los tres p nominales son 0,001998; FWER=0,053946. Con 1000 lotes y un resultado tan cercano al umbral, corresponde llamarlo indicio y no resultado positivo ni ausencia de efecto demostrada. La secuencia exacta de cuatro tamaños no se comparte y el patrón cromático relacional de ocho cuerdas no está enriquecido; una misma tradición de construcción o catalogación puede explicar semejanzas marginales sin relaciones contables.',
'',
'Frente a Huánuco/H-001: QU0240 tiene 24 grupos y tendencia global descendente entre grupos completos (rho=−0,67647); su ventana G10–G15 ajusta más a una plantilla monótona (cos=0,988287) que a H6 (0,951177). Es compatible con el ordenamiento de magnitudes más general hallado en H-001, sin validar seis categorías tributarias. QU0231 tiene diez grupos y una única ventana completa de seis, con cos H6=0,635586: no reproduce H6. Su nota además informa valores revisados por posiciones de nudos, sin que aquí se sustituyan por lecturas antiguas.',
'',
'QU0241 tiene 12 grupos, pero varios son cuerdas sin valor registrado y solo dos grupos tienen suma completa; no existe una ventana completa de seis para probar dos bloques H6. QU0242 tiene siete grupos, 16/24 valores conocidos y tampoco una ventana completa de seis. QU0244 tiene once grupos y cero ventanas completas; entre sus grupos completos la correlación es creciente (rho=+0,714286), no decreciente en la dirección registrada. Los múltiples de seis por sí solos no fueron una regularidad significativa en H-001.',
'',
'En L2 predominan relaciones pequeñas respecto del padre: C 20/27, D 18/31, F 9/11 y B 26/36 entre pares positivos conocidos. Ninguno de esos cuatro presenta una suma exacta del conjunto completo de hijos L2 igual al padre. Esto es más compatible descriptivamente con aportes subordinados/ajustes o registros paralelos que con desgloses exhaustivos, pero no demuestra su función. En las seis piezas hay cero desgloses exactos no triviales: 0/52 conjuntos completos L2 con al menos dos hijos positivos y 0/5 en L3. Se separan coincidencias uno-a-uno de descomposiciones con al menos dos hijos positivos en la tabla.',
'',
'Prioridad razonable: documentar C2019↔F2018 con lectura física de las once L1 desconocidas de C y de los componentes F #40–#43, congelar esa correspondencia y buscar evidencia independiente. No corresponde afirmar desciframiento ni una relación contable validada sobre el archivo solo con estas pruebas.','',
'## Reproducción y transparencia','',
'python analisis/07_leymebamba_nulo_interquipu.py','',
'Dependencias existentes: Python, NumPy y SciPy. Bases abiertas con mode=ro y PRAGMA query_only=ON; no se escribe bytecode ni se modifica el repositorio. Script, reporte y JSON quedan exclusivamente en /tmp. Declarar si se integra: Codex · Ronda 4, relaciones inter-quipu Leymebamba y controles de lotes comparables · diseño, script, ejecución y reporte.',
'',
'SHA256 Medium='+out['sha256_medium']+'; Large='+out['sha256_large'],'','Pools por slot:',json.dumps(pooldocs,default=plain,ensure_ascii=False)])
(OUT_DIR/'07_leymebamba_nulo_interquipu.md').write_text('\n'.join(lines)+'\n')
print('DONE. Résultados con p<.05:',[(name,s['metric'],s['p'],s['p_FWER_all_66']) for name,ss in results.items() for s in ss if s['p']<.05],flush=True)
