#!/usr/bin/env python3
"""Ronda 5 - Worker Claude (SOLO LECTURA).
5.1 Restas/impuestos (a-b=c) con nulo permutacional.
5.2 Balances Debe=Haber, cuerdas-suma por color (tipo QU0184), resumen V<->R (tipo QU0244).
5.3 Grupos = periodos/anios (autocorrelacion lag-1 vs azar; casos 12/24 grupos).
Universo integro: n_l1>=12, frac_broken<=0.25, sin 9 artefactos. No escribe en el repo.
"""
import os, sqlite3, random
from collections import defaultdict, Counter
from pathlib import Path
random.seed(5)

REPO_ROOT = Path(__file__).resolve().parent.parent
LRG = str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite")
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_MD = OUT_DIR / "10_contabilidad_restas_balances_periodos.md"
conL = sqlite3.connect(f"file:{LRG}?mode=ro", uri=True); curL = conL.cursor()

EXCL = {"QU0568","QU0420","QU0377","QU0136","QU0386","QU0376","QU0112","QU0113","QU0434"}

def cid_int(t): return int(t.split(":")[-1])

# atributos okr_cord (attach, termination, level) y direccion de nudos
print("cargando atributos...", flush=True)
attach={}; term={}; clevel={}
for ci,at,tm,lv in curL.execute("SELECT CORD_ID,ATTACHMENT_TYPE,TERMINATION,CORD_LEVEL FROM okr_cord"):
    attach[ci]=at; term[ci]=tm; clevel[ci]=lv
knot=defaultdict(Counter)
for ci,dr in curL.execute("SELECT CORD_ID,DIRECTION FROM okr_knot"):
    if dr: knot[ci][dr]+=1

# Incahuasi set
inca=set(r[0] for r in curL.execute(
    "SELECT quipu_id FROM okr_khipu_main WHERE PROVENANCE LIKE '%ncahuasi%'"))

# carga de todas las cuerdas
print("cargando cuerdas...", flush=True)
rows=curL.execute(
    "SELECT quipu_id,record_index,cord_id,total_value,color_pattern,okr_group_id,"
    "group_spacing_cm,okr_level,parent_cord_id FROM cord ORDER BY quipu_id,record_index,okr_level,recorded_order,cord_id"
).fetchall()
fichas=defaultdict(lambda: {"L1":[],"L2":[]})
for q,rec,cid,val,col,grp,sp,lvl,par in rows:
    ci=cid_int(cid)
    d=dict(ci=ci,val=val,col=col,grp=grp,sp=sp,lvl=lvl,par=par,
            attach=attach.get(ci),term=term.get(ci),
            kdir=(knot[ci].most_common(1)[0][0] if knot.get(ci) else None))
    if lvl==1: fichas[(q,rec)]["L1"].append(d)
    elif lvl==2: fichas[(q,rec)]["L2"].append(d)

# universo limpio
def frac_broken(L1):
    b=sum(1 for c in L1 if c["term"]=="B"); return b/len(L1) if L1 else 1.0
universe={}
for key,dd in fichas.items():
    q=key[0]
    if q in EXCL: continue
    L1=dd["L1"]
    if len(L1)<12: continue
    if frac_broken(L1)>0.25: continue
    universe[key]=dd
print(f"universo limpio: {len(universe)} fichas", flush=True)

def groups_of(L1):
    gs=[];cg=None;st=0
    for i,c in enumerate(L1):
        g=c["grp"] if c["grp"] else None
        if g!=cg:
            if cg is not None: gs.append((st,i))
            cg=g;st=i
    if cg is not None: gs.append((st,len(L1)))
    return gs

def colbase(c): return (c or "").split(":")[0].split("-")[0].split("%")[0].strip()

# ===================================================================
# 5.1 restas a-b=c
# ===================================================================
def count_triplets(vals):
    """Tripletas contiguas a-b=c con a>=20,a>b>0,c>0,|a-b-c|<=1. Devuelve lista de (i,a,b,c,tax)."""
    res=[]
    for i in range(len(vals)-2):
        a,b,c=vals[i],vals[i+1],vals[i+2]
        if None in (a,b,c): continue
        if a>=20 and a>b>0 and c>0 and abs(a-b-c)<=1:
            res.append((i,a,b,c, b/a<=0.35))
    return res

def null_triplets(vals, k, nperm=500):
    base=[v for v in vals]
    ge=0
    for _ in range(nperm):
        random.shuffle(base)
        if len(count_triplets(base))>=k: ge+=1
    return (ge+1)/(nperm+1)

