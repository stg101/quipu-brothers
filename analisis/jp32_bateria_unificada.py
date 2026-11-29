"""Bateria unificada (revisada tras H-016: U = inacabada; el modo amplio es el principal): recalcula los patrones del equipo con un cargador propio y las mismas reglas.

Solo lectura sobre large/quipus.sqlite (y el modelo, para la bateria M). Biblioteca estandar.
Para cada prueba da observado, media y desviacion del nulo, z, p de permutacion y tamano del efecto.
Cuando el nulo simple puede ser demasiado facil se agrega un nulo mas duro (clave "duro").
Uso: python analisis/jp32_bateria_unificada.py [salida.json] [estricto|amplio]
  estricto: descarta fichas con >25% de cuerdas rotas O sin dato de extremo (por defecto)
  amplio:   descarta solo por cuerdas rotas, como el universo U1 del equipo
"""
import json
import math
import random
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parents[1]
con = sqlite3.connect((RAIZ / "recursos/oficiales/data/large/quipus.sqlite").as_uri() + "?mode=ro", uri=True)
SEMILLA = 2026112822
rnd = random.Random(SEMILLA)
ARTEFACTOS = {"QU0568", "QU0420", "QU0377", "QU0136", "QU0386", "QU0376", "QU0112", "QU0113", "QU0434"}
SAL = {}
MODO = sys.argv[2] if len(sys.argv) > 2 else "estricto"
MALAS = ("B", "U", "") if MODO == "estricto" else ("B",)
T0 = time.time()


# ------------------------------------------------------------------ utilidades
def phi_cola(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def nulo_a(obs, nul, **k):
    m = sum(nul) / len(nul)
    sd = math.sqrt(sum((x - m) ** 2 for x in nul) / (len(nul) - 1))
    return dict(obs=round(obs, 4), media=round(m, 4), sd=round(sd, 4), z=round((obs - m) / sd, 2) if sd else None,
                p=round((1 + sum(x >= obs - 1e-12 for x in nul)) / (1 + len(nul)), 8), n_perm=len(nul),
                max_nulo=round(max(nul), 4), razon=round(obs / m, 2) if m else None, **k)


def signos(pos, neg, **k):
    """Prueba de signos exacta por quipu (cada pieza vota una vez)."""
    n = pos + neg
    logp = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - n * math.log(2) for i in range(pos, n + 1)]
    m = max(logp)
    p = math.exp(m) * sum(math.exp(x - m) for x in logp)
    return dict(obs=pos, n=n, media=n / 2, z=round((pos - n / 2) / math.sqrt(n / 4), 2), p=p, tasa=round(pos / n, 3), **k)


def fisher(a, b, c, d):
    n, r, s = a + b + c + d, a + b, a + c
    lc = lambda x, y: math.lgamma(x + 1) - math.lgamma(y + 1) - math.lgamma(x - y + 1)
    return sum(math.exp(lc(r, i) + lc(n - r, s - i) - lc(n, s)) for i in range(a, min(r, s) + 1))


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    x, y = sum((i - ma) ** 2 for i in a), sum((j - mb) ** 2 for j in b)
    return sum((i - ma) * (j - mb) for i, j in zip(a, b)) / math.sqrt(x * y) if x and y else 0.0


def listo(clave, d):
    SAL[clave] = d
    print(f"[{time.time() - T0:6.1f}s] {clave}: {json.dumps(d, ensure_ascii=False)}", flush=True)


# --------------------------------------------------------------------- carga
fis = {}
for t in ("okr", "as1_as9"):
    for cid, te, lo, at in con.execute(f"SELECT CORD_ID, TERMINATION, CORD_LENGTH, ATTACHMENT_TYPE FROM {t}_cord"):
        fis[f"{t}:cord:{cid}"] = (te or "", lo, at or "")
meta = {q: (p or "", m or "", a or "") for q, p, m, a in con.execute("SELECT quipu_id, provenance, museum, alias FROM quipu")}
Q = defaultdict(list)
for r in con.execute("SELECT cord_id, quipu_id, record_index, recorded_order, total_value, color_pattern, value_status, "
                     "okr_level, parent_cord_id, okr_classification, okr_group_id FROM cord ORDER BY quipu_id, record_index, recorded_order, cord_id"):
    te, lo, at = fis.get(r[0], ("", None, ""))
    Q[r[1:3]].append(dict(id=r[0], o=r[3] or 0, v=r[4], col=r[5], st=r[6], lv=r[7], pa=r[8], cl=r[9], g=r[10] or 0, te=te, len=lo, at=at))
nudo = defaultdict(list)
for cid, tc, di, vt, cl in con.execute("SELECT CORD_ID, TYPE_CODE, DIRECTION, knot_value_type, CLUSTER_ID FROM okr_knot"):
    nudo[f"okr:cord:{cid}"].append((tc, di, vt, cl))
clus = defaultdict(list)
for cid, kl, sp in con.execute("SELECT CORD_ID, CLUSTER_ID, START_POS FROM okr_knot_cluster"):
    clus[f"okr:cord:{cid}"].append((kl, sp))


def l1(k):
    return [c for c in Q[k] if c["lv"] == 1 and c["cl"] != "T"]


