#!/usr/bin/env python3
"""
Frente 6C (Ronda 6) — Quipu Brothers
1) 6C.1: Espectro "Planificación Estatal vs Ejecución/Rendimiento Local" (Benford + Dígitos Terminales)
2) 6C.2: Contraste Binario Directo SIERRA vs COSTA + Pan-Imperialidad de la Gramática del Color (H-007)
3) 6C.3: Microestructura de Nudos (okr_knot) y Dualidad Par/Impar (Hanan/Hurin)

Reglas:
- SOLO LECTURA sobre large/quipus.sqlite (?mode=ro) y modelo-huanuco/cords.csv.
- Universo limpio estándar: record_index=1, n_l1 >= 12, frac_broken_l1 <= 0.25 (TERMINATION='B'),
  excluyendo los 9 artefactos de H-002. NUNCA tratar NULL (no_knots) como 0 en distribuciones numéricas.
- Semilla fija: SEED = 2026112806.
"""

import csv
import json
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

# =============================================================================
# CONSTANTES Y CONFIGURACIÓN
# =============================================================================
import os
REPO_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite"
HUANUCO_CSV = REPO_ROOT / "recursos/oficiales/data/modelo-huanuco/cords.csv"
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_JSON = OUT_DIR / "16_planificacion_benford_sierra_costa_nudos.json"

SEED = 2026112806
RNG = np.random.default_rng(SEED)

EXCLUDED_H002 = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434",
}

BENFORD_PROBS = np.array([math.log10(1.0 + 1.0 / d) for d in range(1, 10)], dtype=float)
COMPOUND_RE = re.compile(r"[:|\-*%_]")

# =============================================================================
# UTILIDADES ESTADÍSTICAS
# =============================================================================

def bh_fdr(pvals):
    """Benjamini-Hochberg FDR q-values."""
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    if n == 0:
        return np.array([])
    valid = np.isfinite(p)
    q = np.full(n, np.nan, dtype=float)
    pv = p[valid]
    m = len(pv)
    if m == 0:
        return q
    order = np.argsort(pv)
    ranked = pv[order]
    qv = np.empty(m, dtype=float)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        val = min(prev, ranked[i] * m / (i + 1))
        qv[order[i]] = val
        prev = val
    q[valid] = np.clip(qv, 0.0, 1.0)
    return q


def fmt_p(p):
    if p is None or not np.isfinite(p):
        return "NA"
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


def cmh_test(tables):
    """Cochran-Mantel-Haenszel 2x2 test across strata."""
    num_or = den_or = obs_a = exp_a = var_a = 0.0
    rbg_PR = rbg_QS = rbg_PSQR = 0.0
    n_inf = 0
    for a, b, c, d in tables:
        n = a + b + c + d
        if n <= 1:
            continue
        r1, r0, c1, c0 = a + b, c + d, a + c, b + d
        if r1 == 0 or r0 == 0 or c1 == 0 or c0 == 0:
            continue
        n_inf += 1
        num_or += (a * d) / n
        den_or += (b * c) / n
        obs_a += a
        exp_a += (r1 * c1) / n
        var_a += (r1 * r0 * c1 * c0) / (n * n * (n - 1))
        R, S = (a * d) / n, (b * c) / n
        P, Q = (a + d) / n, (b + c) / n
        rbg_PR += P * R
        rbg_QS += Q * S
        rbg_PSQR += P * S + Q * R

    if n_inf == 0 or var_a <= 0:
        return dict(or_val=np.nan, ci_lo=np.nan, ci_hi=np.nan, z=np.nan, p=np.nan,
                    obs_a=obs_a, exp_a=exp_a, n_strata=len(tables), n_inf=n_inf,
                    log_or=np.nan, se_log_or=np.nan)

    z = (obs_a - exp_a) / math.sqrt(var_a)
    p = float(2.0 * stats.norm.sf(abs(z)))
    if den_or > 0 and num_or > 0:
        or_val = num_or / den_or
        var_log = (
            rbg_PR / (2.0 * num_or * num_or)
            + rbg_PSQR / (2.0 * num_or * den_or)
            + rbg_QS / (2.0 * den_or * den_or)
        )
        se = math.sqrt(max(var_log, 0.0))
        log_or = math.log(or_val)
        ci_lo = math.exp(log_or - 1.96 * se)
        ci_hi = math.exp(log_or + 1.96 * se)
    else:
        or_val = np.inf if den_or == 0 and num_or > 0 else 0.0
        log_or = np.nan
        se = np.nan
        ci_lo = ci_hi = np.nan

    return dict(or_val=or_val, ci_lo=ci_lo, ci_hi=ci_hi, z=z, p=p,
                obs_a=obs_a, exp_a=exp_a, n_strata=len(tables), n_inf=n_inf,
                log_or=log_or, se_log_or=se)


def wilcoxon_safe(diffs):
    d = np.asarray(diffs, dtype=float)
    d = d[np.isfinite(d)]
    n_tot = len(d)
    nz = d[d != 0]
    n_pos = int(np.sum(d > 0))
    n_neg = int(np.sum(d < 0))
    med = float(np.median(d)) if n_tot > 0 else np.nan
    mean = float(np.mean(d)) if n_tot > 0 else np.nan
    if len(nz) == 0:
        return dict(n=n_tot, n_nz=0, n_pos=0, n_neg=0, med=med, mean=mean, p=1.0)
    if len(nz) < 6:
        p_sign = float(stats.binomtest(n_pos, len(nz), 0.5).pvalue)
        return dict(n=n_tot, n_nz=len(nz), n_pos=n_pos, n_neg=n_neg, med=med, mean=mean, p=p_sign)
    res = stats.wilcoxon(nz, zero_method="wilcox", alternative="two-sided")
    return dict(n=n_tot, n_nz=len(nz), n_pos=n_pos, n_neg=n_neg, med=med, mean=mean, p=float(res.pvalue))


def mutual_info_gstat(x_codes, y_codes):
    """2 * N * MI = G-statistic for two integer label arrays."""
    n = len(x_codes)
    if n == 0:
        return 0.0
    nx = int(x_codes.max()) + 1
    ny = int(y_codes.max()) + 1
    tab = np.zeros((nx, ny), dtype=float)
    np.add.at(tab, (x_codes, y_codes), 1.0)
    rs = tab.sum(axis=1, keepdims=True)
    cs = tab.sum(axis=0, keepdims=True)
    exp = (rs * cs) / n
    mask = tab > 0
    return float(2.0 * np.sum(tab[mask] * np.log(tab[mask] / exp[mask])))


