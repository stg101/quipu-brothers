import os
"""Ronda 3. SQLite ro; sin escrituras en repositorio ni bytecode local."""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import runpy,sqlite3,itertools,math,json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.stats import binom,rankdata
from scipy.special import gammaln
ROOT=Path(__file__).resolve().parent.parent
OUT_DIR=Path(os.environ.get('QUIPU_OUT_DIR','/tmp/quipu-analisis')); OUT_DIR.mkdir(parents=True,exist_ok=True)
NS=runpy.run_path(str(ROOT/'analisis/03_taxonomia_y_auditoria_large.py'),run_name='r3_readonly')
B=10000; SEED=2026112803
rng=np.random.default_rng(SEED)
m=NS['connect_ro'](NS['MED_DB']); l=NS['connect_ro'](NS['LRG_DB'])
m.execute('PRAGMA query_only=ON');l.execute('PRAGMA query_only=ON')
cache=NS['preload_large_cache'](l)
records=NS['load_medium_records'](m)
BASES=[5,6,8,10,12,15,20,25,30,40,50,60,80,100,120,150,200,250,500]
EXCLUDE={'QU0568','QU0420','QU0112','QU0113'}
def plain(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,np.generic):return x.item()
 if isinstance(x,Path):return str(x)
 raise TypeError(str(type(x)))
def tercio(v,unit=100):
 k=round(3*v/unit)
 return k>=1 and abs(3*v-unit*k)<=2
def quota(v):return v%10==0 or tercio(v)
def physical_groups(rec):
 return [list(g) for _,g in itertools.groupby(rec['l1'],lambda c:c['okr_group_id'])]
def bandcount(cs):
 return sum(1 for color,g in itertools.groupby(cs,lambda c:c['color_pattern']) if color)
def true_gaps(rec):
 gs=physical_groups(rec); lookup={cl['CLUSTER_ID']:cl for cl in cache['clusters'].get(rec['quipu_id'],[])}
 gaps=[]
 for i in range(len(gs)-1):
  a=lookup.get(gs[i][0]['okr_group_id']);b=lookup.get(gs[i+1][0]['okr_group_id'])
  if not a or not b or a['END_POSITION'] is None or b['START_POSITION'] is None:continue
  gap=round(float(b['START_POSITION']-a['END_POSITION']),6)
  if gap<0:continue
  nl=sum(map(len,gs[:i+1]));nr=len(rec['l1'])-nl
  gaps.append(dict(gap=gap,k=nl,left_groups=i+1,right_groups=len(gs)-i-1,left_n=nl,right_n=nr,left_bands=bandcount(rec['l1'][:nl]),right_bands=bandcount(rec['l1'][nl:])))
 med=float(np.median([g['gap'] for g in gaps])) if gaps else None
 eligible=[g for g in gaps if g['left_n']>=4 and g['right_n']>=4 and g['gap']>0]
 best=max(eligible,key=lambda g:g['gap']) if eligible else None
 if best:best=dict(best,median_gap=med,ratio=best['gap']/med if med and med>0 else None)
 return gaps,best
data=[];tax=Counter()
for rec in records:
 rec['l1'].sort(key=lambda c:(c['recorded_order'],c['cord_id']))
 st=NS['analyze_record_full'](rec,cache)
 arch=NS['classify_record'](NS['detect_summation'](rec),NS['detect_color_periodicity'](rec),st)
 tax[arch]+=1
 n=len(rec['l1']);oc=[cache['ocord'].get(c['cord_id']) for c in rec['l1']]
 missing=sum(o is None for o in oc)
 unknown=sum(o is not None and not o['TERMINATION'] for o in oc)
 broken=sum(o is not None and o['TERMINATION']=='B' for o in oc)
 # Conservative upper bound: every unknown termination might be broken.
 clean=n>=12 and missing==0 and (broken+unknown)/n<=.25 and not st['coding_artifact_flag'] and rec['quipu_id'] not in EXCLUDE
 gaps,best=true_gaps(rec)
 dirs=[]
 for cord in rec['l1']:
  ds={dr for tc,dr,kvt in cache['knots'].get(cord['cord_id'],[]) if dr in ['S','Z']}
  dirs.append(next(iter(ds)) if len(ds)==1 else ('MIX' if len(ds)>1 else None))
 known=[(i,d) for i,d in enumerate(dirs) if d in ['S','Z']]
 transitions=[(known[i][0]+1,known[i+1][0]+1) for i in range(len(known)-1) if known[i][1]!=known[i+1][1]]
 dc=Counter(d for _,d in known)
 sz=len(transitions)==1 and dc['S']>=5 and dc['Z']>=5
 raw=[];intact=[]
 for cord,o in zip(rec['l1'],oc):
  if cord['total_value'] is not None and cord['total_value']>=10:
   raw.append(cord['total_value'])
   if o is not None and o['TERMINATION'] and o['TERMINATION']!='B':intact.append(cord['total_value'])
 parents={c['cord_id']:c for c in rec['l1']}
 sub_all=[];sub_clean=[]
 for sub in rec['l2']:
  parent=parents.get(sub['parent_cord_id']);sv=sub['total_value']
  if not parent or parent['total_value'] is None or parent['total_value']<=0 or sv is None or sv<=0:continue
  ratio=sv/parent['total_value']
  if ratio>.30:continue
  detail=dict(parent_order=parent['recorded_order'],parent=parent['total_value'],sub=sv,ratio=ratio)
  sub_all.append(detail)
  op=cache['ocord'].get(parent['cord_id']);ot=cache['ocord'].get(sub['cord_id'])
  if all(o is not None and o['TERMINATION'] and o['TERMINATION']!='B' for o in [op,ot]):sub_clean.append(detail)
 f=dict(quipu_id=rec['quipu_id'],record_index=rec['record_index'],alias=rec['alias'],n_l1=n,archetype=arch,clean=clean,missing_large=missing,unknown_termination=unknown,broken=broken,broken_lower=broken/n,broken_upper=(broken+unknown)/n,coding_artifact=bool(st['coding_artifact_flag'] or rec['quipu_id'] in EXCLUDE),gap_candidates=gaps,best_gap=best,legacy_gap=st['bipart_eff'],sz=sz,dir_counts=dict(dc),n_known_dir=len(known),dir_transitions=transitions,n_mixed_dirs=dirs.count('MIX'),n_sub_adjust_raw=len(sub_all),n_sub_adjust_verified=len(sub_clean),sub_adjust=sub_clean,n_groups=st['n_groups'],values=raw,intact_values=intact)
 f['_rec']=rec;f['_st']=st
 data.append(f)