U = []
for k in sorted(Q):
    L = [c for c in Q[k] if c["lv"] == 1]
    if len(L) < 10 or k[0] in ARTEFACTOS:
        continue
    if sum(c["te"] in MALAS for c in L) / len(L) <= 0.25:
        U.append(k)
SAL["_universo"] = dict(fichas_totales=len(Q), limpias=len(U), modo=MODO)
print(SAL["_universo"])


def grupos(L):
    d = {}
    for c in L:
        if c["g"] > 0:
            d.setdefault(c["g"], []).append(c)
    return list(d.values())


def sierra(k):
    p = meta[k[0]][0].lower()
    return any(s in p for s in ("leymebamba", "chachapoyas", "cóndores", "condores"))


def mezcla(vals):
    """Baraja valores conocidos dejando fijos los huecos."""
    ix = [i for i, v in enumerate(vals) if v is not None]
    w = [vals[i] for i in ix]
    rnd.shuffle(w)
    out = vals[:]
    for i, v in zip(ix, w):
        out[i] = v
    return out


# ============================================================ A. OPERACIONES
# A1 repartir en pares iguales
A1 = []
for k in U:
    L = l1(k)
    vs = [c["v"] for c in L]
    pos = [v for v in vs if v and v > 0]
    den = [i for i in range(len(L) - 1) if L[i]["g"] == L[i + 1]["g"] and L[i]["g"] > 0]
    if len(pos) >= 10 and len(set(pos)) > 1 and den:
        A1.append((vs, den))
f = lambda vs, den: len({vs[i] for i in den if vs[i] is not None and vs[i] >= 10 and vs[i] == vs[i + 1]}) >= 2
_n = [sum(f(mezcla(v), d) for v, d in A1) for _ in range(2000)]
# nulo duro: barajar solo DENTRO de cada grupo (conserva el parecido de escala entre vecinas)
A1g = []
for vs, den in A1:
    corr, ini = [], None
    for i in den:
        if corr and corr[-1][-1] == i:
            corr[-1].append(i + 1)
        else:
            corr.append([i, i + 1])
    A1g.append((vs, den, corr))


def dentro(vs, corr):
    w = vs[:]
    for ix in corr:
        for i, v in zip(ix, mezcla([vs[i] for i in ix])):
            w[i] = v
    return w


_o = sum(f(*x) for x in A1)
listo("A1_pares_iguales", nulo_a(_o, _n, n=len(A1), hist=sorted(Counter(_n).items()),
                                 duro=dict(nombre="barajar solo dentro de cada grupo", **nulo_a(_o, [sum(f(dentro(v, c), d) for v, d, c in A1g) for _ in range(2000)]))))

# A2 sumar: top cords adyacentes; A3 sobre grupos de seis
A2 = []
for k in U:
    tops = [c for c in Q[k] if (c["cl"] == "T" or c["lv"] < 0) and c["v"] and c["v"] > 0]
    gs = [(min(c["o"] for c in g), max(c["o"] for c in g), [c["v"] or 0 for c in g])
          for g in grupos([c for c in l1(k) if c["cl"] not in ("M", "K")]) if len(g) >= 2]
    ps = [(t["v"], ad) for t in tops for ad in [[i for i, (a, b, _) in enumerate(gs) if t["o"] in (a - 1, b + 1)]] if ad]
    if ps:
        A2.append((ps, [g[2] for g in gs]))


def cs(ps, gs):
    s = [sum(g) for g in gs]
    return sum(any(s[i] == v for i in ad) for v, ad in ps)


def sh(gs):
    v = [x for g in gs for x in g]
    rnd.shuffle(v)
    it = iter(v)
    return [[next(it) for _ in g] for g in gs]


_n = [sum(cs(p, sh(g)) for p, g in A2) for _ in range(2000)]


def gira(gs):
    if len(gs) < 2:
        return gs
    r_ = rnd.randrange(1, len(gs))
    return gs[r_:] + gs[:r_]


# nulo duro: grupos reales intactos, pero cada cuerda superior queda junto a OTRO grupo del mismo quipu
_o = sum(cs(*x) for x in A2)
listo("A2_top_suma", nulo_a(_o, _n, n=sum(len(p) for p, _ in A2), fichas=len(A2), hist=sorted(Counter(_n).items()),
                            duro=dict(nombre="mismos grupos, vecino cambiado", **nulo_a(_o, [sum(cs(p, gira(g)) for p, g in A2) for _ in range(2000)]))))
ex = [(ps, gs, [next(i for i in ad if sum(gs[i]) == v) for v, ad in ps if any(sum(gs[i]) == v for i in ad)]) for ps, gs in A2]
ex = [x for x in ex if x[2]]
o6 = sum(len(gs[i]) == 6 for _, gs, m in ex for i in m)
listo("A3_top_en_seis", nulo_a(o6, [sum(len(rnd.choice(gs)) == 6 for _, gs, m in ex for _ in m) for _ in range(5000)],
                               n=sum(len(m) for _, _, m in ex), fichas=len(ex),
                               fichas_con_seis=sum(any(len(gs[i]) == 6 for i in m) for _, gs, m in ex)))

# A4 plantilla de seis posiciones
P6 = {}
for k in U:
    gs = [[c["v"] for c in g] for g in grupos([c for c in l1(k) if c["cl"] not in ("M", "K")]) if len(g) == 6]
    gs = [g for g in gs if None not in g and sum(g) > 0]
    if len(gs) >= 3:
        s = [sum(g[j] for g in gs) for j in range(6)]
        P6[k] = [x / sum(s) for x in s]


