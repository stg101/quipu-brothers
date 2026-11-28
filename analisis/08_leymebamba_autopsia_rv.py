#!/usr/bin/env python3
"""Ronda 4 - Worker Claude (SOLO LECTURA).
Autopsia del archivo LC1-257 de Leymebamba (Laguna de los Condores):
trio atado QU0241-QU0242-QU0244 + QU0231, panorama QU0240/QU0243.
Todo sale impreso desde SQLite. No escribe en el repo.
"""
import sqlite3
from collections import defaultdict, Counter

import os
from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
LRG = str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite")
conL = sqlite3.connect(f"file:{LRG}?mode=ro", uri=True); curL = conL.cursor()

def cid_int(t): return int(t.split(":")[-1])

_oc={}
def okrcord(q):
    if q in _oc: return _oc[q]
    m={}
    for r in curL.execute("SELECT CORD_ID,TWIST,ATTACHMENT_TYPE,TERMINATION,CORD_LENGTH FROM okr_cord WHERE quipu_id=?",(q,)):
        m[r[0]]=dict(twist=r[1],attach=r[2],term=r[3],length=r[4])
    _oc[q]=m; return m
_kd={}
def knotdir(q):
    if q in _kd: return _kd[q]
    d=defaultdict(Counter)
    for ci,dr in curL.execute("SELECT CORD_ID,DIRECTION FROM okr_knot WHERE quipu_id=?",(q,)):
        if dr: d[ci][dr]+=1
    _kd[q]=d; return d

def load_all(q,rec=1):
    """Todas las cuerdas (todos los niveles) con atributos."""
    rows=curL.execute(
        "SELECT cord_id,recorded_order,total_value,color_pattern,okr_group_id,"
        "group_spacing_cm,okr_level,parent_cord_id FROM cord WHERE quipu_id=? AND record_index=? "
        "ORDER BY okr_level, recorded_order, cord_id",(q,rec)).fetchall()
    oc=okrcord(q); kd=knotdir(q)
    out=[]
    for cid,ro,val,col,grp,sp,lvl,par in rows:
        ci=cid_int(cid); kc=kd.get(ci,Counter())
        ocr=oc.get(ci,{})
        out.append(dict(cid=cid,ci=ci,ro=ro,val=val,col=col,grp=grp,sp=sp,lvl=lvl,par=par,
            kdir=(kc.most_common(1)[0][0] if kc else None),
            twist=ocr.get("twist"),attach=ocr.get("attach"),term=ocr.get("term"),length=ocr.get("length")))
    return out

def groups_of(L1):
    gs=[];cg=None;st=0
    for i,c in enumerate(L1):
        g=c["grp"] if c["grp"] else None
        if g!=cg:
            if cg is not None: gs.append((st,i))
            cg=g;st=i
    if cg is not None: gs.append((st,len(L1)))
    return gs

def runs(seq):
    """Compacta ['R','R','V'] -> [('R',2),('V',1)]."""
    out=[]
    for x in seq:
        if out and out[-1][0]==x: out[-1][1]+=1
        else: out.append([x,1])
    return [(a,b) for a,b in out]

out=[];W=out.append
W("# Ronda 4 - Autopsia del archivo LC1-257 de Leymebamba (Laguna de los Condores)\n")
W("Procedencia: Leymebamba/Chachapoyas (Sierra Norte). Lote CMA-628/LC1-257, investigadores UR011-UR015 (Urton/Brezine).\n")