assert len(data)==587 and tax['protocolo_multibloque']==208,(len(data),tax)
U1=[f for f in data if f['clean']]
U2=[f for f in U1 if f['archetype']=='protocolo_multibloque']
pool=[v for f in U1 for v in f['intact_values']]
poolq=sum(quota(v) for v in pool);pooln=len(pool)
poolunits={u:sum(v%u==0 for v in pool) for u in BASES}
for f in data:
 vs=f['intact_values'];n=len(vs);k=sum(quota(v) for v in vs)
 own=f in U1
 den=pooln-(n if own else 0);num=poolq-(k if own else 0)
 p0=num/den if den else 1.
 p=float(binom.sf(k-1,n,p0)) if n else 1.
 f.update(n_thirds_raw=sum(v%10!=0 and tercio(v) for v in f['values']),n_thirds_intact=sum(v%10!=0 and tercio(v) for v in vs),n_m20_raw=sum(v%20==0 for v in f['values']),n_m20_intact=sum(v%20==0 for v in vs),n_arith=n,distinct_vals=len(set(vs)),quota_k=k,quota_rate=k/n if n else None,quota_base_LOO=p0,p_binom=p,quota_logp=-float(binom.logsf(k-1,n,p0))/math.log(10) if n and p>0 else (300. if n else 0.))
 units=[]
 for u in BASES:
  hits=sum(v%u==0 for v in vs); rate=hits/n if n else 0.
  base=(poolunits[u]-(hits if own else 0))/den if den else 1.
  pu=float(binom.sf(hits-1,n,base)) if n else 1.
  if n>=8 and rate>=.60:units.append(dict(u=u,hits=hits,rate=rate,p_bonf_units=min(1,pu*len(BASES))))
 bestunit=min(units,key=lambda z:z['p_bonf_units']) if units else None
 f['unit_candidates']=units;f['unit_best']=bestunit
 f['arith_score']=max(f['quota_logp'] if n>=8 and f['distinct_vals']>=5 else 0.,-math.log10(max(1e-300,bestunit['p_bonf_units'])) if bestunit else 0.)
 # Continuous S3 evidence only when clean partition exists in recorded directions.
 nd=f['n_known_dir'];s=f['dir_counts'].get('S',0)
 logcomb=float(gammaln(nd+1)-gammaln(s+1)-gammaln(nd-s+1)) if nd else 0.
 f['sz_score']=max(0.,(logcomb-math.log(2))/math.log(10)) if f['sz'] else 0.
def features(f,gap_threshold=3.,quota_p=.001,legacy=False):
 gap=f['best_gap']
 if legacy and f['legacy_gap']:
  bp=f['legacy_gap'];gap=dict(gap=bp['gap_cm'],ratio=bp['gap_ratio'],median_gap=None,left_n=bp['left_n'],right_n=bp['right_n'],left_groups=bp['left_grps'],right_groups=bp['right_grps'],left_bands=bandcount(f['_rec']['l1'][:bp['left_n']]),right_bands=bandcount(f['_rec']['l1'][bp['left_n']:]))
 s1=f['n_arith']>=8 and ((f['p_binom']<=quota_p and f['distinct_vals']>=5) or bool(f['unit_candidates']))
 ratio=gap['ratio'] if gap else None
 # Median zero: the inequality gap >= 2*median is directly true for a positive gap.
 s2=bool(gap and gap['left_n']>=4 and gap['right_n']>=4 and gap['gap']>=gap_threshold and (ratio is None or ratio>=2))
 s3=f['sz'];s4=f['n_sub_adjust_verified']>=2
 sides=[gap[k] for k in ['left_groups','right_groups','left_bands','right_bands']] if gap else []
 s5=16<=f['n_l1']<=65 and any(4<=x<=7 for x in sides)
 binary=np.array([s1,s2,s3,s4,s5],int)
 raw=np.array([f['arith_score'],math.log1p(gap['gap'])*(min(ratio,4) if ratio is not None else 4) if gap else 0.,f['sz_score'],math.log1p(f['n_sub_adjust_verified']),1/(1+abs(f['n_l1']-26)/26) if s5 else 0.],float)
 return binary,raw*binary
