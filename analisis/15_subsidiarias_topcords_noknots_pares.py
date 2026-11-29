#!/usr/bin/env python3
"""Ronda 6 - Frente 6B (Claude Code) - SOLO LECTURA.
6B.1 Subsidiarias L2 como ajustes (efecto 68 azul).
6B.2 Top Cords (okr_level<0) y cuerdas intactas no_knots.
6B.3 Autopsia de pares duplicados de H-006.
No escribe en el repo. Escribe 15_subsidiarias_topcords_noknots_pares.md.
"""
import sqlite3, random, statistics, math
from collections import defaultdict, Counter
SEED=2026112806; random.seed(SEED)

import os
from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
LRG = str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite")
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_MD = OUT_DIR / "15_subsidiarias_topcords_noknots_pares.md"
con=sqlite3.connect(f"file:{LRG}?mode=ro",uri=True); cur=con.cursor()
EXCL={"QU0568","QU0420","QU0377","QU0136","QU0386","QU0376","QU0112","QU0113","QU0434"}

def cid_int(t): return int(t.split(":")[-1])
# atributos
attach={};term={};clevel={}
for ci,at,tm,lv in cur.execute("SELECT CORD_ID,ATTACHMENT_TYPE,TERMINATION,CORD_LEVEL FROM okr_cord"):
    attach[ci]=at;term[ci]=tm;clevel[ci]=lv
cordlen={}
for ci,ln in cur.execute("SELECT CORD_ID,CORD_LENGTH FROM okr_cord"): cordlen[ci]=ln
knot=defaultdict(Counter); hasknot=set()
for ci,dr in cur.execute("SELECT CORD_ID,DIRECTION FROM okr_knot"):
    hasknot.add(ci)
    if dr: knot[ci][dr]+=1

rows=cur.execute(
 "SELECT quipu_id,record_index,cord_id,total_value,color_pattern,okr_group_id,group_spacing_cm,"
 "okr_level,parent_cord_id,value_status,recorded_order,okr_classification FROM cord WHERE record_index=1 "
 "ORDER BY quipu_id,okr_level,recorded_order,cord_id").fetchall()
Q=defaultdict(lambda:{"L1":[],"L2":[],"T":[]})
for q,rec,cid,val,col,grp,sp,lvl,par,vs,ro,cls in rows:
    ci=cid_int(cid)
    d=dict(ci=ci,val=val,col=col,grp=grp,sp=sp,lvl=lvl,par=par,vs=vs,ro=ro,cls=cls,
           attach=attach.get(ci),term=term.get(ci),kdir=(knot[ci].most_common(1)[0][0] if knot.get(ci) else None),
           hasknot=ci in hasknot,length=cordlen.get(ci))
    if lvl==1: Q[q]["L1"].append(d)
    elif lvl==2: Q[q]["L2"].append(d)
    if cls=="T" or lvl<0: Q[q]["T"].append(d)

def frac_broken(L1):
    b=sum(1 for c in L1 if c["term"]=="B"); return b/len(L1) if L1 else 1.0
universe={}
for q,dd in Q.items():
    if q in EXCL: continue
    L1=dd["L1"]
    if len(L1)<12: continue
    if frac_broken(L1)>0.25: continue
    universe[q]=dd

def colbase(c): return (c or "").split(":")[0].split("-")[0].split("%")[0].strip()
def m10(v): return v%10==0
def m5(v): return v%5==0
def groups_of(L1):
    gs=[];cg=None;st=0
    for i,c in enumerate(L1):
        g=c["grp"] if c["grp"] else None
        if g!=cg:
            if cg is not None: gs.append((st,i))
            cg=g;st=i
    if cg is not None: gs.append((st,len(L1)))
    return gs

out=[];W=out.append
W("# Ronda 6 - Frente 6B: subsidiarias-ajuste, top cords, no_knots y pares duplicados\n")
W(f"Universo limpio (Large, rec=1, n_l1>=12, frac_broken<=0.25, sin 9 artefactos): **{len(universe)}** quipus. SEED={SEED}.\n")

# ================= 6B.1 =================
W("## 6B.1 — Subsidiarias L2 como variaciones/ajustes (efecto 68 azul)\n")
# construir pares padre-hijo con valores conocidos
cid2L1={}
for q,dd in universe.items():
    for c in dd["L1"]: cid2L1[(q,c["ci"])]=c
pairs=[]  # (q, parent, child)
for q,dd in universe.items():
    pmap={c["ci"]:c for c in dd["L1"]}
    for ch in dd["L2"]:
        p=pmap.get(cid_int(ch["par"])) if ch["par"] else None
        if p and p["val"] and ch["val"] and p["val"]>0 and ch["val"]>0:
            pairs.append((q,p,ch))