out=[]; W=out.append
W("# Ronda 5 - Contabilidad inca: restas/impuestos, balances, periodicidad\n")
W(f"Universo integro (n_l1>=12, frac_broken<=0.25, sin 9 artefactos): **{len(universe)}** fichas. "
  f"Incahuasi en okr_khipu_main: **{len(inca)}** quipus.\n")

W("## 5.1 — Restas / impuestos (a - b = c, a>=20) con nulo permutacional\n")
cands=[]
for key,dd in universe.items():
    vals=[c["val"] for c in dd["L1"]]
    trips=count_triplets(vals)
    if len(trips)>=2:
        p=null_triplets(vals,len(trips))
        if p<=0.01:
            cands.append((key,trips,p))
cands.sort(key=lambda x:(x[2],-len(x[1])))
W(f"- Fichas con >=2 tripletas a-b=c (a>=20) y p<=0.01 vs nulo (500 perm): **{len(cands)}**\n")
W("| quipu | rec | inca | #tripletas | p_nulo | ejemplos (a-b=c, * = impuesto b/a<=.35) |")
W("|---|---|---|---|---|---|")
for key,trips,p in cands[:20]:
    q,rec=key
    ex="; ".join(f"{a}-{b}={c}{'*' if tax else ''}" for _,a,b,c,tax in trips[:4])
    W(f"| {q} | {rec} | {'SI' if q in inca else ''} | {len(trips)} | {p:.3f} | {ex} |")

# foco Incahuasi
W("\n### Foco Incahuasi/Cañete\n")
inca_keys=[k for k in universe if k[0] in inca]
W(f"- Fichas Incahuasi en universo limpio: {len(inca_keys)}")
inca_hits=[(k,t,p) for (k,t,p) in cands if k[0] in inca]
W(f"- Incahuasi con restas significativas (p<=0.01): {len(inca_hits)} -> {[k[0] for k,_,_ in inca_hits]}")
# tasas de impuesto repetidas en Incahuasi
for key in inca_keys[:40]:
    vals=[c["val"] for c in universe[key]["L1"]]
    trips=count_triplets(vals)
    taxes=[round(b/a,2) for _,a,b,c,tax in trips if tax]
    if taxes:
        cc=Counter(taxes)
        rep=[(r,n) for r,n in cc.items() if n>=2]
        if rep:
            W(f"  - {key[0]}: tasas b/a repetidas {rep} (tripletas: {[(a,b,c) for _,a,b,c,_ in trips[:5]]})")

# ===================================================================
# 5.2 balances
# ===================================================================
W("\n## 5.2 — Balances Debe=Haber, cuerdas-suma por color, resumen V<->R\n")
# a) balance entre dos bloques por gap/R-V/S-Z, sumas <=1%
bal_hits=[]
for key,dd in universe.items():
    L1=dd["L1"]; vals=[c["val"] for c in L1]
    tot=sum(v for v in vals if v is not None)
    if tot<100: continue
    # corte por mayor gap >=2
    best=None
    for i in range(1,len(L1)):
        sp=L1[i]["sp"]
        if sp and sp>=2:
            sA=sum(v for v in vals[:i] if v is not None)
            sB=tot-sA
            if sA>0 and sB>0:
                d=abs(sA-sB)/max(sA,sB)
                if best is None or d<best[0]: best=(d,i,sA,sB,"gap%.1f"%sp)
    # corte por cambio R->V (primer bloque R, resto V) agregado
    if best and best[0]<=0.01:
        bal_hits.append((key,best))
W(f"- Balances ~Debe=Haber (dos bloques por gap>=2cm, sumas a <=1%): **{len(bal_hits)}**")
W("| quipu | corte | sumaA | sumaB | dif% |")
W("|---|---|---|---|---|")
for key,(d,i,sA,sB,why) in sorted(bal_hits,key=lambda x:x[1][0])[:12]:
    W(f"| {key[0]} | #{i} ({why}) | {sA} | {sB} | {d*100:.2f}% |")

# b) cuerda-suma por color (tipo QU0184): una L1 ~= suma de subs de su color, o de L1 de otro color
W("\n### Cuerdas-suma por color (tipo QU0184: cabecera = Σ de un color) — tol 2%\n")
colorsum=[]
for key,dd in universe.items():
    L1=dd["L1"]; L2=dd["L2"]
    # suma de subs por color
    subcol=defaultdict(int)
    for c in L2:
        if c["val"]: subcol[colbase(c["col"])]+=c["val"]
    l1col=defaultdict(int)
    for c in L1:
        if c["val"]: l1col[colbase(c["col"])]+=c["val"]
    for c in L1:
        if not c["val"] or c["val"]<100: continue
        cb=colbase(c["col"])
        # vs subs del mismo color
        for tgtname,tgt in (("subs "+cb,subcol.get(cb,0)),):
            if tgt>=100 and abs(c["val"]-tgt)/tgt<=0.02 and tgt!=c["val"]+0:
                colorsum.append((key[0],c["val"],cb,tgtname,tgt)); break
        else:
            # vs L1 de otro color
            for oc,s in l1col.items():
                if oc!=cb and s>=100 and abs(c["val"]-s)/s<=0.02:
                    colorsum.append((key[0],c["val"],cb,"L1 "+oc,s)); break