def strata(fs,coverage=False):
 buckets={}
 for i,f in enumerate(fs):
  k=int(np.digitize(f['n_l1'],[20,30,45,65,100,200]))
  if coverage:k=(k,f['n_known_dir']>=10)
  buckets.setdefault(k,[]).append(i)
 return list(buckets.values())
def calibrated(fs,featurematrix,buckets,include_sz=True):
 scorecols=np.zeros_like(featurematrix,float)
 for ix in buckets:
  for j in range(5):
   tail=rankdata(-featurematrix[ix,j],method='max')/len(ix)
   scorecols[ix,j]=-2*np.log(tail)
 if not include_sz:scorecols[:,2]=0
 return scorecols
def analyze_null(fs,blocks=((0,),(1,),(2,),(3,),(4,)),coverage=False):
 n=len(fs);bm=np.stack([features(f)[0] for f in fs]);raw=np.stack([features(f)[1] for f in fs])
 buckets=strata(fs,coverage);cols=calibrated(fs,raw,buckets)
 score=cols.sum(axis=1);no=score-cols[:,2]
 nullscores=np.zeros((B,n));nullnosz=np.zeros((B,n));nullcounts=np.zeros((B,n),np.int16)
 for ix in buckets:
  ix=np.array(ix)
  for block in blocks:
   order=np.argsort(rng.random((B,len(ix))),axis=1);source=ix[order]
   for j in block:
    nullscores[:,ix]+=cols[source,j]
    if j!=2:nullnosz[:,ix]+=cols[source,j]
    nullcounts[:,ix]+=bm[source,j]
 obs=bm.sum(axis=1);max_count=nullcounts.max(axis=1);maxnull=nullscores.max(axis=1);maxno=nullnosz.max(axis=1)
 items=[]
 for i,f in enumerate(fs):
  items.append(dict(quipu_id=f['quipu_id'],record_index=f['record_index'],alias=f['alias'],n_l1=f['n_l1'],signals=bm[i],n_signals=int(obs[i]),p_count_ind=(1+int(np.sum(nullcounts[:,i]>=obs[i])))/(B+1),p_count_FWER=(1+int(np.sum(max_count>=obs[i])))/(B+1),score=float(score[i]),p_ind=(1+int(np.sum(nullscores[:,i]>=score[i]-1e-12)))/(B+1),p_FWER=(1+int(np.sum(maxnull>=score[i]-1e-12)))/(B+1),score_noSZ=float(no[i]),p_ind_noSZ=(1+int(np.sum(nullnosz[:,i]>=no[i]-1e-12)))/(B+1),p_FWER_noSZ=(1+int(np.sum(maxno>=no[i]-1e-12)))/(B+1)))
 items.sort(key=lambda z:(-z['score'],-z['n_signals'],z['quipu_id'],z['record_index']))
 for rank,item in enumerate(items,1):item['rank']=rank
 ranksno=sorted(items,key=lambda z:(-z['score_noSZ'],z['quipu_id'],z['record_index']))
 for rank,item in enumerate(ranksno,1):item['rank_noSZ']=rank
 globalcounts=[]
 for threshold in [3,4,5]:
  null=(nullcounts>=threshold).sum(axis=1);observed=int(np.sum(obs>=threshold))
  globalcounts.append(dict(at_least=threshold,observed=observed,expected=float(null.mean()),null_CI95=np.quantile(null,[.025,.975]),p_global=(1+int(np.sum(null>=observed)))/(B+1)))
 return dict(N=n,strata=[len(ix) for ix in buckets],marginals=bm.sum(axis=0),globalcounts=globalcounts,items=items)
nullresults={}
for name,fs in [('U1',U1),('U2',U2)]:
 nullresults[name]=analyze_null(fs)
 print(name,'N',len(fs),'marginals',nullresults[name]['marginals'],'top',[(x['quipu_id'],x['p_FWER']) for x in nullresults[name]['items'][:5]],flush=True)
# Structural dependence check: transport S2 and S5 together; preserve S3 observability strata.
robust=analyze_null(U2,blocks=((0,),(1,4),(2,),(3,)),coverage=True)
# 18 threshold choices: recompute gates and empirical tails; same statistic, no new optimized weights.
sensitivity=[]
for gapthr,pquota,useSZ in itertools.product([2.5,3.,5.],[.01,.001,.00001],[True,False]):
 bm=np.stack([features(f,gapthr,pquota)[0] for f in U2]);raw=np.stack([features(f,gapthr,pquota)[1] for f in U2])
 scores=calibrated(U2,raw,strata(U2),useSZ).sum(axis=1)
 order=sorted(range(len(U2)),key=lambda i:(-scores[i],-int(bm[i].sum()) if useSZ else -int(bm[i,[0,1,3,4]].sum()),U2[i]['quipu_id'],U2[i]['record_index']))
 ranked=[U2[i]['quipu_id']+':'+str(U2[i]['record_index']) for i in order]
 requested=[U2[i]['quipu_id']+':'+str(U2[i]['record_index']) for i in order if bm[i,2]] if useSZ else ranked
 sensitivity.append(dict(gap=gapthr,quota_p=pquota,include_SZ=useSZ,top5=ranked[:5],QU0552_rank=ranked.index('QU0552:1')+1,top5_if_REQUIRE_SZ=requested[:5],QU0552_rank_if_REQUIRE_SZ=requested.index('QU0552:1')+1))