W(f"- Pares padre-L1 → hijo-L2 con ambos valores conocidos: **{len(pairs)}**")
# (a) ratio y redondez
ratios=[ch["val"]/p["val"] for q,p,ch in pairs]
W(f"- (a) mediana ratio L2/L1 = **{statistics.median(ratios):.3f}** (si <1, hijos mas pequenos)")
# sign test: cuantos hijos < padre
less=sum(1 for r in ratios if r<1); eq=sum(1 for r in ratios if r==1); more=sum(1 for r in ratios if r>1)
# binomial two-sided approx
n=less+more
from math import comb
p_sign=sum(comb(n,k) for k in range(0,min(less,more)+1))*2/(2**n) if n<1000 else 0.0
W(f"  - hijos < padre: {less}; = : {eq}; > : {more}  (sign-test p≈{p_sign:.2e})")
pL1=[p["val"] for q,p,ch in pairs if p["val"]>=10]; pL2=[ch["val"] for q,p,ch in pairs if ch["val"]>=10]
r10_L1=sum(1 for v in pL1 if m10(v))/len(pL1); r10_L2=sum(1 for v in pL2 if m10(v))/len(pL2)
r5_L1=sum(1 for v in pL1 if m5(v))/len(pL1); r5_L2=sum(1 for v in pL2 if m5(v))/len(pL2)
W(f"  - %m10 (>=10): padres L1={r10_L1*100:.1f}%  hijos L2={r10_L2*100:.1f}%  | %m5: L1={r5_L1*100:.1f}% L2={r5_L2*100:.1f}%")
# (b) regla cromatica
same=[(p,ch) for q,p,ch in pairs if colbase(ch["col"])==colbase(p["col"])]
diff=[(p,ch) for q,p,ch in pairs if colbase(ch["col"])!=colbase(p["col"])]
def stats_grp(g):
    r=[ch["val"]/p["val"] for p,ch in g]
    b=[ch["val"] for p,ch in g if ch["val"]>=10]
    r10=sum(1 for v in b if m10(v))/len(b) if b else float('nan')
    return statistics.median(r), r10, len(g)
sm=stats_grp(same); df=stats_grp(diff)
W(f"- (b) Hijos MISMO color: n={sm[2]}, mediana ratio={sm[0]:.3f}, %m10={sm[1]*100:.1f}%")
W(f"      Hijos DISTINTO color: n={df[2]}, mediana ratio={df[0]:.3f}, %m10={df[1]*100:.1f}%")
# OR de 'no redondo' para distinto color
a=sum(1 for p,ch in diff if ch["val"]>=10 and not m10(ch["val"])); b_=sum(1 for p,ch in diff if ch["val"]>=10 and m10(ch["val"]))
c=sum(1 for p,ch in same if ch["val"]>=10 and not m10(ch["val"])); d=sum(1 for p,ch in same if ch["val"]>=10 and m10(ch["val"]))
OR=(a*d)/(b_*c) if b_*c else float('inf')
W(f"      OR(no-redondo | distinto color) = {OR:.2f}  [distinto: {a} no-red/{b_} red; mismo: {c} no-red/{d} red]")
# (c) efecto 68 azul en L1
W("\n- (c) Efecto '68 azul' (L1 no-m10 en quipus mayoritariamente redondos):")
contrast_hits=0; end_hits=0; tested=0; total_nonround=0
for q,dd in universe.items():
    L1=dd["L1"]; bigv=[c for c in L1 if c["val"] and c["val"]>=10]
    if len(bigv)<10: continue
    fr=sum(1 for c in bigv if m10(c["val"]))/len(bigv)
    if fr<0.70: continue
    tested+=1
    nonround=[c for c in bigv if not m10(c["val"])]
    total_nonround+=len(nonround)
    # color raro = color que aparece en <=20% de L1
    colcount=Counter(colbase(c["col"]) for c in L1)
    nL=len(L1)
    for c in nonround:
        if colcount[colbase(c["col"])]/nL<=0.20: contrast_hits+=1
        if c["ro"] >= 0.8*nL: end_hits+=1  # ultimo 20%
W(f"  - quipus mayoritariamente redondos (>=70% m10, >=10 vals): {tested}; cuerdas no-m10: {total_nonround}")
if total_nonround:
    W(f"  - de ellas en color raro (<=20% del quipu): {contrast_hits} ({contrast_hits/total_nonround*100:.1f}%); en ultimo 20% del quipu: {end_hits} ({end_hits/total_nonround*100:.1f}%)")