def mr(ps):
    return sum(pearson(ps[i], ps[j]) for i in range(len(ps)) for j in range(i)) / (len(ps) * (len(ps) - 1) / 2)


pr = list(P6.values())
uno = {}
for k, v in P6.items():
    uno.setdefault(meta[k[0]][1], v)
uno = list(uno.values())
listo("A4_plantilla_seis", nulo_a(mr(pr), [mr([rnd.sample(p, 6) for p in pr]) for _ in range(2000)], n=len(pr),
                                  duro=dict(nombre="una pieza por museo", n=len(uno), **nulo_a(mr(uno), [mr([rnd.sample(p, 6) for p in uno]) for _ in range(2000)]))))


# A5 copiar: par Lima - Gotemburgo
def serie(q):
    return [c["v"] for c in Q[(q, 1)] if c["lv"] == 1]


def mejor(a, b, m=100):
    pos = defaultdict(list)
    for i, v in enumerate(a):
        if v is not None and v >= m:
            pos[v].append(i)
    return max(Counter(i - j for j, v in enumerate(b) for i in pos.get(v, ())).values(), default=0)


a, b = serie("QU0048"), serie("QU0346")
_n = [mejor(a, mezcla(b)) for _ in range(5000)]
listo("A5_copia_lima_gotemburgo", nulo_a(mejor(a, b), _n, n=len(b), hist=sorted(Counter(_n).items())))
# nulo duro: el mejor par de TODO el corpus cuando no hay copia (pares de museos distintos, barajando)
S = {k[0]: serie(k[0]) for k in U if k[1] == 1}
S = {q: v for q, v in S.items() if sum(x is not None and x >= 100 for x in v) >= 10}
qs = sorted(S)


def maxpar(rot):
    best = 0
    idx = defaultdict(list)
    for q in qs:
        for i, v in enumerate(S[q]):
            if v is not None and v >= 100:
                idx[v].append((q, i))
    for q in qs:
        w = mezcla(S[q]) if rot else S[q]
        ct = Counter((r, i - j) for j, v in enumerate(w) if v is not None and v >= 100 for r, i in idx[v] if r > q)
        if ct:
            best = max(best, max(ct.values()))
    return best


SAL["A5_copia_lima_gotemburgo"]["duro"] = dict(nombre=f"mejor par entre {len(qs)} quipus ({len(qs) * (len(qs) - 1) // 2} pares) al barajar",
                                               **nulo_a(mejor(a, b), [maxpar(True) for _ in range(499)]))
print("   duro:", SAL["A5_copia_lima_gotemburgo"]["duro"])
# A6 copias dentro del mismo sitio (conteos de H-006)
listo("A6_copias_mismo_sitio", dict(obs=6, n=7561, resto=2, n_resto=34924, razon=round((6 / 7561) / (2 / 34924), 2), p=fisher(6, 7555, 2, 34922),
                                    z=round((6 / 7561 - 2 / 34924) / math.sqrt((8 / 42485) * (1 - 8 / 42485) * (1 / 7561 + 1 / 34924)), 2), origen="conteos de H-006"))


# A7 Puruchuco: secciones que suman otro quipu (control positivo: Urton y Brezine 2005)
# Cuerda vacia cuenta como 0; tolerancia de H-012 (+-2 o 1,5%). Columnas con total >= 3.
# Estructura publicada: tres secciones de 16 columnas.
def plegado(det, sup):
    d_, s_ = [v or 0 for v in det], [v or 0 for v in sup]
    best, w, K = 0, 16, 3
    for paso in range(w, w + 10):
        for ini in range(0, len(d_) - (K - 1) * paso - w + 1):
            sm = [d_[ini + j] + d_[ini + j + paso] + d_[ini + j + 2 * paso] for j in range(w)]
            for o_ in range(0, len(s_) - w + 1):
                n_ = 0
                for j in range(w):
                    y = s_[o_ + j]
                    if y >= 3 and abs(sm[j] - y) <= (2 if y < 134 else .015 * y) and sm[j] > 0:
                        n_ += 1
                if n_ > best:
                    best = n_
    return best


d, s_ = serie("QU0292"), serie("QU0291")
listo("A7_puruchuco", nulo_a(plegado(d, s_), [plegado(rnd.sample(d, len(d)), s_) for _ in range(1999)], n=sum(1 for v in s_ if v and v >= 3)))

# A8 Incahuasi: grupos de QU0502 que reaparecen como cuerdas de QU0487
g502 = [[c["v"] or 0 for c in g] for g in grupos(l1(("QU0502", 1))) if len(g) >= 5]
v487 = {v for v in serie("QU0487") if v and v >= 100}
cuenta = lambda gs: sum(any(sum(g) + e in v487 for e in (-2, -1, 0, 1, 2)) for g in gs if sum(g) >= 100)
listo("A8_incahuasi_cadena", nulo_a(cuenta(g502), [cuenta(sh(g502)) for _ in range(2000)], n=len(g502)))
# nulo duro: el mejor par ordenado entre TODOS los quipus de Incahuasi
IN = [k for k in sorted(Q) if "ncahuasi" in meta[k[0]][0]]
ING = {k: [[c["v"] or 0 for c in g] for g in grupos(l1(k)) if len(g) >= 5] for k in IN}
ING = {k: g for k, g in ING.items() if len(g) >= 4}
INV = {k: {x + e for c in Q[k] if c["lv"] == 1 and c["v"] and c["v"] >= 100 for x in [c["v"]] for e in (-2, -1, 0, 1, 2)} for k in IN}