def ficha(q, title):
    W(f"\n## {title} ({q})\n")
    allc=load_all(q)
    L1=[c for c in allc if c["lvl"]==1]
    L2=[c for c in allc if c["lvl"]==2]
    L3=[c for c in allc if c["lvl"]>=3]
    vals=[c["val"] for c in L1]
    tot=sum(v for v in vals if v is not None)
    gs=groups_of(L1)
    W(f"- L1={len(L1)}  L2={len(L2)}  L3+={len(L3)}  suma_L1=**{tot}**  grupos_OKR={len(gs)}")
    # R/V y S/Z
    rv=[(c["attach"] or "-") for c in L1]
    sz=[(c["kdir"] or "-") for c in L1]
    W(f"- ATTACH(R/V) L1: {''.join(rv)}")
    W(f"- KNOT(S/Z)  L1: {''.join(sz)}")
    W(f"- runs R/V: {runs(rv)}")
    W(f"- runs S/Z: {runs(sz)}")
    # gaps fisicos destacados
    gaps=[(i+1,c['sp']) for i,c in enumerate(L1) if c['sp'] and c['sp']>=3]
    W(f"- gaps fisicos >=3cm (antes de #): {gaps}")
    # desglose por grupo
    W("\n| grupo | #cuerdas | rango | suma | colores | R/V | S/Z |")
    W("|---|---|---|---|---|---|---|")
    for gi,(a,b) in enumerate(gs,1):
        s=sum(v for v in vals[a:b] if v is not None)
        cols=Counter(c["col"] for c in L1[a:b])
        rvg="".join(rv[a:b]); szg="".join(sz[a:b])
        colstr=",".join(f"{k}×{v}" for k,v in cols.most_common(4))
        W(f"| G{gi} | {b-a} | #{a+1}-#{b} | {s} | {colstr} | {rvg} | {szg} |")
    # subsidiarias: suman al padre?
    childmap=defaultdict(list)
    for c in L2+L3:
        childmap[c["par"]].append(c)
    cid2=  {c["cid"]:c for c in allc}
    match=0; checked=0; examples=[]
    for c in L1:
        kids=childmap.get(c["cid"],[])
        if kids:
            checked+=1
            sk=sum(k["val"] for k in kids if k["val"])
            if c["val"] and sk==c["val"]: match+=1; examples.append((c["val"],[k["val"] for k in kids],"=="))
            elif c["val"] and abs(sk-(c["val"] or 0))<=2: examples.append((c["val"],[k["val"] for k in kids],"≈"))
    W(f"\n- Cuerdas L1 con hijos L2: {checked}; con Σhijos == valor padre exacto: **{match}**")
    if examples[:6]:
        W(f"- ejemplos (padre : hijos): " + "; ".join(f"{p}:{k}{s}" for p,k,s in examples[:6]))
    # subsidiarias pequenas de ajuste
    small=sum(1 for c in L2 if c["val"] and c["val"]<=5)
    W(f"- subsidiarias L2 con valor <=5 (ajuste/pequenas): {small} de {len(L2)}")
    # valores crudos
    W(f"- valores L1: {vals}")
    return dict(q=q,L1=L1,L2=L2,L3=L3,tot=tot,gs=gs,rv=rv,sz=sz)

d241=ficha("QU0241","LC1-257C — QU0241 (atado; suma≈2000)")
d242=ficha("QU0242","LC1-257D — QU0242 (atado; nudo que une el trio)")
d244=ficha("QU0244","LC1-257F — QU0244 (atado; triparticion)")
d231=ficha("QU0231","LC1-257B — QU0231 (grupo de 3 unidos)")

# panorama 240/243
W("\n## Panorama QU0240 (257A) y QU0243 (257E)\n")
for q in ("QU0240","QU0243"):
    allc=load_all(q); L1=[c for c in allc if c["lvl"]==1]
    tot=sum(c["val"] for c in L1 if c["val"])
    gs=groups_of(L1)
    rv="".join((c["attach"] or "-") for c in L1)
    W(f"- {q}: L1={len(L1)} suma={tot} grupos={len(gs)} R/V={rv}")

# comparacion con Huanuco
W("\n## Comparacion con Modelo Huanuco (QU1001)\n")
W("- QU1001: 26 L1, bloque estatal (6) + 6 categorias locales (15) + cola 500,500; "
  "biparticion S/Z en nudos; subsidiarias de ajuste +10/+20; total ~4000 (mult de 1000).")
W("- LC1-257: ver tabla resumen abajo.")
W("\n| quipu | L1 | suma | grupos | R/V runs | S/Z runs | subs suman a padre? |")
W("|---|---|---|---|---|---|---|")
for d in (d241,d242,d244,d231):
    rvr=runs(d["rv"]); szr=runs(d["sz"])
    W(f"| {d['q']} | {len(d['L1'])} | {d['tot']} | {len(d['gs'])} | {rvr} | {szr} | (ver seccion) |")

report="\n".join(out)
with open(str(OUT_DIR / "08_leymebamba_autopsia_rv.md"),"w") as f: f.write(report)
print(report)
conL.close()
