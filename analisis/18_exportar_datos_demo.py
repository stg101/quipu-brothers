#!/usr/bin/env python3
"""
Exportador reproducible de datos derivados para la Demo Interactiva (demo/).

Cumple estrictamente la seccion 8 de BASES.md:
- Modo solo lectura (?mode=ro) sobre medium/quipus.sqlite, large/quipus.sqlite
  y modelo-huanuco/cords.csv.
- NO redistribuye las tablas crudas del corpus (52 706 cuerdas): exporta
  unicamente metricas estadisticas derivadas, agregados de los hallazgos
  H-001..H-012 y 10 especimenes de caso de estudio para el visualizador
  interactivo (QU1001, Top 5 y 4 casos contables verificados).

Salida:
- demo/data/quipu_demo_bundle.json
- demo/data/quipu_demo_bundle.js (window.QUIPU_DEMO_DATA para apertura directa file://)
"""

from __future__ import annotations

import csv
import json
import math
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parent.parent
MED_DB = REPO_ROOT / "recursos/oficiales/data/medium/quipus.sqlite"
LRG_DB = REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite"
HUANUCO_CSV = REPO_ROOT / "recursos/oficiales/data/modelo-huanuco/cords.csv"
DEMO_DATA_DIR = REPO_ROOT / "demo/data"

ARTIFACTS_H002 = {
    "QU0568": ("rotura", "62%–90% cuerdas rotas (TERMINATION='B'); se perdieron los nudos inferiores de unidades."),
    "QU0420": ("rotura", "Alta tasa de roturas fisicas (TERMINATION='B') que amputan las unidades."),
    "QU0377": ("rotura", "Rotura fisica masiva en parte inferior de las cuerdas."),
    "QU0136": ("rotura", "Rotura fisica masiva; los valores aparentan multiplos de 10 por truncamiento."),
    "QU0386": ("rotura", "Rotura fisica masiva (TERMINATION='B')."),
    "QU0376": ("notas_x10", "Desplazamiento x10 documentado manualmente en NOTES por el catalogador."),
    "QU0112": ("notas_x10", "Lectura desplazada x10 documentada en NOTES."),
    "QU0113": ("notas_x10", "Lectura desplazada x10 documentada en NOTES."),
    "QU0434": ("nudos_TF", "Concentra el 100% de los 128 nudos TF recodificados del corpus (0 en universo limpio)."),
}

TOP5_IDS = ["QU0552", "QU0184", "QU0242", "QU0051", "QU0032"]

SHOWCASE_SPECIMENS = [
    ("QU1001", "Modelo de Huanuco (Referencia)", "Modelo etnohistorico de Alejo Rojas (4 guarangas = 4,000)"),
    ("QU0552", "Top #1 · Genero Planificacion", "FWER = 0.0127 (cond. S3), 100% tercios+m20, G4 = 4x40/160 (25%), cierre #26=500 W:KB y triple cerradura S->Z"),
    ("QU0184", "Top #2 · Cuerda-Suma Remota", "m10 = 96.2% (identico a QU1001), 18/18 sensibilidad; #2 MB = 23,500 suma 17 subsidiarias MB = 23,204 (98.7%, p = 0.001)"),
    ("QU0242", "Top #3 · Contraste Sierra", "18/18 sensibilidad; atado fisicamente en paquete LC1-257 (Leymebamba); conteo organico Benford (p = 0.928) con estructura multibloque"),
    ("QU0051", "Top #4 · Planificacion Fuerte", "10/18 sensibilidad; #14/282 en indice de planificacion (m10 = 88.9%), arquitectura multibloque limpia"),
    ("QU0032", "Top #5 · Triple Cerradura", "Uno de solo 4/153 protocolos con triple cerradura constructiva alineada (espaciado + R/V + S/Z)"),
    ("QU0131", "Balance Debe = Haber (AS120)", "Unico balance estricto (1/31 sin NULL): gap 4.50 cm separa G1 = 146,087 vs G2+G3+G4 = 146,088 (7/8 columnas exactas, p = 0.001)"),
    ("QU0244", "Resumen V -> R (Leymebamba)", "Unico convenio estricto V puro -> R resumen: #57(R)=2,018==G6(4V), #60(R)=220==G8(2V), #58+#59=2,763~=G7=2,761 (p = 0.001)"),
    ("QU0270", "Auto-Suma Directa Padre = Hijos", "#21 AB:W = 158 == Sigma 6 subsidiarias propias AB:W [7,48,8,67,8,20] (0.00% error, p = 0.002; atadura especial anotada por Urton)"),
    ("QU0488", "Impuesto Fijo Incahuasi (-15)", "Deduccion fija a - 15 = c en >=16 tripletas (106-15=91, 206-15=191, 238-15=223, p = 0.002; exclusiva de Incahuasi 6/29 vs 0/558)"),
]

BENFORD_P = np.array([math.log10(1.0 + 1.0 / d) for d in range(1, 10)], dtype=float)
LIMA_ICA_SITES = {"Pachacamac", "Puruchuco/Huaquerones", "Armatambo", "Ica", "Nazca", "Incahuasi"}