def mejor_in():
    b_ = 0
    for k, gs in ING.items():
        s = [x for x in map(sum, sh(gs)) if x >= 100]
        b_ = max([b_] + [sum(x in INV[j] for x in s) for j in IN if j != k])
    return b_


SAL["A8_incahuasi_cadena"]["duro"] = dict(nombre=f"mejor par entre {len(ING)} x {len(IN) - 1} pares de Incahuasi", **nulo_a(cuenta(g502), [mejor_in() for _ in range(1999)]))
print("   duro:", SAL["A8_incahuasi_cadena"]["duro"])


# A9 deduccion fija
def deduc(vs):
    best = 0
    ds = {v for v in vs if v and v >= 5}
    for dd in ds:
        i = n = 0
        while i < len(vs) - 2:
            t = vs[i:i + 3]
            if None not in t and dd in t and min(t) > 0:
                x, y, z = sorted(t)
                if x == dd and y > dd and x + y == z:
                    n += 1
                    i += 3
                    continue
            i += 1
        best = max(best, n)
    return best


ded = {k: deduc([c["v"] for c in Q[k] if c["lv"] == 1]) for k in Q}
inc = [k for k in Q if "ncahuasi" in meta[k[0]][0] and any(c["lv"] == 1 for c in Q[k])]
tot = [k for k in Q if any(c["lv"] == 1 for c in Q[k])]
A, R = sum(ded[k] >= 4 for k in inc), sum(ded[k] >= 4 for k in tot if k not in set(inc))
listo("A9_deduccion_fija", dict(obs=A, n=len(inc), resto=R, n_resto=len(tot) - len(inc), p=fisher(A, len(inc) - A, R, len(tot) - len(inc) - R),
                                z=round((A / len(inc) - R / (len(tot) - len(inc))) / math.sqrt(((A + R) / len(tot)) * (1 - (A + R) / len(tot)) * (1 / len(inc) + 1 / (len(tot) - len(inc)))), 2)))

# A10 balance QU0131
L = l1(("QU0131", 1))
G = [[c["v"] for c in g] for g in grupos(L)]
col = lambda gs: sum(gs[0][j] == gs[1][j] + gs[2][j] + gs[3][j] for j in range(8)) if len(gs) >= 4 and all(len(x) >= 8 and None not in x[:8] for x in gs[:4]) else 0
listo("A10_balance_QU0131", nulo_a(col(G), [col(sh(G)) for _ in range(100000)], n=8, grupos=[len(x) for x in G]))

# A11 cabecera QU0184
subs = [c for c in Q[("QU0184", 1)] if c["lv"] == 2 and c["v"]]
cab = [c["v"] for c in l1(("QU0184", 1)) if c["col"] == "MB" and c["v"]]
err = lambda v: min(abs(x - v) / x for x in cab)
mb = [c["v"] for c in subs if c["col"] == "MB"]
todos = [c["v"] for c in subs]
from itertools import combinations  # noqa: E402

obs11 = err(sum(mb))
T11 = sum(todos)
fuera = list(combinations(todos, len(todos) - len(mb)))
errs = [err(T11 - sum(x)) for x in fuera]
m_ = sum(errs) / len(errs)
sd_ = math.sqrt(sum((x - m_) ** 2 for x in errs) / (len(errs) - 1))
listo("A11_cabecera_QU0184", dict(obs=round(100 * obs11, 2), media=round(100 * m_, 2), sd=round(100 * sd_, 2), z=round((m_ - obs11) / sd_, 2),
                                  p=round(sum(x <= obs11 + 1e-12 for x in errs) / len(errs), 6), n_perm=len(errs), n=len(mb), suma=sum(mb), unidad="% de error"))

# A12 QU0244: cuerdas R que repiten sumas de grupos V
L = l1(("QU0244", 1))
gV = [g for g in grupos(L) if len(g) >= 2 and all(c["at"] == "V" for c in g)]
vR = [c["v"] for c in L if c["at"] == "R" and c["v"] and c["v"] >= 50]


def vr(vals):
    m = dict(zip([c["id"] for c in L], vals))
    s = {sum(m[c["id"]] or 0 for c in g) for g in gV}
    return sum((m[c["id"]] or 0) in s for c in L if c["at"] == "R" and (m[c["id"]] or 0) >= 50)


base = [c["v"] for c in L]
listo("A12_resumen_QU0244", nulo_a(vr(base), [vr(mezcla(base)) for _ in range(50000)], n=len(vR)))

# A13 arbol QU0333
pad = {c["id"]: c for c in l1(("QU0333", 1))}
hij = defaultdict(list)
for c in Q[("QU0333", 1)]:
    if c["lv"] == 2 and c["pa"] in pad:
        hij[c["pa"]].append(c["v"])