legacy=features(next(f for f in U2 if f['quipu_id']=='QU0552'),legacy=True)
# Intra-ficha tests and exact selection-aware calculations.
def pairmax(seq,distinct=False):
 if len(seq)<2:return 0
 counts=Counter((a,b) for a,b in zip(seq[:-1],seq[1:]) if not distinct or a!=b)
 return max(counts.values(),default=0)
def falling(n,k):return math.prod(range(n-k+1,n+1)) if n>=k else 0
targettests={}
for q in ['QU0552','QU0184']:
 f=next(x for x in data if x['quipu_id']==q and x['record_index']==1)
 r=f['_rec'];v=f['values'];n=len(v);t=sum(x%10!=0 and tercio(x) for x in v);mt=sum(x%20==0 for x in v)
 others=[z for z in U1 if z is not f and z['n_arith']>0]
 basevalues=[x for z in others for x in z['intact_values']]
 pt=sum(x%10!=0 and tercio(x) for x in basevalues)/len(basevalues);pm=sum(x%20==0 for x in basevalues)/len(basevalues)
 def jointtail(n,t,mt,pt,pm):
  po=max(0,1-pt-pm);terms=[]
  for a in range(t,n+1):
   for b in range(mt,n-a+1):
    cc=n-a-b
    if (a and pt==0) or (b and pm==0) or (cc and po==0):continue
    logprob=gammaln(n+1)-gammaln(a+1)-gammaln(b+1)-gammaln(cc+1)
    for k,pp in [(a,pt),(b,pm),(cc,po)]:
     if k:logprob+=k*math.log(pp)
    terms.append(math.exp(logprob))
  return min(1.,sum(terms))
 iid=jointtail(n,t,mt,pt,pm)
 mixture=[]
 for z in others:
  vz=z['intact_values'];zt=sum(x%10!=0 and tercio(x) for x in vz)/len(vz);zm=sum(x%20==0 for x in vz)/len(vz)
  mixture.append(jointtail(n,t,mt,zt,zm))
 # All known labels shuffled preserves arithmetic category counts exactly.
 target=dict(n_values_ge10=n,thirds_non_m10=t,m20=mt,pooled_LOO_p_third=pt,pooled_LOO_p_m20=pm,iid_joint_p=iid,mixture_ficha_joint_p=float(np.mean(mixture)),p_under_intraficha_value_shuffle=1.,intact_counts=dict(n=len(f['intact_values']),thirds=sum(x%10!=0 and tercio(x) for x in f['intact_values']),m20=sum(x%20==0 for x in f['intact_values'])),max_other_thirds=int(max(sum(x%10!=0 and tercio(x) for x in z['intact_values']) for z in others)),n_other_fichas=len(others))
 target['gap_audit']=dict(certified_intercluster=f['gap_candidates'],best_eligible=f['best_gap'],legacy=f['legacy_gap'])
 if not f['sz']:
  target['SZ_alignment']=dict(available=False,reason='No existe bipartición S/Z registrada; U no es S ni Z',dir_counts=f['dir_counts'])
 else:
  nd=f['n_known_dir'];ns=f['dir_counts']['S'];nz=f['dir_counts']['Z'];transition=f['dir_transitions'][0]
  cleanprob=math.exp(math.log(2)+gammaln(ns+1)+gammaln(nz+1)-gammaln(nd+1))
  gap=f['best_gap'];k=gap['k'] if gap else None
  boundary=transition[0]
  conditional=sum(abs(j-k)<=abs(boundary-k) for j in [ns,nz])/2 if k is not None else None
  target['SZ_alignment']=dict(available=True,known=nd,S=ns,Z=nz,transition_orders=transition,certified_gap_k=k,distance=abs(boundary-k) if k is not None else None,p_clean_label_shuffle=cleanprob,p_alignment_given_clean_fixed_counts=conditional,claimed_k16_conditional_p=sum(abs(j-16)<=1 for j in [ns,nz])/2,claimed_k16_joint_clean_alignment_p=cleanprob*sum(abs(j-16)<=1 for j in [ns,nz])/2,if_span_is_between_15_16_distance=abs(boundary-15))
 cols=[c['color_pattern'] for c in r['l1']];pairs=sum(a=='W' and b=='MB' for a,b in zip(cols,cols[1:]))
 maxobs=pairmax(cols);maxobsdistinct=pairmax(cols,True)
 vals=np.array(cols,dtype=object);simliteral=simmax=simdistinct=0
 for b in range(B):
  z=rng.permutation(vals).tolist()
  simliteral+=sum(a=='W' and bb=='MB' for a,bb in zip(z,z[1:]))>=pairs
  simmax+=pairmax(z)>=maxobs
  simdistinct+=pairmax(z,True)>=maxobsdistinct
 colors=dict(nW=cols.count('W'),nMB=cols.count('MB'),observed_W_MB_pairs=pairs,observed_max_any_pair=maxobs,observed_max_distinct_pair=maxobsdistinct,p_MC_max_distinct_pair=(1+simdistinct)/(B+1),p_MC_literal_pair=(1+simliteral)/(B+1),p_MC_max_any_pair=(1+simmax)/(B+1),pair_starts=[i+1 for i in range(len(cols)-1) if cols[i]=='W' and cols[i+1]=='MB'])
 if q=='QU0552':
  colors['p_exact_fixed_starts_1_5_17_23']=falling(cols.count('W'),4)*falling(cols.count('MB'),4)/falling(len(cols),8)
  colors['p_exact_any_positions_literal_pair']=falling(cols.count('MB'),4)/falling(len(cols),4)
  colors['bonf_U2_any_positions']=min(1,colors['p_exact_any_positions_literal_pair']*len(U2))
  colors['starts_are_registered_cluster_starts']=[i in [g[0]['recorded_order'] for g in physical_groups(r)] for i in [1,5,17,23]]
 target['colors']=colors
 targettests[q]=target
