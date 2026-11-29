"""Datos de la pagina historia/: tres pruebas, la misma pregunta: "y si barajamos?".

Solo lectura sobre large/quipus.sqlite. Biblioteca estandar. Imprime un JSON con el valor
observado y el histograma de las barajas (no exporta cuerdas del corpus).
Uso: python analisis/jp31_datos_pagina_historia.py

REPARTIR  Fichas con pares vecinos iguales, dentro de un grupo, en >=2 valores distintos >=10.
          Nulo: barajar los valores conocidos dentro de la ficha. Reproduccion independiente de H-010.
SUMAR     Top cords que igualan exactamente la suma de su grupo adyacente (universo U1 de H-013).
          Nulo: barajar los valores colgantes dentro de la ficha.
COPIAR    QU0048 (Lima) y QU0346 (Gotemburgo): valores identicos >=100 en la misma posicion relativa,
          eligiendo el MEJOR de todos los desplazamientos. Nulo: barajar QU0346 y volver a elegir el mejor.
CONTROL   Seis grupos consecutivos parecidos (coseno >= 0,95) al perfil H6 del modelo, frente al mismo
          perfil en orden simplemente decreciente: hallazgo que NO respalda al modelo (idea de H-001).
"""
import importlib.util
import json
import math
import random
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("s19", RAIZ / "analisis/19_m6_topcords_arboles_y_constructivo.py")
s19 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s19)
con = sqlite3.connect((RAIZ / "recursos/oficiales/data/large/quipus.sqlite").as_uri() + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
_, fichas, _, u1, _ = s19.load_corpus(con)
rnd = random.Random(2026112821)
N = 2000


def resumen(obs, nulo, **extra):
    return dict(observado=obs, media=round(sum(nulo) / len(nulo), 2), maximo=max(nulo), barajas=len(nulo),
                iguales_o_mas=sum(x >= obs for x in nulo),
                p=round((1 + sum(x >= obs for x in nulo)) / (1 + len(nulo)), 4),
                histograma=sorted(Counter(nulo).items()), **extra)


# ---------------------------------------------------------------- REPARTIR
universo = []
for k, cs in fichas.items():
    L1 = [c for c in cs if c["okr_level"] == 1]
    malas = sum(1 for c in L1 if c["term"] == "B" or not c["term"])
    if len(L1) < 12 or k.split("#")[0] in s19.H002_ARTIFACTS or malas / len(L1) > 0.25:
        continue
    L1.sort(key=lambda c: (c["recorded_order"] or 0, c["cord_id"]))
    vs = [c["total_value"] for c in L1]
    pos = [v for v in vs if v and v > 0]
    if len(pos) < 10 or len(set(pos)) < 2:
        continue
    g = [c["okr_group_id"] or 0 for c in L1]
    dentro = [i for i in range(len(vs) - 1) if g[i] == g[i + 1] and g[i] > 0]
    if dentro:
        universo.append((k, vs, dentro))


def dos_escalas(vs, dentro):
    return len({vs[i] for i in dentro if vs[i] is not None and vs[i] >= 10 and vs[i] == vs[i + 1]}) >= 2


obs = sum(dos_escalas(v, d) for _, v, d in universo)
nulo = []
for _ in range(N):
    t = 0
    for _, vs, d in universo:
        idx = [i for i, v in enumerate(vs) if v is not None]
        val = [vs[i] for i in idx]
        rnd.shuffle(val)
        w = vs[:]
        for i, v in zip(idx, val):
            w[i] = v
        t += dos_escalas(w, d)
    nulo.append(t)
repartir = resumen(obs, nulo, fichas=len(universo))

# ------------------------------------------------------------------- SUMAR
datos = []
for k in sorted(u1):
    cs = fichas[k]
    tops = [c for c in cs if (c["okr_classification"] == "T" or c["okr_level"] < 0)
            and c["total_value"] and c["total_value"] > 0]
    gm = defaultdict(list)
    for c in cs:
        if c["okr_level"] == 1 and c["okr_classification"] not in ("T", "M", "K") and (c["okr_group_id"] or 0) > 0:
            gm[c["okr_group_id"]].append(c)
    grs = []
    for arr in gm.values():
        o = [c["recorded_order"] for c in arr if c["recorded_order"] is not None]
        if len(arr) >= 2 and o:
            grs.append((min(o), max(o), [c["total_value"] or 0 for c in arr]))
    pares = []
    for t in tops:
        ady = [i for i, (a, b, _) in enumerate(grs) if t["recorded_order"] in (a - 1, b + 1)]
        if ady:
            pares.append((t["total_value"], ady))
    if pares:
        datos.append((k, pares, [x[2] for x in grs]))


def sumas(pares, grupos):
    s = [sum(g) for g in grupos]
    return sum(any(s[i] == v for i in ady) for v, ady in pares)


obs = sum(sumas(p, g) for _, p, g in datos)
seis = sum(any(sum(g[i]) == v and len(g[i]) == 6 for i in ady) for _, p, g in datos for v, ady in p)
nulo = []
for _ in range(N):
    t = 0
    for _, p, g in datos:
        val = [v for x in g for v in x]
        rnd.shuffle(val)
        it = iter(val)
        t += sumas(p, [[next(it) for _ in x] for x in g])
    nulo.append(t)
sumar = resumen(obs, nulo, top_cords=sum(len(p) for _, p, _ in datos), fichas=len(datos), sobre_grupos_de_seis=seis)


# ------------------------------------------------------------------ COPIAR
def serie(q):
    cs = [c for c in fichas[q + "#1"] if c["okr_level"] == 1]
    cs.sort(key=lambda c: c["recorded_order"])
    return [c["total_value"] for c in cs]


def mejor(a, b):
    pos = defaultdict(list)
    for i, v in enumerate(a):
        if v is not None and v >= 100:
            pos[v].append(i)
    cnt = Counter(i - j for j, v in enumerate(b) for i in pos.get(v, ()))
    return max(cnt.values(), default=0)


a, b = serie("QU0048"), serie("QU0346")
conocidas = [j for j, v in enumerate(b) if v is not None]
nulo = []
for _ in range(N):
    val = [b[j] for j in conocidas]
    rnd.shuffle(val)
    w = b[:]
    for j, v in zip(conocidas, val):
        w[j] = v
    nulo.append(mejor(a, w))
copiar = resumen(mejor(a, b), nulo, cuerdas=[len(a), len(b)])

# ----------------------------------------------------------------- CONTROL
H6 = [360, 440, 240, 180, 40, 120]
DEC = sorted(H6, reverse=True)


def cos(x, y):
    n = math.sqrt(sum(i * i for i in x) * sum(j * j for j in y))
    return sum(i * j for i, j in zip(x, y)) / n if n else 0


def cuenta(perfil):
    t = 0
    for cs in fichas.values():
        orden, suma, ok = [], defaultdict(int), {}
        for c in sorted((c for c in cs if c["okr_level"] == 1), key=lambda c: c["recorded_order"] or 0):
            g = c["okr_group_id"] or 0
            if g > 0:
                if g not in ok:
                    ok[g] = True
                    orden.append(g)
                ok[g] = ok[g] and c["total_value"] is not None
                suma[g] += c["total_value"] or 0
        S = [suma[g] if ok[g] else None for g in orden]
        hit = False
        for i in range(len(S) - 5):
            w = S[i:i + 6]
            if None not in w and (cos(w, perfil) >= 0.95 or cos(w[::-1], perfil) >= 0.95):
                hit = True
        t += hit
    return t


control = dict(modelo=cuenta(H6), decreciente=cuenta(DEC))
print(json.dumps(dict(repartir=repartir, sumar=sumar, copiar=copiar, control=control), ensure_ascii=False))