ps = [(pad[p]["v"], sum(v or 0 for v in h)) for p, h in hij.items() if len(h) >= 2 and pad[p]["v"]]
vp = [p for p, _ in ps]
nul = []
for _ in range(1000000):
    rnd.shuffle(vp)
    nul.append(sum(x == s for x, (_, s) in zip(vp, ps)))
listo("A13_arbol_QU0333", nulo_a(sum(p == s for p, s in ps), nul, n=len(ps)))


# A14 perfiles proporcionales repetidos entre grupos (umbral tomado de Titicaca 1567: 0,987)
def gem(barajar):
    n = 0
    for k in U:
        gs = [[c["v"] for c in g] for g in grupos(l1(k))]
        gs = [g for g in gs if len(g) >= 6 and None not in g and len(set(g)) >= 4][:40]
        if barajar:
            gs = [rnd.sample(g, len(g)) for g in gs]
        n += any(len(x) == len(y) and x != y and pearson(x, y) >= 0.987 for i, x in enumerate(gs) for y in gs[:i])
    return n


listo("A14_mismas_proporciones", nulo_a(gem(False), [gem(True) for _ in range(1999)], n=len(U)))


# A15 cuartetos ABAB dentro de grupo
def abab(vs):
    return sum(None not in vs[i:i + 4] and vs[i] == vs[i + 2] and vs[i + 1] == vs[i + 3] and vs[i] != vs[i + 1]
               and max(vs[i], vs[i + 1]) >= 10 and min(vs[i], vs[i + 1]) > 0 for i in range(len(vs) - 3))


GV = [[c["v"] for c in g] for k in U for g in grupos(l1(k)) if len(g) >= 4]
listo("A15_ABAB", nulo_a(sum(map(abab, GV)), [sum(abab(mezcla(g)) for g in GV) for _ in range(1999)], n=len(GV)))


# A16 continuidad entre grupos consecutivos
def lag(s):
    return pearson(s[:-1], s[1:])


SG = [[math.log1p(sum(c["v"] or 0 for c in g)) for g in grupos(l1(k))] for k in U]
SG = [s for s in SG if len(s) >= 8 and len(set(s)) > 3]
pp = []
for s in SG:
    o = lag(s)
    pp.append((1 + sum(lag(rnd.sample(s, len(s))) >= o for _ in range(299))) / 300)
n5 = sum(p <= 0.05 for p in pp)
listo("A16_continuidad", dict(obs=n5, n=len(pp), media=round(.05 * len(pp), 1), z=round((n5 - .05 * len(pp)) / math.sqrt(len(pp) * .05 * .95), 2),
                              p=phi_cola((n5 - .05 * len(pp)) / math.sqrt(len(pp) * .05 * .95)), razon=round(n5 / (.05 * len(pp)), 2)))

# ============================================================ B. CODIGO (color, anclaje, separadores)
LU = {k: l1(k) for k in U}


def wilcoxon(d):
    """Rangos con signo de Wilcoxon, dos colas, con correccion por empates (Escalon 3 de la guia del equipo)."""
    d = sorted((x for x in d if x), key=abs)
    n_, i, w, emp = len(d), 0, 0.0, 0
    while i < n_:
        j = i
        while j < n_ and abs(d[j]) == abs(d[i]):
            j += 1
        w += sum((i + j + 1) / 2 for x in d[i:j] if x > 0)
        emp += (j - i) ** 3 - (j - i)
        i = j
    var = n_ * (n_ + 1) * (2 * n_ + 1) / 24 - emp / 48
    z_ = (w - n_ * (n_ + 1) / 4) / math.sqrt(var) if var else 0
    return dict(wil_z=round(z_, 2), wil_p=math.erfc(abs(z_) / math.sqrt(2)))


TAB, EXTRA = [], {}


def cmh(tablas):
    """Odds Ratio de Mantel-Haenszel, estratificado por quipu (Escalones 4 y 5: control de Simpson)."""
    nu = de = oa = ea = va = 0
    for a_, b_, c_, d_ in tablas:
        n_, r1, c1 = a_ + b_ + c_ + d_, a_ + b_, a_ + c_
        if not (r1 and n_ - r1 and c1 and n_ - c1):
            continue
        nu += a_ * d_ / n_
        de += b_ * c_ / n_
        oa += a_
        ea += r1 * c1 / n_
        va += r1 * (n_ - r1) * c1 * (n_ - c1) / (n_ * n_ * (n_ - 1))
    if not va or not de:
        return {}
    z_ = (oa - ea) / math.sqrt(va)
    return dict(or_mh=round(nu / de, 2), cmh_z=round(z_, 2), cmh_p=math.erfc(abs(z_) / math.sqrt(2)))


def voto(fn):
    pos = neg = 0
    difs = []
    TAB.clear()
    for k in U:
        d_ = fn(LU[k], k)
        if d_ is None or d_ == 0:
            continue
        difs.append(d_)
        pos, neg = pos + (d_ > 0), neg + (d_ < 0)
    EXTRA.clear()
    EXTRA.update(wilcoxon(difs), **cmh(TAB))
    return pos, neg, round(sum(difs) / len(difs), 4) if difs else None


def tasa(x):
    return sum(x) / len(x) if x else None


def dif(a_, b_, m=5):
    if len(a_) < m or len(b_) < m:
        return None
    TAB.append((sum(a_), len(a_) - sum(a_), sum(b_), len(b_) - sum(b_)))
    return tasa(a_) - tasa(b_)