# Additional audit: a two-cord cluster span could mean an internal interval,
# but its boundary would be #15/#16, not after #16.
q552=next(f for f in data if f['quipu_id']=='QU0552')
vv552=[c['total_value'] for c in q552['_rec']['l1']]
targettests['QU0552']['alternative_internal_interval']=dict(assumption='START/END locate first/last of the two cords',gap_cm=9.3,k=15,left_sum=sum(vv552[:15]),right_sum=sum(vv552[15:]),left_n=15,right_n=11,distance_to_SZ=2)
thirdleaders=sorted([f for f in U2 if f['quipu_id']!='QU0552'],key=lambda f:-f['n_thirds_intact'])[:5]
third_audit=[dict(quipu_id=f['quipu_id'],record_index=f['record_index'],thirds_intact=f['n_thirds_intact'],thirds_raw=f['n_thirds_raw'],n_intact_ge10=f['n_arith']) for f in thirdleaders]
stability={q:sum(q+':1' in x['top5'] for x in sensitivity) for q in ['QU0552','QU0184','QU0442','QU0051','QU0032','QU0452','QU0242']}
for res in nullresults.values():
 for item in res['globalcounts']:item['p_Bonf6_primary']=min(1,6*item['p_global'])
for item in robust['globalcounts']:item['p_Bonf3_supplementary']=min(1,3*item['p_global'])
# Remove in-memory source data from output; retain only evidence summaries.
rowsout=[]
for f in data:
 if f['clean'] or f['quipu_id'] in ['QU0552','QU0184','QU0452','QU0442','QU0051','QU0032']:
  rowsout.append({k:v for k,v in f.items() if not k.startswith('_') and k not in ['values','intact_values']})
