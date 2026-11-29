"""¿Y si la lista de 1549 esta equivocada en parte? Busca varias VERSIONES de la lista en el corpus.

Mismo detector que analisis/jp32 (correlacion de log-valores en cualquier tramo, en ambos sentidos, umbral
del 95 % del maximo por barajas), aplicado a versiones distintas de la lista. Para cada una se plantan
copias danadas (control positivo) y se mide cuantas se recuperan.
Las cifras son del documento (Ortiz de Zuñiga 1967, pp. 305-307), no del archivo del modelo.
Solo lectura. Biblioteca estandar. Uso: python analisis/jp34_variantes_de_la_lista.py
"""
import json
import random
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
fuente = (RAIZ / "analisis/jp32_bateria_unificada.py").read_text(encoding="utf-8")
argv, sys.argv = sys.argv, ["32", "", "estricto"]
exec(compile(fuente.split("# ============================================================ A. OPERACIONES")[0].replace("__file__", repr(str(RAIZ / "analisis/jp32_bateria_unificada.py"))), "carga22", "exec"))
sys.argv = argv
rnd = random.Random(2026112824)

# (servicio, hogares, situacion en los testimonios de 1562)
# c = el servicio lo repite al menos un testigo; d = algun testigo lo niega o contradice; s = nadie mas lo menciona
DOC = [("oro", 120, "c"), ("plata", 60, "c"), ("muros", 400, "d"), ("siembra Cuzco", 400, "d"), ("yanaconas", 150, "c"), ("cuerpo de Topa Inca", 150, "s"), ("armas", 10, "s"),
       ("chachapoyas", 200, "s"), ("Quito", 200, "s"), ("cuerpo de Huayna Capac", 20, "s"), ("plumas", 120, "c"), ("miel", 60, "d"), ("cumbi", 400, "c"), ("tintes", 40, "s"),
       ("ovejas", 240, "c"), ("maiz", 40, "c"), ("aji", 40, "c"), ("sal", 60, "c"), ("coca", 60, "c"), ("venados", 40, "c"), ("suelas", 40, "c"), ("carpinteros", 40, "c"),
       ("olleros", 40, "c"), ("tambo", 68, "c"), ("cargas", 80, "c"), ("indias del Inca", 40, "c"), ("guerra y hamacas", 500, "c"), ("siembra local", 500, "c")]
v = lambda f: [x[1] for x in DOC if f(x)]
VERS = {
    "el documento tal cual (28)": v(lambda x: True),
    "sin oro ni plata, que eran otra pregunta (26)": v(lambda x: x[0] not in ("oro", "plata")),
    "sin el 10 y el 20, agregados despues (26)": v(lambda x: x[1] not in (10, 20)),
    "sin lo que algun testigo niega (25)": v(lambda x: x[2] != "d"),
    "solo lo que otro testigo confirma (19)": v(lambda x: x[2] == "c"),
    "solo la parte local, desde plumas (18)": [x[1] for x in DOC[10:]],
    "solo la parte del Cuzco y guardias (8)": [x[1] for x in DOC[2:10]],
}
SER = [[c["v"] for c in l1(k)] for k in U]


def punt(vs, M, minimo):
    n, best = len(M), -1
    R = M[::-1]
    for i in range(len(vs) - n + 1):
        w = vs[i:i + n]
        ix = [j for j, x in enumerate(w) if x is not None]
        if len(ix) < minimo:
            continue
        x = [math.log1p(w[j]) for j in ix]
        for m in (M, R):
            r = pearson(x, [m[j] for j in ix])
            best = max(best, r)
    return best


sal = []
for nombre, lista in VERS.items():
    M = [math.log1p(x) for x in lista]
    n, mi = len(M), max(6, int(.77 * len(M)))
    S = [(k, s) for k, s in zip(U, SER) if len(s) >= n]
    obs = [(punt(s, M, mi), k[0]) for k, s in S]
    top = max(obs)
    nul = sorted(max(punt(mezcla(s), M, mi) for _, s in S) for _ in range(200))
    u95 = nul[int(.95 * len(nul))]
    anf = [s for _, s in S if len(s) >= n + 4]
    ok = 0
    for _ in range(200):
        h = rnd.choice(anf)[:]
        i = rnd.randrange(len(h) - n + 1)
        esc, ruido = math.exp(rnd.uniform(math.log(.1), math.log(4))), rnd.choice((0, .2, .4))
        for j, x in enumerate(lista):
            h[i + j] = None if rnd.random() < .10 else max(0, round(x * esc * math.exp(rnd.gauss(0, math.log1p(ruido)))))
        ok += punt(h, M, mi) > u95
    d = dict(version=nombre, cuerdas=n, quipus=len(S), mejor=round(top[0], 3), quipu=top[1], umbral=round(u95, 3), p=round((1 + sum(x >= top[0] for x in nul)) / (1 + len(nul)), 3), recupera=round(ok / 200, 2))
    sal.append(d)
    print(d, flush=True)
(RAIZ / "analisis/resultados/34_variantes.json").write_text(json.dumps(sal, ensure_ascii=False, indent=1), encoding="utf-8")