def frontera(L, k):
    b_, i_ = [], []
    for x, y in zip(L, L[1:]):
        if x["col"] and y["col"] and x["g"] > 0 and y["g"] > 0:
            (i_ if x["g"] == y["g"] else b_).append(x["col"] != y["col"])
    return dif(b_, i_, 3)


p, n, m = voto(frontera)
listo("B1_color_cambia_en_borde", signos(p, n, dif=m, **EXTRA))


def pos_en_grupo(L, cond, cual):
    a_, b_ = [], []
    for g in grupos(L):
        if len(g) >= 3:
            for i, c in enumerate(g):
                if c["col"]:
                    h = cond(c["col"])
                    if h is not None:
                        (a_ if i == (0 if cual == 0 else len(g) - 1) else b_).append(h)
    return a_, b_


esW = lambda c: c == "W"
esComp = lambda c: None if c == "W" else (":" in c or "|" in c)
p, n, m = voto(lambda L, k: dif(*pos_en_grupo(L, esW, 0), 4))
x_ = dict(EXTRA)
ps_, ns_, ms_ = voto(lambda L, k: dif(*pos_en_grupo(L, esW, 0), 4) if sierra(k) else None)
listo("B2_blanco_abre", signos(p, n, dif=m, **x_, duro=dict(nombre="solo sierra (Leymebamba)", **signos(ps_, ns_, dif=ms_, **EXTRA))))
p, n, m = voto(lambda L, k: dif(*pos_en_grupo(L, esComp, 1), 4))
x_ = dict(EXTRA)
ps_, ns_, ms_ = voto(lambda L, k: dif(*pos_en_grupo(L, esComp, 1), 4) if sierra(k) else None)
listo("B3_compuesto_cierra", signos(p, n, dif=m, **x_, duro=dict(nombre="solo sierra (Leymebamba)", **signos(ps_, ns_, dif=ms_, **EXTRA))))


def kb(L, k):
    a_ = ["KB" in (c["col"] or "") for c in Q[k] if c["lv"] >= 2 and c["col"]]
    return dif(a_, ["KB" in c["col"] for c in L if c["col"]], 5)


p, n, m = voto(kb)
listo("B4_oscuro_en_subsidiarias", signos(p, n, dif=m, **EXTRA))


def mi(x, y):
    n_ = len(x)
    cx, cy, cxy = Counter(x), Counter(y), Counter(zip(x, y))
    return sum(v / n_ * math.log(v * n_ / (cx[i] * cy[j])) for (i, j), v in cxy.items())


def acopla(pares, N=1999):
    o = sum(len(x) * mi(x, y) for x, y in pares)
    n1 = [sum(len(x) * mi(x, rnd.sample(y, len(y))) for x, y in pares) for _ in range(N)]

    def rota(y):
        r_ = rnd.randrange(1, len(y))
        return y[r_:] + y[:r_]

    n2 = [sum(len(x) * mi(x, rota(y)) for x, y in pares) for _ in range(N)]
    return nulo_a(o, n1, n=len(pares), duro=dict(nombre="desplazamiento circular (respeta los bloques)", **nulo_a(o, n2)))


prv, psz = [], []
for k in U:
    L = [c for c in LU[k] if c["col"] and c["at"] in ("R", "V")]
    if len(L) >= 12 and len({c["at"] for c in L}) == 2 and len({c["col"] for c in L}) > 1:
        prv.append(([c["col"] for c in L], [c["at"] for c in L]))
    z = []
    for c in LU[k]:
        dd = [x[1] for x in nudo.get(c["id"], ()) if x[1] in ("S", "Z") and x[0] == "S"]
        if c["col"] and dd:
            z.append((c["col"], Counter(dd).most_common(1)[0][0]))
    if len(z) >= 12 and len({x[1] for x in z}) == 2 and len({x[0] for x in z}) > 1:
        psz.append(([x[0] for x in z], [x[1] for x in z]))
listo("B5_color_anclaje", acopla(prv))
listo("B6_color_direccion_nudo", acopla(psz))


def sinnudo(LL):
    t = 0
    for fl, bo in LL:
        t += sum(x and y for x, y in zip(fl, bo))
    return t


NN = []
for k in U:
    L = [c for c in LU[k] if c["g"] > 0]
    fl = [c["st"] == "no_knots" and c["te"] not in ("B", "U", "") for c in L]
    bo = [i == 0 or i == len(L) - 1 or L[i - 1]["g"] != L[i]["g"] or L[i + 1]["g"] != L[i]["g"] for i in range(len(L))]
    if sum(fl) >= 2 and len(fl) - sum(fl) >= 5:
        NN.append((fl, bo))


def rot(fl):
    r_ = rnd.randrange(1, len(fl))
    return fl[r_:] + fl[:r_]


o = sinnudo(NN)
listo("B7_vacias_en_borde", nulo_a(o, [sinnudo([(rnd.sample(f_, len(f_)), b_) for f_, b_ in NN]) for _ in range(1999)], n=len(NN),
                                   duro=dict(nombre="desplazamiento circular", **nulo_a(o, [sinnudo([(rot(f_), b_) for f_, b_ in NN]) for _ in range(1999)]))))


