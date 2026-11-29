"""Correlacion etnohistorica: comprobaciones detras de la cadena de 2 minutos.

Solo lectura sobre medium/quipus.sqlite. Biblioteca estandar, sin dependencias.
Imprime resultados; no escribe archivos. Uso: python analisis/jp30_correlacion_etnohistorica.py

A  Cuerdas no redondas que son tercios (terminan en 33, 34, 66 o 67), por ficha.
B  Control "mirar en otra parte": el mejor conjunto espejo {a, b, 100-a, 100-b} de cada ficha.
C  Tres cuerdas contiguas que reparten un total redondo entre tres (p. ej. 666+667+667).
D  Procedencia Huacho / Huaura.
E  Titicaca 1567 (Julien 1988, tabla 3) y pares de grupos con proporciones igual de parecidas.
F  Prediccion que NO se cumplio: partes irregulares con total redondo.
G  Top cords que suman un grupo, comparando contra todos los grupos de la ficha.

Limites: A se formulo despues de ver QU0552 (H-003), por eso B controla la eleccion de
terminaciones; C no es significativo para QU0552 al barajar el orden. Nada de esto prueba
que QU0552 perteneciera a un personaje o a un documento concreto.
"""
import math
import random
import sqlite3
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DB = Path(__file__).resolve().parents[1] / "recursos/oficiales/data/medium/quipus.sqlite"
con = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
rnd = random.Random(20261128)
TERCIOS = {33, 34, 66, 67}

prov = {q: p or "" for q, p in con.execute("SELECT quipu_id, provenance FROM quipu")}
fichas = defaultdict(list)
for q, r, v, g in con.execute(
    "SELECT quipu_id, record_index, total_value, okr_group_id FROM cord WHERE okr_level = 1 "
    "ORDER BY quipu_id, record_index, recorded_order"
):
    fichas[(q, r)].append((v, g))


def grupos(L):
    d = defaultdict(list)
    for v, g in L:
        if g and g > 0:
            d[g].append(v)
    return list(d.values())


def barajar(gs):
    vals = [v for g in gs for v in g]
    rnd.shuffle(vals)
    it = iter(vals)
    return [[next(it) for _ in g] for g in gs]


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    x, y = sum((i - ma) ** 2 for i in a), sum((j - mb) ** 2 for j in b)
    return sum((i - ma) * (j - mb) for i, j in zip(a, b)) / math.sqrt(x * y) if x and y else 0


print("A. No redondas (>=33) que son tercios; fichas con >=8 no redondas")
A = []
for k, L in fichas.items():
    nr = [v for v, _ in L if v and v >= 33 and v % 10]
    if len(nr) >= 8:
        A.append((sum(v % 100 in TERCIOS for v in nr), len(nr), k[0]))
A.sort(key=lambda r: -r[0] / r[1])
resto = [r for r in A if r[2] != "QU0552"]
print(f"   fichas: {len(A)} | resto del corpus: {sum(r[0] for r in resto)}/{sum(r[1] for r in resto)}"
      f" = {sum(r[0] for r in resto) / sum(r[1] for r in resto):.3f}")
for t, n, q in A[:6]:
    print(f"   {q}: {t}/{n} = {t / n:.2f}  {prov[q]}")


def mejor_espejo(nr):
    ct = Counter(v % 100 for v in nr)
    return max((sum(ct[i] for i in {a, b, 100 - a, 100 - b}), a, b)
               for a in range(1, 50) for b in range(a, 50) if a % 10 or b % 10)


print("B. Mejor conjunto espejo, sea cual sea (fichas con >=10 no redondas y >=6 distintas)")
B = []
for k, L in fichas.items():
    nr = [v for v, _ in L if v and v >= 33 and v % 10]
    if len(nr) >= 10 and len(set(nr)) >= 6:
        m, a, b = mejor_espejo(nr)
        B.append((m / len(nr), k[0], sorted({a, b, 100 - a, 100 - b}), len(nr)))
B.sort(reverse=True)
print(f"   fichas: {len(B)}")
for r in B[:4]:
    print("  ", r)