W(f"- Cuerdas-suma por color encontradas: **{len(colorsum)}**")
W("| quipu | cabecera | color | iguala a | suma | dif% |")
W("|---|---|---|---|---|---|")
for q,hv,cb,tname,tgt in colorsum[:12]:
    W(f"| {q} | {hv} | {cb} | {tname} | {tgt} | {abs(hv-tgt)/tgt*100:.2f}% |")

# c) resumen V<->R (tipo QU0244): cuerda R = suma de un grupo V (o viceversa)
W("\n### Resumen V<->R (una cuerda de anclaje iguala suma de un bloque del otro anclaje) — exacto/±1\n")
vr_hits=[]
for key,dd in universe.items():
    L1=dd["L1"]
    gs=groups_of(L1)
    gsum={}; gatt={}
    for gi,(a,b) in enumerate(gs):
        gsum[gi]=sum(v for v in (c["val"] for c in L1[a:b]) if v is not None)
        atts=[c["attach"] for c in L1[a:b] if c["attach"]]
        gatt[gi]=Counter(atts).most_common(1)[0][0] if atts else None
    # cuerda R individual que iguala suma de un grupo V
    for c in L1:
        if not c["val"] or c["val"]<100 or c["attach"] not in ("R","V"): continue
        for gi,(a,b) in enumerate(gs):
            if c in L1[a:b]: continue
            if gatt[gi] and gatt[gi]!=c["attach"] and gsum[gi]>=100 and abs(c["val"]-gsum[gi])<=1:
                vr_hits.append((key[0],c["attach"],c["val"],gatt[gi],gsum[gi])); break
W(f"- Resúmenes V<->R exactos: **{len(vr_hits)}**")
for q,ca,cv,ga,gv in vr_hits[:10]:
    W(f"  - {q}: cuerda {ca}={cv} = Σ grupo {ga}={gv}")

# ===================================================================
# 5.3 periodicidad
# ===================================================================
W("\n## 5.3 — Grupos = periodos/años (autocorrelacion lag-1 vs azar; 12/24 grupos)\n")
def lag1_test(gsums, nperm=500):
    if len(gsums)<4: return None
    import statistics
    def l1(seq):
        m=sum(seq)/len(seq)
        num=sum((seq[i]-m)*(seq[i+1]-m) for i in range(len(seq)-1))
        den=sum((x-m)**2 for x in seq)
        return num/den if den else 0
    obs=l1(gsums)
    base=gsums[:]; ge=0
    for _ in range(nperm):
        random.shuffle(base)
        if l1(base)>=obs: ge+=1
    return obs,(ge+1)/(nperm+1)
per_hits=[]
g1224=[]
for key,dd in universe.items():
    L1=dd["L1"]; gs=groups_of(L1)
    ng=len(gs)
    gsums=[sum(v for v in (c["val"] for c in L1[a:b]) if v is not None) for a,b in gs]
    if ng>=4:
        r=lag1_test(gsums)
        if r and r[1]<=0.05 and r[0]>0.3:
            per_hits.append((key[0],ng,r[0],r[1],sum(gsums)))
    if ng in (12,24):
        g1224.append((key[0],ng,sum(gsums),gsums))
per_hits.sort(key=lambda x:x[3])
W(f"- Fichas con autocorrelacion lag-1 de sumas de grupo significativa (p<=0.05, r>0.3): **{len(per_hits)}**")
W("| quipu | #grupos | r_lag1 | p | suma_total |")
W("|---|---|---|---|---|")
for q,ng,r,p,tot in per_hits[:12]:
    W(f"| {q} | {ng} | {r:.2f} | {p:.3f} | {tot} |")
W(f"\n- Quipus con exactamente 12 o 24 grupos: **{len(g1224)}**")
for q,ng,tot,gsums in g1224[:12]:
    W(f"  - {q}: {ng} grupos, suma_total={tot}, sumas_grupo={gsums}")

report="\n".join(out)
OUT_MD.write_text(report, encoding="utf-8")
print(report)
conL.close()