def cuota(L, k):
    a_, b_ = [], []
    for g in grupos(L):
        if len({c["col"] for c in g if c["col"]}) >= 2:
            for x, y in zip(g, g[1:]):
                if x["col"] and y["col"] and x["v"] and y["v"]:
                    (a_ if x["col"] == y["col"] else b_).append(x["v"] == y["v"])
    return dif(a_, b_, 3)


p, n, m = voto(cuota)
listo("B8_mismo_color_misma_cuota", signos(p, n, dif=m, **EXTRA))
# B9 sierra vs costa en anclaje mixto, dentro de la serie UR
mix = {}
for k in U:
    ats = [c["at"] for c in LU[k] if c["at"] in ("R", "V")]
    if len(ats) >= 10 and meta[k[0]][2].startswith("UR") and meta[k[0]][0]:
        mix[k] = min(ats.count("R"), ats.count("V")) / len(ats) >= 0.10
s1 = [v for k, v in mix.items() if sierra(k)]
s0 = [v for k, v in mix.items() if not sierra(k)]
if s1 and s0:
    pq = (sum(s1) + sum(s0)) / (len(s1) + len(s0))
    listo("B9_anclaje_sierra_costa", dict(obs=sum(s1), n=len(s1), resto=sum(s0), n_resto=len(s0), p=fisher(sum(s1), len(s1) - sum(s1), sum(s0), len(s0) - sum(s0)),
                                          z=round((tasa(s1) - tasa(s0)) / math.sqrt(pq * (1 - pq) * (1 / len(s1) + 1 / len(s0))), 2),
                                          razon=round(tasa(s1) / tasa(s0), 2) if sum(s0) else None))


# ============================================================ C. FABRICACION
def largo(L, k):
    a_ = [c["len"] for c in L if c["len"] and c["len"] > 0 and c["te"] not in ("B", "U", "") and c["st"] == "no_knots"]
    b_ = [c["len"] for c in L if c["len"] and c["len"] > 0 and c["te"] not in ("B", "U", "") and c["v"]]
    return None if len(a_) < 3 or len(b_) < 3 else sum(a_) / len(a_) - sum(b_) / len(b_)


p, n, m = voto(largo)
listo("C1_anudadas_mas_cortas", signos(p, n, dif_cm=m, **EXTRA))


def grilla(L, k):
    dec, uni = [], []
    for c in L:
        ks, cl = nudo.get(c["id"], []), clus.get(c["id"], [])
        if len(cl) == 1 and cl[0][1] is not None and ks:
            ti = {x[0] for x in ks}
            if ti == {"S"} and c["v"] and 10 <= c["v"] <= 90:
                dec.append(cl[0][1])
            elif ti <= {"L", "E"} and c["v"] and c["v"] <= 9:
                uni.append(cl[0][1])
    return None if len(dec) < 3 or len(uni) < 3 else sum(uni) / len(uni) - sum(dec) / len(dec)


p, n, m = voto(grilla)
listo("C2_altura_decimal", signos(p, n, dif_cm=m, **EXTRA))

# ============================================================ M. EL MODELO DE HUANUCO CONTRA EL CORPUS
import csv  # noqa: E402

with open(RAIZ / "recursos/oficiales/data/modelo-huanuco/cords.csv", encoding="utf-8-sig") as fh:
    MOD = [int(r["total_value"]) for r in csv.DictReader(fh) if r["okr_level"] == "1"]
H6, DEC = (360, 440, 240, 180, 40, 120), (440, 360, 240, 180, 120, 40)


def cos(x, y):
    n_ = math.sqrt(sum(i * i for i in x) * sum(j * j for j in y))
    return sum(i * j for i, j in zip(x, y)) / n_ if n_ else 0


GS = []
for k in sorted(Q):
    s = [None if any(c["v"] is None for c in g) else sum(c["v"] for c in g) for g in grupos(l1(k))]
    if len(s) >= 6:
        GS.append(s)


def hit(s, perf):
    for i in range(len(s) - 5):
        w = s[i:i + 6]
        if None not in w and (cos(w, perf) >= .95 or cos(w[::-1], perf) >= .95):
            return True
    return False


oH, oD = sum(hit(s, H6) for s in GS), sum(hit(s, DEC) for s in GS)
nH, nD = [], []
for _ in range(1999):
    b_ = [mezcla(s) for s in GS]
    nH.append(sum(hit(s, H6) for s in b_))
    nD.append(sum(hit(s, DEC) for s in b_))
vistos, rk = set(), []
for q_ in permutations(H6):
    if q_[::-1] in vistos:
        continue
    vistos.add(q_)
    rk.append(sum(hit(s, q_) for s in GS))
listo("M1_seis_categorias", nulo_a(oH, nH, n=len(GS), duro=dict(nombre="puesto entre los 360 ordenes posibles", puesto=1 + sum(x > oH for x in rk), ordenes=len(rk), mejor=max(rk),
                                                                p=round(sum(x >= oH for x in rk) / len(rk), 4))))
listo("M2_orden_decreciente", nulo_a(oD, nD, n=len(GS), duro=dict(nombre="puesto entre los 360 ordenes posibles", puesto=1 + sum(x > oD for x in rk), ordenes=len(rk),
                                                                  p=round(sum(x >= oD for x in rk) / len(rk), 4))))