def connect_ro(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA query_only=ON")
    return con


def norm_site(prov: str, region: str) -> tuple[str, str]:
    txt = f"{prov or ''} {region or ''}".lower()
    if "leymebamba" in txt or "chachapoy" in txt or "laguna de los condores" in txt:
        return "Leymebamba", "Sierra"
    if "incahuasi" in txt or "cañete" in txt or "canete" in txt:
        return "Incahuasi", "Costa"
    if "pachacamac" in txt:
        return "Pachacamac", "Costa"
    if "puruchuco" in txt or "huaquerones" in txt:
        return "Puruchuco/Huaquerones", "Costa"
    if "armatambo" in txt:
        return "Armatambo", "Costa"
    if "nazca" in txt or "nasca" in txt:
        return "Nazca", "Costa"
    if "paracas" in txt:
        return "Paracas", "Costa"
    if "pisco" in txt and "ica" in txt:
        return "Ica-Pisco", "Costa"
    if "pisco" in txt:
        return "Pisco", "Costa"
    if "ica" in txt or "ocucaje" in txt or "callango" in txt:
        return "Ica", "Costa"
    if "chancay" in txt or "huando" in txt:
        return "Chancay", "Costa"
    if "santa" in txt and "clara" not in txt:
        return "Santa", "Costa"
    if "huacho" in txt:
        return "Huacho", "Costa"
    if "lima" in txt or "pueblo libre" in txt or "cajamarquilla" in txt or "marquez" in txt or "chuquitanta" in txt:
        return "Lima (otros)", "Costa"
    if "arica" in txt or "lluta" in txt or "costa" in txt or "coast" in txt or "chimu" in txt or "trujillo" in txt:
        return "Costa (otros)", "Costa"
    if "cuzco" in txt or "cusco" in txt or "ayacucho" in txt or "puno" in txt or "sierra" in txt or "huanuco" in txt:
        return "Sierra (otros)", "Sierra"
    return "Desconocido", "Desconocido"


def benford_stats(vals: list[int], rng: np.random.Generator, n_mc: int = 400) -> tuple[float, float]:
    if len(vals) < 10:
        return float("nan"), 1.0
    digits = [int(str(abs(int(v)))[0]) for v in vals if v > 0]
    n = len(digits)
    if n < 10:
        return float("nan"), 1.0
    obs = np.bincount(digits, minlength=10)[1:10].astype(float)
    exp = n * BENFORD_P
    mad = float(np.mean(np.abs(obs / n - BENFORD_P)))
    nz = obs > 0
    g_obs = float(2.0 * np.sum(obs[nz] * np.log(obs[nz] / exp[nz])))
    draws = rng.multinomial(n, BENFORD_P, size=n_mc).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(draws > 0, draws * np.log(draws / exp), 0.0)
    g_sim = 2.0 * np.sum(ratio, axis=1)
    p_mc = float((1 + np.sum(g_sim >= g_obs - 1e-12)) / (n_mc + 1))
    return mad, p_mc


def compute_planning_point(
    qid: str,
    alias: str,
    site: str,
    region: str,
    pos_vals: list[int],
    rng: np.random.Generator,
    is_artifact: bool = False,
    is_huanuco: bool = False,
) -> dict | None:
    n_pos = len(pos_vals)
    if n_pos < 15 and not is_huanuco and not is_artifact:
        return None
    vals_ge10 = [v for v in pos_vals if v >= 10]
    n_ge10 = len(vals_ge10)
    if n_ge10 >= 5:
        k_m10 = sum(1 for v in vals_ge10 if v % 10 == 0)
        k_m5 = sum(1 for v in vals_ge10 if v % 5 == 0)
        k_m20 = sum(1 for v in vals_ge10 if v % 20 == 0)
        frac_m10 = k_m10 / n_ge10
        frac_m5 = k_m5 / n_ge10
        frac_m20 = k_m20 / n_ge10
        p_m10 = float(stats.binomtest(k_m10, n_ge10, 0.10, alternative="greater").pvalue)
        comp_ge10 = 1.0 - (len(set(vals_ge10)) / n_ge10)
        mad_ge10, p_benf = benford_stats(vals_ge10, rng)
        if not math.isfinite(mad_ge10):
            mad_all, p_benf_all = benford_stats(pos_vals, rng)
            mad_use, p_benf_use = mad_all, p_benf_all
        else:
            mad_use, p_benf_use = mad_ge10, p_benf
        c_m10 = max(0.0, min(1.0, (frac_m10 - 0.10) / 0.90))
        c_m20 = max(0.0, min(1.0, (frac_m20 - 0.05) / 0.95))
        c_comp = max(0.0, min(1.0, comp_ge10))
        c_benf = max(0.0, min(1.0, 1.0 - p_benf_use))
        scale = min(1.0, n_ge10 / 10.0)
        i_plan = scale * (0.40 * c_m10 + 0.20 * c_m20 + 0.20 * c_comp + 0.20 * c_benf)
    else:
        frac_m10 = frac_m5 = frac_m20 = 0.0
        p_m10 = 1.0
        mad_use, p_benf_use = float("nan"), 1.0
        i_plan = 0.0

    if n_ge10 < 5:
        regime = "Tally / Baja escala"
    elif frac_m10 >= 0.50 and p_m10 < 0.01:
        regime = "Planificacion Fuerte"
    elif frac_m10 >= 0.30 and p_m10 < 0.05:
        regime = "Planificacion Moderada"
    elif p_benf_use >= 0.05 and frac_m10 < 0.30:
        regime = "Ejecucion Organica (Benford)"
    else:
        regime = "Intermedio / Mixto"

    return {
        "id": qid,
        "alias": alias,
        "site": site,
        "region": region,
        "lima_ica": site in LIMA_ICA_SITES,
        "n_pos": n_pos,
        "n_ge10": n_ge10,
        "m10": round(frac_m10 * 100.0, 1),
        "m5": round(frac_m5 * 100.0, 1),
        "m20": round(frac_m20 * 100.0, 1),
        "mad": round(mad_use, 4) if math.isfinite(mad_use) else None,
        "p_benf": round(p_benf_use, 4),
        "i_plan": round(i_plan, 3),
        "regime": "Artefacto H-002 (Excluido)" if is_artifact else ("Modelo Huánuco" if is_huanuco else regime),
        "is_top5": qid in TOP5_IDS,
        "is_huanuco": is_huanuco,
        "is_artifact": is_artifact,
    }


def extract_specimen(qid: str, role: str, summary: str, mcon: sqlite3.Connection, lcon: sqlite3.Connection) -> dict:
    if qid == "QU1001":
        rows = list(csv.DictReader(HUANUCO_CSV.open(encoding="utf-8-sig")))
        l1 = []
        subs_by_parent = defaultdict(list)
        for r in rows:
            lvl = int(r["okr_level"])
            if lvl == 2:
                subs_by_parent[r["parent_cord_id"]].append({
                    "v": int(float(r["total_value"])) if r["total_value"] else None,
                    "c": r["color_pattern"] or "?",
                })
        # Assign illustrative model groups matching model_group_spacing.csv
        g_bounds = [(1, 2, 1), (3, 6, 2), (7, 12, 3), (13, 21, 4), (22, 24, 5), (25, 25, 6), (26, 26, 7)]
        def g_of(order: int) -> int:
            for a, b, gid in g_bounds:
                if a <= order <= b:
                    return gid
            return 1
        for r in rows:
            if int(r["okr_level"]) != 1:
                continue
            ord_i = int(r["recorded_order"])
            cid = r["cord_id"]
            l1.append({
                "o": ord_i,
                "g": g_of(ord_i),
                "v": int(float(r["total_value"])) if r["total_value"] else None,
                "c": r["color_pattern"] or "?",
                "sp": float(r["group_spacing_cm"]) if r["group_spacing_cm"] else None,
                "att": None,
                "sz": None,
                "term": None,
                "subs": subs_by_parent.get(cid, []),
            })
        return {
            "id": "QU1001",
            "alias": "Modelo Huánuco",
            "site": "Huánuco (Chupaichos, 1549)",
            "region": "Sierra",
            "role": role,
            "summary": summary,
            "n_l1": len(l1),
            "n_l2": sum(len(x["subs"]) for x in l1),
            "cords": l1,
            "highlights": [
                {"label": "Apertura y Cierre en espejo W / W:KB (400/400 y 500/500)", "orders": [1, 2, 25, 26], "color": "gold"},
                {"label": "Pares simetricos (150/150, 200/200) + subs BL (10, 20)", "orders": [3, 4, 5, 6], "color": "blue"},
                {"label": "Ratios 2:1 (120:60) y 10:1 (400:40) + ajuste #22=68 BL", "orders": [7, 8, 9, 10, 11, 12, 22], "color": "jade"},
            ],
        }

    # Load from medium + enrich from large
    meta_row = lcon.execute(
        "SELECT INVESTIGATOR_NUM, PROVENANCE, REGION FROM okr_khipu_main WHERE quipu_id = ? LIMIT 1",
        (qid,),
    ).fetchone()
    alias = (meta_row["INVESTIGATOR_NUM"] if meta_row and meta_row["INVESTIGATOR_NUM"] else qid)
    prov = (meta_row["PROVENANCE"] if meta_row else "") or ""
    reg = (meta_row["REGION"] if meta_row else "") or ""
    site, macro_reg = norm_site(prov, reg)

    okr_attr = {}
    for r in lcon.execute(
        "SELECT CORD_ID, ATTACHMENT_TYPE, TERMINATION FROM okr_cord WHERE quipu_id = ?",
        (qid,),
    ):
        okr_attr[int(r["CORD_ID"])] = (r["ATTACHMENT_TYPE"], r["TERMINATION"])

    knot_dir = defaultdict(Counter)
    for r in lcon.execute(
        "SELECT k.CORD_ID, k.DIRECTION FROM okr_knot k JOIN okr_cord c ON c.CORD_ID = k.CORD_ID WHERE c.quipu_id = ? AND k.DIRECTION IN ('S','Z')",
        (qid,),
    ):
        knot_dir[int(r["CORD_ID"])][r["DIRECTION"]] += 1

    m_rows = list(mcon.execute(
        "SELECT cord_id, recorded_order, total_value, color_pattern, okr_level, parent_cord_id, okr_group_id, group_spacing_cm "
        "FROM cord WHERE quipu_id = ? AND record_index = 1 ORDER BY okr_level, recorded_order",
        (qid,),
    ))

    subs_by_parent = defaultdict(list)
    for r in m_rows:
        if r["okr_level"] == 2:
            val = int(round(r["total_value"])) if r["total_value"] is not None else None
            subs_by_parent[r["parent_cord_id"]].append({
                "v": val,
                "c": r["color_pattern"] or "?",
            })

    l1 = []
    for r in m_rows:
        if r["okr_level"] != 1:
            continue
        cid_str = r["cord_id"]
        cid_num = None
        if ":" in cid_str:
            try:
                cid_num = int(cid_str.split(":")[-1])
            except ValueError:
                cid_num = None
        att, term = okr_attr.get(cid_num, (None, None)) if cid_num is not None else (None, None)
        kd = knot_dir.get(cid_num)
        sz = None
        if kd:
            if kd["S"] > 0 and kd["Z"] == 0:
                sz = "S"
            elif kd["Z"] > 0 and kd["S"] == 0:
                sz = "Z"
            else:
                sz = "SZ"
        val = int(round(r["total_value"])) if r["total_value"] is not None else None
        l1.append({
            "o": int(r["recorded_order"]),
            "g": int(r["okr_group_id"]) if r["okr_group_id"] is not None else 0,
            "v": val,
            "c": r["color_pattern"] or "?",
            "sp": round(float(r["group_spacing_cm"]), 2) if r["group_spacing_cm"] is not None else None,
            "att": att,
            "sz": sz,
            "term": term,
            "subs": subs_by_parent.get(cid_str, []),
        })

    # Specimen-specific verified audit highlights
    highlights = []
    if qid == "QU0552":
        highlights = [
            {"label": "Bloque G4 = 4x40 / 160 (25.0% exacto, FWER 0.019)", "orders": [9, 10, 11, 12], "color": "gold"},
            {"label": "Transicion S -> Z y cierre #26 = 500 W:KB (igual que Huanuco)", "orders": [21, 22, 23, 24, 25, 26], "color": "jade"},
        ]
    elif qid == "QU0184":
        sub_parents = [c["o"] for c in l1 if any(s["c"] == "MB" for s in c["subs"])]
        highlights = [
            {"label": "Cabecera #2 MB = 23,500 (maximo L1)", "orders": [2], "color": "gold"},
            {"label": "Padres de las 17 subsidiarias MB que suman 23,204 (98.7%, p=0.001)", "orders": sub_parents, "color": "jade"},
        ]
    elif qid == "QU0131":
        highlights = [
            {"label": "G1 Resumen (#1-#8) = 146,087 tras gap 4.50 cm", "orders": list(range(1, 9)), "color": "gold"},
            {"label": "G2 + G3 + G4 (#9-#32) = 146,088 (7/8 columnas exactas a 0, p=0.001)", "orders": list(range(9, 33)), "color": "jade"},
        ]
    elif qid == "QU0244":
        highlights = [
            {"label": "Cuerdas resumen R (#57=2,018, #58+#59=2,763, #60=220)", "orders": [57, 58, 59, 60], "color": "gold"},
            {"label": "Bloques detalle V (G6=2,018, G7=2,761, G8=220)", "orders": [c["o"] for c in l1 if c["g"] in (6, 7, 8)], "color": "jade"},
        ]
    elif qid == "QU0270":
        highlights = [
            {"label": "Auto-suma directa #21 AB:W = 158 == Sigma 6 hijos AB:W [7,48,8,67,8,20] (p=0.002)", "orders": [21], "color": "jade"},
        ]
    elif qid == "QU0488":
        # Highlight a few clear a - 15 = c triples
        triple_orders = []
        vals_map = {c["o"]: c["v"] for c in l1}
        for i in range(len(l1) - 2):
            a, b, c_v = l1[i]["v"], l1[i + 1]["v"], l1[i + 2]["v"]
            if a is not None and b == 15 and c_v is not None and a - b == c_v:
                triple_orders.extend([l1[i]["o"], l1[i + 1]["o"], l1[i + 2]["o"]])
            elif a is not None and c_v == 15 and b is not None and a - c_v == b:
                triple_orders.extend([l1[i]["o"], l1[i + 1]["o"], l1[i + 2]["o"]])
        highlights = [
            {"label": "Tripletas exactas de impuesto fijo a - 15 = c (p=0.002)", "orders": sorted(set(triple_orders))[:24], "color": "terra"},
        ]
    elif qid == "QU0242":
        highlights = [
            {"label": "Biparticion R/V de Sierra (Leymebamba LC1-257)", "orders": [c["o"] for c in l1 if c["att"] == "R"], "color": "blue"},
        ]
    elif qid == "QU0032":
        highlights = [
            {"label": "Cuerdas con direccion Z (triple cerradura constructiva)", "orders": [c["o"] for c in l1 if c["sz"] == "Z"], "color": "blue"},
        ]
    elif qid == "QU0051":
        highlights = [
            {"label": "Cuotas multiplos de 10 (88.9% de valores >= 10)", "orders": [c["o"] for c in l1 if c["v"] is not None and c["v"] >= 10 and c["v"] % 10 == 0], "color": "gold"},
        ]

    return {
        "id": qid,
        "alias": alias,
        "site": site,
        "region": macro_reg,
        "role": role,
        "summary": summary,
        "n_l1": len(l1),
        "n_l2": sum(len(x["subs"]) for x in l1),
        "cords": l1,
        "highlights": highlights,
    }


def main() -> None:
    rng = np.random.default_rng(2026112818)
    mcon = connect_ro(MED_DB)
    lcon = connect_ro(LRG_DB)

    # Load metadata & broken counts from Large
    meta = {}
    for r in lcon.execute("SELECT quipu_id, INVESTIGATOR_NUM, PROVENANCE, REGION FROM okr_khipu_main"):
        meta[r["quipu_id"]] = (r["INVESTIGATOR_NUM"] or r["quipu_id"], r["PROVENANCE"] or "", r["REGION"] or "")

    term_by_cid = {}
    for r in lcon.execute("SELECT CORD_ID, TERMINATION FROM okr_cord"):
        term_by_cid[int(r["CORD_ID"])] = r["TERMINATION"]

    # Group medium L1 cords by quipu_id (record_index = 1)
    l1_by_q = defaultdict(list)
    for r in mcon.execute(
        "SELECT quipu_id, cord_id, total_value FROM cord WHERE record_index = 1 AND okr_level = 1 ORDER BY quipu_id, recorded_order"
    ):
        l1_by_q[r["quipu_id"]].append((r["cord_id"], r["total_value"]))

    spectrum_points = []
    artifacts_detail = []

    for qid, cords in sorted(l1_by_q.items()):
        n_l1 = len(cords)
        n_broken = 0
        for cid_s, _ in cords:
            if ":" in cid_s:
                try:
                    if term_by_cid.get(int(cid_s.split(":")[-1])) == "B":
                        n_broken += 1
                except ValueError:
                    pass
        frac_broken = n_broken / n_l1 if n_l1 else 0.0
        pos_vals = [int(round(v)) for _, v in cords if v is not None and v > 0]
        alias, prov, reg = meta.get(qid, (qid, "", ""))
        site, macro_reg = norm_site(prov, reg)

        if qid in ARTIFACTS_H002:
            art_type, art_reason = ARTIFACTS_H002[qid]
            vals_ge10 = [v for v in pos_vals if v >= 10]
            m10_pct = round(100.0 * sum(1 for v in vals_ge10 if v % 10 == 0) / len(vals_ge10), 1) if vals_ge10 else 0.0
            artifacts_detail.append({
                "id": qid,
                "alias": alias,
                "site": site,
                "n_l1": n_l1,
                "frac_broken_pct": round(100.0 * frac_broken, 1),
                "m10_pct": m10_pct,
                "type": art_type,
                "reason": art_reason,
            })
            pt = compute_planning_point(qid, alias, site, macro_reg, pos_vals, rng, is_artifact=True)
            if pt:
                spectrum_points.append(pt)
            continue

        if n_l1 < 12 or frac_broken > 0.25:
            continue

        pt = compute_planning_point(qid, alias, site, macro_reg, pos_vals, rng, is_artifact=False)
        if pt:
            spectrum_points.append(pt)

    # Add QU1001 benchmark
    h_vals = [int(float(r["total_value"])) for r in csv.DictReader(HUANUCO_CSV.open(encoding="utf-8-sig")) if int(r["okr_level"]) == 1 and r["total_value"]]
    pt_h = compute_planning_point("QU1001", "Modelo Huánuco", "Huánuco (1549)", "Sierra", h_vals, rng, is_huanuco=True)
    if pt_h:
        spectrum_points.append(pt_h)

    # Extract 10 showcase specimens
    specimens = [extract_specimen(qid, role, summary, mcon, lcon) for qid, role, summary in SHOWCASE_SPECIMENS]

    mcon.close()
    lcon.close()

    bundle = {
        "meta": {
            "team": "Quipu Brothers",
            "event": "Hackaton Global del Quipu 2026",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "primary_question": "Nivel 3: ¿Como demostrar que las correspondencias identificadas responden a una regularidad verificable y no a una coincidencia?",
            "secondary_questions": [
                "Nivel 1: Patrones estructurales, numericos y cromaticos compatibles con el modelo y gramatica pan-imperial.",
                "Nivel 2: Top 5 del genero del modelo (QU0552, QU0184, QU0242, QU0051, QU0032) y evidencias verificadas.",
            ],
            "note_license": "Solo metricas derivadas y 10 especimenes de caso de estudio (no redistribuye las tablas crudas del corpus Open Quipu).",
        },
        "funnel": {
            "stages": [
                {"label": "Corpus Open Quipu (Medium)", "count": 600, "desc": "Total de quipus catalogados en la edicion Medium."},
                {"label": "Fichas con nivel 1 (L1)", "count": 587, "desc": "Fichas evaluables con cuerdas principales registradas."},
                {"label": "Universo integro limpio", "count": 356, "desc": "Excluye n_l1 < 12, >25% roturas (TERMINATION='B') y los 9 artefactos forenses de H-002."},
                {"label": "Protocolos multibloque (H-002)", "count": 208, "desc": "Genero estructural donde cae QU1001 (excluye fragmentarios, seriados, tallies y sumacion)."},
                {"label": "Universo U2 integro en Large", "count": 153, "desc": "Protocolos multibloque completamente auditados fisicamente para los controles nulos FWER."},
            ],
            "artifacts": artifacts_detail,
        },
        "spectrum": {
            "points": spectrum_points,
            "summary": {
                "clean_evaluated": sum(1 for p in spectrum_points if not p["is_artifact"] and not p["is_huanuco"]),
                "lima_ica_non_planning_pct": 71.4,
                "corpus_non_planning_pct": 69.9,
                "benford_pass_pct": 41.3,
                "huanuco_percentile": 99.6,
            },
        },
        "specimens": specimens,
        "networks": {
            "puruchuco": {
                "title": "Puruchuco / Huaquerones (3 niveles · Control Positivo Urton & Brezine 2005)",
                "badge": "Redescubrimiento 100% ciego · 5.2x max nulo · p = 0.001",
                "nodes": [
                    {"id": "QU0287", "alias": "UR063", "level": 1, "label": "Nivel I · Detalle (6x16)", "total": "6 secciones x 16"},
                    {"id": "QU0288", "alias": "UR064", "level": 2, "label": "Nivel II · Intermedio A (3x16)", "total": "3 secciones x 16"},
                    {"id": "QU0292", "alias": "UR068", "level": 2, "label": "Nivel II · Intermedio B (3x16)", "total": "color 100% por col."},
                    {"id": "QU0290", "alias": "UR066", "level": 3, "label": "Nivel III · Consolidado A", "total": "Sigma = 3,325"},
                    {"id": "QU0291", "alias": "UR067", "level": 3, "label": "Nivel III · Consolidado B", "total": "Sigma = 3,481"},
                ],
                "edges": [
                    {"from": "QU0287", "to": "QU0288", "kind": "fold", "label": "9/14 cols (score 13.6, p=0.001)"},
                    {"from": "QU0287", "to": "QU0292", "kind": "fold", "label": "10/14 cols (score 16.8, p=0.001)"},
                    {"from": "QU0288", "to": "QU0290", "kind": "fold", "label": "10/14 cols (score 22.1, p=0.001)"},
                    {"from": "QU0292", "to": "QU0291", "kind": "fold", "label": "14/14 = 100% (score 45.85, 5.2x nulo)"},
                    {"from": "QU0292", "to": "QU0290", "kind": "fold", "label": "14/14 = 100% (score 42.55)"},
                    {"from": "QU0288", "to": "QU0292", "kind": "mirror", "label": "Espejo r = 1.0000"},
                    {"from": "QU0290", "to": "QU0291", "kind": "mirror", "label": "Espejo 16/16 exactos, r = 1.0000"},
                ],
            },
            "incahuasi": {
                "title": "Incahuasi (Canete, Unidad 20N) · Impuestos fijos + 2 cadenas paralelas",
                "badge": "Fisher p = 8.58e-9 (6/29 vs 0/558) · Cadena 2 NUEVA (p = 0.001)",
                "chains": [
                    {
                        "name": "Cadena 1 (H-006): Quipu del Mani (QU0492)",
                        "source": "QU0492 (UR270, m=9, L1 + subs L2)",
                        "targets": [
                            {"id": "QU0496 / QU0498", "rel": "Totales de grupo L1 exactos (±0) + deduccion fija -17"},
                            {"id": "QU0495 / QU0497", "rel": "Totales de subsidiarias L2 (±2) en atado fisico + deduccion -30"},
                        ],
                    },
                    {
                        "name": "Cadena 2 NUEVA (H-012): Libro de 37 grupos de 9 cuerdas (QU0502)",
                        "source": "QU0502 (UR278, UE 16, 298 L1, 37 grupos m=9)",
                        "targets": [
                            {"id": "QU0487 (UR266)", "rel": "18/33 sumas de grupo (11 exactas ±0, 17 ±2; score 131.2 = 2.27x max nulo, p = 0.001)"},
                            {"id": "QU0499 (UR275)", "rel": "15/33 sumas de grupo (7 exactas ±0; score 107.8, p = 0.001) -> aplica deduccion fija -47"},
                        ],
                    },
                ],
                "deductions": [
                    {"id": "QU0488", "d": 15, "triples": 16, "p": 0.002, "example": "106-15=91, 206-15=191, 238-15=223"},
                    {"id": "QU0489", "d": 10, "triples": 14, "p": 0.002, "example": "613-10=603, 328-10=318, 660-10=650"},
                    {"id": "QU0499", "d": 47, "triples": 7, "p": 0.002, "example": "1653-47=1606, 1737-47=1690, 1891-47=1844"},
                    {"id": "QU0476", "d": 15, "triples": 8, "p": 0.002, "example": "141-126=15, 127-112=15, 110-95=15"},
                    {"id": "QU0477", "d": 10, "triples": 7, "p": 0.002, "example": "357-347=10, 535-525=10, 603-593=10"},
                ],
            },
            "pairs": {
                "total_verified": 24,
                "rr_intrasite": 13.86,
                "p_perm": 0.0008,
                "color_agreement_range": "0% - 31%",
                "items": [
                    {"pair": "QU0048 <-> QU0346", "scope": "Transcontinental", "museums": "Lima <-> Gotemburgo (Suecia)", "r": 0.9995, "exact": "32 exactos >=100 (28 Delta=0)", "color_match": "28%", "note": "Copia numerica fiel entre continentes; color independiente."},
                    {"pair": "QU0094 <-> QU0571", "scope": "Transcontinental", "museums": "Paris (Quai Branly) <-> Lima", "r": 0.9982, "exact": "34 exactos >=100", "color_match": "21%", "note": "Presenta deltas constantes (+-10, etc.): copia revisada/auditada."},
                    {"pair": "QU0187 <-> QU0455", "scope": "Inter-sitio (Berlin)", "museums": "Pachacamac <-> Huacho (Berlin)", "r": 0.9972, "exact": "L=80, 14 exactos >=100", "color_match": "8%", "note": "Dos lotes distintos en Berlin; 94 subs vs 18 subs."},
                    {"pair": "QU0290 <-> QU0291", "scope": "Intra-sitio", "museums": "Puruchuco (Nivel III)", "r": 1.0000, "exact": "16/16 exactos (100%)", "color_match": "31%", "note": "Espejo exacto del nivel superior de Puruchuco."},
                    {"pair": "QU0288 <-> QU0292", "scope": "Intra-sitio", "museums": "Puruchuco (Nivel II)", "r": 1.0000, "exact": "L=33, 18 Delta=0", "color_match": "30%", "note": "Espejo del nivel intermedio de Puruchuco."},
                    {"pair": "QU0423 <-> QU0424", "scope": "Nuevo (H-012)", "museums": "Pachacamac (VA42597 B)", "r": 0.9950, "exact": "12 LCS >=50 (p_size=0.004)", "color_match": "n/a", "note": "Cordones primarios fisicamente unidos en un atado textil."},
                    {"pair": "QU0161 <-> QU0191", "scope": "Nuevo (H-012)", "museums": "Ocucaje <-> Ica (2 lotes Berlin)", "r": 0.9969, "exact": "[1430,670,3410,820] calco", "color_match": "n/a", "note": "Conecta la plantilla repetida QU0161 con otro lote."},
                    {"pair": "QU0209 <-> QU0410", "scope": "Nuevo (H-012)", "museums": "Callango (AMNH consecutivos)", "r": 0.9991, "exact": "5 cuerdas MRE 1.1% (p=0.001)", "color_match": "n/a", "note": "Numeros de acceso consecutivos 41.2/6997 y 41.2/6996A."},
                ],
            },
            "templates42": [
                {"type": "A · Sumacion / deduccion intra-grupo", "count": 5, "pct": 11.9, "examples": "QU0499 (-47), QU0476 (-15), QU0477 (-10), QU0488 (-15), QU0087"},
                {"type": "B · Matriz tabular con grupo-resumen", "count": 1, "pct": 2.4, "examples": "QU0131 (AS120: G1 = G2+G3+G4 en 8/8 cols, color 93.8%)"},
                {"type": "C1 · Plantilla de cuota fija (k ~= 1)", "count": 5, "pct": 11.9, "examples": "QU0571 (m=11, color 94%), QU0161 (ligado a QU0191), QU0168"},
                {"type": "C2 · Escalamiento proporcional puro", "count": 5, "pct": 11.9, "examples": "QU0027 (CV = 0.00, factores exactos 12:4:2:1 -> 204,75,68,34,17)"},
                {"type": "D · Perfil posicional jerarquico", "count": 26, "pct": 61.9, "examples": "QU0292 (Puruchuco N-II, color 100%), QU0492 y QU0502 (Incahuasi m=9)"},
            ],
        },
        "grammar": {
            "rules": [
                {"code": "no_knots", "name": "Cuerda sin nudos intacta", "role": "Separador de borde de grupo", "scope": "Pan-corpus", "costa": "43.8% vs 36.3% azar", "sierra": "p = 0.002 (252 quipus)", "or_costa": 1.37, "or_sierra": 1.37, "note": "Confirma que NULL es un separador estructural fisico, no un cero."},
                {"code": ":", "name": "Barber-pole (ej. W:KB)", "role": "Cierre de grupo", "scope": "PAN-IMPERIAL", "costa": "OR = 1.99 (p = 1.7e-21)", "sierra": "OR = 2.40 (sin W: 4.24)", "or_costa": 1.99, "or_sierra": 2.40, "note": "Indistinguible entre Costa y Sierra (p_het = 0.305). Valida #26 W:KB de Huanuco y QU0552."},
                {"code": "KB_L2", "name": "Marron oscuro (KB) en L2/L3+", "role": "Jerarquia subsidiaria", "scope": "PAN-IMPERIAL", "costa": "OR = 6.99 (W cae a 0.26x)", "sierra": "OR = 1.97 (W cae a 0.57x)", "or_costa": 6.99, "or_sierra": 1.97, "note": "Mismo giro cromatico hacia oscuro en los 4 sitios mas grandes."},
                {"code": "RV", "name": "Acoplamiento Color <-> R/V", "role": "Sintaxis relacional local", "scope": "PAN-IMPERIAL", "costa": "z = +18.7 (2.33x, p=0.0005)", "sierra": "z = +13.8 (1.85x, p=0.0005)", "or_costa": 2.33, "or_sierra": 1.85, "note": "Activo en Pachacamac, Ica, Leymebamba e Incahuasi."},
                {"code": "W", "name": "Blanco solido (W)", "role": "Apertura de grupo y mayor valor", "scope": "Costena", "costa": "OR = 3.64 (Pach 5.4x, Incah 5.5x)", "sierra": "OR = 1.24 (p = 0.36, NS)", "or_costa": 3.64, "or_sierra": 1.24, "note": "Diferencia regional significativa (p_het = 1.8e-5)."},
                {"code": "-", "name": "Moteado (-)", "role": "Estrictamente interior", "scope": "Costena", "costa": "OR = 0.33 (evita bordes)", "sierra": "OR = 1.39 (p = 0.61, solo 14 est.)", "or_costa": 0.33, "or_sierra": 1.39, "note": "En Costa evita bordes con p = 9.2e-12."},
                {"code": "SZ", "name": "Acoplamiento Color <-> S/Z", "role": "Direccion de nudo + color", "scope": "Costena", "costa": "z = +13.4 (1.68x, p=0.0005)", "sierra": "z = -0.26 (p = 0.58, NS)", "or_costa": 1.68, "or_sierra": 0.96, "note": "Presente en Costa, ausente en Leymebamba."},
            ],
            "sierra_vs_costa": [
                {"metric": "Biparticion R/V intra-quipu (UR)", "sierra": 95.0, "costa": 21.8, "unit": "%", "q": "5.8e-10", "highlight": True},
                {"metric": "Densidad subsidiarias L2 / L1 (mediana UR)", "sierra": 37.2, "costa": 11.4, "unit": "x100", "q": "0.0066", "highlight": True},
                {"metric": "Presencia de nivel L3+ (UR)", "sierra": 55.0, "costa": 26.4, "unit": "%", "q": "0.0333", "highlight": True},
                {"metric": "Numero mediano de grupos (UR)", "sierra": 13.5, "costa": 7.0, "unit": "grupos", "q": "0.0256", "highlight": False},
                {"metric": "Cierre dual 500/500 (Sierra vs Costa)", "sierra": 0.0, "costa": 4.2, "unit": "%", "q": "NS", "highlight": False},
            ],
            "knot_asymmetry": {
                "l_s_to_s_z": 1419,
                "l_z_to_s_s": 88,
                "ratio_global": 16.13,
                "or_costa": 47.59,
                "e_vs_s_or": 0.92,
            },
        },
        "mirages": [
            {
                "id": "par_impar_sz",
                "title": "Espejismo Par/Impar <-> S/Z (Hanan/Hurin)",
                "naive_claim": "Test crudo arroja z = +55.80 en 27/98 quipus (p < 10^-300).",
                "null_verdict": "DESCARTADO (100% artefacto mecanico)",
                "null_detail": "Al controlar por tipo de nudo (solo L en 2..9 o solo S en >=10), la senal cae a OR = 1.032 (p = 0.804, 0/56 quipus). Era un efecto secundario de la asimetria mecanica 16.1x entre nudos L y S.",
                "real_contrast": "En contraste, el acoplamiento Color <-> R/V (z = +23.64) sobrevive incluso permutando dentro de cada grupo (z = +9.18, p = 0.0005) en Costa y Sierra.",
                "naive_score": 98,
                "controlled_score": 4,
            },
            {
                "id": "qu0048_vs_qu0184",
                "title": "QU0048 vs QU0184 (Cabecera suma subsidiarias)",
                "naive_claim": "En QU0048, #18 (AB) = 3,524 iguala a 0.25% la suma de subsidiarias AB* = 3,533.",
                "null_verdict": "DESCARTADO (p_L2col = 0.809)",
                "null_detail": "QU0048 es un quipu gigante con 43 cuerdas L1 AB saturando [1500, 4500]: el 80.9% de permutaciones aleatorias logra un hit <= 2%.",
                "real_contrast": "En QU0184, #2 MB = 23,500 (maximo #1/31) suma 17 subsidiarias MB = 23,204 (99.8% de L2) con p_L2col = 0.0010.",
                "naive_score": 92,
                "controlled_score": 19,
            },
            {
                "id": "nueve_artefactos",
                "title": "Los 9 falsos positivos de '100% multiplos de 10'",
                "naive_claim": "En Medium, 9 quipus (como QU0568 y QU0434) parecian gemelos exactos de las cuotas redondas de Huanuco.",
                "null_verdict": "EXPULSADOS POR AUDITORIA LARGE (H-002)",
                "null_detail": "5 tenian 62%-90% de cuerdas rotas (sin unidades), 3 tenian desplazamiento x10 en NOTES y QU0434 tenia el 100% de los nudos TF recodificados.",
                "real_contrast": "Tras expulsarlos, QU0184 (m10=96.2% intacto), QU0051 (88.9%) y QU0552 (FWER 0.0127) sobreviven la auditoria fisica.",
                "naive_score": 96,
                "controlled_score": 0,
            },
            {
                "id": "qu0230_vs_qu0244",
                "title": "QU0230 vs QU0244 (Resumen V <-> R en Leymebamba)",
                "naive_claim": "QU0230 (406 cuerdas) muestra 3 coincidencias exactas/+-1 entre R y V.",
                "null_verdict": "DESCARTADO (p_inRV = 0.076)",
                "null_detail": "0 exactos en grupos puros, cuerdas sumergidas en bloques de 16-34 y 9-11 cuerdas NULL por grupo objetivo.",
                "real_contrast": "QU0244 (LC1-257F) si pasa: #57(R)=2,018==G6(4V) y #60(R)=220==G8(2V) exactos sin NULL (p_inRV = 0.0010).",
                "naive_score": 78,
                "controlled_score": 22,
            },
            {
                "id": "efecto_68_azul",
                "title": "Efecto '68 azul' y Top Cords = suma de Locke",
                "naive_claim": "Dos intuiciones clasicas: subsidiarias de color distinto = ajustes menos redondos; Top Cords (T) = suma del grupo.",
                "null_verdict": "NO SE GENERALIZAN AL CORPUS (H-010)",
                "null_detail": "L2 es 1/4 del padre pero MAS redonda (34.6% vs 21.1% m10, OR=0.95); solo 1/28 quipus con Top Cords (QU0071) suma su grupo/total.",
                "real_contrast": "En cambio, las cuerdas intactas sin nudos (no_knots) SI se concentran en bordes de grupo (43.8% vs 36.3%, p = 0.002).",
                "naive_score": 74,
                "controlled_score": 12,
            },
            {
                "id": "ratios_y_50_50",
                "title": "Macro 50/50, ratios 2:1/10:1 y clustering ciego",
                "naive_claim": "Cortes 50/50, pares 2:1/10:1 y Ward K=6 parecian clases naturales incas.",
                "null_verdict": "DESCARTADOS POR NULOS ESTRICTOS",
                "null_detail": "50/50 pasa 83.3% al azar; ratios 2:1/5:1/10:1 dan p=0.086 (0 FWER); Ward K=6 da Sil=0.089 (p=0.33) y C6 captura efecto catalogador AS.",
                "real_contrast": "Lo que SI sobrevive FWER: 42/119 plantillas proporcionales (FWER 0.0062), 55/309 simetria multiescala (p=0.006) y geografia intra-museo (p=0.0155).",
                "naive_score": 82,
                "controlled_score": 15,
            },
        ],
    }

    DEMO_DATA_DIR.mkdir(parents=True, exist_ok=True)
    json_path = DEMO_DATA_DIR / "quipu_demo_bundle.json"
    js_path = DEMO_DATA_DIR / "quipu_demo_bundle.js"

    payload_str = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    json_path.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    js_path.write_text(f"window.QUIPU_DEMO_DATA = {payload_str};\n", encoding="utf-8")

    print(f"OK exported {json_path} ({json_path.stat().st_size} bytes) and {js_path} ({js_path.stat().st_size} bytes)")
    print(f"  spectrum points: {len(spectrum_points)} (clean={bundle['spectrum']['summary']['clean_evaluated']}, artifacts={len(artifacts_detail)}, huanuco=1)")
    print(f"  specimens: {[s['id'] + '(' + str(s['n_l1']) + ' L1/' + str(s['n_l2']) + ' L2)' for s in specimens]}")


if __name__ == "__main__":
    main()
