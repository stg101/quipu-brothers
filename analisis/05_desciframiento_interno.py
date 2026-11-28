#!/usr/bin/env python3
"""Ronda 3 - Worker Claude (SOLO LECTURA).
4A: desciframiento interno de QU0552 (fisico + aritmetica x3 + attachment/twist).
4B: comparacion de los 6 quipus con biparticion limpia S<->Z (+ barrido min>=4).
4C: autopsia contable de QU0184 (cabeceras 14430 W / 23500 MB) y QU0442.
Cada suma/razon se imprime. No escribe nada en el repo.
"""
import sqlite3
from collections import defaultdict, Counter, OrderedDict

import os
from pathlib import Path
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
MED = str(REPO_ROOT / "recursos/oficiales/data/medium/quipus.sqlite")
LRG = str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite")
conL = sqlite3.connect(f"file:{LRG}?mode=ro", uri=True); curL = conL.cursor()

def cid_int(cid_text):
    return int(cid_text.split(":")[-1])

# ---- carga de una ficha enriquecida ----
_okrcord = {}  # (quipu)->{CORD_ID: row}
def okrcord_map(q):
    if q in _okrcord: return _okrcord[q]
    m = {}
    for r in curL.execute(
        "SELECT CORD_ID, TWIST, ATTACHMENT_TYPE, TERMINATION, CORD_LENGTH, THICKNESS, FIBER "
        "FROM okr_cord WHERE quipu_id=?", (q,)):
        m[r[0]] = dict(twist=r[1], attach=r[2], term=r[3], length=r[4], thick=r[5], fiber=r[6])
    _okrcord[q] = m; return m

_knotdir = {}
def knotdir_map(q):
    if q in _knotdir: return _knotdir[q]
    d = defaultdict(Counter)
    for cidi, direction in curL.execute(
        "SELECT CORD_ID, DIRECTION FROM okr_knot WHERE quipu_id=?", (q,)):
        if direction: d[cidi][direction] += 1
    _knotdir[q] = d; return d

def load_cords(q, rec=1, level=1):
    rows = curL.execute(
        "SELECT cord_id, recorded_order, total_value, color_pattern, okr_group_id, "
        "group_spacing_cm, okr_level, parent_cord_id, okr_classification "
        "FROM cord WHERE quipu_id=? AND record_index=? AND okr_level=? "
        "ORDER BY recorded_order, cord_id", (q, rec, level)).fetchall()
    oc = okrcord_map(q); kd = knotdir_map(q)
    out = []
    for cid, ro, val, col, grp, sp, lvl, par, cls in rows:
        ci = cid_int(cid)
        kc = kd.get(ci, Counter())
        dom = kc.most_common(1)[0][0] if kc else None
        ocr = oc.get(ci, {})
        out.append(dict(cid=cid, ci=ci, ro=ro, val=val, col=col, grp=grp, sp=sp,
                        lvl=lvl, par=par, cls=cls, kdir=dom, kdir_counts=dict(kc),
                        twist=ocr.get("twist"), attach=ocr.get("attach"),
                        term=ocr.get("term"), length=ocr.get("length")))
    return out

def groups_of(cords):
    gs=[]; cur_g=None; start=0
    for i,c in enumerate(cords):
        g=c["grp"] if c["grp"] else None
        if g!=cur_g:
            if cur_g is not None: gs.append((start,i))
            cur_g=g; start=i
    if cur_g is not None: gs.append((start,len(cords)))
    return gs

def sz_transitions(cords):
    """Secuencia de direccion de nudos por cuerda (solo cuerdas con nudos), transiciones."""
    seq=[(i,c["kdir"]) for i,c in enumerate(cords) if c["kdir"] in ("S","Z")]
    labels=[x[1] for x in seq]
    trans=sum(1 for a,b in zip(labels,labels[1:]) if a!=b)
    # tamanos de los 2 lados si trans==1
    sides=None
    if trans==1:
        for k in range(1,len(labels)):
            if labels[k]!=labels[k-1]:
                sides=(k, len(labels)-k, labels[0], labels[k]); break
    return labels, trans, sides, seq

out=[]; W=out.append
def hr(t): W(f"\n## {t}\n")

W("# Ronda 3 - Desciframiento interno QU0552 / QU0184 / biparticion S<->Z\n")

# =====================================================================
# 4A - QU0552
# =====================================================================
hr("4A — Desciframiento interno de QU0552 (PE037, Huacho)")
Q="QU0552"
L1=load_cords(Q,1,1); L2=load_cords(Q,1,2)
W("### Tabla fisica/aritmetica de las 26 cuerdas L1\n")
W("| # | val | color | grupo | sp(cm) | knot_dir | twist | attach | term | largo |")
W("|---|---|---|---|---|---|---|---|---|---|")
for i,c in enumerate(L1,1):
    W(f"| {i} | {c['val']} | {c['col']} | {c['grp']} | {c['sp']} | {c['kdir']} "
      f"| {c['twist']} | {c['attach']} | {c['term']} | {c['length']} |")