def corte(s, tol):
    t, a_ = sum(s), 0
    for x in s[:-1]:
        a_ += x
        if abs(a_ / t - .5) <= tol:
            return True
    return False


CO = [[sum(c["v"] for c in g) for g in grupos(LU[k])] for k in U if all(c["v"] is not None for c in LU[k] if c["g"] > 0)]
CO = [s for s in CO if len(s) >= 4 and sum(s) > 0]
CO9 = []
for k in U:
    L = [c for c in LU[k] if c["g"] > 0]
    if L and sum(c["v"] is not None for c in L) / len(L) >= .9:
        s = [sum(c["v"] or 0 for c in g) for g in grupos(L)]
        if len(s) >= 4 and sum(s) > 0:
            CO9.append(s)
for tol, cl_, X in ((.05, "M3_mitades_5pct", CO), (.02, "M3b_mitades_2pct", CO), (.05, "M3c_mitades_90pct_datos", CO9)):
    listo(cl_, nulo_a(sum(corte(s, tol) for s in X), [sum(corte(rnd.sample(s, len(s)), tol) for s in X) for _ in range(2000)], n=len(X)))
SE = [[c["v"] for c in LU[k]] for k in U]
fin = lambda v: len(v) > 1 and v[-1] is not None and v[-1] == v[-2] and v[-1] >= 10
listo("M4_cierre_en_par", nulo_a(sum(map(fin, SE)), [sum(fin(mezcla(v)) for v in SE) for _ in range(1000)], n=len(SE)))


def ratios(L, vs):
    t = 0
    for i in range(len(L) - 1):
        x, y = vs[i], vs[i + 1]
        if x and y and L[i]["g"] == L[i + 1]["g"] > 0 and min(x, y) >= 10:
            t += max(x, y) / min(x, y) in (2.0, 10.0)
    return t


listo("M5_ratios_2_10", nulo_a(sum(ratios(LU[k], [c["v"] for c in LU[k]]) for k in U),
                               [sum(ratios(LU[k], mezcla([c["v"] for c in LU[k]])) for k in U) for _ in range(1999)], n=len(U)))


# M6 detector de Huanuco: correlacion (log) con las 26 cuerdas, en cualquier ventana y en ambos sentidos
LM = [math.log1p(v) for v in MOD]
nM = len(LM)


def punt(vs, umbral=-1):
    best = -1
    for i in range(len(vs) - nM + 1):
        w = vs[i:i + nM]
        ix = [j for j, v in enumerate(w) if v is not None]
        if len(ix) < 20:
            continue
        x = [math.log1p(w[j]) for j in ix]
        for M_ in (LM, LM[::-1]):
            r_ = pearson(x, [M_[j] for j in ix])
            if r_ > best:
                best = r_
    return best


VK = [k for k in U if len(LU[k]) >= nM]
VE = [[c["v"] for c in LU[k]] for k in VK]
obsM = [punt(v) for v in VE]
top = max(obsM)
nmax = []
for _ in range(500):
    nmax.append(max(punt(mezcla(v)) for v in VE))
nmax.sort()
u95 = nmax[int(.95 * len(nmax))]
listo("M6_detector_huanuco", dict(nulo_a(top, nmax), n=len(VE), umbral95=round(u95, 4), mas_parecidos=sorted(((round(o_, 3), k_[0], meta[k_[0]][0]) for o_, k_ in zip(obsM, VK)), reverse=True)[:5]))


# Control positivo: plantar copias de Huanuco deterioradas dentro de quipus reales y ver si el detector las halla
def planta(ruido, falta, escala=True):
    host = rnd.choice([v for v in VE if len(v) >= nM + 4])[:]
    i = rnd.randrange(0, len(host) - nM + 1)
    f_ = math.exp(rnd.uniform(math.log(.1), math.log(4))) if escala else 1
    c_ = [max(0, round(v * f_ * math.exp(rnd.gauss(0, math.log1p(ruido))))) for v in MOD]
    for j in range(nM):
        host[i + j] = None if rnd.random() < falta else c_[j]
    return host


pot = []
for ruido in (0, .05, .10, .20, .30, .40, .60, .80):
    for falta in (0, .10, .20):
        N_ = 300
        ok = sum(punt(planta(ruido, falta)) > u95 for _ in range(N_))
        pot.append(dict(ruido=ruido, falta=falta, deteccion=round(ok / N_, 3)))
listo("M7_control_positivo", dict(umbral=round(u95, 4), copias_por_celda=300, potencia=pot))

# M8 valores identicos en orden (copia literal, aunque sea parcial)
obsI = max(mejor(MOD, v, 40) for v in VE)
nulI = [max(mejor(MOD, mezcla(v), 40) for v in VE) for _ in range(500)]
listo("M8_copia_literal", nulo_a(obsI, nulI, n=len(VE)))
pr_ = Counter(p for p, _, _ in meta.values())
listo("M9_procedencia", dict(quipus=len(meta), sin_dato=pr_[""], huanuco=sum("uánuco" in p.lower() or "uanuco" in p.lower() for p, _, _ in meta.values()),
                             sierra=sum(any(s in p.lower() for s in ("leymebamba", "chachapoyas", "cuzco", "cusco")) for p, _, _ in meta.values())))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if out:
    out.write_text(json.dumps(SAL, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"listo en {time.time() - T0:.0f}s")