out=dict(seed=SEED,B=B,sha256_medium=hashlib.sha256(NS['MED_DB'].read_bytes()).hexdigest(),sha256_large=hashlib.sha256(NS['LRG_DB'].read_bytes()).hexdigest(),taxonomy=dict(tax),U1=len(U1),U2=len(U2),pool_intact_values_ge10=pooln,pool_quota_rate=poolq/pooln,nulls=nullresults,robust_dependent_blocks_U2=robust,sensitivity=sensitivity,intraficha=targettests,QU0552_signals_strict=features(next(f for f in U2 if f['quipu_id']=='QU0552'))[0],QU0552_signals_legacy=legacy[0],evidence=rowsout,third_count_audit=third_audit,top5_membership_18=stability)
(OUT_DIR/'04_nulo_multidimensional.json').write_text(json.dumps(out,default=plain,ensure_ascii=False,indent=2))
lines=['# Ronda 3 — nulo multidimensional y auditoría de H-003','',
f'{len(data)} fichas L1; taxonomía exacta: {dict(tax)}; U1={len(U1)}; U2={len(U2)}; B={B}; semilla={SEED}.',
'',
'## Definiciones y auditoría previa','',
'- Los 208 protocolo_multibloque se reconstruyen ejecutando las funciones de analisis/03_taxonomia_y_auditoria_large.py sin main y con bytecode desactivado; solo lectura, orden recorded_order/cord_id.',
'- Integridad U1: n_l1≥12, todas las L1 enlazadas a okr_cord, (B+terminaciones desconocidas)/n≤0,25, sin coding_artifact_flag ni QU0568/QU0420/QU0112/QU0113. Se usa una cota conservadora: desconocido NO equivale a intacto. U2 añade la clase protocolo_multibloque. El filtro físico es una condición del universo, no una sexta señal independiente.',
'- S1: ≥8 L1 intactas con valor≥10 y (p binomial cuota≤0,001 y ≥5 valores distintos, o ≥60% divisibles por alguna de las 19 bases predefinidas 5,6,8,10,12,15,20,25,30,40,50,60,80,100,120,150,200,250,500). Cuota=m10 o floor/ceil(k·100/3), verificado mediante |3v−100k|≤2, k≥1. Tercios no-m10 se cuentan aparte para evitar solapamiento. No se interpreta un residuo como valor racional físico exacto.',
'- La tasa binomial usa SOLO L1 con terminación conocida no B y valor≥10 de U1, excluyendo la propia ficha al calcular su base. Las cuerdas no son ensayos independientes: p binomial es descriptor de S1, no una prueba arqueológica autónoma. En la combinación se sustituye por colas empíricas entre fichas.',
'- S2: intervalo next.START_POSITION−prev.END_POSITION entre clústeres L1 identificados por grupo, ≥3cm y ≥2×mediana de intervalos no negativos registrados, con ≥4 cuerdas por lado. NO se sustituye el ancho de un clúster por un intervalo vacío. Se escoge el mayor intervalo elegible; si la mediana es cero la desigualdad se evalúa directamente.',
'- S3: una sola transición entre direcciones de cuerda registradas S/Z y al menos cinco de cada una; U, MIX y ausentes no se reinterpretan. No cumplir por falta de metadatos significa no documentado, no inexistencia física de partición; se informa cobertura.',
'- S4: ≥2 subsidiarias L2 con 0<sub/padre≤0,30, y tanto padre como subsidiaria con terminación Large conocida y no B. Se evita llamar ajuste a una subsidiaria rota. Se conservan también los conteos sin este filtro en JSON.',
'- S5: 16≤n_l1≤65, y en la partición del mayor intervalo real elegible al menos un lado tiene 4–7 grupos OKR o corridas de color. S2 y S5 comparten la partición y NO son independientes; hay un nulo de sensibilidad que las transporta juntas.',
f'- Tasa base limpia, ponderada por cuerda: {poolq}/{pooln}={poolq/pooln:.6f}; no se reutiliza automáticamente el 34,6% de Medium sin limpiar.',
'',
'## Test 3.1 — tasas marginales','',
'| Universo | N | S1 cuotas | S2 gap real | S3 S/Z | S4 subs verificadas | S5 escala/bloques |',
'|---|---:|---|---|---|---|---|']
for name,res in nullresults.items():
 lines.append('| '+name+' | '+str(res['N'])+' | '+' | '.join(f'{int(k)}/{res["N"]} ({100*k/res["N"]:.2f}%)' for k in res['marginals'])+' |')
lines.extend(['','## Test 3.2 — nulo de independencia condicional al tamaño','',
'- Estratos fijos de n_l1: [12,20), [20,30), [30,45), [45,65), [65,100), [100,200), [200,∞). En cada realización se permuta cada dimensión entre fichas del estrato; su indicador binario y evidencia continua viajan juntos.',
'- Estadístico continuo: −2Σlog(tail empírica), con tail=fracción del estrato con evidencia≥la observada y empates conservadores. S1 usa log-p cuota o mejor log-p de unidad (ajustado por 19 bases); S2 log(1+gap)·min(ratio,4); S3 log10[C(n_known,nS)/2] si partición limpia; S4 log(1+n_subs); S5 1/(1+|n−26|/26) si cumple. Cada componente se pone a cero cuando no pasa su señal. No se compara con una chi-cuadrado de Fisher: se calibra por las 10000 permutaciones.',
'- p individual=(1+#scores nulos de esa ficha≥observado)/10001; FWER compara contra el máximo de TODAS las fichas del universo en cada realización. No incluye la búsqueda histórica de variables, colores o umbrales en rondas anteriores.',
'- El nulo propuesto elimina dependencias entre señales: rechazarlo no prueba planificación ni causalidad. El control complementario conserva S2/S5 juntas y estratifica además por disponibilidad de ≥10 direcciones S/Z; esas dependencias de construcción/registro no deben llamarse señales independientes.',
'',
'| Universo | ≥ señales | Observado | Esperado | IC95% nulo | p global | p Bonferroni de familia |',
'|---|---:|---:|---:|---|---:|---:|'])
for name,res in list(nullresults.items())+[('U2 dependiente+registro',robust)]:
 for g in res['globalcounts']:
  lines.append(f'| {name} | {g["at_least"]} | {g["observed"]} | {g["expected"]:.4f} | {g["null_CI95"].tolist()} | {g["p_global"]:.6f} | {g.get("p_Bonf6_primary",g.get("p_Bonf3_supplementary")):.6f} |')
lines.extend(['','Familia primaria: 2 universos ×3 umbrales=6; suplemento dependiente: 3 umbrales. Estas correcciones no cubren la selección histórica del hallazgo.'])
for name,res in list(nullresults.items())+[('U2 dependiente+registro',robust)]:
 lines.extend(['',f'### {name}: Top 10 por estadístico continuo','',
 '| # | quipu | rec | n_l1 | S1..S5 | señales | score | p individual | FWER | puesto sin S/Z | FWER sin S/Z |',
 '|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|'])
 chosen=res['items'][:10]
 for z in chosen:
  lines.append('| '+' | '.join([str(z['rank']),z['quipu_id'],str(z['record_index']),str(z['n_l1']),''.join(map(str,z['signals'])),str(z['n_signals']),f'{z["score"]:.5f}',f'{z["p_ind"]:.6f}',f'{z["p_FWER"]:.6f}',str(z['rank_noSZ']),f'{z["p_FWER_noSZ"]:.6f}'])+' |')
 lines.extend(['','Candidatos de H-003 aunque no entren al Top 10:',json.dumps([x for x in res['items'] if x['quipu_id'] in ['QU0552','QU0184','QU0442','QU0051','QU0032','QU0452']],default=plain,ensure_ascii=False)])