W("\n### Subsidiarias L2\n")
W("| val | color | twist | attach | parent |")
W("|---|---|---|---|---|")
for c in L2:
    W(f"| {c['val']} | {c['col']} | {c['twist']} | {c['attach']} | {c['par']} |")

vals=[c["val"] for c in L1]
tot=sum(v for v in vals if v is not None)
subs_sum=sum(c["val"] for c in L2 if c["val"])
W(f"\n- Suma L1 observada = **{tot}**; suma subsidiarias = **{subs_sum}**; total+subs = **{tot+subs_sum}**")
# reconstruido #25=500 (obs 300) -> +200 ; subs reconstr 350 (obs 260? usar dato)
val25=vals[24]
tot_rec = tot + (500 - val25 if val25 is not None else 0)
W(f"- #25 observado = {val25}; reconstruido a 500 -> suma L1 reconstruida = **{tot_rec}**")

# a) hipotesis x3
hr3=[ (v*3 if v is not None else None) for v in vals]
gs=groups_of(L1)
W("\n### (a) Hipotesis tripartita (x3)\n")
W(f"- Total x3 (obs) = **{tot*3}**  | Total x3 (recon #25=500) = **{tot_rec*3}**")
for target in (28000,30000,10000,27000,9000):
    W(f"  - dist a {target}: obs {tot*3-target:+d} / recon {tot_rec*3-target:+d}")
W("\n- Sumas por grupo OKR (obs y x3):\n")
W("| grupo | cuerdas | suma | suma x3 |")
W("|---|---|---|---|")
for gi,(a,b) in enumerate(gs,1):
    s=sum(v for v in vals[a:b] if v is not None)
    W(f"| G{gi} | #{a+1}-#{b} | {s} | {s*3} |")

# b) secciones S vs Z + razones adyacentes
labels,trans,sides,seq=sz_transitions(L1)
W("\n### (b) Seccion S vs Z y estructura\n")
W(f"- Secuencia knot_dir L1: {''.join(l for l in labels)}")
W(f"- transiciones S<->Z = **{trans}**; lados = {sides}")
if sides:
    k=sides[0]
    # posiciones reales de corte en indice de cord con nudos
    idx_cut=seq[k][0]
    sS=sum(v for v in vals[:idx_cut] if v is not None)
    sZ=sum(v for v in vals[idx_cut:] if v is not None)
    W(f"- corte en cuerda indice {idx_cut+1}; suma lado1={sS} ({sS/tot*100:.1f}%) vs lado2={sZ} ({sZ/tot*100:.1f}%)")
# gap fisico
gaps=[(i,c["sp"]) for i,c in enumerate(L1) if c["sp"] and c["sp"]>=3]
W(f"- gaps fisicos >=3cm: {[(i+1,s) for i,s in gaps]}")
# razones adyacentes limpias
W("- razones adyacentes (a/b) notables:")
rz=[]
for i in range(len(vals)-1):
    a,b=vals[i],vals[i+1]
    if a and b:
        r=a/b
        for name,tgt in (("2:1",2),("1:2",0.5),("1:1",1),("10:1",10)):
            if abs(r-tgt)<=tgt*0.05:
                rz.append(f"#{i+1}/#{i+2}={a}/{b}≈{name}")
W("  " + "; ".join(rz))

# c) attachment/twist en frontera S->Z
W("\n### (c) ATTACHMENT / TWIST en la frontera S->Z\n")
twists="".join((c["twist"] or "-") for c in L1)
attaches="".join((c["attach"] or "-") for c in L1)
W(f"- TWIST  por cuerda L1: {twists}")
W(f"- ATTACH por cuerda L1: {attaches}")
W(f"- distinct twists={set(c['twist'] for c in L1)}; distinct attach={set(c['attach'] for c in L1)}")

# =====================================================================
# 4B - biparticion S<->Z
# =====================================================================
hr("4B — Quipus con biparticion limpia S<->Z")
SIX=["QU0552","QU0032","QU0452","QU0094","QU0039","QU0062"]
W("| quipu | nL1 conNudos | seq | trans | ladoS | ladoZ | sumaS | sumaZ | %S | corte: grupo? gap? color? twist? attach? |")
W("|---|---|---|---|---|---|---|---|---|---|")
def analyze_sz(q):
    L=load_cords(q,1,1)
    labels,trans,sides,seq=sz_transitions(L)
    row=dict(q=q,n=len(labels),seq="".join(labels),trans=trans,sides=sides,L=L,seq_idx=seq)
    return row