def triples(vs):
    return [(i + 1, t) for i in range(len(vs) - 2)
            for t in [vs[i:i + 3]]
            if None not in t and min(t) >= 33 and max(t) - min(t) == 1 and sum(t) % 100 == 0 and sum(t) % 3]


print("C. Tres contiguas que reparten un total redondo entre tres")
for k, L in fichas.items():
    vs = [v for v, _ in L]
    obs = triples(vs)
    if obs:
        ge = 0
        for _ in range(5000):
            w = vs[:]
            rnd.shuffle(w)
            ge += len(triples(w)) >= len(obs)
        print(f"   {k[0]} ({prov[k[0]]}): {obs} | p al barajar el orden = {(ge + 1) / 5001:.4f}")

print("D. Huacho / Huaura:", sorted(q for q, p in prov.items() if "uacho" in p or "uaura" in p))

print("E. Titicaca 1567")
mineros = [41, 41, 39, 38, 46, 48, 57, 53, 42, 33, 35, 27]
ropa = [83, 83, 77, 76, 93, 92, 114, 106, 85, 66, 71, 54]
censo = [1233, 1384, 1221, 1207, 1470, 1438, 1804, 1663, 1341, 1039, 1112, 866]
umbral = 0.987
print(f"   sumas {sum(mineros)}, {sum(ropa)} | redondas: {sum(v % 10 == 0 for v in mineros + ropa)}/24"
      f" | r(mineros, ropa) = {pearson(mineros, ropa):.4f} | r(mineros, censo) = {pearson(mineros, censo):.4f}")


def gemelos(mezclar):
    f = Counter()
    for k, L in fichas.items():
        gs = [g for g in grupos(L) if len(g) >= 6 and None not in g and len(set(g)) >= 4]
        if mezclar:
            gs = [rnd.sample(g, len(g)) for g in gs]
        for a, b in combinations(gs[:40], 2):
            if len(a) == len(b) and a != b and pearson(a, b) >= umbral:
                f[k] += 1
    return f


obs = gemelos(False)
nulo = [len(gemelos(True)) for _ in range(199)]
print(f"   fichas con grupos (>=6 cuerdas) de proporciones r >= {umbral}: {len(obs)}"
      f" | al barajar dentro del grupo: media {sum(nulo) / len(nulo):.1f}, max {max(nulo)}")


def redondos(gg):
    t = a = 0
    for g in gg:
        if len(g) >= 3 and None not in g and sum(g) >= 50 and 2 * sum(v % 10 != 0 for v in g) >= len(g):
            t += 1
            a += sum(g) % 100 == 0
    return t, a


print("F. Partes irregulares con total multiplo de 100 (prediccion que NO se cumple)")
todos = [grupos(L) for L in fichas.values()]
t, a = map(sum, zip(*map(redondos, todos)))
nul = []
for _ in range(300):
    T, X = map(sum, zip(*(redondos(barajar(g)) for g in todos)))
    nul.append(X / T)
print(f"   {a}/{t} = {a / t:.3f} | nulo {sum(nul) / len(nul):.3f} | p = {(1 + sum(x >= a / t for x in nul)) / 301:.3f}")

print("G. Top cords (okr_level < 0 o clasificacion T, valor > 0) iguales a la suma de algun grupo")
tops = defaultdict(list)
for q, r, v in con.execute("SELECT quipu_id, record_index, total_value FROM cord "
                           "WHERE (okr_level < 0 OR okr_classification = 'T') AND total_value > 0"):
    tops[(q, r)].append(v)
ex, tam, con6, conalg = 0, Counter(), set(), set()
for k, ts in tops.items():
    gs = [g for g in grupos(fichas.get(k, [])) if len(g) >= 2]
    for v in ts:
        m = [len(g) for g in gs if sum(x or 0 for x in g) == v]
        if m:
            ex += 1
            conalg.add(k)
            tam[6 if 6 in m else m[0]] += 1
            if 6 in m:
                con6.add(k)
print(f"   exactas {ex}/{sum(map(len, tops.values()))} en {len(conalg)} fichas | por tamano {dict(tam)}"
      f" | fichas con m=6: {len(con6)}")