lines.extend(['','## Test intra-ficha: QU0552 y QU0184','',
'### Resumen de contrastes y selección','',
'| Contraste QU0552 | p / resultado | Interpretación |',
'|---|---|---|',
'| Una transición S/Z al barajar 17 S y 9 Z | 6,40092e-7 | Evento de ordenamiento; no valida por sí solo planificación |',
'| Alineación con supuesto corte k=16, condicionada a una transición y conteos fijos | 0,5 | Dos orientaciones posibles; no usar 6,4e-7 como p de alineación |',
'| Intervalo interclúster después de #16 | 0,5 cm | 9,3 es ancho del clúster #15–#16 |',
'| Cuatro W→MB en posiciones fijadas 1/5/17/23 | 3,20046e-7 | Posiciones seleccionadas tras observar la ficha |',
'| Cuatro W→MB en cualquier posición | 0,00234114 exacto | Bonferroni U2=0,351171; #23 no abre clúster catalogado |',
'| Máximo de cualquier par cromático distinto A→B | '+str(targettests['QU0552']['colors']['p_MC_max_distinct_pair'])+' | Selección relacional incluida, sin corregir todo el corpus |',
'| Máximo de cualquier par, incluyendo A→A | '+str(targettests['QU0552']['colors']['p_MC_max_any_pair'])+' | Control más amplio y conservador |',
'| 16 tercios y 10 m20 bajo muestreo iid de cuerdas limpias | '+str(targettests['QU0552']['iid_joint_p'])+' | Supuesto iid fuerte; 16/25 tercios +9 m20 en cuerdas intactas |',
'| Mismo evento bajo mezcla de fichas limpias | '+str(targettests['QU0552']['mixture_ficha_joint_p'])+' | Aumenta mucho al conservar heterogeneidad entre piezas |',
'| Mismo evento al barajar valores dentro de QU0552 | 1 | Las cantidades no cambian al permutar |',
'',
'Conteos de tercios fuera de QU0552 en U2 (mismo criterio entero, sin llamarlos semánticamente tercios probados):',json.dumps(third_audit,default=plain,ensure_ascii=False),'',
'Los tests condicionales separan cuentas fijas, alineación y selección de posiciones. Barajar valores dentro de una ficha conserva sus cantidades de tercios/m20: para esa simultaneidad el p interno es exactamente 1. El modelo multinomial con tasas limpias estima otro experimento (muestreo de cuerdas independientes); el modelo mezcla-ficha muestrea primero una ficha limpia distinta y luego n valores de sus tasas empíricas, permitiendo heterogeneidad entre piezas. Ambos son modelos de remuestreo, no una demostración histórica.',
''])
for q,t in targettests.items():
 lines.extend([f'### {q}',json.dumps(t,default=plain,ensure_ascii=False),''])
lines.extend(['Para colores se distinguen: cuatro posiciones fijadas antes de ver datos, cualquier posición para el par literal W→MB, y máximo de cualquier par cromático tras selección relacional. También se presenta el máximo sobre pares distintos A→B y el máximo ampliado incluyendo A→A. Se calibran con 10000 barajados del multiconjunto cromático de la propia ficha. No se multiplican p de estas pruebas por los del score global: reutilizan datos y hubo selección posterior.','',
'## Test 3.3 — sensibilidad de Top 5','',
'Se recalculan las puertas binarias y las colas empíricas para 3 umbrales de gap ×3 de cuota ×con/sin contribución S3. No se mantiene artificialmente fijo el score continuo. Se muestran además los Top 5 al exigir S3 como criterio de elegibilidad: es un universo restringido distinto, y su puesto no es comparable al de todo U2.',
'',
'| gap | p cuota | incluye S3 | puesto QU0552 | Top 5 U2 | Top si S3 obligatorio |',
'|---:|---:|---|---:|---|---|'])
for t in sensitivity:
 lines.append(f'| {t["gap"]} | {t["quota_p"]} | {t["include_SZ"]} | {t["QU0552_rank"]} | {t["top5"]} | {t["top5_if_REQUIRE_SZ"]} |')