# ================= 6B.2 =================
W("\n## 6B.2 — Top Cords (okr_classification='T' o okr_level<0) y cuerdas intactas no_knots\n")
Tquipus=[q for q,dd in sorted(Q.items()) if dd["T"]]
W(f"- Quipus con top cords (okr_classification='T' o okr_level<0): **{len(Tquipus)}** (total T: {sum(len(Q[q]['T']) for q in Tquipus)})")
W("  *(Nota metodológica corregida: en Open Quipu las Top Cords llevan su propio `okr_group_id` unitario adyacente `recorded_order = min_ord-1` o `max_ord+1` al grupo colgante que resumen, nunca el mismo `okr_group_id`; además 116 Top Cords tienen `okr_level=1, okr_classification='T'`. Ver análisis completo y control nulo en `analisis/19_m6_topcords_arboles_y_constructivo.py` / `H-013`.)*")
W("\n| quipu | #T con val | T=Σgrupo ady.(±0) | T=Σtotal L1(±1) | T=Σcolor(±1) | no-suma |")
W("|---|---|---|---|---|---|")
Tverified=[]
tot_adj_exact=0
for q in Tquipus:
    dd=Q[q]
    pends=[c for c in dd["L1"] if c["cls"] not in ("T","M","K") and (c["grp"] or 0)>0]
    Ts=[t for t in dd["T"] if t["val"] and t["val"]>0]
    if not Ts: continue
    gm=defaultdict(list)
    for c in pends: gm[c["grp"]].append(c)
    grps=[]
    for gid,arr in gm.items():
        if len(arr)<2: continue
        ords=[c["ro"] for c in arr if c["ro"] is not None]
        if not ords: continue
        grps.append((min(ords), max(ords), sum(c["val"] for c in arr if c["val"] is not None)))
    totL1=sum(c["val"] for c in pends if c["val"] is not None)
    colsum=defaultdict(int)
    for c in pends:
        if c["val"]: colsum[colbase(c["col"])]+=c["val"]
    cg=ct=cc=cn=0
    for t in Ts:
        matched=False
        if t["ro"] is not None and any(t["ro"] in (mn-1, mx+1) and t["val"]==gs for mn,mx,gs in grps):
            cg+=1; tot_adj_exact+=1; matched=True
        if totL1>0 and abs(t["val"]-totL1)<=1: ct+=1; matched=True
        if any(abs(t["val"]-s)<=1 for s in colsum.values() if s>0): cc+=1; matched=True
        if not matched: cn+=1
    W(f"| {q} | {len(Ts)} | {cg} | {ct} | {cc} | {cn} |")
    if cg+ct>0: Tverified.append(q)
W(f"\n- Quipus con sumación T adyacente verificada (Locke clásico, T=Σgrupo adyacente exacto o Σtotal): **{len(Tverified)}** ({tot_adj_exact} Top Cords exactas adyacentes; detalle limpio U1 y nulo permutacional en `H-013`) -> {Tverified}")

# no_knots
W("\n### Cuerdas L1 intactas sin nudos (no_knots)\n")
nk_quipus=[]
for q,dd in universe.items():
    L1=dd["L1"]
    nk=[c for c in L1 if c["vs"]=="no_knots"]
    withval=[c for c in L1 if c["val"] is not None]
    if len(nk)>=2 and len(withval)>=5:
        nk_quipus.append(q)
W(f"- Quipus con >=2 no_knots intactas y >=5 con valor: **{len(nk_quipus)}**")
# test borde de grupo
border=0; nk_total=0; wcolor=0; composite=0
obs_border_rate=[]
for q in nk_quipus:
    L1=universe[q]["L1"]; gs=groups_of(L1)
    bordset=set()
    for aa,bb in gs: bordset.add(aa); bordset.add(bb-1)
    nk=[i for i,c in enumerate(L1) if c["vs"]=="no_knots"]
    nk_total+=len(nk)
    border+=sum(1 for i in nk if i in bordset)
    for i in nk:
        cb=L1[i]["col"] or ""
        if colbase(cb)=="W": wcolor+=1
        if (":" in cb) or ("-" in cb): composite+=1
    # tasa esperada de borde
    exp=len(bordset)/len(L1)
    obs=sum(1 for i in nk if i in bordset)/len(nk) if nk else 0
    obs_border_rate.append((obs,exp))
W(f"- no_knots totales: {nk_total}; en borde de grupo: {border} ({border/nk_total*100:.1f}%)")
mean_exp=statistics.mean(e for o,e in obs_border_rate); mean_obs=statistics.mean(o for o,e in obs_border_rate)
W(f"  - tasa media en borde observada={mean_obs*100:.1f}% vs esperada(azar)={mean_exp*100:.1f}%")
W(f"- no_knots en color W: {wcolor} ({wcolor/nk_total*100:.1f}%); compuesto (:/-): {composite} ({composite/nk_total*100:.1f}%)")
# null permutacional del borde
def border_null(L1, k_nk, nperm=500):
    gs=groups_of(L1); bord=set()
    for aa,bb in gs: bord.add(aa); bord.add(bb-1)
    idx=list(range(len(L1))); ge=0
    obs=None
    for _ in range(nperm):
        s=random.sample(idx,k_nk)
        c=sum(1 for i in s if i in bord)
        # acumular distrib
    return bord
