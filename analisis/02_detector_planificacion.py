#!/usr/bin/env python3
"""Ronda 2 - Worker Claude (SOLO LECTURA).
3A: detector de 'aritmetica de planificacion/reparto' con p-valor exacto por ficha.
3B: ranking transparente/aditivo del Top 15 del genero planificacion.
3C: auditoria arqueologica enriquecida desde large/quipus.sqlite del Top 8-10.
No escribe nada en el repo.
"""
import os, sqlite3, math, random
from pathlib import Path
from collections import defaultdict, OrderedDict

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
MED = str(REPO_ROOT / "recursos/oficiales/data/medium/quipus.sqlite")
LRG = str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite")
random.seed(7)

con = sqlite3.connect(f"file:{MED}?mode=ro", uri=True)
cur = con.cursor()

# ---------- carga nivel 1 ----------
rows = cur.execute(
    "SELECT quipu_id, record_index, cord_id, total_value, color_pattern, "
    "okr_group_id, group_spacing_cm, okr_classification "
    "FROM cord WHERE okr_level=1 ORDER BY quipu_id, record_index, recorded_order, cord_id"
).fetchall()
fichas = OrderedDict()
for q, rec, cid, val, col, grp, sp, cls in rows:
    fichas.setdefault((q, rec), []).append(
        dict(cid=cid, val=val, col=col, grp=grp, sp=sp, cls=cls))

# subsidiarias nivel 2 con padre y valor
subs_l2 = defaultdict(list)  # (q,rec) -> list of (parent_cid, val)
for q, rec, pcid, val in cur.execute(
        "SELECT quipu_id, record_index, parent_cord_id, total_value FROM cord WHERE okr_level=2"):
    subs_l2[(q, rec)].append((pcid, val))

meta = {}
for q, alias, museum, prov in cur.execute("SELECT quipu_id, alias, museum, provenance FROM quipu"):
    meta[q] = dict(alias=alias, museum=museum, prov=prov)

# ---------- tasa base del corpus ----------
all_vals = [c["val"] for cs in fichas.values() for c in cs if c["val"] is not None]
big = [v for v in all_vals if v >= 10]
def is_round10(v): return v % 10 == 0
def is_tercio(v):  return (v % 100) in (33, 34, 66, 67)
def is_quota(v):   return is_round10(v) or is_tercio(v)
p0_r10 = sum(1 for v in big if is_round10(v)) / len(big)
p0_terc = sum(1 for v in big if is_tercio(v)) / len(big)
p0_quota = sum(1 for v in big if is_quota(v)) / len(big)

# ---------- binomial upper tail P(X>=k | n,p) ----------
def binom_sf(k, n, p):
    if k <= 0: return 1.0
    if k > n:  return 0.0
    # exacto con logs para estabilidad
    tot = 0.0
    logp = math.log(p) if p > 0 else -1e9
    logq = math.log(1-p) if p < 1 else -1e9
    # sumar cola superior; usar complemento si k pequeno
    def logpmf(i):
        return (math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)) + i*logp + (n-i)*logq
    for i in range(k, n+1):
        tot += math.exp(logpmf(i))
    return min(1.0, tot)

# ---------- utilidades ----------
def okr_groups(cords):
    groups = []; cur_g = None; start = 0
    for i, c in enumerate(cords):
        g = c["grp"] if (c["grp"] is not None and c["grp"] > 0) else None
        if g != cur_g:
            if cur_g is not None: groups.append((start, i))
            cur_g = g; start = i
    if cur_g is not None: groups.append((start, len(cords)))
    return groups

def near_mult(s, bases=(100,200,400,500,1000), tol=2):
    for b in bases:
        if s >= b*0.5 and abs(s - round(s/b)*b) <= tol and round(s/b) >= 1:
            return b
    return None