lines.extend(['','Comparación del vector QU0552 si se acepta el ancho intra-clúster como gap: estricto='+str(out['QU0552_signals_strict'])+'; legado='+str(out['QU0552_signals_legacy'])+'. Este cambio es semántico, no un pequeño ajuste de umbral.','',
'## Veredicto sobre H-003','',
'No recomiendo pasar H-003 a 🟢 Validado tal como está redactado. Sí se obtiene evidencia condicional de convergencia para QU0552, pero no cinco señales independientes y robustas a retirar S↔Z, ni la partición espacial específica afirmada. No se modificó el estado del hallazgo en el repositorio.',
'',
'QU0552 es #1 en U1 y U2 bajo el score declarado; U2 tiene p individual=0,000300 y FWER=0,012699, y el control que conserva S2/S5 y disponibilidad de direcciones da FWER=0,016098. El conteo binario es distinto: su p FWER es '+str(next(z for z in nullresults['U2']['items'] if z['quipu_id']=='QU0552')['p_count_FWER'])+'; la significación del score continuo depende de la magnitud y rareza de sus componentes, no solo de contar cuatro marcas.',
'',
'En U2 se observan 5 fichas con ≥4 señales frente a 1,543 esperadas (p=0,007699; Bonferroni6=0,046195). Al conservar S2/S5 y la observabilidad de S/Z, se esperan 2,1675 (p=0,026097; Bonferroni3≈0,078292): el exceso de conteos no supera esta última familia. No hay ninguna ficha con las cinco señales estrictas. FWER controla buscar candidatos en el universo fijado, pero no haber elegido este score después de conocer QU0552.',
'',
'Al retirar S↔Z, QU0552 baja a #2 de U2 y pierde significación FWER (0,427357; en el control dependiente 0,451355). QU0184 queda #1 sin S/Z, pero tampoco es significativo (FWER=0,418558). La hipótesis de convergencia resistente a perder S3 no se sostiene con este protocolo.',
'',
'El primer puesto QU0552 se mantiene en las 9/9 configuraciones que incluyen S3; pasa a #2 en las 9/9 que lo omiten. Frecuencia de pertenencia al Top 5 de las 18 configuraciones: '+json.dumps(stability,ensure_ascii=False)+'. El Top 5 de H-003 no es estable: QU0442 nunca entra, y sus dos señales activas no equivalen a la convergencia completa; los puestos de QU0032/QU0051 cambian. Exigir S3 restringe U2 a solo cuatro fichas: el puesto #1 ahí no es una validación independiente.',
'',
'Corrección espacial necesaria: 9,3=19,0−9,7 es el ancho del clúster G6, no el intervalo G6→G7; este último es 19,5−19,0=0,5cm. El máximo intervalo interclúster verificable de QU0552 es 1,1cm después de #4. Si START/END localizan el primer/último anclaje de G6, el gran intervalo interno sería entre #15 y #16, con sumas 4320/4999 (15/11 cuerdas), a DOS cuerdas de S→Z, no a ≤1; se requiere una fuente física adicional para resolver la semántica del ancho. No corresponde afirmar que no existe ningún espacio grande: sí corresponde rechazar su localización automática después de #16.',
'',
'La transición S/Z sí es inusual bajo intercambio de etiquetas (p exacto=2/C(26,17)=6,40092e-7). Condicionada a que hay una sola transición y a los conteos 17/9, solo hay dos orientaciones: la supuesta cercanía a k=16 tiene p=1/2. QU0184 solo tiene dirección U registrada y no admite un contraste S/Z.',
'',
'Las cuatro W→MB son reales, pero #23 no es inicio de clúster catalogado y las posiciones se seleccionaron a posteriori. p=3,2e-7 para cuatro sitios fijados no incorpora esa selección; al buscar sitios se vuelve 0,002341 y al elegir cualquier par cromático '+str(targettests['QU0552']['colors']['p_MC_max_any_pair'])+'. No supera una búsqueda en todo U2. Estas pruebas no se multiplican con las del score para fabricar un p conjunto.',
'',
'La afirmación de que ningún otro quipu supera dos tercios es falsa bajo la definición numérica usada: QU0094 tiene 32 valores compatibles no-m10 en Medium (31 intactos), QU0571 27 en Medium y QU0413 21. QU0552 conserva una densidad excepcional (16/26; 16/25 intactos) y el complemento m20, pero debe describirse esa densidad/combinación y no una unicidad por cantidad absoluta. La probabilidad iid ≈2,88e-26 cambia a ≈7,11e-9 con heterogeneidad entre fichas; ninguna cifra prueba por sí misma el sentido administrativo de los valores.',
'',
'Resultado defendible para Pregunta 3: QU0552 presenta una combinación rara bajo el nulo estratificado especificado, parcialmente resistente al control de dependencias; es un candidato prioritario para estudio, no una validación semántica ni independiente de las decisiones analíticas. Antes de cambiar H-003 de estado deben corregirse los errores factuales de gap y unicidad de tercios, documentar la dependencia de S3 y reformular la validación como condicional a un protocolo congelado o una muestra externa.','',
'## Reproducción','',
'python analisis/04_nulo_multidimensional.py','',
'Depende del script taxonómico del repositorio (solo se cargan funciones, sin ejecutar main ni escribir bytecode), NumPy y SciPy ya presentes. SHA256 Medium='+out['sha256_medium']+'; Large='+out['sha256_large']+'. No se modificó ningún archivo del repositorio. Declaración si se integra: Codex · Ronda 3, auditoría de gaps, universo íntegro y controles multidimensionales/intra-ficha/sensibilidad · diseño, script, ejecución y reporte.'])
(OUT_DIR/'04_nulo_multidimensional.md').write_text('\n'.join(lines)+'\n')
print('DONE','U1',len(U1),'U2',len(U2),'quota base',poolq/pooln,flush=True)