def perm_diff_means(x, y, n_perm=1999, rng=RNG):
    """Two-sided permutation test for difference in means (and medians)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x = x[np.isfinite(x)]
    y = y[np.isfinite(y)]
    nx, ny = len(x), len(y)
    if nx < 2 or ny < 2:
        return np.nan, np.nan
    obs_diff = float(np.mean(x) - np.mean(y))
    pooled = np.concatenate([x, y])
    count = 0
    for _ in range(n_perm):
        perm = rng.permutation(pooled)
        d = float(np.mean(perm[:nx]) - np.mean(perm[nx:]))
        if abs(d) >= abs(obs_diff) - 1e-12:
            count += 1
    p_perm = (count + 1) / (n_perm + 1)
    _, p_mw = stats.mannwhitneyu(x, y, alternative="two-sided")
    return float(p_mw), float(p_perm)


def classify_color(pat):
    if pat is None:
        return None
    s = pat.strip()
    if not s:
        return None
    return dict(
        raw=s,
        is_compound=bool(COMPOUND_RE.search(s)),
        is_solid=not bool(COMPOUND_RE.search(s)),
        has_colon=":" in s,
        has_pipe="|" in s,
        has_dash="-" in s,
        is_w_solid=(s == "W"),
        is_kb_solid=(s == "KB"),
        is_dark=(s in ("KB", "DB", "MB", "B", "BL", "BB", "GG") or s.startswith("KB") or s.startswith("DB")),
    )


def first_digit(v):
    """Leading digit 1..9 of positive integer v."""
    while v >= 10:
        v //= 10
    return int(v)


def benford_metrics(vals, n_mc=2000, rng=RNG):
    """Compute Benford MAD (Nigrini), G-stat, Chi2, and exact finite-sample MC p-values."""
    n = len(vals)
    if n == 0:
        return dict(n=0, mad=np.nan, g_stat=np.nan, chi2=np.nan,
                    p_chi2=np.nan, p_g_asymp=np.nan, p_g_mc=np.nan, p_mad_mc=np.nan,
                    digit_counts=[0]*9)
    digits = np.array([first_digit(v) for v in vals], dtype=int)
    counts = np.bincount(digits, minlength=10)[1:10].astype(float)
    obs_p = counts / n
    exp_c = n * BENFORD_PROBS

    mad = float(np.mean(np.abs(obs_p - BENFORD_PROBS)))
    chi2 = float(np.sum((counts - exp_c) ** 2 / exp_c))
    mask = counts > 0
    g_stat = float(2.0 * np.sum(counts[mask] * np.log(counts[mask] / exp_c[mask])))
    p_chi2 = float(stats.chi2.sf(chi2, df=8))
    p_g_asymp = float(stats.chi2.sf(g_stat, df=8))

    # Finite-sample Monte Carlo under exact Benford multinomial(n, BENFORD_PROBS)
    draws = rng.multinomial(n, BENFORD_PROBS, size=n_mc).astype(float)
    draw_p = draws / n
    draw_mad = np.mean(np.abs(draw_p - BENFORD_PROBS), axis=1)
    # Vectorized G-stat
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(draws > 0, np.log(draws / exp_c), 0.0)
    draw_g = 2.0 * np.sum(draws * ratio, axis=1)

    p_g_mc = float((np.sum(draw_g >= g_stat - 1e-12) + 1) / (n_mc + 1))
    p_mad_mc = float((np.sum(draw_mad >= mad - 1e-12) + 1) / (n_mc + 1))

    return dict(
        n=n, mad=mad, g_stat=g_stat, chi2=chi2,
        p_chi2=p_chi2, p_g_asymp=p_g_asymp, p_g_mc=p_g_mc, p_mad_mc=p_mad_mc,
        digit_counts=[int(x) for x in counts],
    )


# =============================================================================
# CARGA DE DATOS (SOLO LECTURA)
# =============================================================================

def load_corpus():
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    cur = conn.cursor()

    # 1. Quipu metadata (source_record record_index=1 + okr_khipu_main / as1_as9_khipu_main + quipu)
    qmeta = {}
    for row in cur.execute("""
        SELECT q.quipu_id, q.alias, q.museum, q.provenance, q.okr_ids,
               sr.source, sr.okr_id,
               COALESCE(km.PROVENANCE, am.PROVENANCE) AS raw_prov,
               COALESCE(km.REGION, am.REGION) AS raw_reg,
               COALESCE(km.MUSEUM_NAME, am.MUSEUM_NAME) AS raw_museum,
               COALESCE(km.INVESTIGATOR_NUM, am.INVESTIGATOR_NUM) AS inv_num,
               COALESCE(km.CONDITIONOFKHIPU, am.CONDITIONOFKHIPU) AS cond
        FROM quipu q
        LEFT JOIN source_record sr ON q.quipu_id = sr.quipu_id AND sr.record_index = 1
        LEFT JOIN okr_khipu_main km ON sr.source = 'okr' AND sr.okr_quipu_id = km.KHIPU_ID
        LEFT JOIN as1_as9_khipu_main am ON sr.source = 'as1_as9' AND sr.okr_quipu_id = am.KHIPU_ID
    """):
        (qid, alias, mus, qprov, okr_ids, src, okr_id, rprov, rreg, rmus, inv_num, cond) = row
        # Catalog series from alias (canonical UR / AS / PE / QU)
        m = re.match(r"^([A-Za-z]+)", (alias or inv_num or "").strip())
        series = m.group(1).upper() if m else "OTHER"
        qmeta[qid] = dict(
            quipu_id=qid, alias=alias or "", series=series,
            museum=rmus or mus or "", q_prov=qprov,
            raw_prov=rprov, raw_reg=rreg, okr_id=okr_id or "",
            source=src or "", inv_num=inv_num or "", cond=cond or "",
        )

    # 2. Cords (record_index=1) + okr_cord / as1_as9_cord metadata
    cord_rows = cur.execute("""
        WITH all_meta AS (
            SELECT 'okr:cord:' || CORD_ID AS cord_id, quipu_id,
                   TERMINATION, ATTACHMENT_TYPE, TWIST, FIBER
            FROM okr_cord
            UNION ALL
            SELECT 'as1_as9:cord:' || CORD_ID AS cord_id, quipu_id,
                   TERMINATION, ATTACHMENT_TYPE, TWIST, FIBER
            FROM as1_as9_cord
        )
        SELECT c.cord_id, c.quipu_id, c.recorded_order, c.total_value, c.color_pattern,
               c.value_status, c.color_status, c.okr_level, c.parent_cord_id,
               c.okr_classification, c.okr_group_id, c.group_spacing_cm,
               m.TERMINATION, m.ATTACHMENT_TYPE, m.TWIST, m.FIBER
        FROM cord c
        LEFT JOIN all_meta m ON c.cord_id = m.cord_id AND c.quipu_id = m.quipu_id
        WHERE c.record_index = 1
    """).fetchall()

    # 3. Accepted knots (joined to okr_knot / as1_as9_knot) for record_index=1
    knot_rows = cur.execute("""
        WITH raw_k AS (
            SELECT 'okr:cord:' || CORD_ID AS cord_id, KNOT_ID, quipu_id,
                   TYPE_CODE, DIRECTION, NUM_TURNS, CLUSTER_ID, CLUSTER_ORDINAL, KNOT_ORDINAL
            FROM okr_knot
            UNION ALL
            SELECT 'as1_as9:cord:' || CORD_ID AS cord_id, KNOT_ID, quipu_id,
                   TYPE_CODE, DIRECTION, NUM_TURNS, CLUSTER_ID, CLUSTER_ORDINAL, KNOT_ORDINAL
            FROM as1_as9_knot
        )
        SELECT ak.cord_id, ak.quipu_id, k.TYPE_CODE, k.DIRECTION, k.NUM_TURNS,
               k.CLUSTER_ID, k.CLUSTER_ORDINAL, k.KNOT_ORDINAL
        FROM accepted_knot ak
        JOIN cord c ON ak.cord_id = c.cord_id
        JOIN raw_k k ON ak.cord_id = k.cord_id AND ak.okr_knot_id = k.KNOT_ID AND ak.quipu_id = k.quipu_id
        WHERE c.record_index = 1
    """).fetchall()

    # Also audit ALL raw knots in full corpus (for TF / rare knots outside clean universe)
    full_rare_knots = cur.execute("""
        WITH raw_k AS (
            SELECT 'okr:cord:' || CORD_ID AS cord_id, quipu_id, TYPE_CODE, DIRECTION FROM okr_knot
            UNION ALL
            SELECT 'as1_as9:cord:' || CORD_ID AS cord_id, quipu_id, TYPE_CODE, DIRECTION FROM as1_as9_knot
        )
        SELECT k.TYPE_CODE, k.quipu_id, COUNT(*)
        FROM cord c
        JOIN raw_k k ON c.cord_id = k.cord_id AND c.quipu_id = k.quipu_id
        WHERE c.record_index = 1
        GROUP BY k.TYPE_CODE, k.quipu_id
    """).fetchall()

    conn.close()

    knots_by_cord = defaultdict(list)
    for cid, qid, tcode, direc, nturns, cl_id, cl_ord, k_ord in knot_rows:
        knots_by_cord[cid].append(dict(
            type_code=(tcode or "").strip(),
            direction=(direc or "").strip(),
            num_turns=nturns,
            cluster_id=cl_id,
            cluster_ord=cl_ord,
            knot_ord=k_ord,
        ))

    cords_by_quipu = defaultdict(list)
    cord_by_id = {}
    for r in cord_rows:
        (cid, qid, rec_ord, tot_val, col_pat, val_stat, col_stat,
         lvl, parent_id, okr_cls, grp_id, spacing, term, attach, twist, fiber) = r
        # CRITICAL RULE: NEVER treat NULL (no_knots) as 0 in numeric values!
        pos_val = int(tot_val) if (val_stat == "available" and tot_val is not None and int(tot_val) > 0) else None
        rec = dict(
            cord_id=cid, quipu_id=qid, recorded_order=rec_ord,
            total_value=tot_val, pos_val=pos_val,
            value_status=val_stat, color_pattern=col_pat, color_status=col_stat,
            cinfo=classify_color(col_pat), okr_level=lvl, parent_cord_id=parent_id,
            okr_classification=okr_cls, okr_group_id=grp_id, group_spacing_cm=spacing,
            termination=term, attachment=(attach or "").strip(),
            twist=(twist or "").strip(), fiber=(fiber or "").strip(),
            knots=knots_by_cord.get(cid, []),
        )
        cords_by_quipu[qid].append(rec)
        cord_by_id[cid] = rec

    # Filter to standard clean intact universe
    clean_quipus = {}
    for qid, clist in sorted(cords_by_quipu.items()):
        if qid in EXCLUDED_H002:
            continue
        l1 = [c for c in clist if c["okr_level"] == 1]
        if len(l1) < 12:
            continue
        n_b = sum(1 for c in l1 if c["termination"] == "B")
        if (n_b / len(l1)) > 0.25:
            continue
        clean_quipus[qid] = clist

    # Load QU1001 (Modelo Huánuco)
    huanuco_cords = []
    with open(HUANUCO_CSV, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            val = int(row["total_value"]) if row["total_value"] else None
            lvl = int(row["okr_level"])
            huanuco_cords.append(dict(
                cord_id=row["cord_id"], quipu_id="QU1001",
                recorded_order=int(row["recorded_order"]),
                total_value=val, pos_val=val if (val is not None and val > 0) else None,
                value_status=row["value_status"], color_pattern=row["color_pattern"],
                color_status=row["color_status"], cinfo=classify_color(row["color_pattern"]),
                okr_level=lvl, parent_cord_id=row["parent_cord_id"] or None,
                okr_classification=None, okr_group_id=None,
                group_spacing_cm=float(row["group_spacing_cm"]) if row["group_spacing_cm"] else None,
                termination="K", attachment="", twist="", fiber="", knots=[],
            ))

    return clean_quipus, cord_by_id, qmeta, huanuco_cords, full_rare_knots


# =============================================================================
# CLASIFICACIÓN GEOGRÁFICA TRANSPARENTE (SIERRA vs COSTA vs DESCONOCIDO)
# =============================================================================

def classify_geography(raw_prov, raw_reg):
    """
    Transparent, strict rule-based provenance classifier using ONLY PROVENANCE & REGION.
    Never invents provenance from museum location alone.
    Returns (macro_region, site_group, is_lima_ica_focus).
    """
    p = (raw_prov or "").strip().strip('"').strip()
    r = (raw_reg or "").strip().strip('"').strip()
    pl = p.lower()
    rl = r.lower()

    # 1. Explicit SIERRA
    if "leymebamba" in pl or "chachapoyas" in rl or "chachapoyas" in pl:
        return "SIERRA", "Leymebamba", False
    if any(k in pl or k in rl for k in ["cuzco", "cusco", "ayacucho", "huanuco", "huánuco", "puno", "cajamarca", "apurimac", "junin"]):
        return "SIERRA", p or r, False

    # 2. Explicit COSTA (specific sites & coastal regions)
    if "pachacamac" in pl or "pachacmac" in pl:
        return "COSTA", "Pachacamac", True
    if "huaquerones" in pl or "puruchuco" in rl or "puruchuco" in pl:
        return "COSTA", "Puruchuco/Huaquerones", True
    if "armatambo" in pl:
        return "COSTA", "Armatambo", True
    if "incahuasi" in pl:
        return "COSTA", "Incahuasi", True
    if any(k in pl or k in rl for k in ["arica", "lluta", "mollepampa", "playa miller"]):
        return "COSTA", "Arica/Lluta", False
    if any(k in pl for k in ["ocucaje", "callango", "ullujalla", "ullujaya"]) or re.search(r"\bica\b", pl):
        return "COSTA", "Ica", True
    if "nazca" in pl or "atarco" in pl or "nazca" in rl:
        return "COSTA", "Nazca", True
    if "paracas" in pl:
        return "COSTA", "Paracas", True
    if "pisco" in pl or "tambo colorado" in pl:
        return "COSTA", "Pisco", True
    if "santa" == pl:
        return "COSTA", "Santa", False
    if "chancay" in pl or "huando" in pl:
        return "COSTA", "Chancay", True
    if "huacho" in pl or "huaura" in pl:
        return "COSTA", "Huacho/Huaura", True
    if "cajamarquilla" in pl:
        return "COSTA", "Cajamarquilla", True
    if "chuquitanta" in pl:
        return "COSTA", "Chuquitanta", True
    if "marquez" in pl:
        return "COSTA", "Marquez", True
    if "lima" in pl:  # Huaca Perez Lima, Pueblo Libre Lima, near Lima
        return "COSTA", "Lima_otros", True
    if "acari" in pl:
        return "COSTA", "Acari", False
    if "costa sur" in pl or "south coast" in rl:
        return "COSTA", "Costa_Sur_gen", True
    if "central coast" in pl or "central coast" in rl:
        return "COSTA", "Costa_Central_gen", True

    # 3. Unknown / Ambiguous (empty, 'unknown', 'Peru', 'Aankoop', 'Inka, Late Horizon' without site)
    return "DESCONOCIDO", "Sin_procedencia", False


# =============================================================================
# 6C.1 — ESPECTRO PLANIFICACIÓN ESTATAL VS EJECUCIÓN ORGÁNICA (BENFORD + TERMINALES)
# =============================================================================

def analyze_6c1(clean_quipus, qmeta, huanuco_cords):
    print("\n" + "=" * 88)
    print("6C.1 — ESPECTRO PLANIFICACIÓN ESTATAL VS EJECUCIÓN LOCAL (BENFORD + DÍGITOS TERMINALES)")
    print("=" * 88)

    all_items = list(clean_quipus.items()) + [("QU1001", huanuco_cords)]
    records = []

    for qid, clist in all_items:
        l1 = [c for c in clist if c["okr_level"] == 1]
        n_l1 = len(l1)
        n_broken = sum(1 for c in l1 if c["termination"] == "B")
        frac_broken = n_broken / n_l1 if n_l1 else np.nan
        pos_vals = [c["pos_val"] for c in l1 if c["pos_val"] is not None]
        n_pos = len(pos_vals)
        vals_ge10 = [v for v in pos_vals if v >= 10]
        n_ge10 = len(vals_ge10)
        n_no_knots = sum(1 for c in l1 if c["value_status"] == "no_knots")

        if qid == "QU1001":
            macro, site, lima_ica = "MODELO_HUANUCO", "Huanuco_1549", False
            alias, series, museum, raw_prov = "QU1001", "MODELO", "Etnohistorico (1549)", "Huanuco"
        else:
            m = qmeta[qid]
            macro, site, lima_ica = classify_geography(m["raw_prov"], m["raw_reg"])
            alias, series, museum, raw_prov = m["alias"], m["series"], m["museum"], (m["raw_prov"] or "")

        if n_pos < 10:
            continue

        # Benford on all positive values AND on values >= 10
        b_all = benford_metrics(pos_vals, n_mc=2000, rng=RNG)
        b_ge10 = benford_metrics(vals_ge10, n_mc=2000, rng=RNG) if n_ge10 >= 10 else None

        # Terminal digits on values >= 10
        if n_ge10 > 0:
            k_m10 = sum(1 for v in vals_ge10 if v % 10 == 0)
            k_m5 = sum(1 for v in vals_ge10 if v % 5 == 0)
            k_m20 = sum(1 for v in vals_ge10 if v % 20 == 0)
            k_m50 = sum(1 for v in vals_ge10 if v % 50 == 0)
            k_m100 = sum(1 for v in vals_ge10 if v % 100 == 0)
            frac_m10 = k_m10 / n_ge10
            frac_m5 = k_m5 / n_ge10
            frac_m20 = k_m20 / n_ge10
            frac_m50 = k_m50 / n_ge10
            frac_m100 = k_m100 / n_ge10
            p_m10 = float(stats.binomtest(k_m10, n_ge10, 0.10, alternative="greater").pvalue)
            p_m5 = float(stats.binomtest(k_m5, n_ge10, 0.20, alternative="greater").pvalue)
            p_m20 = float(stats.binomtest(k_m20, n_ge10, 0.05, alternative="greater").pvalue)
            p_m50 = float(stats.binomtest(k_m50, n_ge10, 0.02, alternative="greater").pvalue)
            p_m100 = float(stats.binomtest(k_m100, n_ge10, 0.01, alternative="greater").pvalue)
        else:
            k_m10 = k_m5 = k_m20 = k_m50 = k_m100 = 0
            frac_m10 = frac_m5 = frac_m20 = frac_m50 = frac_m100 = np.nan
            p_m10 = p_m5 = p_m20 = p_m50 = p_m100 = 1.0

        uniq_ratio = len(set(pos_vals)) / n_pos
        compression = 1.0 - uniq_ratio
        uniq_ge10 = (len(set(vals_ge10)) / n_ge10) if n_ge10 > 0 else np.nan
        comp_ge10 = (1.0 - uniq_ge10) if n_ge10 > 0 else 0.0

        med_val = float(np.median(pos_vals))
        max_val = int(max(pos_vals))
        sum_val = int(sum(pos_vals))

        # Transparent composite Planning Index I_plan in [0, 1]:
        # Requires decimal/macro scale (n_ge10 >= 5); otherwise tally/small-count -> I_plan = 0.0
        if n_ge10 >= 5:
            c_m10 = max(0.0, min(1.0, (frac_m10 - 0.10) / 0.90))
            c_m20 = max(0.0, min(1.0, (frac_m20 - 0.05) / 0.95))
            c_comp = max(0.0, min(1.0, comp_ge10))
            p_benf_use = b_ge10["p_g_mc"] if b_ge10 is not None else b_all["p_g_mc"]
            c_benf = max(0.0, min(1.0, 1.0 - p_benf_use))
            # Scale factor penalizes tiny n_ge10 (5..9) linearly up to 1.0 at n_ge10>=10
            scale = min(1.0, n_ge10 / 10.0)
            # Roundness dominates (60%) + quota compression (20%) + calibrated Benford departure (20%)
            i_plan = scale * (0.40 * c_m10 + 0.20 * c_m20 + 0.20 * c_comp + 0.20 * c_benf)
        else:
            c_m10 = c_m20 = c_comp = c_benf = 0.0
            i_plan = 0.0

        records.append(dict(
            quipu_id=qid, alias=alias, series=series, macro=macro, site=site,
            lima_ica=lima_ica, museum=museum, raw_prov=raw_prov,
            n_l1=n_l1, frac_broken=frac_broken, n_pos=n_pos, n_ge10=n_ge10,
            n_no_knots=n_no_knots, med_val=med_val, max_val=max_val, sum_val=sum_val,
            mad_all=b_all["mad"], g_all=b_all["g_stat"], chi2_all=b_all["chi2"],
            p_benf_all_mc=b_all["p_g_mc"], p_benf_all_asymp=b_all["p_g_asymp"],
            mad_ge10=b_ge10["mad"] if b_ge10 else np.nan,
            g_ge10=b_ge10["g_stat"] if b_ge10 else np.nan,
            chi2_ge10=b_ge10["chi2"] if b_ge10 else np.nan,
            p_benf_ge10_mc=b_ge10["p_g_mc"] if b_ge10 else np.nan,
            p_benf_ge10_asymp=b_ge10["p_g_asymp"] if b_ge10 else np.nan,
            k_m10=k_m10, frac_m10=frac_m10, p_m10=p_m10,
            k_m5=k_m5, frac_m5=frac_m5, p_m5=p_m5,
            k_m20=k_m20, frac_m20=frac_m20, p_m20=p_m20,
            k_m50=k_m50, frac_m50=frac_m50, p_m50=p_m50,
            k_m100=k_m100, frac_m100=frac_m100, p_m100=p_m100,
            uniq_ratio=uniq_ratio, compression=compression, comp_ge10=comp_ge10,
            c_m10=c_m10, c_m20=c_m20, c_comp=c_comp, c_benf=c_benf, i_plan=i_plan,
            sample_vals=pos_vals[:15],
        ))

    # Compute BH-FDR separately on archaeological corpus (>=15 primary, and >=10 sensitivity)
    arch_15 = [r for r in records if r["quipu_id"] != "QU1001" and r["n_pos"] >= 15]
    arch_10 = [r for r in records if r["quipu_id"] != "QU1001" and r["n_pos"] >= 10]
    huanuco = [r for r in records if r["quipu_id"] == "QU1001"][0]

    def assign_regimes(subset):
        q_m10 = bh_fdr([r["p_m10"] if r["n_ge10"] >= 5 else np.nan for r in subset])
        q_m5 = bh_fdr([r["p_m5"] if r["n_ge10"] >= 5 else np.nan for r in subset])
        q_benf_ge10 = bh_fdr([r["p_benf_ge10_mc"] for r in subset])
        q_benf_all = bh_fdr([r["p_benf_all_mc"] for r in subset])
        for i, r in enumerate(subset):
            r["q_m10"] = float(q_m10[i]) if np.isfinite(q_m10[i]) else np.nan
            r["q_m5"] = float(q_m5[i]) if np.isfinite(q_m5[i]) else np.nan
            r["q_benf_ge10"] = float(q_benf_ge10[i]) if np.isfinite(q_benf_ge10[i]) else np.nan
            r["q_benf_all"] = float(q_benf_all[i]) if np.isfinite(q_benf_all[i]) else np.nan

            # Regime classification:
            # 1) TALLY / BAJA MAGNITUD: n_ge10 < 5 (purely small counts 1..9)
            # 2) PLANIFICACION_FUERTE: n_ge10 >= 5, frac_m10 >= 0.50, q_m10 < 0.05
            # 3) PLANIFICACION_MODERADA: n_ge10 >= 5, 0.30 <= frac_m10 < 0.50, q_m10 < 0.05
            # 4) INTERMEDIO_NO_BENFORD: n_ge10 >= 5, not Planning, but (q_m10 < 0.05 or q_m5 < 0.05 or q_benf_ge10 < 0.05 or q_benf_all < 0.05)
            # 5) EJECUCION_ORGANICA: n_ge10 >= 5, compatible with Benford (q_benf >= 0.05) and low roundness (q_m10 >= 0.05, q_m5 >= 0.05)
            if r["n_ge10"] < 5:
                reg = "TALLY_BAJA_MAG"
            elif np.isfinite(r["q_m10"]) and r["q_m10"] < 0.05 and r["frac_m10"] >= 0.50:
                reg = "PLANIFICACION_FUERTE"
            elif np.isfinite(r["q_m10"]) and r["q_m10"] < 0.05 and r["frac_m10"] >= 0.30:
                reg = "PLANIFICACION_MOD"
            elif (
                (np.isfinite(r["q_m10"]) and r["q_m10"] < 0.05)
                or (np.isfinite(r["q_m5"]) and r["q_m5"] < 0.05)
                or (np.isfinite(r["q_benf_ge10"]) and r["q_benf_ge10"] < 0.05)
                or (np.isfinite(r["q_benf_all"]) and r["q_benf_all"] < 0.05)
            ):
                reg = "INTERMEDIO_NO_BENFORD"
            else:
                reg = "EJECUCION_ORGANICA"
            r["regime"] = reg

    assign_regimes(arch_10)
    # Re-assign FDR specifically on primary n_pos >= 15
    assign_regimes(arch_15)

    # Also compute pooled Benford across all clean L1 values >= 10 vs QU1001
    pooled_ge10 = [c["pos_val"] for qid, clist in clean_quipus.items() for c in clist
                   if c["okr_level"] == 1 and c["pos_val"] is not None and c["pos_val"] >= 10]
    pooled_all = [c["pos_val"] for qid, clist in clean_quipus.items() for c in clist
                  if c["okr_level"] == 1 and c["pos_val"] is not None]
    pb_ge10 = benford_metrics(pooled_ge10, n_mc=2000, rng=RNG)
    pb_all = benford_metrics(pooled_all, n_mc=2000, rng=RNG)
    print(f"\n[POOLED CORPUS LIMPIO]")
    print(f"  Todos L1 > 0  (N={pb_all['n']}): MAD={pb_all['mad']:.5f}, G={pb_all['g_stat']:.1f}, digits={pb_all['digit_counts']}")
    print(f"  L1 >= 10      (N={pb_ge10['n']}): MAD={pb_ge10['mad']:.5f}, G={pb_ge10['g_stat']:.1f}, digits={pb_ge10['digit_counts']}")
    pooled_m10 = sum(1 for v in pooled_ge10 if v % 10 == 0) / len(pooled_ge10)
    pooled_m5 = sum(1 for v in pooled_ge10 if v % 5 == 0) / len(pooled_ge10)
    pooled_m20 = sum(1 for v in pooled_ge10 if v % 20 == 0) / len(pooled_ge10)
    pooled_m50 = sum(1 for v in pooled_ge10 if v % 50 == 0) / len(pooled_ge10)
    pooled_m100 = sum(1 for v in pooled_ge10 if v % 100 == 0) / len(pooled_ge10)
    print(f"  Redondez pooled (>=10): m10={100*pooled_m10:.2f}% (azar 10%), m5={100*pooled_m5:.2f}% (20%), "
          f"m20={100*pooled_m20:.2f}% (5%), m50={100*pooled_m50:.2f}% (2%), m100={100*pooled_m100:.2f}% (1%)")

    # Summary by regime for primary (>=15) and sensitivity (>=10) and Lima/Ica sites
    for label, sub in [
        ("PRIMARIO (n_pos >= 15)", arch_15),
        ("SENSIBILIDAD (n_pos >= 10)", arch_10),
        ("LIMA+ICA (sitios foco, n_pos >= 15)", [r for r in arch_15 if r["lima_ica"]]),
        ("SOLO PACHACAMAC+PURUCHUCO+ARMATAMBO+ICA+NAZCA+INCAHUASI (>=15)",
         [r for r in arch_15 if r["site"] in {"Pachacamac", "Puruchuco/Huaquerones", "Armatambo", "Ica", "Nazca", "Incahuasi"}]),
    ]:
        c = Counter(r["regime"] for r in sub)
        n = len(sub)
        n_ge10_ok = sum(1 for r in sub if r["n_ge10"] >= 10)
        n_benf_ok = sum(1 for r in sub if r["n_ge10"] >= 10 and r["p_benf_ge10_mc"] >= 0.05)
        n_m10_low = sum(1 for r in sub if r["n_ge10"] >= 5 and r["frac_m10"] < 0.30)
        print(f"\n[{label}] N={n} (con n_ge10>=10: {n_ge10_ok})")
        for reg in ["PLANIFICACION_FUERTE", "PLANIFICACION_MOD", "INTERMEDIO_NO_BENFORD", "EJECUCION_ORGANICA", "TALLY_BAJA_MAG"]:
            print(f"  {reg:24s}: {c[reg]:3d} ({100*c[reg]/max(n,1):5.1f}%)")
        n_exec_tot = c["EJECUCION_ORGANICA"] + c["TALLY_BAJA_MAG"]
        n_plan_tot = c["PLANIFICACION_FUERTE"] + c["PLANIFICACION_MOD"]
        print(f"  --> Ejecución Orgánica + Tally: {n_exec_tot}/{n} ({100*n_exec_tot/max(n,1):.1f}%) | "
              f"Planificación (Fuerte+Mod): {n_plan_tot}/{n} ({100*n_plan_tot/max(n,1):.1f}%)")
        print(f"  --> Benford p_MC>=0.05 (entre n_ge10>=10): {n_benf_ok}/{n_ge10_ok} ({100*n_benf_ok/max(n_ge10_ok,1):.1f}%)")

    # Breakdown by each of the 6 key Lima/Ica sites + Leymebamba
    print("\n[DESGLOSE POR SITIO (n_pos >= 15)]")
    for sname in ["Pachacamac", "Ica", "Puruchuco/Huaquerones", "Incahuasi", "Nazca", "Armatambo", "Leymebamba"]:
        sub = [r for r in arch_15 if r["site"] == sname]
        c = Counter(r["regime"] for r in sub)
        med_ip = float(np.median([r["i_plan"] for r in sub])) if sub else np.nan
        med_m10 = float(np.nanmedian([r["frac_m10"] for r in sub])) if sub else np.nan
        print(f"  {sname:22s}: N={len(sub):2d} | PlanF={c['PLANIFICACION_FUERTE']:2d} PlanM={c['PLANIFICACION_MOD']:2d} "
              f"Interm={c['INTERMEDIO_NO_BENFORD']:2d} EjecOrg={c['EJECUCION_ORGANICA']:2d} Tally={c['TALLY_BAJA_MAG']:2d} "
              f"| med_I_plan={med_ip:.3f} med_m10={100*med_m10:4.1f}%")

    # Rank arch_15 by I_plan descending
    ranked_15 = sorted(arch_15, key=lambda r: (-r["i_plan"], -r["frac_m10"] if np.isfinite(r["frac_m10"]) else 0.0))
    rank_map_15 = {r["quipu_id"]: i + 1 for i, r in enumerate(ranked_15)}

    print("\n[QU1001 (MODELO HUÁNUCO) — BENCHMARK]")
    print(f"  QU1001: n_pos={huanuco['n_pos']}, n_ge10={huanuco['n_ge10']}, med={huanuco['med_val']:.0f}, "
          f"MAD(>=10)={huanuco['mad_ge10']:.4f}, G={huanuco['g_ge10']:.1f} (p_MC={fmt_p(huanuco['p_benf_ge10_mc'])}), "
          f"m10={100*huanuco['frac_m10']:.1f}% (p={fmt_p(huanuco['p_m10'])}), m5={100*huanuco['frac_m5']:.1f}%, "
          f"m20={100*huanuco['frac_m20']:.1f}%, m50={100*huanuco['frac_m50']:.1f}%, m100={100*huanuco['frac_m100']:.1f}%, "
          f"uniq={huanuco['uniq_ratio']:.3f}, I_plan={huanuco['i_plan']:.4f}")

    print("\n[TOP 20 QUIPUS ARQUEOLÓGICOS POR ÍNDICE DE PLANIFICACIÓN I_plan (n_pos >= 15)]")
    for i, r in enumerate(ranked_15[:20], 1):
        print(
            f"  #{i:2d} {r['quipu_id']} ({r['alias']:7s}) [{r['site']:18s}] | n_pos={r['n_pos']:3d} n>=10={r['n_ge10']:3d} "
            f"brk={100*r['frac_broken']:4.1f}% | I_plan={r['i_plan']:.3f} | "
            f"m10={100*r['frac_m10']:5.1f}% (q={fmt_p(r['q_m10'])}) m5={100*r['frac_m5']:5.1f}% m20={100*r['frac_m20']:4.1f}% "
            f"m100={100*r['frac_m100']:4.1f}% | MAD10={r['mad_ge10']:.3f} pB10={fmt_p(r['p_benf_ge10_mc'])} "
            f"| uniq={r['uniq_ratio']:.2f} | {r['regime']} | vals={r['sample_vals'][:8]}"
        )

    # Strict macro-scale Top 15 (requiring n_ge10 >= 15, avoiding low-count inflation, and auditing Large integrity)
    ranked_ge15 = [r for r in ranked_15 if r["n_ge10"] >= 15]
    print(f"\n[TOP 15 MACRO-ESCALA GENUINOS (n_ge10 >= 15, N_eval={len(ranked_ge15)}, auditados en Large)]")
    for i, r in enumerate(ranked_ge15[:15], 1):
        clist = clean_quipus[r["quipu_id"]]
        l1 = [c for c in clist if c["okr_level"] == 1]
        vstat = Counter(c["value_status"] for c in l1)
        n_grp = len({c["okr_group_id"] for c in l1 if c["okr_group_id"] is not None})
        print(
            f"  #{i:2d} {r['quipu_id']} ({r['alias']:13s}) [{r['site']:16s}] | L1={r['n_l1']:3d} grp={n_grp:2d} "
            f"n>=10={r['n_ge10']:3d} med={r['med_val']:5.0f} brk={100*r['frac_broken']:4.1f}% | "
            f"I_plan={r['i_plan']:.3f} m10={100*r['frac_m10']:5.1f}% m20={100*r['frac_m20']:4.1f}% "
            f"m100={100*r['frac_m100']:4.1f}% MAD10={r['mad_ge10']:.3f} pB10={fmt_p(r['p_benf_ge10_mc'])} "
            f"| vstat={dict(vstat)} | mus={r['museum'][:30]}"
        )

    # Specific target quipus check
    targets = ["QU1001", "QU0552", "QU0184", "QU0242", "QU0051", "QU0032", "QU0131", "QU0488", "QU0499", "QU0240", "QU0244"]
    rec_by_id = {r["quipu_id"]: r for r in records}
    print("\n[POSICIÓN DE QUIPUS DE REFERENCIA]")
    for qid in targets:
        r = rec_by_id.get(qid)
        if not r:
            print(f"  {qid}: NO EVALUADO (n_pos < 10 o fuera de universo limpio)")
            continue
        rk = rank_map_15.get(qid, "N/A(n<15)")
        print(
            f"  {qid} ({r['alias']:7s}) [{r['site']:18s}] | rank_15={str(rk):>4s}/{len(ranked_15)} | "
            f"n_pos={r['n_pos']:3d} n>=10={r['n_ge10']:3d} med={r['med_val']:5.0f} | I_plan={r['i_plan']:.3f} | "
            f"m10={100*(r['frac_m10'] if np.isfinite(r['frac_m10']) else 0):5.1f}% (q={fmt_p(r.get('q_m10'))}) "
            f"m5={100*(r['frac_m5'] if np.isfinite(r['frac_m5']) else 0):5.1f}% "
            f"m20={100*(r['frac_m20'] if np.isfinite(r['frac_m20']) else 0):4.1f}% | "
            f"MAD10={r['mad_ge10'] if np.isfinite(r['mad_ge10']) else -1:.3f} pB10={fmt_p(r['p_benf_ge10_mc'])} | "
            f"uniq={r['uniq_ratio']:.2f} | {r.get('regime', 'BENCHMARK')}"
        )

    return rec_by_id, arch_15, arch_10, huanuco, ranked_15, rank_map_15


# =============================================================================
# 6C.2 — CONTRASTE BINARIO SIERRA VS COSTA + PAN-IMPERIALIDAD DE H-007
# =============================================================================

def run_h007_battery(subset_quipus, cord_by_id, label, n_perm=1999):
    """Run the 5 core H-007 tests on a geographic subset of clean quipus."""
    # Group L1 cords into OKR groups
    quipu_groups = {}
    for qid, clist in subset_quipus.items():
        l1 = sorted([c for c in clist if c["okr_level"] == 1], key=lambda x: x["recorded_order"])
        gmap = defaultdict(list)
        for c in l1:
            if c["okr_group_id"] is not None:
                gmap[c["okr_group_id"]].append(c)
        quipu_groups[qid] = list(gmap.values())

    def group_pos_test(feat_fn, pos_fn, min_m=3, restrict_fn=None):
        tables = []
        q_diffs = []
        for qid, groups in quipu_groups.items():
            q_obs = q_exp = 0.0
            q_inf = False
            for g in groups:
                m = len(g)
                if m < min_m:
                    continue
                colored = [(i, c) for i, c in enumerate(g)
                           if c["cinfo"] is not None and (restrict_fn is None or restrict_fn(c))]
                if len(colored) < min_m:
                    continue
                a = b = cc = d = 0
                for i, cord in colored:
                    f = feat_fn(cord)
                    p = pos_fn(i, m)
                    if f and p:
                        a += 1
                    elif f and not p:
                        b += 1
                    elif not f and p:
                        cc += 1
                    else:
                        d += 1
                tables.append((a, b, cc, d))
                ng = a + b + cc + d
                if (a + b) > 0 and (cc + d) > 0 and (a + cc) > 0 and (b + d) > 0:
                    q_inf = True
                    q_obs += a
                    q_exp += (a + b) * (a + cc) / ng
            if q_inf:
                q_diffs.append(q_obs - q_exp)
        return cmh_test(tables), wilcoxon_safe(q_diffs)

    # 1) W solid at group opening (pos=1, m>=3)
    res_w_open = group_pos_test(lambda c: c["cinfo"]["is_w_solid"], lambda i, m: i == 0, min_m=3)
    # 2) ':' barber-pole at group closing (pos=m, m>=3)
    res_col_close = group_pos_test(lambda c: c["cinfo"]["has_colon"], lambda i, m: i == m - 1, min_m=3)
    # 2b) ':' barber-pole at group closing excluding W solid (vs non-W solids/other)
    res_col_close_now = group_pos_test(
        lambda c: c["cinfo"]["has_colon"], lambda i, m: i == m - 1, min_m=3,
        restrict_fn=lambda c: not c["cinfo"]["is_w_solid"]
    )
    # 3) '-' mottled at edges (1 or m, m>=3) -> expect OR < 1 (interior preference)
    res_dash_edge = group_pos_test(lambda c: c["cinfo"]["has_dash"], lambda i, m: (i == 0 or i == m - 1), min_m=3)

    # 4) KB enrichment & W depletion in L2/L3+ vs L1 (intra-quipu CMH)
    def sub_color_test(feat_fn, lvl_fn):
        tables = []
        q_diffs = []
        for qid, clist in subset_quipus.items():
            sub_c = [c for c in clist if lvl_fn(c) and c["cinfo"] is not None]
            l1_c = [c for c in clist if c["okr_level"] == 1 and c["cinfo"] is not None]
            if not sub_c or not l1_c:
                continue
            a = sum(1 for c in sub_c if feat_fn(c))
            b = len(sub_c) - a
            cc = sum(1 for c in l1_c if feat_fn(c))
            d = len(l1_c) - cc
            tables.append((a, b, cc, d))
            if (a + cc) > 0 and (b + d) > 0:
                q_diffs.append(a / len(sub_c) - cc / len(l1_c))
        return cmh_test(tables), wilcoxon_safe(q_diffs)

    res_kb_sub = sub_color_test(lambda c: c["cinfo"]["is_kb_solid"], lambda c: c["okr_level"] >= 2)
    res_w_sub = sub_color_test(lambda c: c["cinfo"]["is_w_solid"], lambda c: c["okr_level"] >= 2)

    # 5) Local coupling Color <-> R/V (within-quipu G-stat vs n_perm permutations)
    def local_coupling_test(bin_fn):
        mixed = {}
        for qid, clist in subset_quipus.items():
            sub = []
            for c in clist:
                if c["okr_level"] != 1 or c["cinfo"] is None:
                    continue
                bv = bin_fn(c)
                if bv is not None:
                    sub.append((c["cinfo"]["raw"], bv))
            n1 = sum(b for _, b in sub)
            n0 = len(sub) - n1
            if n1 >= 2 and n0 >= 2 and len(set(col for col, _ in sub)) >= 2:
                mixed[qid] = sub
        if not mixed:
            return dict(n_q=0, n_cords=0, g_obs=0.0, g_exp=0.0, ratio=np.nan, z=np.nan, p=np.nan, n_sig=0)
        obs_tot = 0.0
        perm_tot = np.zeros(n_perm, dtype=float)
        p_per_q = []
        n_cords = 0
        for qid, sub in mixed.items():
            cols = [x[0] for x in sub]
            cmap = {col: i for i, col in enumerate(sorted(set(cols)))}
            xc = np.array([cmap[col] for col in cols], dtype=np.int32)
            yc = np.array([x[1] for x in sub], dtype=np.int32)
            n_cords += len(yc)
            g_obs = mutual_info_gstat(xc, yc)
            obs_tot += g_obs
            gp = np.empty(n_perm, dtype=float)
            for b in range(n_perm):
                gp[b] = mutual_info_gstat(xc, RNG.permutation(yc))
            perm_tot += gp
            p_per_q.append((np.sum(gp >= g_obs - 1e-12) + 1) / (n_perm + 1))
        g_exp = float(np.mean(perm_tot))
        sd = float(np.std(perm_tot))
        z = (obs_tot - g_exp) / sd if sd > 0 else 0.0
        p = float((np.sum(perm_tot >= obs_tot - 1e-12) + 1) / (n_perm + 1))
        qv = bh_fdr(p_per_q)
        return dict(
            n_q=len(mixed), n_cords=n_cords, g_obs=obs_tot, g_exp=g_exp,
            ratio=obs_tot / max(g_exp, 1e-9), z=z, p=p,
            n_sig=int(np.sum(qv < 0.05)),
        )

    res_rv = local_coupling_test(lambda c: 1 if c["attachment"] == "R" else (0 if c["attachment"] == "V" else None))

    def dom_sz(c):
        ns = sum(1 for k in c["knots"] if k["direction"] == "S")
        nz = sum(1 for k in c["knots"] if k["direction"] == "Z")
        if ns > nz:
            return 1
        if nz > ns:
            return 0
        return None

    res_sz = local_coupling_test(dom_sz)

    print(f"\n  [{label} | N={len(subset_quipus)} quipus]")
    for nm, (cmh, wil) in [
        ("W_apertura (pos=1)", res_w_open),
        (":_cierre (pos=m)", res_col_close),
        (":_cierre (sin W)", res_col_close_now),
        ("-_borde (interior<1)", res_dash_edge),
        ("KB en L2/L3+ vs L1", res_kb_sub),
        ("W en L2/L3+ vs L1", res_w_sub),
    ]:
        print(
            f"    {nm:22s} | strata={cmh['n_inf']:4d} | OR={cmh['or_val']:6.3f} "
            f"[{cmh['ci_lo']:5.3f},{cmh['ci_hi']:6.3f}] p_CMH={fmt_p(cmh['p']):>9s} | "
            f"q={wil['n']:3d} (+{wil['n_pos']}/-{wil['n_neg']}) p_Wil={fmt_p(wil['p']):>9s}"
        )
    print(
        f"    {'Color <-> R/V':22s} | q_mix={res_rv['n_q']:3d} (c={res_rv['n_cords']:4d}) | "
        f"G={res_rv['g_obs']:7.1f} vs {res_rv['g_exp']:6.1f} ({res_rv['ratio']:.2f}x) "
        f"z={res_rv['z']:+6.2f} p={fmt_p(res_rv['p']):>8s} FDR<0.05: {res_rv['n_sig']}"
    )
    print(
        f"    {'Color <-> S/Z':22s} | q_mix={res_sz['n_q']:3d} (c={res_sz['n_cords']:4d}) | "
        f"G={res_sz['g_obs']:7.1f} vs {res_sz['g_exp']:6.1f} ({res_sz['ratio']:.2f}x) "
        f"z={res_sz['z']:+6.2f} p={fmt_p(res_sz['p']):>8s} FDR<0.05: {res_sz['n_sig']}"
    )

    return dict(
        n_quipus=len(subset_quipus),
        w_open=res_w_open, col_close=res_col_close, col_close_now=res_col_close_now,
        dash_edge=res_dash_edge, kb_sub=res_kb_sub, w_sub=res_w_sub,
        color_rv=res_rv, color_sz=res_sz,
    )


def analyze_6c2(clean_quipus, cord_by_id, qmeta, rec_by_id_6c1):
    print("\n" + "=" * 88)
    print("6C.2 — CONTRASTE BINARIO SIERRA VS COSTA + PAN-IMPERIALIDAD DE H-007")
    print("=" * 88)

    # 1. Exhaustive audit of ALL (raw_prov, raw_reg) in clean universe
    prov_table = defaultdict(lambda: dict(count=0, series=Counter(), macro="", site=""))
    macro_groups = defaultdict(dict)
    site_groups = defaultdict(dict)

    for qid, clist in clean_quipus.items():
        m = qmeta[qid]
        macro, site, _ = classify_geography(m["raw_prov"], m["raw_reg"])
        key = (m["raw_prov"] or "", m["raw_reg"] or "")
        prov_table[key]["count"] += 1
        prov_table[key]["series"][m["series"]] += 1
        prov_table[key]["macro"] = macro
        prov_table[key]["site"] = site
        macro_groups[macro][qid] = clist
        site_groups[site][qid] = clist

    print("\n[INVENTARIO EXHAUSTIVO DE PROCEDENCIAS (356 QUIPUS LIMPIOS)]")
    for macro in ["SIERRA", "COSTA", "DESCONOCIDO"]:
        ser_tot = Counter(qmeta[qid]["series"] for qid in macro_groups[macro])
        print(f"  >> {macro:12s}: N={len(macro_groups[macro]):3d} | series={dict(ser_tot)}")

    print("\n  Tabla completa (PROVENANCE | REGION -> Macro / Sitio | N | Series):")
    for (rp, rr), info in sorted(prov_table.items(), key=lambda x: (x[1]["macro"], -x[1]["count"], x[0])):
        print(f"    {info['macro']:11s} | {info['site']:22s} | N={info['count']:3d} | "
              f"ser={dict(info['series'])} | prov={rp!r} | reg={rr!r}")

    # 2. Compute per-quipu structural, constructive, numeric, and closing-block metrics
    q_feats = {}
    for qid, clist in clean_quipus.items():
        l1 = sorted([c for c in clist if c["okr_level"] == 1], key=lambda x: x["recorded_order"])
        n_l1 = len(l1)
        n_l2 = sum(1 for c in clist if c["okr_level"] == 2)
        n_l3p = sum(1 for c in clist if c["okr_level"] >= 3)

        gmap = defaultdict(list)
        for c in l1:
            if c["okr_group_id"] is not None:
                gmap[c["okr_group_id"]].append(c)
        groups = list(gmap.values())
        n_groups = len(groups)
        mean_grp_sz = float(np.mean([len(g) for g in groups])) if n_groups > 0 else np.nan
        l2_l1_ratio = n_l2 / n_l1
        has_l3p = 1.0 if n_l3p > 0 else 0.0

        # Constructive: R/V on L1
        n_r = sum(1 for c in l1 if c["attachment"] == "R")
        n_v = sum(1 for c in l1 if c["attachment"] == "V")
        if (n_r + n_v) >= 5:
            r_frac = n_r / (n_r + n_v)
            rv_mix = min(n_r, n_v) / (n_r + n_v)
            rv_bipart = 1.0 if (n_r >= 2 and n_v >= 2) else 0.0
        else:
            r_frac = rv_mix = rv_bipart = np.nan

        # Constructive: S/Z across all accepted knots of L1 cords
        n_s = sum(1 for c in l1 for k in c["knots"] if k["direction"] == "S")
        n_z = sum(1 for c in l1 for k in c["knots"] if k["direction"] == "Z")
        if (n_s + n_z) >= 5:
            s_frac = n_s / (n_s + n_z)
            sz_mix = min(n_s, n_z) / (n_s + n_z)
            sz_bipart = 1.0 if (n_s >= 2 and n_z >= 2) else 0.0
        else:
            s_frac = sz_mix = sz_bipart = np.nan

        # Numeric from 6C.1
        r6 = rec_by_id_6c1.get(qid)
        i_plan = r6["i_plan"] if r6 else np.nan
        frac_m10 = r6["frac_m10"] if (r6 and r6["n_ge10"] >= 5) else np.nan
        pos_l1 = [c["pos_val"] for c in l1 if c["pos_val"] is not None]
        med_val = float(np.median(pos_l1)) if len(pos_l1) >= 5 else np.nan

        # Closing / dual-final architecture (inspired by QU1001 500/500 closing block)
        # Metric A: last_grp_gt_body_med (last OKR group sum > median of preceding groups' sums; requires >=3 groups with positive sums)
        # Metric B: last_grp_sum_ratio = sum(last_group) / median(body_group_sums)
        # Metric C: last_grp_mean_gt_body = mean(last_group_pos) > median(body_group_means)
        # Metric D: last_pair_sym_10pct = last 2 positive L1 cords within 10% of each other (both >= 10)
        # Metric E: last_grp_dual_sym = last group has >=2 positive cords, sum > body median, AND halves (or 2 cords) within 10%
        grp_sums = []
        grp_means = []
        for g in groups:
            gv = [c["pos_val"] for c in g if c["pos_val"] is not None]
            if gv:
                grp_sums.append(sum(gv))
                grp_means.append(float(np.mean(gv)))
            else:
                grp_sums.append(None)
                grp_means.append(None)

        valid_body_sums = [s for s in grp_sums[:-1] if s is not None] if len(grp_sums) >= 3 else []
        valid_body_means = [m for m in grp_means[:-1] if m is not None] if len(grp_means) >= 3 else []
        if len(valid_body_sums) >= 2 and grp_sums[-1] is not None:
            med_bs = float(np.median(valid_body_sums))
            med_bm = float(np.median(valid_body_means))
            last_grp_gt_body = 1.0 if grp_sums[-1] > med_bs else 0.0
            last_grp_sum_ratio = grp_sums[-1] / med_bs if med_bs > 0 else np.nan
            last_grp_mean_gt_body = 1.0 if grp_means[-1] > med_bm else 0.0
        else:
            last_grp_gt_body = last_grp_sum_ratio = last_grp_mean_gt_body = np.nan

        if len(l1) >= 2 and l1[-1]["pos_val"] is not None and l1[-2]["pos_val"] is not None:
            v1, v2 = l1[-2]["pos_val"], l1[-1]["pos_val"]
            if max(v1, v2) >= 10:
                last_pair_sym = 1.0 if abs(v1 - v2) / max(v1, v2) <= 0.10 else 0.0
                last_pair_eq = 1.0 if v1 == v2 else 0.0
            else:
                last_pair_sym = 0.0
                last_pair_eq = 0.0
        else:
            last_pair_sym = last_pair_eq = np.nan

        # Symmetric internal halves in last group (size >= 2, at least 2 positive vals >= 10)
        if groups:
            lg_vals = [c["pos_val"] for c in groups[-1] if c["pos_val"] is not None]
            if len(lg_vals) >= 2 and max(lg_vals) >= 10:
                mid = len(lg_vals) // 2
                h1, h2 = sum(lg_vals[:mid]), sum(lg_vals[mid:])
                last_grp_sym = 1.0 if (max(h1, h2) > 0 and abs(h1 - h2) / max(h1, h2) <= 0.10) else 0.0
            else:
                last_grp_sym = 0.0
        else:
            last_grp_sym = np.nan

        q_feats[qid] = dict(
            n_l1=float(n_l1), n_groups=float(n_groups), mean_grp_sz=mean_grp_sz,
            l2_l1_ratio=l2_l1_ratio, has_l3p=has_l3p,
            r_frac=r_frac, rv_mix=rv_mix, rv_bipart=rv_bipart,
            s_frac=s_frac, sz_mix=sz_mix, sz_bipart=sz_bipart,
            i_plan=i_plan, med_val=med_val, frac_m10=frac_m10,
            last_grp_gt_body=last_grp_gt_body, last_grp_sum_ratio=last_grp_sum_ratio,
            last_grp_mean_gt_body=last_grp_mean_gt_body,
            last_pair_sym=last_pair_sym, last_pair_eq=last_pair_eq,
            last_grp_sym=last_grp_sym,
        )

    feature_list = [
        ("n_l1", "Estructura: n_l1"),
        ("n_groups", "Estructura: n_groups"),
        ("mean_grp_sz", "Estructura: tam. medio grupo"),
        ("l2_l1_ratio", "Estructura: L2/L1"),
        ("has_l3p", "Estructura: presencia L3+"),
        ("r_frac", "Constructiva: R/(R+V)"),
        ("rv_mix", "Constructiva: mezcla R/V min/tot"),
        ("rv_bipart", "Constructiva: bipartición R/V (>=2 c/u)"),
        ("s_frac", "Constructiva: S/(S+Z)"),
        ("sz_mix", "Constructiva: mezcla S/Z min/tot"),
        ("sz_bipart", "Constructiva: bipartición S/Z (>=2 c/u)"),
        ("i_plan", "Numérica: índice I_plan"),
        ("med_val", "Numérica: mediana L1 (+)"),
        ("frac_m10", "Numérica: frac m10 (>=10)"),
        ("last_grp_gt_body", "Cierre: último grupo > med cuerpo (suma)"),
        ("last_grp_sum_ratio", "Cierre: ratio suma último grupo / med cuerpo"),
        ("last_grp_mean_gt_body", "Cierre: media último grupo > med cuerpo"),
        ("last_pair_sym", "Cierre: último par simétrico (<=10%, >=10)"),
        ("last_pair_eq", "Cierre: último par igual exacto (>=10)"),
        ("last_grp_sym", "Cierre: último grupo mitades simétricas (<=10%)"),
    ]

    contrast_results = {}
    for scope_name, filter_fn in [
        ("GLOBAL (Sierra vs Costa)", lambda qid: True),
        ("CONTROL CATALOGADOR: SOLO SERIE UR (Sierra vs Costa)", lambda qid: qmeta[qid]["series"] == "UR"),
    ]:
        sierra_ids = [qid for qid in macro_groups["SIERRA"] if filter_fn(qid)]
        costa_ids = [qid for qid in macro_groups["COSTA"] if filter_fn(qid)]
        print(f"\n[{scope_name} | Sierra N={len(sierra_ids)}, Costa N={len(costa_ids)}]")

        rows_out = []
        p_mw_list = []
        p_perm_list = []
        for fkey, flabel in feature_list:
            xs = np.array([q_feats[q][fkey] for q in sierra_ids], dtype=float)
            xc = np.array([q_feats[q][fkey] for q in costa_ids], dtype=float)
            xs = xs[np.isfinite(xs)]
            xc = xc[np.isfinite(xc)]
            p_mw, p_perm = perm_diff_means(xs, xc, n_perm=1999, rng=RNG)
            p_mw_list.append(p_mw)
            p_perm_list.append(p_perm)
            rows_out.append(dict(
                key=fkey, label=flabel,
                n_s=len(xs), med_s=float(np.median(xs)) if len(xs) else np.nan, mean_s=float(np.mean(xs)) if len(xs) else np.nan,
                n_c=len(xc), med_c=float(np.median(xc)) if len(xc) else np.nan, mean_c=float(np.mean(xc)) if len(xc) else np.nan,
                p_mw=p_mw, p_perm=p_perm,
            ))
        q_mw = bh_fdr(p_mw_list)
        q_perm = bh_fdr(p_perm_list)
        for i, r in enumerate(rows_out):
            r["q_mw"] = float(q_mw[i])
            r["q_perm"] = float(q_perm[i])
            sig = "***" if (r["q_perm"] < 0.05 or r["q_mw"] < 0.05) else ("*" if (r["p_perm"] < 0.05 or r["p_mw"] < 0.05) else "")
            print(
                f"  {r['label']:45s} | S(n={r['n_s']:2d}) med={r['med_s']:6.3f} avg={r['mean_s']:6.3f} | "
                f"C(n={r['n_c']:3d}) med={r['med_c']:6.3f} avg={r['mean_c']:6.3f} | "
                f"pMW={fmt_p(r['p_mw']):>8s} qMW={fmt_p(r['q_mw']):>7s} | "
                f"pP={fmt_p(r['p_perm']):>7s} qP={fmt_p(r['q_perm']):>7s} {sig}"
            )
        contrast_results[scope_name] = rows_out

    # Sensitivity note: check the 4 Núñez del Prado (Cusco museum, blank provenance) quipus + Leymebamba closing audit
    ndp_ids = [qid for qid in clean_quipus if "nunez del prado" in qmeta[qid]["museum"].lower()]
    print(f"\n  [Nota transparencia: museo 'O. Nunez del Prado, Cuzco' sin PROVENANCE explícito: N={len(ndp_ids)} -> {ndp_ids}]")
    sierra_last_audit = Counter()
    for qid in macro_groups["SIERRA"]:
        l1 = sorted([c for c in clean_quipus[qid] if c["okr_level"] == 1], key=lambda x: x["recorded_order"])
        gmap = defaultdict(list)
        for c in l1:
            if c["okr_group_id"] is not None:
                gmap[c["okr_group_id"]].append(c)
        groups = list(gmap.values())
        if not groups:
            sierra_last_audit["sin_grupos"] += 1
        else:
            lg = groups[-1]
            n_pos_lg = sum(1 for c in lg if c["pos_val"] is not None)
            if n_pos_lg == 0:
                sierra_last_audit["ultimo_grupo_vacio_sin_nudos"] += 1
            else:
                sierra_last_audit["ultimo_grupo_con_valor"] += 1
    print(f"  [Auditoría cierre Leymebamba (N=20): {dict(sierra_last_audit)}]")

    # 3. Pan-imperiality of H-007 Color Grammar
    print("\n[PAN-IMPERIALIDAD DE LA GRAMÁTICA DEL COLOR (H-007): COSTA vs SIERRA y 4 SITIOS LÍDERES]")
    h007_res = {}
    h007_res["COSTA"] = run_h007_battery(macro_groups["COSTA"], cord_by_id, "COSTA (todos)")
    h007_res["SIERRA"] = run_h007_battery(macro_groups["SIERRA"], cord_by_id, "SIERRA (Leymebamba)")
    h007_res["DESCONOCIDO"] = run_h007_battery(macro_groups["DESCONOCIDO"], cord_by_id, "SIN PROCEDENCIA")
    for site_name in ["Pachacamac", "Ica", "Leymebamba", "Incahuasi"]:
        h007_res[f"SITE_{site_name}"] = run_h007_battery(site_groups[site_name], cord_by_id, f"SITIO: {site_name}")

    # Formal interaction test (Costa vs Sierra log-OR difference) for each CMH metric
    print("\n  [Prueba formal de heterogeneidad Costa vs Sierra (diferencia de log-OR)]")
    for metric_key, metric_lbl in [
        ("w_open", "W apertura (pos=1)"),
        ("col_close", ": cierre (pos=m)"),
        ("dash_edge", "- bordes vs interior"),
        ("kb_sub", "KB en L2/L3+ vs L1"),
        ("w_sub", "W en L2/L3+ vs L1"),
    ]:
        c_m = h007_res["COSTA"][metric_key][0]
        s_m = h007_res["SIERRA"][metric_key][0]
        if np.isfinite(c_m["log_or"]) and np.isfinite(s_m["log_or"]) and np.isfinite(c_m["se_log_or"]) and np.isfinite(s_m["se_log_or"]):
            se_diff = math.sqrt(c_m["se_log_or"]**2 + s_m["se_log_or"]**2)
            z_het = (s_m["log_or"] - c_m["log_or"]) / se_diff if se_diff > 0 else np.nan
            p_het = float(2.0 * stats.norm.sf(abs(z_het))) if np.isfinite(z_het) else np.nan
            print(f"    {metric_lbl:22s}: OR_Costa={c_m['or_val']:.3f} vs OR_Sierra={s_m['or_val']:.3f} | z_diff={z_het:+.2f}, p_het={fmt_p(p_het)}")
        else:
            print(f"    {metric_lbl:22s}: OR_Costa={c_m['or_val']:.3f} vs OR_Sierra={s_m['or_val']:.3f} | heterogeneidad NA (celdas=0)")

    return contrast_results, h007_res


# =============================================================================
# 6C.3 — MICROESTRUCTURA DE NUDOS (okr_knot) Y DUALIDAD PAR/IMPAR (HANAN/HURIN)
# =============================================================================

def analyze_6c3(clean_quipus, qmeta, full_rare_knots):
    print("\n" + "=" * 88)
    print("6C.3 — MICROESTRUCTURA DE NUDOS (okr_knot) Y DUALIDAD PAR/IMPAR (HANAN/HURIN)")
    print("=" * 88)

    # 1. Audit knot type frequencies in clean universe (and full corpus for rare types like TF)
    type_counts = Counter()
    type_quipus = defaultdict(Counter)
    type_dirs = defaultdict(Counter)

    for qid, clist in clean_quipus.items():
        for c in clist:
            for k in c["knots"]:
                tc = k["type_code"] if k["type_code"] else "(vacío)"
                type_counts[tc] += 1
                type_quipus[tc][qid] += 1
                type_dirs[tc][k["direction"] if k["direction"] else "(vacío)"] += 1

    tot_k = sum(type_counts.values())
    print(f"\n[AUDITORÍA DE TIPOS DE NUDOS EN UNIVERSO LIMPIO (N={tot_k} accepted_knot)]")
    for tc, cnt in type_counts.most_common():
        nq = len(type_quipus[tc])
        topq = [(qid, qmeta[qid]["alias"], qmeta[qid]["raw_prov"] or "", c) for qid, c in type_quipus[tc].most_common(5)]
        print(f"  {tc:8s}: {cnt:6d} ({100*cnt/tot_k:6.3f}%) | quipus={nq:3d} | dirs={dict(type_dirs[tc])}")
        if tc not in ("S", "L", "E"):
            print(f"           Top concentradores: {topq}")

    # Full corpus check for TF / SP / EE / LL / BL (including outside clean universe)
    full_by_type = defaultdict(Counter)
    for tc, qid, cnt in full_rare_knots:
        tcs = (tc or "").strip()
        if tcs in ("SP", "TF", "EE", "LL", "BL"):
            full_by_type[tcs][qid] += cnt
    print("\n[AUDITORÍA EN CORPUS COMPLETO (586 fichas) PARA NUDOS RAROS (SP, TF, EE, LL, BL)]")
    for tc in ["SP", "TF", "EE", "LL", "BL"]:
        c = full_by_type[tc]
        tot = sum(c.values())
        in_cl = sum(v for k, v in c.items() if k in clean_quipus)
        top_list = [(q, qmeta[q]["alias"] if q in qmeta else "", "CLEAN" if q in clean_quipus else "EXCL", v)
                    for q, v in c.most_common(6)]
        print(f"  {tc:4s}: total={tot:4d} (en limpio={in_cl:4d}, {len(c)} quipus) | {top_list}")

    # 2. Intra-cord S/Z mixing & paired Units (L/E) vs Higher-Order (S) shift
    print("\n[MEZCLA S/Z INTRA-CUERDA Y CAMBIO DE DIRECCIÓN UNIDADES (L/E) VS ÓRDENES SUPERIORES (S)]")
    n_cords_ge2 = 0
    n_cords_mixed = 0
    q_mix_stats = defaultdict(lambda: [0, 0])  # [mixed, total_ge2]

    # Paired intra-cord tables (McNemar):
    # A) Any Units (L or E) vs Higher-order (S): cord has clear majority direction in Units (L/E) AND clear majority in S
    # B) Strictly L vs S on same cord
    # C) Strictly E vs S on same cord
    # D) Strictly L vs E on same cord (rare, sanity check)
    # Also exact paired knot-cluster comparisons: exact 1-to-1 cords where units has pure dir and S has pure dir
    pair_defs = [
        ("UNIDADES (L/E) vs SUPERIORES (S)", {"L", "E"}, {"S"}),
        ("SOLO L (2..9) vs SUPERIORES (S)", {"L"}, {"S"}),
        ("SOLO E (1) vs SUPERIORES (S)", {"E"}, {"S"}),
    ]
    pair_tables = {}
    for pname, set_u, set_h in pair_defs:
        # 2x2 McNemar table: (u=S, h=S), (u=S, h=Z), (u=Z, h=S), (u=Z, h=Z)
        ss = sz = zs = zz = 0
        # Per-quipu discordant counts (sz - zs) for Wilcoxon across quipus
        q_disc = defaultdict(lambda: [0, 0, 0])  # [uS_hZ, uZ_hS, total_paired]
        by_series = defaultdict(lambda: [0, 0, 0, 0])
        by_macro = defaultdict(lambda: [0, 0, 0, 0])

        for qid, clist in clean_quipus.items():
            ser = qmeta[qid]["series"]
            macro, _, _ = classify_geography(qmeta[qid]["raw_prov"], qmeta[qid]["raw_reg"])
            for c in clist:
                # Only count mixing once (on first pair_def)
                if pname == pair_defs[0][0]:
                    sz_k = [k["direction"] for k in c["knots"] if k["direction"] in ("S", "Z")]
                    if len(sz_k) >= 2:
                        n_cords_ge2 += 1
                        q_mix_stats[qid][1] += 1
                        if "S" in sz_k and "Z" in sz_k:
                            n_cords_mixed += 1
                            q_mix_stats[qid][0] += 1

                u_dirs = [k["direction"] for k in c["knots"] if k["type_code"] in set_u and k["direction"] in ("S", "Z")]
                h_dirs = [k["direction"] for k in c["knots"] if k["type_code"] in set_h and k["direction"] in ("S", "Z")]
                if not u_dirs or not h_dirs:
                    continue
                # Strict unambiguous majority on each side (usually 1 unit knot vs >=1 S knots)
                us, uz = u_dirs.count("S"), u_dirs.count("Z")
                hs, hz = h_dirs.count("S"), h_dirs.count("Z")
                if us == uz or hs == hz:
                    continue
                u_dom = "S" if us > uz else "Z"
                h_dom = "S" if hs > hz else "Z"
                q_disc[qid][2] += 1
                if u_dom == "S" and h_dom == "S":
                    ss += 1; by_series[ser][0] += 1; by_macro[macro][0] += 1
                elif u_dom == "S" and h_dom == "Z":
                    sz += 1; q_disc[qid][0] += 1; by_series[ser][1] += 1; by_macro[macro][1] += 1
                elif u_dom == "Z" and h_dom == "S":
                    zs += 1; q_disc[qid][1] += 1; by_series[ser][2] += 1; by_macro[macro][2] += 1
                else:
                    zz += 1; by_series[ser][3] += 1; by_macro[macro][3] += 1

        n_tot = ss + sz + zs + zz
        n_disc = sz + zs
        p_mcnemar = float(stats.binomtest(sz, n_disc, 0.5).pvalue) if n_disc > 0 else 1.0
        or_mcn = sz / zs if zs > 0 else np.inf
        # Per-quipu Wilcoxon on (sz_q - zs_q) / tot_q across quipus with >=1 discordant cord
        q_rates = [(v[0] - v[1]) / v[2] for v in q_disc.values() if (v[0] + v[1]) > 0]
        wil_q = wilcoxon_safe(q_rates)

        if pname == pair_defs[0][0]:
            n_q_ge2 = len(q_mix_stats)
            n_q_any_mix = sum(1 for m, t in q_mix_stats.values() if m > 0)
            med_q_mix = float(np.median([m / t for m, t in q_mix_stats.values() if t >= 5]))
            print(f"  Cuerdas con >=2 nudos S/Z: {n_cords_ge2} | mezclan S y Z: {n_cords_mixed} ({100*n_cords_mixed/n_cords_ge2:.2f}%)")
            print(f"  Quipus con >=1 cuerda (>=2 nudos S/Z): {n_q_ge2} | con >=1 cuerda mixta: {n_q_any_mix} ({100*n_q_any_mix/n_q_ge2:.1f}%) | "
                  f"mediana tasa mezcla por quipu (t>=5): {100*med_q_mix:.1f}%")
            top_mix_q = sorted([(m / t, m, t, q) for q, (m, t) in q_mix_stats.items() if t >= 10], reverse=True)[:8]
            print(f"  Top quipus con mayor mezcla intra-cuerda (t>=10): {[(q, qmeta[q]['alias'], f'{m}/{t}={100*r:.0f}%') for r, m, t, q in top_mix_q]}")

        print(f"\n  >> {pname}: N_cuerdas_pareadas={n_tot} ({len(q_disc)} quipus)")
        print(f"     SS={ss}, uS->hZ={sz}, uZ->hS={zs}, ZZ={zz} | tasa discordancia={100*n_disc/max(n_tot,1):.2f}%")
        print(f"     McNemar exacto: uS->hZ ({sz}) vs uZ->hS ({zs}) => OR={or_mcn:.3f}, p={fmt_p(p_mcnemar)}")
        print(f"     Wilcoxon inter-quipu (n_q_disc={wil_q['n']}): +{wil_q['n_pos']}/-{wil_q['n_neg']}, med_diff={wil_q['med']:+.4f}, p_Wil={fmt_p(wil_q['p'])}")
        for ser_k in ["UR", "AS", "PE", "QU"]:
            b = by_series[ser_k]
            if b[1] + b[2] > 0:
                ps = float(stats.binomtest(b[1], b[1] + b[2], 0.5).pvalue)
                print(f"       Serie {ser_k:2s}: SS={b[0]:4d}, uS->hZ={b[1]:4d}, uZ->hS={b[2]:4d}, ZZ={b[3]:4d} | OR={b[1]/max(b[2],1e-9):.2f}, p={fmt_p(ps)}")
        for mac_k in ["COSTA", "SIERRA", "DESCONOCIDO"]:
            b = by_macro[mac_k]
            if b[1] + b[2] > 0:
                pm = float(stats.binomtest(b[1], b[1] + b[2], 0.5).pvalue)
                print(f"       Macro {mac_k:11s}: SS={b[0]:4d}, uS->hZ={b[1]:4d}, uZ->hS={b[2]:4d}, ZZ={b[3]:4d} | OR={b[1]/max(b[2],1e-9):.2f}, p={fmt_p(pm)}")

        if pname == "SOLO L (2..9) vs SUPERIORES (S)":
            # Audit per-quipu breakdown of L vs S shift in Sierra vs Costa
            s_qs = [(q, qmeta[q]["alias"], v[0], v[1], v[2]) for q, v in q_disc.items()
                    if classify_geography(qmeta[q]["raw_prov"], qmeta[q]["raw_reg"])[0] == "SIERRA" and (v[0] + v[1]) > 0]
            c_qs = [(q, qmeta[q]["alias"], v[0], v[1], v[2]) for q, v in q_disc.items()
                    if classify_geography(qmeta[q]["raw_prov"], qmeta[q]["raw_reg"])[0] == "COSTA" and (v[0] + v[1]) > 0]
            c_pos = sum(1 for x in c_qs if x[2] > x[3])
            c_neg = sum(1 for x in c_qs if x[3] > x[2])
            s_pos = sum(1 for x in s_qs if x[2] > x[3])
            s_neg = sum(1 for x in s_qs if x[3] > x[2])
            print(f"       Auditoría inter-quipu L vs S: COSTA (+uS>hZ={c_pos} / -uZ>hS={c_neg} quipus) | "
                  f"SIERRA (+uS>hZ={s_pos} / -uZ>hS={s_neg} quipus): {s_qs}")

        pair_tables[pname] = dict(ss=ss, sz=sz, zs=zs, zz=zz, or_mcn=or_mcn, p_mcnemar=p_mcnemar, wil_q=wil_q)

    # 3. Parity (Even vs Odd) & Last Digit (0..9) coupling to S/Z, R/V, Color (W vs dark) intra-quipu (1000 perms)
    print("\n[DUALIDAD PAR/IMPAR Y ÚLTIMO DÍGITO ↔ R/V, S/Z (CRUDO Y CONTROLADO POR NUDO L), COLOR (1 000 PERMUTACIONES)]")

    def cord_dom_sz(c):
        ns = sum(1 for k in c["knots"] if k["direction"] == "S")
        nz = sum(1 for k in c["knots"] if k["direction"] == "Z")
        if ns > nz:
            return 1  # S
        if nz > ns:
            return 0  # Z
        return None

    def cord_L_sz(c):
        """Direction strictly of L (units 2..9) knots on cord."""
        ns = sum(1 for k in c["knots"] if k["type_code"] == "L" and k["direction"] == "S")
        nz = sum(1 for k in c["knots"] if k["type_code"] == "L" and k["direction"] == "Z")
        if ns > nz:
            return 1
        if nz > ns:
            return 0
        return None

    def cord_S_sz(c):
        """Direction strictly of S (higher-order) knots on cord."""
        ns = sum(1 for k in c["knots"] if k["type_code"] == "S" and k["direction"] == "S")
        nz = sum(1 for k in c["knots"] if k["type_code"] == "S" and k["direction"] == "Z")
        if ns > nz:
            return 1
        if nz > ns:
            return 0
        return None

    def run_parity_coupling(title, x_fn, y_fn, cord_filter, is_binary_x=True, n_perm=1000):
        """
        Tests both:
         - Global CMH + Wilcoxon (when x and y are binary)
         - Local within-quipu G-statistic vs n_perm within-quipu permutations!
        """
        mixed = {}
        for qid, clist in clean_quipus.items():
            sub = []
            for c in clist:
                if c["okr_level"] != 1 or c["pos_val"] is None:
                    continue
                if not cord_filter(c):
                    continue
                xv = x_fn(c)
                yv = y_fn(c)
                if xv is not None and yv is not None:
                    sub.append((xv, yv))
            if len(sub) < 6:
                continue
            if len(set(x for x, _ in sub)) < 2 or len(set(y for _, y in sub)) < 2:
                continue
            # Require at least 2 of each y class if binary y
            yc_cnt = Counter(y for _, y in sub)
            if min(yc_cnt.values()) < 2:
                continue
            mixed[qid] = sub

        if not mixed:
            print(f"  {title:52s} | SIN QUIPUS EVALUABLES")
            return None

        # Global CMH if binary x and binary y
        cmh_res = wil_res = None
        if is_binary_x:
            tables = []
            q_diffs = []
            for qid, sub in mixed.items():
                a = sum(1 for x, y in sub if x == 1 and y == 1)
                b = sum(1 for x, y in sub if x == 1 and y == 0)
                cc = sum(1 for x, y in sub if x == 0 and y == 1)
                d = sum(1 for x, y in sub if x == 0 and y == 0)
                tables.append((a, b, cc, d))
                if (a + b) > 0 and (cc + d) > 0:
                    q_diffs.append(a / (a + b) - cc / (cc + d))
            cmh_res = cmh_test(tables)
            wil_res = wilcoxon_safe(q_diffs)

        # Local G-stat vs n_perm within-quipu permutations
        obs_tot = 0.0
        perm_tot = np.zeros(n_perm, dtype=float)
        p_per_q = []
        tot_cords = 0
        q_details = []
        for qid, sub in mixed.items():
            x_u = {v: i for i, v in enumerate(sorted(set(x for x, _ in sub)))}
            y_u = {v: i for i, v in enumerate(sorted(set(y for _, y in sub)))}
            xc = np.array([x_u[x] for x, _ in sub], dtype=np.int32)
            yc = np.array([y_u[y] for _, y in sub], dtype=np.int32)
            tot_cords += len(yc)
            g_obs = mutual_info_gstat(xc, yc)
            obs_tot += g_obs
            gp = np.empty(n_perm, dtype=float)
            for b in range(n_perm):
                gp[b] = mutual_info_gstat(xc, RNG.permutation(yc))
            perm_tot += gp
            pq = float((np.sum(gp >= g_obs - 1e-12) + 1) / (n_perm + 1))
            p_per_q.append(pq)
            q_details.append((qid, len(yc), g_obs, float(np.mean(gp)), pq))

        g_exp = float(np.mean(perm_tot))
        sd = float(np.std(perm_tot))
        z = (obs_tot - g_exp) / sd if sd > 0 else 0.0
        p_glob = float((np.sum(perm_tot >= obs_tot - 1e-12) + 1) / (n_perm + 1))
        qv = bh_fdr(p_per_q)
        n_sig = int(np.sum(qv < 0.05))
        sig_qs = [(q_details[i][0], qmeta[q_details[i][0]]["alias"], round(q_details[i][2], 1), fmt_p(qv[i]))
                  for i in range(len(q_details)) if qv[i] < 0.05]

        cmh_str = (
            f"OR={cmh_res['or_val']:.3f} [{cmh_res['ci_lo']:.3f},{cmh_res['ci_hi']:.3f}] "
            f"pCMH={fmt_p(cmh_res['p']):>8s} pWil={fmt_p(wil_res['p']):>7s}"
            if cmh_res is not None else "multi-cat (G-test)"
        )
        print(
            f"  {title:52s} | q={len(mixed):3d} (c={tot_cords:5d}) | {cmh_str:48s} | "
            f"G={obs_tot:7.1f}/{g_exp:6.1f} ({obs_tot/max(g_exp,1e-9):.2f}x) z={z:+6.2f} pP={fmt_p(p_glob):>7s} FDR<.05={n_sig}"
        )
        if sig_qs:
            print(f"      Quipus FDR<0.05: {sig_qs[:8]}")

        return dict(
            title=title, n_q=len(mixed), n_cords=tot_cords,
            cmh=cmh_res, wil=wil_res, g_obs=obs_tot, g_exp=g_exp,
            ratio=obs_tot / max(g_exp, 1e-9), z=z, p_perm=p_glob,
            n_sig_fdr05=n_sig, sig_qs=sig_qs[:8],
        )

    parity_results = []
    # A. Binary Parity (1=PAR, 0=IMPAR)
    parity_results.append(run_parity_coupling(
        "PAR/IMPAR <-> R/V (R=1 vs V=0)",
        lambda c: 1 if (c["pos_val"] % 2 == 0) else 0,
        lambda c: 1 if c["attachment"] == "R" else (0 if c["attachment"] == "V" else None),
        lambda c: True, is_binary_x=True, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "PAR/IMPAR <-> S/Z (CRUDO, dom S=1 vs Z=0)",
        lambda c: 1 if (c["pos_val"] % 2 == 0) else 0,
        cord_dom_sz,
        lambda c: True, is_binary_x=True, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "PAR/IMPAR <-> S/Z (CONTROL: solo nudo L, dig 2..9)",
        lambda c: 1 if (c["pos_val"] % 2 == 0) else 0,
        cord_L_sz,
        lambda c: (c["pos_val"] % 10) in {2, 3, 4, 5, 6, 7, 8, 9}, is_binary_x=True, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "PAR/IMPAR <-> S/Z (CONTROL: solo nudo S, v>=10)",
        lambda c: 1 if (c["pos_val"] % 2 == 0) else 0,
        cord_S_sz,
        lambda c: c["pos_val"] >= 10, is_binary_x=True, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "PAR/IMPAR <-> Color W sólido vs Oscuro (KB/DB/MB..)",
        lambda c: 1 if (c["pos_val"] % 2 == 0) else 0,
        lambda c: (1 if c["cinfo"]["is_w_solid"] else (0 if c["cinfo"]["is_dark"] else None)) if c["cinfo"] else None,
        lambda c: True, is_binary_x=True, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "PAR/IMPAR <-> Color W sólido vs no-W",
        lambda c: 1 if (c["pos_val"] % 2 == 0) else 0,
        lambda c: (1 if c["cinfo"]["is_w_solid"] else 0) if c["cinfo"] else None,
        lambda c: True, is_binary_x=True, n_perm=1000
    ))

    # B. Last Digit (0..9)
    parity_results.append(run_parity_coupling(
        "ÚLTIMO DÍGITO (0..9) <-> R/V",
        lambda c: c["pos_val"] % 10,
        lambda c: 1 if c["attachment"] == "R" else (0 if c["attachment"] == "V" else None),
        lambda c: True, is_binary_x=False, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "ÚLTIMO DÍGITO (0..9) <-> S/Z (CRUDO)",
        lambda c: c["pos_val"] % 10,
        cord_dom_sz,
        lambda c: True, is_binary_x=False, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "ÚLTIMO DÍGITO (2..9) <-> S/Z (CONTROL: solo nudo L)",
        lambda c: c["pos_val"] % 10,
        cord_L_sz,
        lambda c: (c["pos_val"] % 10) in {2, 3, 4, 5, 6, 7, 8, 9}, is_binary_x=False, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "ÚLTIMO DÍGITO (0..9) <-> Color W vs Oscuro",
        lambda c: c["pos_val"] % 10,
        lambda c: (1 if c["cinfo"]["is_w_solid"] else (0 if c["cinfo"]["is_dark"] else None)) if c["cinfo"] else None,
        lambda c: True, is_binary_x=False, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "PAR/IMPAR <-> Color W vs no-W (CONTROL: v%10 != 0)",
        lambda c: 1 if (c["pos_val"] % 2 == 0) else 0,
        lambda c: (1 if c["cinfo"]["is_w_solid"] else 0) if c["cinfo"] else None,
        lambda c: (c["pos_val"] % 10) != 0, is_binary_x=True, n_perm=1000
    ))
    parity_results.append(run_parity_coupling(
        "ÚLTIMO DÍGITO (1..9) <-> Color W vs Oscuro (sin 0)",
        lambda c: c["pos_val"] % 10,
        lambda c: (1 if c["cinfo"]["is_w_solid"] else (0 if c["cinfo"]["is_dark"] else None)) if c["cinfo"] else None,
        lambda c: (c["pos_val"] % 10) != 0, is_binary_x=False, n_perm=1000
    ))

    # Apply BH-FDR across the 12 parity/last-digit global permutation tests
    valid_pr = [p for p in parity_results if p is not None]
    q_par = bh_fdr([p["p_perm"] for p in valid_pr])
    print(f"\n  [BH-FDR sobre las {len(valid_pr)} pruebas de Paridad / Último Dígito]")
    for p, q in zip(valid_pr, q_par):
        p["q_perm_family"] = float(q)
        print(f"    {p['title']:52s}: z={p['z']:+6.2f}, p_perm={fmt_p(p['p_perm'])}, q_FDR={fmt_p(q)}")

    return pair_tables, parity_results


# =============================================================================
# MAIN
# =============================================================================

def main():
    print("Cargando corpus Open Quipu (Large, solo lectura) + Modelo Huánuco (QU1001)...")
    clean_quipus, cord_by_id, qmeta, huanuco_cords, full_rare_knots = load_corpus()
    print(f"Universo limpio cargado: {len(clean_quipus)} quipus íntegros limpios "
          f"(+ QU1001 con {len(huanuco_cords)} cuerdas). SEED={SEED}")

    rec_by_id_6c1, arch_15, arch_10, huanuco, ranked_15, rank_map_15 = analyze_6c1(
        clean_quipus, qmeta, huanuco_cords
    )
    contrast_results, h007_res = analyze_6c2(clean_quipus, cord_by_id, qmeta, rec_by_id_6c1)
    pair_tables, parity_results = analyze_6c3(clean_quipus, qmeta, full_rare_knots)

    print("\n" + "=" * 88)
    print("EJECUCIÓN COMPLETA SIN ERRORES (EXIT 0).")
    print("=" * 88)


if __name__ == "__main__":
    main()