# ===================================================================
# 3A por ficha
# ===================================================================
def analyze(key, cords):
    vals_raw = [c["val"] for c in cords]
    vals = [v for v in vals_raw if v is not None and v > 0]
    n_pos = len(vals)
    if n_pos < 12:
        return None
    distinct = len(set(vals))
    # --- a) cuotas decimales/tercios ---
    bigv = [v for v in vals if v >= 10]
    m = len(bigv)
    k_quota = sum(1 for v in bigv if is_quota(v))
    k_terc = sum(1 for v in bigv if is_tercio(v))
    frac_quota = k_quota/m if m else 0.0
    pval = binom_sf(k_quota, m, p0_quota) if m else 1.0
    # --- b) pares/corridas simetricas y razones limpias ---
    adj = 0; adj_hits = 0
    for a, b in zip(vals_raw, vals_raw[1:]):
        if a is None or b is None or a <= 0 or b <= 0: continue
        adj += 1
        eq = (abs(a-b) <= 1 and min(a,b) >= 20)
        r = max(a,b)/min(a,b)
        ratio = (abs(r-2) <= 0.1) or (abs(r-10) <= 0.5 and max(a,b) >= 100)
        if eq or ratio: adj_hits += 1
    frac_sym = adj_hits/adj if adj else 0.0
    # nulo permutacional para b
    def sym_frac(seq):
        h = c = 0
        for a, b in zip(seq, seq[1:]):
            if a<=0 or b<=0: continue
            c += 1
            eq = (abs(a-b)<=1 and min(a,b)>=20); r=max(a,b)/min(a,b)
            ratio=(abs(r-2)<=0.1) or (abs(r-10)<=0.5 and max(a,b)>=100)
            if eq or ratio: h+=1
        return h/c if c else 0
    null_sym = []
    base = vals[:]
    for _ in range(200):
        random.shuffle(base); null_sym.append(sym_frac(base))
    null_sym_mean = sum(null_sym)/len(null_sym)
    sym_excess = frac_sym - null_sym_mean
    # --- c) sumas redondas de grupos ---
    gs = okr_groups(cords)
    round_groups = 0; group_sums = []
    for a, b in gs:
        s = sum(v for v in vals_raw[a:b] if v is not None)
        group_sums.append(s)
        if near_mult(s): round_groups += 1
    # --- d) biparticion fisica por espaciado anomalo ---
    sps = [c["sp"] for c in cords if c["sp"] is not None]
    phys = None
    if sps:
        internal = sps[1:-1] if len(sps) > 2 else sps  # excluye primero y ultimo (remanente)
        med = sorted(internal)[len(internal)//2] if internal else 0
        thr = max(2.0, 2*med)
        total = sum(vals)
        best = None
        for i in range(1, len(cords)-1):  # no en el ultimo (remanente del cordon)
            sp = cords[i]["sp"]
            if sp is None or sp < thr or sp <= 0: continue
            sA = sum(v for v in vals_raw[:i] if v is not None)
            sB = total - sA
            if total<=0: continue
            fA = sA/total
            if 0.35 <= fA <= 0.65:
                # lado con 4-6 grupos o 4-6 bloques de color no alternantes
                def color_blocks(seg):
                    cols=[c["col"] for c in seg]; blk=1
                    for j in range(1,len(cols)):
                        if cols[j]!=cols[j-1]: blk+=1
                    # alternante si casi todos cambian
                    chg=sum(1 for j in range(1,len(cols)) if cols[j]!=cols[j-1])
                    altern = len(cols)>3 and chg >= len(cols)-2
                    return blk, altern
                gA=len(okr_groups(cords[:i])); gB=len(okr_groups(cords[i:]))
                cbA,altA=color_blocks(cords[:i]); cbB,altB=color_blocks(cords[i:])
                local_ok = ((4<=gA<=6 and not altA) or (4<=cbA<=6 and not altA)
                            or (4<=gB<=6 and not altB) or (4<=cbB<=6 and not altB))
                cand=dict(i=i, sp=sp, thr=round(thr,2), fA=round(fA,3), gA=gA, gB=gB,
                          cbA=cbA, cbB=cbB, local_ok=local_ok)
                if best is None or abs(fA-0.5)<abs(best["fA"]-0.5):
                    best=cand
        phys=best
    # --- e) subsidiarias de ajuste ---
    # mapear cords por cid para padres
    cid2val = {c["cid"]: c["val"] for c in cords}
    subs = subs_l2.get(key, [])
    adj_subs = 0
    for pcid, sval in subs:
        pv = cid2val.get(pcid)
        if sval is not None and sval > 0 and pv and pv > 0 and sval <= 0.5*pv:
            adj_subs += 1
    n_subs = len(subs)
    return dict(key=key, n_pos=n_pos, distinct=distinct,
                m=m, k_quota=k_quota, k_terc=k_terc, frac_quota=frac_quota, pval=pval,
                frac_sym=frac_sym, sym_excess=sym_excess,
                round_groups=round_groups, n_groups=len(gs), group_sums=group_sums,
                phys=phys, n_subs=n_subs, adj_subs=adj_subs,
                total=sum(vals))

results = {}
for key, cords in fichas.items():
    r = analyze(key, cords)
    if r: results[key] = r

# ===================================================================
# 3B score aditivo transparente
# ===================================================================
def score(r):
    comp = {}
    # a) cuotas: -log10(p) capado a 8, solo si frac alta
    comp["cuotas"] = min(8.0, -math.log10(r["pval"]+1e-12)) if r["frac_quota"] >= 0.6 else 0.0
    # b) simetria sobre azar (x10, capado 4)
    comp["simetria"] = max(0.0, min(4.0, r["sym_excess"]*10))
    # c) grupos redondos (0.8 c/u, cap 4)
    comp["grupos_redondos"] = min(4.0, r["round_groups"]*0.8)
    # d) biparticion fisica con lado local (3 si valida, 1 si gap pero sin lado local)
    if r["phys"]:
        comp["fisica"] = 3.0 if r["phys"]["local_ok"] else 1.0
    else:
        comp["fisica"] = 0.0
    # e) subsidiarias de ajuste (1.5 si hay)
    comp["subsidiarias"] = 1.5 if r["adj_subs"] >= 1 else 0.0
    # compatibilidad de escala (cuerdas ~26)
    comp["escala26"] = max(0.0, 2.0 - abs(r["n_pos"]-26)*0.08)
    s = sum(comp.values())
    # PENALIZACION anti-tally plano: poca diversidad de valores
    if r["distinct"] <= 2:
        s *= 0.15
    elif r["distinct"] <= 4:
        s *= 0.55
    return s, comp

for r in results.values():
    r["score"], r["comp"] = score(r)

ranked = sorted(results.values(), key=lambda r: r["score"], reverse=True)

# candidatos de interes a incluir si aparecen
INTERES = ["QU0190","QU0191","QU0389","QU0465","QU0544","QU0550","QU0524","QU0184",
           "QU0150","QU0552","QU0386","QU0442","QU0568","QU0112","QU0449","QU0450",
           "QU0269","QU0113","QU0168","QU0180"]

# ===================================================================
# 3C auditoria en LARGE
# ===================================================================
conL = sqlite3.connect(f"file:{LRG}?mode=ro", uri=True)
curL = conL.cursor()
def enrich(q):
    row = curL.execute(
        "SELECT PROVENANCE, REGION, NICKNAME, MUSEUM_NAME, CONDITIONOFKHIPU, COMPLETE, "
        "EARLIEST_AGE, LATEST_AGE, INVESTIGATOR_NUM, NOTES, OKR_NUM "
        "FROM okr_khipu_main WHERE quipu_id=? LIMIT 1", (q,)).fetchone()
    pc = curL.execute("SELECT PCORD_LENGTH, FIBER, NOTES, plainnotes FROM okr_primary_cord WHERE quipu_id=? LIMIT 1",(q,)).fetchone()
    reg = None
    sr = curL.execute("SELECT okr_id FROM source_record WHERE quipu_id=? LIMIT 1",(q,)).fetchone()
    if sr:
        reg = curL.execute("SELECT other_names, collection_location, country, comments FROM okr_registry WHERE okr_id=? LIMIT 1",(sr[0],)).fetchone()
    return row, pc, reg

# Top 8-10 solidos (del ranking) + forzar QU0552
top_keys = []
for r in ranked:
    if r["key"][0] not in [k[0] for k in top_keys]:
        top_keys.append(r["key"])
    if len(top_keys) >= 10: break
if ("QU0552",1) not in top_keys and ("QU0552",1) in results:
    top_keys.append(("QU0552",1))

# ===================================================================
# REPORTE
# ===================================================================
out=[]; W=out.append
W("# Ronda 2 - Detector de genero PLANIFICACION ESTATAL (aritmetica + fisica + categorias)\n")
W(f"Fichas Medium con >=12 cuerdas positivas evaluadas: **{len(results)}**.\n")
W("## Tasa base del corpus (valores >= 10 en todo Medium)\n")
W(f"- N valores >=10: {len(big)}")
W(f"- multiplos de 10: **{p0_r10*100:.1f}%**")
W(f"- tercios exactos (v%100 in 33,34,66,67): **{p0_terc*100:.2f}%**")
W(f"- cuota (mult.10 O tercio): **{p0_quota*100:.1f}%** -> tasa base para el p-valor binomial.\n")

W("## 3A/3B - Top 15 del genero planificacion (score aditivo transparente)\n")
W("Componentes del score: cuotas(-log10 p, si frac>=60%), simetria(exceso vs azar x10), "
  "grupos_redondos(0.8 c/u), fisica(3 si gap+lado local / 1 si solo gap), subsidiarias(1.5), "
  "escala26(~2-|n-26|·0.08). Penalizacion ×0.15 si <=2 valores distintos, ×0.55 si <=4.\n")
W("| # | quipu | rec | n | distintos | frac_cuota | p-valor | sim_exc | grupos_red | fisica(fA) | subs_aj | score |")
W("|---|---|---|---|---|---|---|---|---|---|---|---|")
for i, r in enumerate(ranked[:15], 1):
    q, rec = r["key"]
    ph = f"{r['phys']['fA']*100:.0f}%{'+L' if r['phys']['local_ok'] else ''}" if r["phys"] else "-"
    W(f"| {i} | {q} | {rec} | {r['n_pos']} | {r['distinct']} | {r['frac_quota']*100:.0f}% | "
      f"{r['pval']:.1e} | {r['sym_excess']*100:+.0f}pp | {r['round_groups']}/{r['n_groups']} | "
      f"{ph} | {r['adj_subs']}/{r['n_subs']} | {r['score']:.2f} |")

W("\n### Candidatos de interes (Codex/3A) y su posicion\n")
W("| quipu | en_top15 | score | n | frac_cuota | p-valor | nota |")
W("|---|---|---|---|---|---|---|")
rank_pos = {r["key"][0]: i+1 for i, r in enumerate(ranked)}
for q in INTERES:
    key=(q,1)
    if key in results:
        r=results[key]; pos=rank_pos.get(q,"?")
        flat = "tally plano" if r["distinct"]<=4 else ""
        W(f"| {q} | #{pos} | {r['score']:.2f} | {r['n_pos']} | {r['frac_quota']*100:.0f}% | {r['pval']:.1e} | {flat} |")
    else:
        W(f"| {q} | - | - | - | - | - | <12 cuerdas pos o no en medium |")

W("\n## 3C - Auditoria arqueologica enriquecida (large/quipus.sqlite)\n")
for key in top_keys:
    q, rec = key
    r = results.get(key)
    row, pc, reg = enrich(q)
    W(f"### {q} rec{rec} — score {r['score']:.2f}")
    if row:
        prov,region,nick,mus,cond,comp,ea,la,inv,notes,okrn = row
        W(f"- OKR={okrn} nick={nick!r} investigador={inv}")
        W(f"- procedencia={prov!r} region={region!r}")
        W(f"- museo={mus!r}")
        W(f"- condicion={cond!r} completo={comp} edad={ea}..{la}")
        if notes: W(f"- NOTAS: {str(notes)[:300]}")
    if pc and pc[0]:
        W(f"- cordon primario: largo={pc[0]} fibra={pc[1]}")
    if reg and reg[3]:
        W(f"- registro: {str(reg[3])[:200]}")
    cords = fichas[key]
    vstr=", ".join(str(c["val"]) for c in cords)
    cstr=", ".join(str(c["col"]) for c in cords)
    sstr=", ".join(str(c["sp"]) for c in cords)
    W(f"- valores: [{vstr}]")
    W(f"- colores: [{cstr}]")
    W(f"- espaciado: [{sstr}]")
    W(f"- aritmetica: cuota {r['frac_quota']*100:.0f}% (p={r['pval']:.1e}), tercios={r['k_terc']}, "
      f"grupos_redondos={r['round_groups']}/{r['n_groups']}, subs_ajuste={r['adj_subs']}/{r['n_subs']}, distintos={r['distinct']}")
    if r["phys"]:
        W(f"- biparticion fisica: gap={r['phys']['sp']}cm (thr {r['phys']['thr']}) en pos {r['phys']['i']} -> "
          f"fA={r['phys']['fA']*100:.1f}% | grupos A/B={r['phys']['gA']}/{r['phys']['gB']} | lado_local={r['phys']['local_ok']}")
    W("")

report="\n".join(out)
with open(str(OUT_DIR / "02_detector_planificacion.md"),"w") as f: f.write(report)
print(report[:6000])
print("\n... [reporte completo en /tmp/quipu-analisis/02_detector_planificacion.md] ...")
con.close(); conL.close()