for q in SIX:
    r=analyze_sz(q); L=r["L"]
    if r["sides"]:
        k=r["sides"][0]; idx=r["seq_idx"][k][0]
        vals_=[c["val"] for c in L]
        sS=sum(v for v in vals_[:idx] if v); sZ=sum(v for v in vals_[idx:] if v)
        tt=sS+sZ
        # coincidencias en el corte
        cL,cR=L[idx-1],L[idx]
        chg_grp = cL["grp"]!=cR["grp"]
        chg_col = cL["col"]!=cR["col"]
        chg_tw  = cL["twist"]!=cR["twist"]
        chg_at  = cL["attach"]!=cR["attach"]
        gap = cR["sp"] and cR["sp"]>=3
        marks=f"grp={chg_grp} gap={gap}({cR['sp']}) col={chg_col} twist={chg_tw} attach={chg_at}"
        W(f"| {q} | {r['n']} | {r['seq']} | {r['trans']} | {r['sides'][0]} | {r['sides'][1]} "
          f"| {sS} | {sZ} | {sS/tt*100:.1f}% | {marks} |")
    else:
        W(f"| {q} | {r['n']} | {r['seq']} | {r['trans']} | - | - | - | - | - | (sin corte unico) |")

# barrido: todos los quipus con trans==1 y min>=4 por lado
W("\n### Barrido completo: trans==1 con >=4 cuerdas por lado\n")
allq=[row[0] for row in curL.execute("SELECT DISTINCT quipu_id FROM cord WHERE okr_level=1")]
hits=[]
for q in allq:
    L=load_cords(q,1,1)
    labels,trans,sides,seq=sz_transitions(L)
    if trans==1 and sides and min(sides[0],sides[1])>=4:
        hits.append((q,sides[0],sides[1]))
W(f"- quipus con trans==1 y min>=4 por lado: **{len(hits)}** -> {hits}")
W(f"  (con min>=5 son los 6 conocidos; este barrido verifica si bajar a 4 agrega alguno)")

# =====================================================================
# 4C - QU0184 y QU0442
# =====================================================================
hr("4C — Autopsia contable de QU0184 (Pachacamac) y QU0442 (Ica)")
Q="QU0184"
L1=load_cords(Q,1,1); L2=load_cords(Q,1,2)
W(f"### QU0184 — {len(L1)} L1, {len(L2)} subsidiarias\n")
h1=L1[0]; h2=L1[1]
W(f"- cabecera #1 = {h1['val']} ({h1['col']}) ; #2 = {h2['val']} ({h2['col']})")
# L1 W excluyendo #1,#2
def colbase(c): return (c or "").split(":")[0].split("-")[0].split("%")[0].strip()
L1_W=[c for c in L1[2:] if colbase(c["col"])=="W"]
L1_W_all=[c for c in L1 if colbase(c["col"])=="W"]
sumW=sum(c["val"] for c in L1_W if c["val"])
sumW_all=sum(c["val"] for c in L1_W_all if c["val"])
W(f"- suma L1 color W (sin #1,#2) = **{sumW}** vs #1={h1['val']} -> dif {sumW-(h1['val'] or 0):+d} "
  f"({sumW/h1['val']*100:.1f}%)" if h1['val'] else "")
# subsidiarias MB
L2_MB=[c for c in L2 if colbase(c["col"])=="MB"]
sumMB=sum(c["val"] for c in L2_MB if c["val"])
W(f"- #subsidiarias MB = {len(L2_MB)}; suma = **{sumMB}** vs #2={h2['val']} -> dif {sumMB-(h2['val'] or 0):+d} "
  f"({sumMB/h2['val']*100:.1f}%)" if h2['val'] else "")
allsubs=sum(c["val"] for c in L2 if c["val"])
W(f"- suma TODAS las subsidiarias ({len(L2)}) = {allsubs}")
# desglose subsidiarias por color
bycol=defaultdict(lambda:[0,0])
for c in L2:
    if c["val"]: bycol[colbase(c["col"])][0]+=c["val"]; bycol[colbase(c["col"])][1]+=1
W(f"- subsidiarias por color: " + ", ".join(f"{k}:{v[0]}(n={v[1]})" for k,v in sorted(bycol.items(),key=lambda x:-x[1][0])))

Q="QU0442"
L1=load_cords(Q,1,1)
vals=[c["val"] for c in L1 if c["val"] is not None]
W(f"\n### QU0442 — {len(L1)} L1\n")
head=vals[0]+vals[1]
tail=[v for v in vals if v==50]
mid=sum(v for v in vals[2:] if v not in (50,) )  # excluye cierre 50s aprox
W(f"- cabecera {vals[0]}+{vals[1]} = **{head}**")
W(f"- #cuerdas de 50 al cierre = {len(tail)} -> suma {sum(tail)}")
cnt=Counter(vals)
W(f"- conteo de valores: {dict(cnt)}")
W(f"- suma total = {sum(vals)}; suma de los '60' = {60*cnt[60]}; suma de los '100' = {100*cnt[100]}")

report="\n".join(out)
with open(str(OUT_DIR / "05_desciframiento_interno.md"),"w") as f: f.write(report)
print(report)
conL.close()