# p-valor global agregado por permutacion
agg_obs=border; agg_perm=[]
for _ in range(500):
    tot=0
    for q in nk_quipus:
        L1=universe[q]["L1"]; gs=groups_of(L1); bord=set()
        for aa,bb in gs: bord.add(aa); bord.add(bb-1)
        nk=[c for c in L1 if c["vs"]=="no_knots"]
        s=random.sample(range(len(L1)),len(nk))
        tot+=sum(1 for i in s if i in bord)
    agg_perm.append(tot)
p_border=(sum(1 for x in agg_perm if x>=agg_obs)+1)/501
W(f"  - p-valor permutacional (no_knots en borde): **{p_border:.3f}** (obs={agg_obs}, nulo medio={statistics.mean(agg_perm):.0f})")

# ================= 6B.3 =================
W("\n## 6B.3 — Autopsia de pares duplicados (H-006)\n")
PAIRS=[("QU0048","QU0346"),("QU0048","QU0223"),("QU0346","QU0223"),
       ("QU0187","QU0455"),("QU0094","QU0571"),
       ("QU0288","QU0292"),("QU0290","QU0291"),("QU0118","QU0458")]
def seqvals(q):
    dd=Q.get(q)
    if not dd: return None
    return dd["L1"]
W("Nota: dos medidas — (1) solapamiento multiset de valores exactos >=100 (sin depender de alineacion), "
  "y (2) mejor alineacion por desplazamiento (offset y direccion que maximiza Δ=0).\n")
W("| par | nA | nB | mset≥100 exactos | best offset/dir | L_vent | Δ=0 | Δ=±1 | %mismo color (vent) | R/V inv? | S/Z inv? | Δ const? | subs A/B |")
W("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
def multiset_overlap(la,lb,thr=100):
    ca=Counter(c["val"] for c in la if c["val"] and c["val"]>=thr)
    cb=Counter(c["val"] for c in lb if c["val"] and c["val"]>=thr)
    return sum(min(ca[v],cb[v]) for v in ca)
def best_offset(la,lb):
    """Prueba B directa e invertida, todos los offsets; maximiza # de Δ=0 (valores no nulos)."""
    best=(-1,0,False,None)
    for inv in (False,True):
        seqB=lb[::-1] if inv else lb
        for off in range(-(len(seqB)-1), len(la)):
            d0=0; L=0
            for i in range(len(la)):
                j=i-off
                if 0<=j<len(seqB):
                    x=la[i]["val"]; y=seqB[j]["val"]
                    if x is not None and y is not None:
                        L+=1
                        if x==y: d0+=1
            if d0>best[0]: best=(d0,off,inv,seqB)
    return best
for A,B in PAIRS:
    la=seqvals(A); lb=seqvals(B)
    if not la or not lb:
        W(f"| {A}↔{B} | - | - | (falta en Large) | | | | | | | | | |"); continue
    mset=multiset_overlap(la,lb)
    d0,off,inv,seqB=best_offset(la,lb)
    # ventana alineada
    pairsv=[]
    for i in range(len(la)):
        j=i-off
        if 0<=j<len(seqB): pairsv.append((la[i],seqB[j]))
    valid=[(x,y) for x,y in pairsv if x["val"] is not None and y["val"] is not None]
    L=len(valid)
    d1=sum(1 for x,y in valid if abs(x["val"]-y["val"])==1)
    samecol=sum(1 for x,y in pairsv if colbase(x["col"])==colbase(y["col"]))
    deltas=[x["val"]-y["val"] for x,y in valid]
    dc=Counter(deltas); const=[(k,v) for k,v in dc.items() if k!=0 and v>=3]
    rvA="".join((x["attach"] or "-") for x,y in pairsv); rvB="".join((y["attach"] or "-") for x,y in pairsv)
    szA="".join((x["kdir"] or "-") for x,y in pairsv); szB="".join((y["kdir"] or "-") for x,y in pairsv)
    rv_inv = rvA==rvB.translate(str.maketrans("RV","VR")) and rvA!=rvB
    sz_inv = szA==szB.translate(str.maketrans("SZ","ZS")) and szA!=szB
    subsA=len(Q[A]["L2"]); subsB=len(Q[B]["L2"])
    colpct=f"{samecol/len(pairsv)*100:.0f}%" if pairsv else "-"
    W(f"| {A}↔{B} | {len(la)} | {len(lb)} | {mset} | {off}/{'inv' if inv else 'dir'} | {L} | {d0} | {d1} | "
      f"{colpct} | {rv_inv} | {sz_inv} | {const if const else '-'} | {subsA}/{subsB} |")

report="\n".join(out)
OUT_MD.write_text(report, encoding="utf-8")
print(report)
con.close()
