#!/usr/bin/env python3
"""
Frente 5D — Gramática Cromática y Roles de Color en Open Quipu (Ronda 5)
Solo lectura sobre large/quipus.sqlite.
Reproducible (semilla fija), controles intra-ficha e intra-grupo.
"""

import sqlite3
import math
import re
from collections import Counter, defaultdict
import numpy as np
from scipy import stats

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite")
EXCLUDED_ARTIFACTS = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434"
}
SEED = 20261128
RNG = np.random.default_rng(SEED)

# =============================================================================
# UTILIDADES ESTADÍSTICAS
# =============================================================================

def bh_fdr(pvals):
    """Benjamini-Hochberg FDR q-values."""
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    if n == 0:
        return np.array([])
    order = np.argsort(p)
    ranked = p[order]
    q = np.empty(n, dtype=float)
    prev = 1.0
    for i in range(n - 1, -1, -1):
        val = min(prev, ranked[i] * n / (i + 1))
        q[order[i]] = val
        prev = val
    return np.clip(q, 0.0, 1.0)


def cmh_test(tables):
    """
    Cochran-Mantel-Haenszel test for a list of 2x2 tables:
    each table = (a, b, c, d) where:
      Row 1 (exposure=1): a (event=1), b (event=0)
      Row 2 (exposure=0): c (event=1), d (event=0)
    Returns dict with OR, ci_low, ci_high, z, p, obs_a, exp_a, n_strata, n_informative.
    """
    num_or = 0.0
    den_or = 0.0
    obs_a = 0.0
    exp_a = 0.0
    var_a = 0.0
    n_inf = 0

    # Robins-Breslow-Greenland variance components for log(OR)
    rbg_P_R = 0.0
    rbg_Q_S = 0.0
    rbg_P_S_Q_R = 0.0

    for a, b, c, d in tables:
        n = a + b + c + d
        if n <= 1:
            continue
        r1 = a + b
        r0 = c + d
        c1 = a + c
        c0 = b + d
        if r1 == 0 or r0 == 0 or c1 == 0 or c0 == 0:
            continue
        n_inf += 1
        num_or += (a * d) / n
        den_or += (b * c) / n
        ea = (r1 * c1) / n
        va = (r1 * r0 * c1 * c0) / (n * n * (n - 1))
        obs_a += a
        exp_a += ea
        var_a += va

        R = (a * d) / n
        S = (b * c) / n
        P = (a + d) / n
        Q = (b + c) / n
        rbg_P_R += P * R
        rbg_Q_S += Q * S
        rbg_P_S_Q_R += P * S + Q * R

    if n_inf == 0 or var_a <= 0:
        return dict(or_val=np.nan, ci_lo=np.nan, ci_hi=np.nan, z=np.nan, p=np.nan,
                    obs_a=obs_a, exp_a=exp_a, n_strata=len(tables), n_inf=n_inf)

    # Continuity-corrected z if |obs - exp| > 0.5 else raw
    diff = obs_a - exp_a
    z_raw = diff / math.sqrt(var_a)
    p_val = 2.0 * stats.norm.sf(abs(z_raw))

    if den_or > 0 and num_or > 0:
        or_val = num_or / den_or
        var_log_or = (
            rbg_P_R / (2.0 * num_or * num_or)
            + rbg_P_S_Q_R / (2.0 * num_or * den_or)
            + rbg_Q_S / (2.0 * den_or * den_or)
        )
        se = math.sqrt(max(var_log_or, 0.0))
        ci_lo = math.exp(math.log(or_val) - 1.96 * se)
        ci_hi = math.exp(math.log(or_val) + 1.96 * se)
    else:
        or_val = np.inf if den_or == 0 and num_or > 0 else 0.0
        ci_lo, ci_hi = np.nan, np.nan

    return dict(
        or_val=or_val, ci_lo=ci_lo, ci_hi=ci_hi,
        z=z_raw, p=p_val, obs_a=obs_a, exp_a=exp_a,
        n_strata=len(tables), n_inf=n_inf
    )


def wilcoxon_safe(diffs):
    """Paired Wilcoxon signed-rank test on diffs (ignoring exact zeros)."""
    d = np.asarray(diffs, dtype=float)
    d = d[np.isfinite(d)]
    n_tot = len(d)
    nz = d[d != 0]
    n_pos = int(np.sum(d > 0))
    n_neg = int(np.sum(d < 0))
    med = float(np.median(d)) if n_tot > 0 else np.nan
    mean = float(np.mean(d)) if n_tot > 0 else np.nan
    if len(nz) < 6:
        # fallback to exact binomial sign test
        n_nz = len(nz)
        if n_nz == 0:
            return dict(n=n_tot, n_nz=0, n_pos=0, n_neg=0, med=med, mean=mean, p=1.0)
        p_sign = float(stats.binomtest(n_pos, n_nz, 0.5).pvalue)
        return dict(n=n_tot, n_nz=n_nz, n_pos=n_pos, n_neg=n_neg, med=med, mean=mean, p=p_sign)
    res = stats.wilcoxon(nz, zero_method="wilcox", alternative="two-sided")
    return dict(n=n_tot, n_nz=len(nz), n_pos=n_pos, n_neg=n_neg, med=med, mean=mean, p=float(res.pvalue))


def within_quipu_auc(x, y):
    """Probability of superiority P(X > Y) + 0.5*P(X == Y) via Mann-Whitney U."""
    if len(x) == 0 or len(y) == 0:
        return np.nan
    u, _ = stats.mannwhitneyu(x, y, alternative="two-sided")
    return float(u / (len(x) * len(y)))


def fmt_p(p):
    if p is None or np.isnan(p):
        return "NA"
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


# =============================================================================
# CARGA DE DATOS Y CLASIFICACIÓN DE COLORES
# =============================================================================

COMPOUND_RE = re.compile(r"[:|\-*%_]")

def classify_color(pat):
    """
    Classify a non-null color_pattern into solid vs compound and exact operators.
    In Open Quipu / Ascher notation:
      ':' = barber-pole (plies of different colors twisted together)
      '-' = mottled (different color fibers mixed/spun together)
      '|' = segmented / color change along cord length (multiple color ranges)
      '*' = speckled / variegated
      '%' = mixed/50-50 variant
    """
    if pat is None:
        return None
    s = pat.strip()
    if not s:
        return None
    has_colon = ":" in s
    has_pipe = "|" in s
    has_dash = "-" in s
    has_star = "*" in s
    has_pct = "%" in s
    is_compound = bool(COMPOUND_RE.search(s))
    # Pure solid white
    is_w_solid = (s == "W")
    # Canonical pair for barber-pole like W:KB / KB:W (unordered pair)
    return dict(
        raw=s,
        is_compound=is_compound,
        is_solid=not is_compound,
        has_colon=has_colon,
        has_pipe=has_pipe,
        has_dash=has_dash,
        has_star=has_star,
        has_pct=has_pct,
        is_w_solid=is_w_solid,
    )


def load_data():
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    cur = con.cursor()

    # Load quipu metadata
    quipu_meta = {}
    for qid, alias, museum, prov, okr_ids in cur.execute(
        "SELECT quipu_id, alias, museum, provenance, okr_ids FROM quipu"
    ):
        quipu_meta[qid] = dict(alias=alias, museum=museum, provenance=prov, okr_ids=okr_ids)

    # Load all cords (record_index = 1) joined with okr_cord / as1_as9_cord
    rows = cur.execute("""
        WITH all_meta AS (
            SELECT 'okr:cord:' || CORD_ID AS cord_id, quipu_id,
                   TERMINATION, ATTACHMENT_TYPE, TWIST, CLUSTER_ID, CLUSTER_ORDINAL, CORD_ORDINAL, FIBER
            FROM okr_cord
            UNION ALL
            SELECT 'as1_as9:cord:' || CORD_ID AS cord_id, quipu_id,
                   TERMINATION, ATTACHMENT_TYPE, TWIST, CLUSTER_ID, CLUSTER_ORDINAL, CORD_ORDINAL, FIBER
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

    # Load knot directions per cord (overall and by TYPE_CODE S/L/E)
    knot_rows = cur.execute("""
        WITH all_knots AS (
            SELECT 'okr:cord:' || ak.okr_knot_id AS kkey, ak.cord_id, ak.quipu_id, k.TYPE_CODE, k.DIRECTION
            FROM accepted_knot ak
            JOIN okr_knot k ON ak.okr_knot_id = k.KNOT_ID AND ak.quipu_id = k.quipu_id
            WHERE ak.cord_id LIKE 'okr:%'
            UNION ALL
            SELECT 'as:cord:' || ak.okr_knot_id AS kkey, ak.cord_id, ak.quipu_id, k.TYPE_CODE, k.DIRECTION
            FROM accepted_knot ak
            JOIN as1_as9_knot k ON ak.okr_knot_id = k.KNOT_ID AND ak.quipu_id = k.quipu_id
            WHERE ak.cord_id LIKE 'as1_as9:%'
        )
        SELECT cord_id, TYPE_CODE, DIRECTION, COUNT(*)
        FROM all_knots
        WHERE DIRECTION IN ('S', 'Z')
        GROUP BY cord_id, TYPE_CODE, DIRECTION
    """).fetchall()

    # Load okr_ascher_cord_color check for multi-color alnum (e.g. MBW)
    multi_alnum_cords = set(r[0] for r in cur.execute("""
        SELECT DISTINCT 'okr:cord:' || CORD_ID
        FROM okr_ascher_cord_color
        WHERE COLOR_CD_2 IS NOT NULL AND TRIM(COLOR_CD_2) != '' AND (OPERATOR_1 IS NULL OR TRIM(OPERATOR_1) = '')
    """))

    con.close()

    # Build knot stats per cord
    knot_dir = defaultdict(lambda: {"S": 0, "Z": 0, "by_type": defaultdict(lambda: {"S": 0, "Z": 0})})
    for cid, tcode, direc, cnt in knot_rows:
        knot_dir[cid][direc] += cnt
        if tcode in ("S", "L", "E"):
            knot_dir[cid]["by_type"][tcode][direc] += cnt

    # Group cords by quipu
    cords_by_quipu = defaultdict(list)
    cord_by_id = {}
    for r in rows:
        (cid, qid, rec_ord, tot_val, col_pat, val_stat, col_stat,
         lvl, parent_id, okr_cls, grp_id, spacing,
         term, attach, twist, fiber) = r
        cinfo = classify_color(col_pat)
        # Value: available -> int >= 1; no_knots -> 0; else None
        if val_stat == "available":
            val_num = int(tot_val)
            is_blank = False
        elif val_stat == "no_knots":
            val_num = 0
            is_blank = True
        else:
            val_num = None
            is_blank = None

        rec = dict(
            cord_id=cid, quipu_id=qid, recorded_order=rec_ord,
            total_value=tot_val, val_num=val_num, is_blank=is_blank,
            value_status=val_stat, color_pattern=col_pat, color_status=col_stat,
            cinfo=cinfo, okr_level=lvl, parent_cord_id=parent_id,
            okr_classification=okr_cls, okr_group_id=grp_id, group_spacing_cm=spacing,
            termination=term, attachment=attach, twist=twist, fiber=fiber,
            is_top=(lvl < 0 or okr_cls == "T"),
            is_top_neg=(lvl == -1),
            knots=knot_dir.get(cid, None),
            is_alnum_multi=(cid in multi_alnum_cords),
        )
        cords_by_quipu[qid].append(rec)
        cord_by_id[cid] = rec

    # Filter to clean intact universe
    clean_quipus = {}
    universe_stats = dict(
        total_quipus=len(cords_by_quipu),
        excl_artifacts_present=0,
        fail_l1=0,
        fail_broken=0,
    )
    for qid, clist in sorted(cords_by_quipu.items()):
        l1 = [c for c in clist if c["okr_level"] == 1]
        n_l1 = len(l1)
        if n_l1 == 0:
            universe_stats["fail_l1"] += 1
            continue
        n_b = sum(1 for c in l1 if c["termination"] == "B")
        frac_b = n_b / n_l1
        if qid in EXCLUDED_ARTIFACTS:
            universe_stats["excl_artifacts_present"] += 1
            continue
        if n_l1 < 12:
            universe_stats["fail_l1"] += 1
            continue
        if frac_b > 0.25:
            universe_stats["fail_broken"] += 1
            continue
        clean_quipus[qid] = clist

    return clean_quipus, cord_by_id, quipu_meta, universe_stats


# =============================================================================
# TEST 5D.1a — POSICIÓN DE FRONTERA (GRUPO OKR Y QUIPU)
# =============================================================================

def run_test_5d1a(clean_quipus):
    print("\n" + "=" * 80)
    print("TEST 5D.1a — POSICIÓN DE FRONTERA (SÓLIDO VS COMPUESTO)")
    print("=" * 80)

    # Feature extractors on colored L1 cords
    features = [
        ("compound_any", lambda c: c["cinfo"]["is_compound"]),
        ("op_colon (:)", lambda c: c["cinfo"]["has_colon"]),
        ("op_dash (-)", lambda c: c["cinfo"]["has_dash"]),
        ("op_pipe (|)", lambda c: c["cinfo"]["has_pipe"]),
        ("op_star_pct (*%)", lambda c: c["cinfo"]["has_star"] or c["cinfo"]["has_pct"]),
        ("solid_W", lambda c: c["cinfo"]["is_w_solid"]),
        ("pair_W_KB", lambda c: c["cinfo"]["raw"] in ("W:KB", "KB:W", "W-KB", "KB-W")),
        ("pair_W_AB", lambda c: c["cinfo"]["raw"] in ("W:AB", "AB:W", "W-AB", "AB-W")),
        ("pair_W_MB", lambda c: c["cinfo"]["raw"] in ("W:MB", "MB:W", "W-MB", "MB-W")),
    ]

    # Build L1 ordered sequences and OKR groups per quipu
    quipu_l1 = {}
    quipu_groups = {}
    for qid, clist in clean_quipus.items():
        l1 = sorted([c for c in clist if c["okr_level"] == 1], key=lambda x: x["recorded_order"])
        quipu_l1[qid] = l1
        # Group by okr_group_id preserving order of appearance
        gmap = defaultdict(list)
        for c in l1:
            if c["okr_group_id"] is not None:
                gmap[c["okr_group_id"]].append(c)
        quipu_groups[qid] = list(gmap.values())

    results = {}

    # 1) INTRA-GROUP BOUNDARY CONTROL (exact stratification by each OKR group!)
    print("\n--- A. Fronteras de grupo OKR (control estricto intra-grupo: CMH por grupo + Wilcoxon por quipu) ---")
    for pos_name, min_m, pos_fn in [
        ("group_first (pos=1, m>=2)", 2, lambda i, m: i == 0),
        ("group_last (pos=m, m>=2)", 2, lambda i, m: i == m - 1),
        ("group_first (pos=1, m>=3)", 3, lambda i, m: i == 0),
        ("group_last (pos=m, m>=3)", 3, lambda i, m: i == m - 1),
        ("group_any_edge (1 or m, m>=3)", 3, lambda i, m: (i == 0 or i == m - 1)),
    ]:
        print(f"\n  [{pos_name}]")
        for fname, ffn in features:
            tables = []
            q_diffs = []
            for qid, groups in quipu_groups.items():
                q_obs = 0.0
                q_exp = 0.0
                q_inf = False
                for g in groups:
                    # Only colored cords in group, keeping original positions?
                    # Strict: require group size >= min_m and all cords colored (or evaluate on colored cords with original boundary flags)
                    m = len(g)
                    if m < min_m:
                        continue
                    colored = [(i, c) for i, c in enumerate(g) if c["cinfo"] is not None]
                    if len(colored) < min_m:
                        continue
                    a = b = c_cnt = d = 0
                    for i, cord in colored:
                        is_feat = ffn(cord)
                        is_pos = pos_fn(i, m)
                        if is_feat and is_pos:
                            a += 1
                        elif is_feat and not is_pos:
                            b += 1
                        elif not is_feat and is_pos:
                            c_cnt += 1
                        else:
                            d += 1
                    tables.append((a, b, c_cnt, d))
                    n_g = a + b + c_cnt + d
                    if (a + b) > 0 and (c_cnt + d) > 0 and (a + c_cnt) > 0 and (b + d) > 0:
                        q_inf = True
                        q_obs += a
                        q_exp += (a + b) * (a + c_cnt) / n_g
                if q_inf:
                    q_diffs.append(q_obs - q_exp)

            cmh = cmh_test(tables)
            wil = wilcoxon_safe(q_diffs)
            results[(pos_name, fname)] = (cmh, wil)
            ratio = cmh["obs_a"] / cmh["exp_a"] if cmh["exp_a"] > 0 else np.nan
            print(
                f"    {fname:18s} | inf_grp={cmh['n_inf']:4d} | Obs={cmh['obs_a']:6.1f} Exp={cmh['exp_a']:6.1f} "
                f"(x{ratio:.3f}) | OR={cmh['or_val']:.3f} [{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] "
                f"p_CMH={fmt_p(cmh['p']):>9s} | quipus={wil['n']:3d} (+{wil['n_pos']}/-{wil['n_neg']}) p_Wil={fmt_p(wil['p']):>9s}"
            )

    # 2) QUIPU-LEVEL BOUNDARY CONTROL (first cord, last cord, first/last cord of quipu, first/last group)
    print("\n--- B. Fronteras del quipu completo (control intra-ficha: CMH por quipu + permutación) ---")
    for pos_name, pos_fn in [
        ("quipu_first_cord (pos=1)", lambda i, n: i == 0),
        ("quipu_last_cord (pos=N)", lambda i, n: i == n - 1),
        ("quipu_either_end (1 or N)", lambda i, n: i == 0 or i == n - 1),
        ("quipu_first_2_cords", lambda i, n: i < 2),
        ("quipu_last_2_cords", lambda i, n: i >= n - 2),
    ]:
        print(f"\n  [{pos_name}]")
        for fname, ffn in features[:7]:
            tables = []
            q_diffs = []
            for qid, l1 in quipu_l1.items():
                n = len(l1)
                colored = [(i, c) for i, c in enumerate(l1) if c["cinfo"] is not None]
                if len(colored) < 12:
                    continue
                a = b = c_cnt = d = 0
                for i, cord in colored:
                    is_feat = ffn(cord)
                    is_pos = pos_fn(i, n)
                    if is_feat and is_pos:
                        a += 1
                    elif is_feat and not is_pos:
                        b += 1
                    elif not is_feat and is_pos:
                        c_cnt += 1
                    else:
                        d += 1
                tables.append((a, b, c_cnt, d))
                if (a + b) > 0 and (c_cnt + d) > 0 and (a + c_cnt) > 0 and (b + d) > 0:
                    q_diffs.append(a - (a + b) * (a + c_cnt) / (a + b + c_cnt + d))
            cmh = cmh_test(tables)
            wil = wilcoxon_safe(q_diffs)
            results[(pos_name, fname)] = (cmh, wil)
            ratio = cmh["obs_a"] / cmh["exp_a"] if cmh["exp_a"] > 0 else np.nan
            print(
                f"    {fname:18s} | inf_q={cmh['n_inf']:3d} | Obs={cmh['obs_a']:5.1f} Exp={cmh['exp_a']:5.1f} "
                f"(x{ratio:.3f}) | OR={cmh['or_val']:.3f} [{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] "
                f"p_CMH={fmt_p(cmh['p']):>9s} | p_Wil={fmt_p(wil['p']):>9s}"
            )

    # 3) FIRST GROUP vs LAST GROUP vs INTERIOR GROUPS (among quipus with >= 3 groups)
    print("\n--- C. Primer grupo vs Último grupo vs Grupos interiores (quipus con >=3 grupos) ---")
    for gpos_name, gpos_fn in [
        ("quipu_first_group", lambda gi, ng: gi == 0),
        ("quipu_last_group", lambda gi, ng: gi == ng - 1),
    ]:
        print(f"\n  [{gpos_name}]")
        for fname, ffn in features[:6]:
            tables = []
            q_diffs = []
            for qid, groups in quipu_groups.items():
                ng = len(groups)
                if ng < 3:
                    continue
                a = b = c_cnt = d = 0
                for gi, g in enumerate(groups):
                    is_pos = gpos_fn(gi, ng)
                    for cord in g:
                        if cord["cinfo"] is None:
                            continue
                        is_feat = ffn(cord)
                        if is_feat and is_pos:
                            a += 1
                        elif is_feat and not is_pos:
                            b += 1
                        elif not is_feat and is_pos:
                            c_cnt += 1
                        else:
                            d += 1
                tables.append((a, b, c_cnt, d))
                if (a + b) > 0 and (c_cnt + d) > 0 and (a + c_cnt) > 0 and (b + d) > 0:
                    q_diffs.append(a - (a + b) * (a + c_cnt) / (a + b + c_cnt + d))
            cmh = cmh_test(tables)
            wil = wilcoxon_safe(q_diffs)
            ratio = cmh["obs_a"] / cmh["exp_a"] if cmh["exp_a"] > 0 else np.nan
            print(
                f"    {fname:18s} | inf_q={cmh['n_inf']:3d} | Obs={cmh['obs_a']:6.1f} Exp={cmh['exp_a']:6.1f} "
                f"(x{ratio:.3f}) | OR={cmh['or_val']:.3f} [{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] "
                f"p_CMH={fmt_p(cmh['p']):>9s} | p_Wil={fmt_p(wil['p']):>9s}"
            )

    # 4) SENSITIVITY CHECK: Intra-quipu (not intra-group) boundary test for compound_any to see if group-size confounding exists!
    print("\n--- D. Chequeo de sensibilidad: ¿los compuestos se concentran en grupos pequeños (m=1..2)? ---")
    for m_label, m_fn in [
        ("singleton (m=1)", lambda m: m == 1),
        ("small (m=1..2)", lambda m: m <= 2),
        ("medium (m=3..6)", lambda m: 3 <= m <= 6),
        ("large (m>=7)", lambda m: m >= 7),
    ]:
        tables = []
        for qid, groups in quipu_groups.items():
            a = b = c_cnt = d = 0
            for g in groups:
                m = len(g)
                is_m = m_fn(m)
                for cord in g:
                    if cord["cinfo"] is None:
                        continue
                    is_comp = cord["cinfo"]["is_compound"]
                    if is_comp and is_m:
                        a += 1
                    elif is_comp and not is_m:
                        b += 1
                    elif not is_comp and is_m:
                        c_cnt += 1
                    else:
                        d += 1
            tables.append((a, b, c_cnt, d))
        cmh = cmh_test(tables)
        ratio = cmh["obs_a"] / cmh["exp_a"] if cmh["exp_a"] > 0 else np.nan
        print(
            f"    compound in {m_label:16s} | inf_q={cmh['n_inf']:3d} | Obs={cmh['obs_a']:6.1f} Exp={cmh['exp_a']:6.1f} "
            f"(x{ratio:.3f}) | OR={cmh['or_val']:.3f} [{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] p_CMH={fmt_p(cmh['p']):>9s}"
        )

    # 5) COLOR CHANGE ACROSS GROUP BOUNDARY vs WITHIN GROUP
    print("\n--- E. Cambio de color en frontera entre grupos vs interior de grupo (control intra-ficha) ---")
    tables_chg = []
    q_chg_diffs = []
    for qid, l1 in quipu_l1.items():
        a = b = c_cnt = d = 0
        for i in range(len(l1) - 1):
            c1, c2 = l1[i], l1[i + 1]
            if c1["cinfo"] is None or c2["cinfo"] is None:
                continue
            is_boundary = (c1["okr_group_id"] != c2["okr_group_id"])
            is_diff_color = (c1["cinfo"]["raw"] != c2["cinfo"]["raw"])
            if is_boundary and is_diff_color:
                a += 1
            elif is_boundary and not is_diff_color:
                b += 1
            elif not is_boundary and is_diff_color:
                c_cnt += 1
            else:
                d += 1
        tables_chg.append((a, b, c_cnt, d))
        if (a + b) >= 2 and (c_cnt + d) >= 2:
            q_chg_diffs.append(a / (a + b) - c_cnt / (c_cnt + d))
    cmh_chg = cmh_test(tables_chg)
    wil_chg = wilcoxon_safe(q_chg_diffs)
    print(
        f"    Color change at group boundary vs interior | inf_q={cmh_chg['n_inf']} | "
        f"OR={cmh_chg['or_val']:.3f} [{cmh_chg['ci_lo']:.3f},{cmh_chg['ci_hi']:.3f}] p_CMH={fmt_p(cmh_chg['p'])} | "
        f"med_diff={wil_chg['med']:+.3f} (+{wil_chg['n_pos']}/-{wil_chg['n_neg']}) p_Wil={fmt_p(wil_chg['p'])}"
    )

    return results


# =============================================================================
# TEST 5D.1b — MAGNITUD NUMÉRICA Y TASA DE CUERDAS SIN NUDOS (NO_KNOTS)
# =============================================================================

def run_test_5d1b(clean_quipus):
    print("\n" + "=" * 80)
    print("TEST 5D.1b — MAGNITUD NUMÉRICA Y CUERDAS EN BLANCO (CONTROL INTRA-FICHA)")
    print("=" * 80)

    contrasts = [
        ("compound_any vs solid", lambda c: c["cinfo"]["is_compound"], lambda c: c["cinfo"]["is_solid"]),
        ("op_colon (:) vs solid", lambda c: c["cinfo"]["has_colon"], lambda c: c["cinfo"]["is_solid"]),
        ("op_dash (-) vs solid", lambda c: c["cinfo"]["has_dash"], lambda c: c["cinfo"]["is_solid"]),
        ("op_pipe (|) vs solid", lambda c: c["cinfo"]["has_pipe"], lambda c: c["cinfo"]["is_solid"]),
        ("op_star_pct vs solid", lambda c: c["cinfo"]["has_star"] or c["cinfo"]["has_pct"], lambda c: c["cinfo"]["is_solid"]),
        ("W_solid vs non-W_solid", lambda c: c["cinfo"]["is_w_solid"], lambda c: c["cinfo"]["is_solid"] and not c["cinfo"]["is_w_solid"]),
        ("W_solid vs all_non-W", lambda c: c["cinfo"]["is_w_solid"], lambda c: not c["cinfo"]["is_w_solid"]),
    ]

    for label, fn_a, fn_b in contrasts:
        # 1) Blank rate (no_knots)
        blank_tables = []
        blank_diffs = []
        # 2) All numeric (available + no_knots=0)
        aucs_all = []
        log_diffs_all = []
        # 3) Positive only (available, val > 0)
        aucs_pos = []
        log_diffs_pos = []
        med_ratios_pos = []

        for qid, clist in clean_quipus.items():
            l1 = [c for c in clist if c["okr_level"] == 1 and c["cinfo"] is not None and c["val_num"] is not None]
            grp_a = [c for c in l1 if fn_a(c)]
            grp_b = [c for c in l1 if fn_b(c)]
            if len(grp_a) < 2 or len(grp_b) < 2:
                continue

            # Blank (no_knots) 2x2
            a1 = sum(1 for c in grp_a if c["is_blank"])
            a0 = len(grp_a) - a1
            b1 = sum(1 for c in grp_b if c["is_blank"])
            b0 = len(grp_b) - b1
            blank_tables.append((a1, a0, b1, b0))
            blank_diffs.append(a1 / len(grp_a) - b1 / len(grp_b))

            # All numeric
            va = np.array([c["val_num"] for c in grp_a], dtype=float)
            vb = np.array([c["val_num"] for c in grp_b], dtype=float)
            aucs_all.append(within_quipu_auc(va, vb) - 0.5)
            log_diffs_all.append(float(np.mean(np.log1p(va)) - np.mean(np.log1p(vb))))

            # Positive only
            vap = va[va > 0]
            vbp = vb[vb > 0]
            if len(vap) >= 2 and len(vbp) >= 2:
                aucs_pos.append(within_quipu_auc(vap, vbp) - 0.5)
                log_diffs_pos.append(float(np.mean(np.log10(vap)) - np.mean(np.log10(vbp))))
                med_ratios_pos.append(float(np.median(vap) / np.median(vbp)))

        cmh_blk = cmh_test(blank_tables)
        wil_blk = wilcoxon_safe(blank_diffs)
        wil_auc_all = wilcoxon_safe(aucs_all)
        wil_log_all = wilcoxon_safe(log_diffs_all)
        wil_auc_pos = wilcoxon_safe(aucs_pos)
        wil_log_pos = wilcoxon_safe(log_diffs_pos)

        print(f"\n  [{label}]")
        print(
            f"    Blank (no_knots) : inf_q={cmh_blk['n_inf']:3d} | OR={cmh_blk['or_val']:.3f} "
            f"[{cmh_blk['ci_lo']:.3f},{cmh_blk['ci_hi']:.3f}] p_CMH={fmt_p(cmh_blk['p']):>9s} | "
            f"med_dRate={wil_blk['med']:+.3f} p_Wil={fmt_p(wil_blk['p']):>9s}"
        )
        print(
            f"    All values (>=0) : q={wil_auc_all['n']:3d} | med_AUC={0.5+wil_auc_all['med']:.3f} "
            f"mean_AUC={0.5+wil_auc_all['mean']:.3f} (+{wil_auc_all['n_pos']}/-{wil_auc_all['n_neg']}) "
            f"p_Wil(AUC)={fmt_p(wil_auc_all['p']):>9s} | med_dLog1p={wil_log_all['med']:+.3f} p_Wil(log)={fmt_p(wil_log_all['p']):>9s}"
        )
        med_r = float(np.median(med_ratios_pos)) if med_ratios_pos else np.nan
        print(
            f"    Positive (>0)    : q={wil_auc_pos['n']:3d} | med_AUC={0.5+wil_auc_pos['med']:.3f} "
            f"mean_AUC={0.5+wil_auc_pos['mean']:.3f} (+{wil_auc_pos['n_pos']}/-{wil_auc_pos['n_neg']}) "
            f"p_Wil(AUC)={fmt_p(wil_auc_pos['p']):>9s} | med_ratio={med_r:.3f}x p_Wil(log10)={fmt_p(wil_log_pos['p']):>9s}"
        )

    # Top 15 individual colors vs rest of same quipu (with BH-FDR)
    print("\n--- Top 15 colores individuales vs resto del mismo quipu (BH-FDR) ---")
    col_counts = Counter()
    for qid, clist in clean_quipus.items():
        for c in clist:
            if c["okr_level"] == 1 and c["cinfo"] is not None:
                col_counts[c["cinfo"]["raw"]] += 1
    top_colors = [col for col, _ in col_counts.most_common(15)]

    rows_out = []
    for col in top_colors:
        aucs_all, aucs_pos, blk_tables = [], [], []
        for qid, clist in clean_quipus.items():
            l1 = [c for c in clist if c["okr_level"] == 1 and c["cinfo"] is not None and c["val_num"] is not None]
            ga = [c for c in l1 if c["cinfo"]["raw"] == col]
            gb = [c for c in l1 if c["cinfo"]["raw"] != col]
            if len(ga) < 2 or len(gb) < 2:
                continue
            a1 = sum(1 for c in ga if c["is_blank"])
            b1 = sum(1 for c in gb if c["is_blank"])
            blk_tables.append((a1, len(ga) - a1, b1, len(gb) - b1))
            va = np.array([c["val_num"] for c in ga], dtype=float)
            vb = np.array([c["val_num"] for c in gb], dtype=float)
            aucs_all.append(within_quipu_auc(va, vb) - 0.5)
            vap, vbp = va[va > 0], vb[vb > 0]
            if len(vap) >= 2 and len(vbp) >= 2:
                aucs_pos.append(within_quipu_auc(vap, vbp) - 0.5)
        w_all = wilcoxon_safe(aucs_all)
        w_pos = wilcoxon_safe(aucs_pos)
        c_blk = cmh_test(blk_tables)
        rows_out.append((col, col_counts[col], w_all, w_pos, c_blk))

    q_all = bh_fdr([r[2]["p"] for r in rows_out])
    q_pos = bh_fdr([r[3]["p"] for r in rows_out])
    q_blk = bh_fdr([r[4]["p"] if not np.isnan(r[4]["p"]) else 1.0 for r in rows_out])
    for i, (col, n_c, w_all, w_pos, c_blk) in enumerate(rows_out):
        print(
            f"    {col:8s} (n={n_c:4d}) | All: q={w_all['n']:3d} AUC={0.5+w_all['mean']:.3f} p={fmt_p(w_all['p']):>8s} FDR={fmt_p(q_all[i]):>8s} | "
            f"Pos: q={w_pos['n']:3d} AUC={0.5+w_pos['mean']:.3f} p={fmt_p(w_pos['p']):>8s} FDR={fmt_p(q_pos[i]):>8s} | "
            f"Blank OR={c_blk['or_val']:.2f} p={fmt_p(c_blk['p']):>8s} FDR={fmt_p(q_blk[i]):>8s}"
        )


# =============================================================================
# TEST 5D.1c — TOP-CORDS (T) Y SUBSIDIARIAS (L2 / L3+) FRENTE A L1
# =============================================================================

def run_test_5d1c(clean_quipus, cord_by_id):
    print("\n" + "=" * 80)
    print("TEST 5D.1c — TOP-CORDS (T) Y SUBSIDIARIAS (L2 / L3+) VS L1 (CONTROL INTRA-FICHA)")
    print("=" * 80)

    def eval_role_vs_l1(role_name, role_pred, l1_exclude_pred=None):
        print(f"\n--- {role_name} vs L1 (mismos quipus) ---")
        # Collect quipus that have at least 1 colored role cord and >=1 colored L1 cord
        sub_quipus = {}
        for qid, clist in clean_quipus.items():
            rc = [c for c in clist if role_pred(c) and c["cinfo"] is not None]
            l1c = [c for c in clist if c["okr_level"] == 1 and c["cinfo"] is not None
                   and (l1_exclude_pred is None or not l1_exclude_pred(c))]
            if len(rc) >= 1 and len(l1c) >= 1:
                sub_quipus[qid] = (rc, l1c)

        tot_r = sum(len(v[0]) for v in sub_quipus.values())
        tot_l1 = sum(len(v[1]) for v in sub_quipus.values())
        print(f"  Quipus con {role_name}: {len(sub_quipus)} | cuerdas {role_name}={tot_r}, L1={tot_l1}")

        # 1) Compound vs solid & operators
        for fname, ffn in [
            ("compound_any", lambda c: c["cinfo"]["is_compound"]),
            ("op_colon (:)", lambda c: c["cinfo"]["has_colon"]),
            ("op_dash (-)", lambda c: c["cinfo"]["has_dash"]),
            ("op_pipe (|)", lambda c: c["cinfo"]["has_pipe"]),
            ("op_star_pct", lambda c: c["cinfo"]["has_star"] or c["cinfo"]["has_pct"]),
            ("solid_W", lambda c: c["cinfo"]["is_w_solid"]),
        ]:
            tables = []
            q_diffs = []
            for qid, (rc, l1c) in sub_quipus.items():
                a = sum(1 for c in rc if ffn(c))
                b = len(rc) - a
                c_cnt = sum(1 for c in l1c if ffn(c))
                d = len(l1c) - c_cnt
                tables.append((a, b, c_cnt, d))
                if (a + c_cnt) > 0 and (b + d) > 0:
                    q_diffs.append(a / len(rc) - c_cnt / len(l1c))
            cmh = cmh_test(tables)
            wil = wilcoxon_safe(q_diffs)
            r_rate = sum(sum(1 for c in rc if ffn(c)) for rc, _ in sub_quipus.values()) / max(tot_r, 1)
            l1_rate = sum(sum(1 for c in l1c if ffn(c)) for _, l1c in sub_quipus.values()) / max(tot_l1, 1)
            print(
                f"    {fname:15s} | role={100*r_rate:5.1f}% vs L1={100*l1_rate:5.1f}% | "
                f"inf_q={cmh['n_inf']:3d} | OR={cmh['or_val']:.3f} [{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] "
                f"p_CMH={fmt_p(cmh['p']):>9s} | med_d={wil['med']:+.3f} (+{wil['n_pos']}/-{wil['n_neg']}) p_Wil={fmt_p(wil['p']):>9s}"
            )

        # 2) Top 20 individual colors in this subset (with BH-FDR)
        cc = Counter()
        for qid, (rc, l1c) in sub_quipus.items():
            for c in rc + l1c:
                cc[c["cinfo"]["raw"]] += 1
        top20 = [col for col, _ in cc.most_common(20)]
        col_rows = []
        for col in top20:
            tables = []
            q_diffs = []
            obs_r = 0
            obs_l1 = 0
            for qid, (rc, l1c) in sub_quipus.items():
                a = sum(1 for c in rc if c["cinfo"]["raw"] == col)
                b = len(rc) - a
                c_cnt = sum(1 for c in l1c if c["cinfo"]["raw"] == col)
                d = len(l1c) - c_cnt
                obs_r += a
                obs_l1 += c_cnt
                tables.append((a, b, c_cnt, d))
                if (a + c_cnt) > 0 and (b + d) > 0:
                    q_diffs.append(a / len(rc) - c_cnt / len(l1c))
            cmh = cmh_test(tables)
            wil = wilcoxon_safe(q_diffs)
            col_rows.append((col, obs_r, obs_l1, cmh, wil))

        qvals = bh_fdr([r[3]["p"] if not np.isnan(r[3]["p"]) else 1.0 for r in col_rows])
        print(f"  Colores con señal en {role_name} vs L1 (Top 20 probados, ordenados por p_CMH):")
        order = np.argsort([r[3]["p"] if not np.isnan(r[3]["p"]) else 1.0 for r in col_rows])
        for idx in order[:12]:
            col, obs_r, obs_l1, cmh, wil = col_rows[idx]
            print(
                f"    {col:8s} | role={obs_r:4d} ({100*obs_r/tot_r:4.1f}%) vs L1={obs_l1:5d} ({100*obs_l1/tot_l1:4.1f}%) | "
                f"inf_q={cmh['n_inf']:3d} | OR={cmh['or_val']:.3f} [{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] "
                f"p_CMH={fmt_p(cmh['p']):>9s} FDR={fmt_p(qvals[idx]):>8s} | p_Wil={fmt_p(wil['p']):>9s}"
            )

    eval_role_vs_l1("TOP-CORDS (T o lvl<0)", lambda c: c["is_top"], l1_exclude_pred=lambda c: c["is_top"])
    eval_role_vs_l1("TOP-CORDS (solo lvl=-1)", lambda c: c["is_top_neg"], l1_exclude_pred=lambda c: c["is_top"])
    eval_role_vs_l1("SUBSIDIARIAS L2", lambda c: c["okr_level"] == 2)
    eval_role_vs_l1("SUBSIDIARIAS L3+", lambda c: c["okr_level"] >= 3)

    # 3) PARENT-CHILD COLOR INHERITANCE / CONTRAST (L2 vs parent L1, L3 vs parent L2)
    print("\n--- Herencia vs Contraste Cromático Padre → Hijo (L2 vs su L1 padre; control permutacional intra-ficha) ---")
    for child_lvl, parent_lvl, label in [(2, 1, "L2 -> padre L1"), (3, 2, "L3 -> padre L2")]:
        obs_matches = 0
        exp_matches = 0.0
        n_pairs = 0
        q_diffs = []
        # Also test exact within-quipu permutation (shuffling parent-child pairing inside each quipu)
        q_pair_data = []
        for qid, clist in clean_quipus.items():
            parents = [c for c in clist if c["okr_level"] == parent_lvl and c["cinfo"] is not None]
            if len(parents) < 2:
                continue
            p_col_counts = Counter(c["cinfo"]["raw"] for c in parents)
            n_p = len(parents)
            pairs = []
            for c in clist:
                if c["okr_level"] == child_lvl and c["cinfo"] is not None and c["parent_cord_id"] in cord_by_id:
                    par = cord_by_id[c["parent_cord_id"]]
                    if par["cinfo"] is not None and par["okr_level"] == parent_lvl:
                        pairs.append((c["cinfo"]["raw"], par["cinfo"]["raw"]))
            if not pairs:
                continue
            q_obs = sum(1 for cc, pc in pairs if cc == pc)
            # Null 1: random parent from same quipu (uniform over all L1/L2 in quipu)
            q_exp = sum(p_col_counts[cc] / n_p for cc, _ in pairs)
            obs_matches += q_obs
            exp_matches += q_exp
            n_pairs += len(pairs)
            # Null 2 (stricter!): permute pairings among existing (child, actual_parent) pairs in quipu
            if len(set(pc for _, pc in pairs)) >= 2 and len(set(cc for cc, _ in pairs)) >= 2:
                q_pair_data.append(pairs)
            q_diffs.append((q_obs - q_exp) / len(pairs))

        # Exact permutation p-value for Null 2 (shuffling parent labels among parent-bearing cords)
        obs_n2 = sum(sum(1 for cc, pc in ps if cc == pc) for ps in q_pair_data)
        B = 2000
        perm_n2 = np.zeros(B)
        for ps in q_pair_data:
            ch = np.array([cc for cc, _ in ps])
            pa = np.array([pc for _, pc in ps])
            for b in range(B):
                perm_n2[b] += np.sum(ch == RNG.permutation(pa))
        exp_n2 = float(np.mean(perm_n2))
        sd_n2 = float(np.std(perm_n2))
        z_n2 = (obs_n2 - exp_n2) / sd_n2 if sd_n2 > 0 else 0.0
        p_n2 = (np.sum(np.abs(perm_n2 - exp_n2) >= abs(obs_n2 - exp_n2)) + 1) / (B + 1)
        wil = wilcoxon_safe(q_diffs)
        print(
            f"  {label:16s} | n_pares={n_pairs:5d} | Obs_match={obs_matches:4d} ({100*obs_matches/max(n_pairs,1):.1f}%) "
            f"vs Exp(quipu)={exp_matches:6.1f} ({100*exp_matches/max(n_pairs,1):.1f}%) | "
            f"Ratio={obs_matches/max(exp_matches,1e-9):.3f} | p_Wil={fmt_p(wil['p'])} | "
            f"Strict_perm (q={len(q_pair_data)}): Obs={obs_n2} Exp={exp_n2:.1f} z={z_n2:+.2f} p_perm={fmt_p(p_n2)}"
        )

    # 4) Check QU0184 (MB in subs) and QU0048 (AB in subs) specifically
    print("\n--- Chequeo de casos de rondas previas (QU0184 y QU0048) ---")
    for qid in ("QU0184", "QU0048"):
        if qid in clean_quipus:
            clist = clean_quipus[qid]
            l1c = Counter(c["cinfo"]["raw"] for c in clist if c["okr_level"] == 1 and c["cinfo"])
            l2c = Counter(c["cinfo"]["raw"] for c in clist if c["okr_level"] == 2 and c["cinfo"])
            print(f"  {qid}: L1 top={l1c.most_common(5)} | L2 top={l2c.most_common(5)}")


# =============================================================================
# TEST 5D.1d — RELACIÓN COLOR <-> ANCLAJE (R/V), DIRECCIÓN DE NUDOS (S/Z), TORSIÓN
# =============================================================================

def mutual_info_gstat(x_codes, y_codes):
    """2 * N * MI = G-statistic (log-likelihood ratio) for contingency table of integer codes."""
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


def run_test_5d1d(clean_quipus):
    print("\n" + "=" * 80)
    print("TEST 5D.1d — COLOR <-> ANCLAJE (R/V), DIRECCIÓN DE NUDOS (S/Z) Y TORSIÓN (LARGE)")
    print("=" * 80)

    def analyze_binary_constructive(title, cords_fn, bin_fn, pos_label, neg_label):
        """
        bin_fn(cord) returns 1 (pos_label), 0 (neg_label), or None.
        Runs:
          1) Global directionality (CMH + Wilcoxon) for compound_any, :, -, |, solid_W, and top 10 colors.
          2) Local convention test: summed within-quipu G-statistic (color_pattern x binary) vs 2000 within-quipu permutations!
          3) Per-quipu Fisher/G-test with BH-FDR to identify specific quipus with genuine local color<->constructive rules.
        """
        print(f"\n--- {title} ({pos_label}=1 vs {neg_label}=0) ---")
        mixed_quipus = {}
        for qid, clist in clean_quipus.items():
            sub = []
            for c in cords_fn(clist):
                if c["cinfo"] is None:
                    continue
                bval = bin_fn(c)
                if bval is not None:
                    sub.append((c, bval))
            n1 = sum(b for _, b in sub)
            n0 = len(sub) - n1
            if n1 >= 2 and n0 >= 2:
                mixed_quipus[qid] = sub

        tot_cords = sum(len(v) for v in mixed_quipus.values())
        tot_1 = sum(sum(b for _, b in v) for v in mixed_quipus.values())
        print(f"  Quipus mixtos ({pos_label}>=2 y {neg_label}>=2): {len(mixed_quipus)} | cuerdas={tot_cords} ({pos_label}={tot_1}, {neg_label}={tot_cords-tot_1})")
        if len(mixed_quipus) == 0:
            return

        # 1) Global directionality (CMH)
        for fname, ffn in [
            ("compound_any", lambda c: c["cinfo"]["is_compound"]),
            ("op_colon (:)", lambda c: c["cinfo"]["has_colon"]),
            ("op_dash (-)", lambda c: c["cinfo"]["has_dash"]),
            ("op_pipe (|)", lambda c: c["cinfo"]["has_pipe"]),
            ("solid_W", lambda c: c["cinfo"]["is_w_solid"]),
            ("solid_AB", lambda c: c["cinfo"]["raw"] == "AB"),
            ("solid_MB", lambda c: c["cinfo"]["raw"] == "MB"),
            ("solid_KB", lambda c: c["cinfo"]["raw"] == "KB"),
        ]:
            tables = []
            q_diffs = []
            for qid, sub in mixed_quipus.items():
                a = sum(1 for c, b in sub if ffn(c) and b == 1)
                b_cnt = sum(1 for c, b in sub if ffn(c) and b == 0)
                c_cnt = sum(1 for c, b in sub if not ffn(c) and b == 1)
                d = sum(1 for c, b in sub if not ffn(c) and b == 0)
                tables.append((a, b_cnt, c_cnt, d))
                if (a + b_cnt) >= 1 and (c_cnt + d) >= 1:
                    q_diffs.append(a / (a + b_cnt) - c_cnt / (c_cnt + d))
            cmh = cmh_test(tables)
            wil = wilcoxon_safe(q_diffs)
            print(
                f"    {fname:15s} | inf_q={cmh['n_inf']:3d} | OR({pos_label})={cmh['or_val']:.3f} "
                f"[{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] p_CMH={fmt_p(cmh['p']):>9s} | "
                f"med_d={wil['med']:+.3f} p_Wil={fmt_p(wil['p']):>9s}"
            )

        # 2) Local convention test (any color_pattern <-> binary coupling within quipu, regardless of sign!)
        B = 2000
        obs_g_total = 0.0
        perm_g_total = np.zeros(B)
        per_quipu_res = []

        for qid, sub in mixed_quipus.items():
            cols = [c["cinfo"]["raw"] for c, _ in sub]
            uniq_c = {col: i for i, col in enumerate(sorted(set(cols)))}
            if len(uniq_c) < 2:
                continue
            x = np.array([uniq_c[col] for col in cols], dtype=np.int32)
            y = np.array([b for _, b in sub], dtype=np.int32)
            g_obs = mutual_info_gstat(x, y)
            obs_g_total += g_obs
            g_perms = np.empty(B, dtype=float)
            for b in range(B):
                g_perms[b] = mutual_info_gstat(x, RNG.permutation(y))
            perm_g_total += g_perms
            p_q = (np.sum(g_perms >= g_obs - 1e-12) + 1) / (B + 1)
            # Cramér's V from G-stat approximation or chi2
            n_q = len(y)
            cramers_v = math.sqrt(min(g_obs / n_q, 1.0))
            per_quipu_res.append((qid, n_q, len(uniq_c), g_obs, float(np.mean(g_perms)), cramers_v, p_q))

        exp_g = float(np.mean(perm_g_total))
        sd_g = float(np.std(perm_g_total))
        z_g = (obs_g_total - exp_g) / sd_g if sd_g > 0 else 0.0
        p_g = (np.sum(perm_g_total >= obs_g_total - 1e-12) + 1) / (B + 1)
        qvals = bh_fdr([r[6] for r in per_quipu_res])
        n_sig_fdr05 = int(np.sum(qvals < 0.05))
        n_sig_p01 = int(sum(1 for r in per_quipu_res if r[6] < 0.01))
        print(
            f"  >> ACOPLAMIENTO LOCAL (G-stat intra-ficha color <-> {pos_label}/{neg_label}): "
            f"q_eval={len(per_quipu_res)} | G_obs={obs_g_total:.1f} vs G_exp={exp_g:.1f} (ratio={obs_g_total/max(exp_g,1e-9):.2f}x) "
            f"| z={z_g:+.2f} | p_perm={fmt_p(p_g)} | quipus FDR<0.05: {n_sig_fdr05} (p<0.01: {n_sig_p01})"
        )
        # Print top 5 quipus with strongest local coupling
        order = np.argsort([r[6] for r in per_quipu_res])
        if n_sig_fdr05 > 0 or p_g < 0.05:
            top_str = ", ".join(
                f"{per_quipu_res[i][0]}(n={per_quipu_res[i][1]},G={per_quipu_res[i][3]:.1f},q={fmt_p(qvals[i])})"
                for i in order[:6]
            )
            print(f"     Top quipus acoplados: {top_str}")

        # 2b) Same local convention test restricted to compound vs solid (2x2 local coupling, flips allowed!)
        obs_g2 = 0.0
        perm_g2 = np.zeros(B)
        n_q2 = 0
        for qid, sub in mixed_quipus.items():
            x = np.array([1 if c["cinfo"]["is_compound"] else 0 for c, _ in sub], dtype=np.int32)
            if x.min() == x.max():
                continue
            y = np.array([b for _, b in sub], dtype=np.int32)
            n_q2 += 1
            obs_g2 += mutual_info_gstat(x, y)
            for b in range(B):
                perm_g2[b] += mutual_info_gstat(x, RNG.permutation(y))
        if n_q2 > 0:
            exp_g2 = float(np.mean(perm_g2))
            z_g2 = (obs_g2 - exp_g2) / max(float(np.std(perm_g2)), 1e-9)
            p_g2 = (np.sum(perm_g2 >= obs_g2 - 1e-12) + 1) / (B + 1)
            print(
                f"  >> ACOPLAMIENTO LOCAL (sólido/compuesto <-> {pos_label}/{neg_label}): "
                f"q={n_q2} | G_obs={obs_g2:.1f} vs G_exp={exp_g2:.1f} | z={z_g2:+.2f} | p_perm={fmt_p(p_g2)}"
            )

    # A) Attachment R vs V on L1 cords
    analyze_binary_constructive(
        "A. Anclaje L1 (R vs V)",
        lambda cl: [c for c in cl if c["okr_level"] == 1],
        lambda c: 1 if c["attachment"] == "R" else (0 if c["attachment"] == "V" else None),
        "R", "V"
    )

    # B) Knot direction S vs Z on L1 cords (pure/majority S vs Z)
    def cord_knot_dir(c, ktype=None):
        kd = c["knots"]
        if kd is None:
            return None
        d = kd if ktype is None else kd["by_type"][ktype]
        ns, nz = d["S"], d["Z"]
        if ns + nz == 0:
            return None
        if ns > nz:
            return 1  # S-dominant
        if nz > ns:
            return 0  # Z-dominant
        return None  # exact tie

    analyze_binary_constructive(
        "B1. Dirección de nudos L1 (todos los tipos, mayoría S vs Z)",
        lambda cl: [c for c in cl if c["okr_level"] == 1],
        lambda c: cord_knot_dir(c, None),
        "S", "Z"
    )
    for kt, kt_name in [("S", "nudos simples (S)"), ("L", "nudos largos (L)"), ("E", "nudos en 8 (E)")]:
        analyze_binary_constructive(
            f"B2. Dirección de nudos L1 estratificada: {kt_name}",
            lambda cl: [c for c in cl if c["okr_level"] == 1],
            lambda c, k=kt: cord_knot_dir(c, k),
            "S", "Z"
        )

    # C) Cord twist S vs Z on L1 cords
    analyze_binary_constructive(
        "C. Torsión de cuerda L1 (TWIST S vs Z)",
        lambda cl: [c for c in cl if c["okr_level"] == 1],
        lambda c: 1 if c["twist"] == "S" else (0 if c["twist"] == "Z" else None),
        "S", "Z"
    )


# =============================================================================
# TEST 5D.2 — MOTIVOS CROMÁTICOS ESTRUCTURALES (GRUPOS m=3..8)
# =============================================================================

def canonical_sig(colors):
    """Map sequence of colors to canonical restricted growth string 'A','B','C',..."""
    mapping = {}
    out = []
    nxt = 0
    for c in colors:
        if c not in mapping:
            mapping[c] = chr(ord("A") + nxt)
            nxt += 1
        out.append(mapping[c])
    return "".join(out)


def classify_archetype(sig):
    """
    Mutually exclusive, exhaustive structural chromatic archetype for m=3..8.
    """
    m = len(sig)
    uniq = set(sig)
    k = len(uniq)
    if k == 1:
        return "MONOCHROME"          # AAAA...
    if k == m:
        return "RAINBOW"             # ABCD...
    if k == 2:
        # Head marked: A followed by all B (ABBB...)
        if sig[0] == "A" and all(ch == "B" for ch in sig[1:]):
            return "HEAD_MARKED"
        # Tail marked: all A followed by single B (AAAB)
        if sig[-1] == "B" and all(ch == "A" for ch in sig[:-1]):
            return "TAIL_MARKED"
        # Check contiguous runs
        runs = 1 + sum(1 for i in range(1, m) if sig[i] != sig[i - 1])
        if runs == 2:
            # Since HEAD_MARKED and TAIL_MARKED excluded, both runs have len >= 2!
            return "BIPARTITE_RUNS"  # AABB, AAABB, AABBB, AAABBB, ...
        # Strict alternation ABAB... (m >= 4; note m=3 ABA is framed/alternating, let's check!)
        if all(sig[i] == ("A" if i % 2 == 0 else "B") for i in range(m)):
            return "ALTERNATING"     # ABA (m=3), ABAB (m=4), ABABA (m=5), ...
    # Periodic alternation of period 3 (e.g. ABCABC)
    if m >= 6 and k == 3 and all(sig[i] == sig[i % 3] for i in range(m)):
        return "ALTERNATING"
    # Multi-color contiguous runs (k >= 3, every color is a single contiguous run, e.g. AABBCC, AABBC)
    runs = 1 + sum(1 for i in range(1, m) if sig[i] != sig[i - 1])
    if runs == k:
        return "MULTI_RUNS"
    # Framed / symmetric ends (sig[0] == sig[-1], e.g. ABBA, ABCA)
    if sig[0] == sig[-1]:
        return "FRAMED"
    return "OTHER"


def run_test_5d2(clean_quipus):
    print("\n" + "=" * 80)
    print("TEST 5D.2 — MOTIVOS CROMÁTICOS ABSTRACTOS Y PREDICCIÓN NUMÉRICA (m=3..8)")
    print("=" * 80)

    # Extract all fully-colored L1 groups of size m=3..8
    groups_all = []
    quipu_group_structure = {}  # for within-quipu color permutation null!

    for qid, clist in clean_quipus.items():
        l1 = sorted([c for c in clist if c["okr_level"] == 1], key=lambda x: x["recorded_order"])
        gmap = defaultdict(list)
        for c in l1:
            if c["okr_group_id"] is not None:
                gmap[c["okr_group_id"]].append(c)

        # Store full L1 colored cords and group slices for within-quipu shuffling
        l1_colored = [c for c in l1 if c["cinfo"] is not None]
        if len(l1_colored) >= 12:
            # Map each fully colored m=3..8 group to indices in l1_colored
            idx_map = {c["cord_id"]: i for i, c in enumerate(l1_colored)}
            g_slices = []
            for gid, gcords in gmap.items():
                m = len(gcords)
                if 3 <= m <= 8 and all(c["cinfo"] is not None for c in gcords):
                    cols = [c["cinfo"]["raw"] for c in gcords]
                    sig = canonical_sig(cols)
                    arch = classify_archetype(sig)
                    vals_valid = all(c["val_num"] is not None for c in gcords)
                    vals = [c["val_num"] for c in gcords] if vals_valid else None
                    groups_all.append(dict(
                        quipu_id=qid, group_id=gid, m=m, cords=gcords,
                        colors=cols, sig=sig, arch=arch,
                        vals=vals,
                        has_nonzero=(vals is not None and any(v > 0 for v in vals)),
                    ))
                    g_slices.append([idx_map[c["cord_id"]] for c in gcords])
            if g_slices:
                quipu_group_structure[qid] = (
                    [c["cinfo"]["raw"] for c in l1_colored],
                    g_slices
                )

    print(f"  Total grupos L1 íntegramente coloreados (m=3..8): {len(groups_all)} en {len(quipu_group_structure)} quipus")
    m_dist = Counter(g["m"] for g in groups_all)
    print(f"  Distribución por tamaño m: {sorted(m_dist.items())}")

    # 1) ARCHETYPE PREVALENCE + WITHIN-QUIPU COLOR PERMUTATION NULL (B=1000)
    arch_order = [
        "MONOCHROME", "RAINBOW", "HEAD_MARKED", "TAIL_MARKED",
        "BIPARTITE_RUNS", "MULTI_RUNS", "ALTERNATING", "FRAMED", "OTHER"
    ]
    obs_arch = Counter(g["arch"] for g in groups_all)

    B_null = 1000
    perm_arch = {a: np.zeros(B_null) for a in arch_order}
    for qid, (col_pool, g_slices) in quipu_group_structure.items():
        # Convert strings to int ids for speed
        uniq = {c: i for i, c in enumerate(set(col_pool))}
        pool_arr = np.array([uniq[c] for c in col_pool], dtype=np.int32)
        for b in range(B_null):
            shuf = RNG.permutation(pool_arr)
            for sl in g_slices:
                sub = shuf[sl]
                # Fast canonical sig
                mp = {}
                nxt = 0
                chars = []
                for v in sub:
                    v_int = int(v)
                    if v_int not in mp:
                        mp[v_int] = chr(65 + nxt)
                        nxt += 1
                    chars.append(mp[v_int])
                a = classify_archetype("".join(chars))
                perm_arch[a][b] += 1

    print("\n--- A. Prevalencia de arquetipos cromáticos (m=3..8) vs Nulo permutacional intra-ficha (B=1000) ---")
    tot_g = len(groups_all)
    for a in arch_order:
        obs = obs_arch[a]
        exp = float(np.mean(perm_arch[a]))
        sd = float(np.std(perm_arch[a]))
        z = (obs - exp) / sd if sd > 0 else 0.0
        p = (np.sum(np.abs(perm_arch[a] - exp) >= abs(obs - exp) - 1e-12) + 1) / (B_null + 1)
        ratio = obs / exp if exp > 0 else np.nan
        print(
            f"    {a:16s} | Obs={obs:4d} ({100*obs/tot_g:5.1f}%) | Exp_null={exp:6.1f} ({100*exp/tot_g:5.1f}%) "
            f"| Ratio={ratio:5.2f}x | z={z:+7.2f} | p_perm={fmt_p(p):>8s}"
        )

    # Breakdown by m=3..8 for key archetypes
    print("\n--- B. Desglose de arquetipos por tamaño de grupo m=3..8 ---")
    hdr = "    m  |  N   |  MONO  | RAINBW |  HEAD  |  TAIL  | BIPART | M_RUNS | ALTERN | FRAMED |  OTHER"
    print(hdr)
    for m in range(3, 9):
        gm = [g for g in groups_all if g["m"] == m]
        cm = Counter(g["arch"] for g in gm)
        print(
            f"    {m}  | {len(gm):4d} | {cm['MONOCHROME']:6d} | {cm['RAINBOW']:6d} | {cm['HEAD_MARKED']:6d} | "
            f"{cm['TAIL_MARKED']:6d} | {cm['BIPARTITE_RUNS']:6d} | {cm['MULTI_RUNS']:6d} | "
            f"{cm['ALTERNATING']:6d} | {cm['FRAMED']:6d} | {cm['OTHER']:6d}"
        )

    # Direct symmetry test: HEAD_MARKED vs TAIL_MARKED
    n_head = obs_arch["HEAD_MARKED"]
    n_tail = obs_arch["TAIL_MARKED"]
    p_ht = float(stats.binomtest(n_head, n_head + n_tail, 0.5).pvalue) if (n_head + n_tail) > 0 else 1.0
    # Per-quipu paired Wilcoxon of HEAD_MARKED - TAIL_MARKED
    q_ht = []
    by_q = defaultdict(list)
    for g in groups_all:
        by_q[g["quipu_id"]].append(g)
    for qid, gs in by_q.items():
        nh = sum(1 for g in gs if g["arch"] == "HEAD_MARKED")
        nt = sum(1 for g in gs if g["arch"] == "TAIL_MARKED")
        if nh + nt > 0:
            q_ht.append(nh - nt)
    wil_ht = wilcoxon_safe(q_ht)
    print(
        f"\n  >> Asimetría direccional HEAD_MARKED (ABBB) vs TAIL_MARKED (AAAB): "
        f"{n_head} vs {n_tail} (ratio={n_head/max(n_tail,1):.2f}x, p_binom={fmt_p(p_ht)}) | "
        f"por quipu (q={wil_ht['n']}): +{wil_ht['n_pos']}/-{wil_ht['n_neg']} p_Wil={fmt_p(wil_ht['p'])}"
    )

    # Also check exact top signatures per m
    print("\n--- C. Top 6 firmas cromáticas exactas por tamaño m=3..8 ---")
    for m in range(3, 9):
        sigs = Counter(g["sig"] for g in groups_all if g["m"] == m)
        top_s = ", ".join(f"{s}:{n}" for s, n in sigs.most_common(6))
        print(f"    m={m} (N={sum(sigs.values()):3d}): {top_s}")

    # =========================================================================
    # 2) DOES CHROMATIC ARCHETYPE PREDICT NUMERIC BEHAVIOR?
    # =========================================================================
    print("\n--- D. ¿El arquetipo cromático predice el comportamiento numérico? (controles permutacionales + línea base MONOCHROME) ---")
    B_num = 5000

    # Helper: groups with valid numeric values and at least 1 nonzero cord
    num_groups = [g for g in groups_all if g["has_nonzero"]]
    mono_by_m = defaultdict(list)
    for g in num_groups:
        if g["arch"] == "MONOCHROME":
            mono_by_m[g["m"]].append(g)

    def test_edge_marked(arch_name, edge_idx_fn):
        """
        Test whether the marked edge cord (pos 0 for HEAD_MARKED, pos -1 for TAIL_MARKED)
        has distinct magnitude, argmax, argmin, blank, or exact-sum role.
        Two controls:
          1) Within-group permutation (shuffling values across the m positions of each group).
          2) Size-matched MONOCHROME baseline (Mann-Whitney / Fisher exact comparing arch vs MONOCHROME of same m!).
        """
        gs = [g for g in num_groups if g["arch"] == arch_name]
        # Also include all-zero groups just to check blank rate on all valid groups
        gs_all_valid = [g for g in groups_all if g["arch"] == arch_name and g["vals"] is not None]
        print(f"\n  [{arch_name}] N_num(>0)={len(gs)} (N_valid={len(gs_all_valid)})")
        if len(gs) < 5:
            return

        # Compute metrics on each group
        def compute_edge_metrics(group_list):
            d_log = []
            gt_mean = []
            is_argmax = []
            is_argmin = []
            is_blank_edge = []
            is_exact_sum = []
            is_near_sum = []
            for g in group_list:
                v = np.array(g["vals"], dtype=float)
                ei = edge_idx_fn(len(v))
                ev = v[ei]
                rest = np.delete(v, ei)
                d_log.append(math.log1p(ev) - float(np.mean(np.log1p(rest))))
                gt_mean.append(1.0 if ev > np.mean(rest) else 0.0)
                # Strict argmax / argmin (credit 1/k for ties)
                mx = np.max(v)
                mn = np.min(v)
                is_argmax.append(1.0 / np.sum(v == mx) if ev == mx else 0.0)
                is_argmin.append(1.0 / np.sum(v == mn) if ev == mn else 0.0)
                is_blank_edge.append(1.0 if ev == 0 else 0.0)
                s_rest = np.sum(rest)
                is_exact_sum.append(1.0 if (ev > 0 and s_rest > 0 and ev == s_rest) else 0.0)
                is_near_sum.append(1.0 if (ev > 0 and s_rest > 0 and abs(ev - s_rest) / s_rest <= 0.05) else 0.0)
            return dict(
                d_log=np.array(d_log),
                gt_mean=np.array(gt_mean),
                is_argmax=np.array(is_argmax),
                is_argmin=np.array(is_argmin),
                is_blank=np.array(is_blank_edge),
                is_exact_sum=np.array(is_exact_sum),
                is_near_sum=np.array(is_near_sum),
            )

        obs_m = compute_edge_metrics(gs)

        # Control 1: Within-group permutation (pick random position as edge in each group)
        perm_stats = {k: np.zeros(B_num) for k in obs_m}
        for b in range(B_num):
            # Vectorized per group? Loop over ~100-300 groups is fast enough if B=2000; let's use B=2000
            pass
        B_p = 2000
        perm_stats = {k: np.zeros(B_p) for k in obs_m}
        for g in gs:
            v = np.array(g["vals"], dtype=float)
            m = len(v)
            logv = np.log1p(v)
            sum_logv = np.sum(logv)
            sum_v = np.sum(v)
            mx = np.max(v)
            mn = np.min(v)
            n_mx = np.sum(v == mx)
            n_mn = np.sum(v == mn)
            # Precompute metric for each possible choice of edge index i=0..m-1
            d_log_i = np.array([logv[i] - (sum_logv - logv[i]) / (m - 1) for i in range(m)])
            gt_mean_i = np.array([1.0 if v[i] > (sum_v - v[i]) / (m - 1) else 0.0 for i in range(m)])
            argmax_i = np.array([1.0 / n_mx if v[i] == mx else 0.0 for i in range(m)])
            argmin_i = np.array([1.0 / n_mn if v[i] == mn else 0.0 for i in range(m)])
            blank_i = np.array([1.0 if v[i] == 0 else 0.0 for i in range(m)])
            exsum_i = np.array([1.0 if (v[i] > 0 and (sum_v - v[i]) > 0 and v[i] == (sum_v - v[i])) else 0.0 for i in range(m)])
            nrsum_i = np.array([1.0 if (v[i] > 0 and (sum_v - v[i]) > 0 and abs(v[i] - (sum_v - v[i])) / (sum_v - v[i]) <= 0.05) else 0.0 for i in range(m)])

            choices = RNG.integers(0, m, size=B_p)
            perm_stats["d_log"] += d_log_i[choices]
            perm_stats["gt_mean"] += gt_mean_i[choices]
            perm_stats["is_argmax"] += argmax_i[choices]
            perm_stats["is_argmin"] += argmin_i[choices]
            perm_stats["is_blank"] += blank_i[choices]
            perm_stats["is_exact_sum"] += exsum_i[choices]
            perm_stats["is_near_sum"] += nrsum_i[choices]

        for k in perm_stats:
            perm_stats[k] /= len(gs)

        # Control 2: Size-matched MONOCHROME baseline (same m distribution!)
        # Stratified comparison by m: compare arch_name vs MONOCHROME of exact same m!
        mono_matched_means = {k: [] for k in obs_m}
        mono_pvals = {}
        # Build size-weighted monochrome expectation and stratified permutation test (arch vs mono within each m)
        m_counts = Counter(g["m"] for g in gs)
        # Collect metrics for all monochrome groups
        mono_metrics_by_m = {m: compute_edge_metrics(mono_by_m[m]) for m in m_counts if len(mono_by_m[m]) > 0}
        arch_metrics_by_m = {m: compute_edge_metrics([g for g in gs if g["m"] == m]) for m in m_counts}

        for k in obs_m:
            # Size-matched expected mean in MONOCHROME
            w_mono = 0.0
            w_tot = 0
            # Stratified permutation test of (arch mean - mono mean) across m strata
            obs_diff_sum = 0.0
            perm_diff_sum = np.zeros(B_p)
            for m, cnt in m_counts.items():
                if m not in mono_metrics_by_m:
                    continue
                xa = arch_metrics_by_m[m][k]
                xm = mono_metrics_by_m[m][k]
                w_mono += len(xa) * float(np.mean(xm))
                w_tot += len(xa)
                obs_diff_sum += len(xa) * (float(np.mean(xa)) - float(np.mean(xm)))
                comb = np.concatenate([xa, xm])
                na, nm = len(xa), len(xm)
                ntot = na + nm
                sum_all = float(np.sum(comb))
                for b in range(B_p):
                    idx = RNG.choice(ntot, size=na, replace=False)
                    sa = float(np.sum(comb[idx]))
                    sm = sum_all - sa
                    perm_diff_sum[b] += na * (sa / na - sm / nm)
            mono_mean = w_mono / max(w_tot, 1)
            p_vs_mono = (np.sum(np.abs(perm_diff_sum) >= abs(obs_diff_sum) - 1e-12) + 1) / (B_p + 1)
            mono_matched_means[k] = mono_mean
            mono_pvals[k] = p_vs_mono

        for k, k_lbl in [
            ("d_log", "mean(log1p(edge) - mean_rest)"),
            ("gt_mean", "P(edge > mean(rest))"),
            ("is_argmax", "P(edge == argmax)"),
            ("is_argmin", "P(edge == argmin)"),
            ("is_blank", "P(edge == 0 / no_knots)"),
            ("is_exact_sum", "P(edge == sum(rest) exact)"),
            ("is_near_sum", "P(edge ≈ sum(rest) ±5%)"),
        ]:
            ov = float(np.mean(obs_m[k]))
            ev = float(np.mean(perm_stats[k]))
            p_wg = (np.sum(np.abs(perm_stats[k] - ev) >= abs(ov - ev) - 1e-12) + 1) / (B_p + 1)
            mv = mono_matched_means[k]
            pm = mono_pvals[k]
            print(
                f"    {k_lbl:30s} | Obs={ov:+.4f} | Null_wg={ev:+.4f} (p_wg={fmt_p(p_wg):>8s}) "
                f"| Mono_m={mv:+.4f} (p_vs_Mono={fmt_p(pm):>8s})"
            )

        # Check what colors appear at the marked edge!
        edge_cords = [g["cords"][edge_idx_fn(g["m"])] for g in gs_all_valid]
        body_cords = [c for g in gs_all_valid for i, c in enumerate(g["cords"]) if i != edge_idx_fn(g["m"])]
        e_comp = sum(1 for c in edge_cords if c["cinfo"]["is_compound"]) / len(edge_cords)
        b_comp = sum(1 for c in body_cords if c["cinfo"]["is_compound"]) / len(body_cords)
        e_w = sum(1 for c in edge_cords if c["cinfo"]["is_w_solid"]) / len(edge_cords)
        b_w = sum(1 for c in body_cords if c["cinfo"]["is_w_solid"]) / len(body_cords)
        top_e = Counter(c["cinfo"]["raw"] for c in edge_cords).most_common(5)
        print(
            f"    Color en posición marcada: compuesto={100*e_comp:.1f}% (cuerpo {100*b_comp:.1f}%), "
            f"W={100*e_w:.1f}% (cuerpo {100*b_w:.1f}%) | Top marcados: {top_e}"
        )

    test_edge_marked("HEAD_MARKED", lambda m: 0)
    test_edge_marked("TAIL_MARKED", lambda m: m - 1)

    # 3) BIPARTITE_RUNS (AABB, AAABB, AABBB, AAABBB, ...)
    bip_gs = [g for g in num_groups if g["arch"] == "BIPARTITE_RUNS"]
    print(f"\n  [BIPARTITE_RUNS (AABB, AAABB, ...)] N_num(>0)={len(bip_gs)}")
    if len(bip_gs) >= 5:
        B_p = 2000
        # For each group, split into run A (len k1) and run B (len k2)
        obs_bal_sum = []    # |sum(A) - sum(B)| / (sum(A) + sum(B))  (only for equal halves k1==k2!)
        obs_bal_mean = []   # |mean(A) - mean(B)| / (mean(A) + mean(B))
        obs_r2_log = []     # SS_between / SS_total on log1p(val) (measures numeric separation by color!)
        obs_a_gt_b = []     # mean(log1p(A)) - mean(log1p(B))

        perm_bal_sum = np.zeros(B_p)
        n_eq_half = 0
        perm_bal_mean = np.zeros(B_p)
        perm_r2_log = np.zeros(B_p)
        perm_a_gt_b = np.zeros(B_p)

        for g in bip_gs:
            v = np.array(g["vals"], dtype=float)
            logv = np.log1p(v)
            k1 = g["sig"].count("A")
            k2 = len(v) - k1
            # Observed
            va, vb = v[:k1], v[k1:]
            la, lb = logv[:k1], logv[k1:]
            ma, mb = np.mean(va), np.mean(vb)
            bm = abs(ma - mb) / (ma + mb) if (ma + mb) > 0 else 0.0
            obs_bal_mean.append(bm)
            obs_a_gt_b.append(float(np.mean(la) - np.mean(lb)))
            # R2 on log1p
            sst = float(np.sum((logv - np.mean(logv)) ** 2))
            if sst > 0:
                ssb = k1 * (np.mean(la) - np.mean(logv)) ** 2 + k2 * (np.mean(lb) - np.mean(logv)) ** 2
                obs_r2_log.append(ssb / sst)
            else:
                obs_r2_log.append(0.0)
            if k1 == k2:
                n_eq_half += 1
                obs_bal_sum.append(abs(np.sum(va) - np.sum(vb)) / np.sum(v))

            # Within-group permutation (randomly assign k1 values to A and k2 to B)
            m = len(v)
            mean_all_l = float(np.mean(logv))
            sum_all_v = float(np.sum(v))
            sum_all_l = float(np.sum(logv))
            for b in range(B_p):
                idx = RNG.choice(m, size=k1, replace=False)
                sa_v = float(np.sum(v[idx]))
                sb_v = sum_all_v - sa_v
                p_ma, p_mb = sa_v / k1, sb_v / k2
                perm_bal_mean[b] += abs(p_ma - p_mb) / (p_ma + p_mb) if (p_ma + p_mb) > 0 else 0.0
                sa_l = float(np.sum(logv[idx]))
                sb_l = sum_all_l - sa_l
                p_mla, p_mlb = sa_l / k1, sb_l / k2
                perm_a_gt_b[b] += (p_mla - p_mlb)
                if sst > 0:
                    perm_r2_log[b] += (k1 * (p_mla - mean_all_l) ** 2 + k2 * (p_mlb - mean_all_l) ** 2) / sst
                if k1 == k2:
                    perm_bal_sum[b] += abs(sa_v - sb_v) / sum_all_v

        perm_bal_mean /= len(bip_gs)
        perm_r2_log /= len(bip_gs)
        perm_a_gt_b /= len(bip_gs)
        if n_eq_half > 0:
            perm_bal_sum /= n_eq_half

        # Also compare against MONOCHROME split at the exact same (m, k1) cut points!
        mono_r2_vals, mono_bm_vals, mono_agb_vals, mono_bs_vals = [], [], [], []
        for g in bip_gs:
            m = g["m"]
            k1 = g["sig"].count("A")
            k2 = m - k1
            if len(mono_by_m[m]) == 0:
                continue
            r2s, bms, agbs, bss = [], [], [], []
            for mg in mono_by_m[m]:
                v = np.array(mg["vals"], dtype=float)
                logv = np.log1p(v)
                va, vb = v[:k1], v[k1:]
                la, lb = logv[:k1], logv[k1:]
                ma, mb = np.mean(va), np.mean(vb)
                bms.append(abs(ma - mb) / (ma + mb) if (ma + mb) > 0 else 0.0)
                agbs.append(float(np.mean(la) - np.mean(lb)))
                sst = float(np.sum((logv - np.mean(logv)) ** 2))
                r2s.append((k1 * (np.mean(la) - np.mean(logv)) ** 2 + k2 * (np.mean(lb) - np.mean(logv)) ** 2) / sst if sst > 0 else 0.0)
                if k1 == k2:
                    bss.append(abs(np.sum(va) - np.sum(vb)) / np.sum(v))
            mono_r2_vals.append(np.mean(r2s))
            mono_bm_vals.append(np.mean(bms))
            mono_agb_vals.append(np.mean(agbs))
            if k1 == k2:
                mono_bs_vals.append(np.mean(bss))

        for lbl, obs_arr, perm_arr, mono_ref in [
            ("R2_between_color (log1p)", obs_r2_log, perm_r2_log, np.mean(mono_r2_vals)),
            ("|mean(A)-mean(B)|/sum (imbal)", obs_bal_mean, perm_bal_mean, np.mean(mono_bm_vals)),
            ("mean(log1p(A))-mean(log1p(B))", obs_a_gt_b, perm_a_gt_b, np.mean(mono_agb_vals)),
        ]:
            ov = float(np.mean(obs_arr))
            ev = float(np.mean(perm_arr))
            p = (np.sum(np.abs(perm_arr - ev) >= abs(ov - ev) - 1e-12) + 1) / (B_p + 1)
            print(f"    {lbl:30s} | Obs={ov:+.4f} | Null_wg={ev:+.4f} (p_wg={fmt_p(p):>8s}) | Mono_cut={mono_ref:+.4f}")
        if n_eq_half > 0:
            ov = float(np.mean(obs_bal_sum))
            ev = float(np.mean(perm_bal_sum))
            p = (np.sum(np.abs(perm_bal_sum - ev) >= abs(ov - ev) - 1e-12) + 1) / (B_p + 1)
            print(f"    Equal halves (n={n_eq_half:3d}) |sumA-sumB|/tot | Obs={ov:+.4f} | Null_wg={ev:+.4f} (p_wg={fmt_p(p):>8s}) | Mono_cut={np.mean(mono_bs_vals):+.4f}")

    # 4) ALTERNATING (ABA, ABAB, ABABA, ABABAB, ABCABC) — test both all (m>=3) and strictly m>=4 (ABAB+)
    for alt_label, min_m_alt in [("ALTERNATING (m=3..8, incl ABA)", 3), ("ALTERNATING (m=4..8, ABAB+)", 4)]:
        alt_gs = [g for g in num_groups if g["arch"] == "ALTERNATING" and g["m"] >= min_m_alt]
        print(f"\n  [{alt_label}] N_num(>0)={len(alt_gs)}")
        if len(alt_gs) >= 5:
            B_p = 2000
            obs_r2 = []
            obs_agb = []
            perm_r2 = np.zeros(B_p)
            perm_agb = np.zeros(B_p)
            for g in alt_gs:
                v = np.array(g["vals"], dtype=float)
                logv = np.log1p(v)
                sig = g["sig"]
                uniq_s = sorted(set(sig))
                mean_all = float(np.mean(logv))
                sst = float(np.sum((logv - mean_all) ** 2))
                # R2 by color label
                if sst > 0:
                    ssb = sum(
                        sig.count(ch) * (float(np.mean([logv[i] for i, c in enumerate(sig) if c == ch])) - mean_all) ** 2
                        for ch in uniq_s
                    )
                    obs_r2.append(ssb / sst)
                else:
                    obs_r2.append(0.0)
                la = [logv[i] for i, c in enumerate(sig) if c == "A"]
                lb = [logv[i] for i, c in enumerate(sig) if c == "B"]
                obs_agb.append(float(np.mean(la) - np.mean(lb)))

                m = len(v)
                idx_by_ch = [np.array([i for i, c in enumerate(sig) if c == ch]) for ch in uniq_s]
                ia, ib = idx_by_ch[0], idx_by_ch[1]
                for b in range(B_p):
                    sh = RNG.permutation(logv)
                    if sst > 0:
                        ssb_p = sum(len(ix) * (float(np.mean(sh[ix])) - mean_all) ** 2 for ix in idx_by_ch)
                        perm_r2[b] += ssb_p / sst
                    perm_agb[b] += float(np.mean(sh[ia]) - np.mean(sh[ib]))
            perm_r2 /= len(alt_gs)
            perm_agb /= len(alt_gs)
            for lbl, obs_arr, perm_arr in [
                ("R2_between_color (log1p)", obs_r2, perm_r2),
                ("mean(log1p(A))-mean(log1p(B))", obs_agb, perm_agb),
            ]:
                ov = float(np.mean(obs_arr))
                ev = float(np.mean(perm_arr))
                p = (np.sum(np.abs(perm_arr - ev) >= abs(ov - ev) - 1e-12) + 1) / (B_p + 1)
                print(f"    {lbl:30s} | Obs={ov:+.4f} | Null_wg={ev:+.4f} (p_wg={fmt_p(p):>8s})")

    # 5) MONOCHROME vs RAINBOW (controlled for group size m AND within-quipu!)
    print("\n--- E. MONOCHROME (AAA...) vs RAINBOW (ABC...) — dispersión, orden jerárquico y ceros ---")
    def group_num_features(g):
        v = np.array(g["vals"], dtype=float)
        logv = np.log1p(v)
        m = len(v)
        sd_log = float(np.std(logv))
        cv = float(np.std(v) / np.mean(v)) if np.mean(v) > 0 else 0.0
        frac_zero = float(np.mean(v == 0))
        # Spearman correlation with position (negative = descending hierarchy H-001!)
        if np.std(v) > 0:
            rho, _ = stats.spearmanr(np.arange(m), v)
            rho = float(rho)
        else:
            rho = 0.0
        # Any exact internal sum: max(v) == sum(others)
        mx = np.max(v)
        ex_sum = 1.0 if (mx > 0 and mx == (np.sum(v) - mx)) else 0.0
        return dict(sd_log=sd_log, cv=cv, frac_zero=frac_zero, rho_pos=rho, ex_sum=ex_sum)

    # Global stratified by m
    for metric_k, metric_lbl in [
        ("sd_log", "std(log1p(val)) [dispersión]"),
        ("cv", "CV = std/mean [dispersión]"),
        ("frac_zero", "Fracción sin nudos (val=0)"),
        ("rho_pos", "Spearman(pos, val) [<0 desc]"),
        ("ex_sum", "P(max == suma resto)"),
    ]:
        # Compare RAINBOW vs MONOCHROME within each m (and within same quipu!)
        q_diffs = []
        for qid, gs in by_q.items():
            gm = [group_num_features(g)[metric_k] for g in gs if g["has_nonzero"] and g["arch"] == "MONOCHROME"]
            gr = [group_num_features(g)[metric_k] for g in gs if g["has_nonzero"] and g["arch"] == "RAINBOW"]
            if len(gm) >= 1 and len(gr) >= 1:
                q_diffs.append(float(np.mean(gr) - np.mean(gm)))
        wil_q = wilcoxon_safe(q_diffs)

        # Also pooled size-stratified permutation test (RAINBOW - MONOCHROME matched by m)
        mono_vals = [group_num_features(g)[metric_k] for g in num_groups if g["arch"] == "MONOCHROME"]
        rain_vals = [group_num_features(g)[metric_k] for g in num_groups if g["arch"] == "RAINBOW"]
        B_p = 2000
        obs_d = 0.0
        perm_d = np.zeros(B_p)
        tot_w = 0
        for m in range(3, 9):
            xm = np.array([group_num_features(g)[metric_k] for g in num_groups if g["m"] == m and g["arch"] == "MONOCHROME"])
            xr = np.array([group_num_features(g)[metric_k] for g in num_groups if g["m"] == m and g["arch"] == "RAINBOW"])
            if len(xm) < 2 or len(xr) < 2:
                continue
            w = min(len(xm), len(xr))
            tot_w += w
            obs_d += w * (float(np.mean(xr)) - float(np.mean(xm)))
            comb = np.concatenate([xr, xm])
            nr, nm = len(xr), len(xm)
            sall = float(np.sum(comb))
            for b in range(B_p):
                ix = RNG.choice(nr + nm, size=nr, replace=False)
                sr = float(np.sum(comb[ix]))
                perm_d[b] += w * (sr / nr - (sall - sr) / nm)
        p_m = (np.sum(np.abs(perm_d) >= abs(obs_d) - 1e-12) + 1) / (B_p + 1) if tot_w > 0 else 1.0
        print(
            f"    {metric_lbl:28s} | MONO={np.mean(mono_vals):+.4f} vs RAIN={np.mean(rain_vals):+.4f} "
            f"| m-strat d={obs_d/max(tot_w,1):+.4f} (p_m={fmt_p(p_m):>8s}) | "
            f"intra-ficha (q={wil_q['n']:2d}): med_d={wil_q['med']:+.4f} p_Wil={fmt_p(wil_q['p']):>8s}"
        )

    # Also check ALL archetypes on Spearman(pos, val) and sd_log
    print("\n--- F. Resumen numérico por arquetipo (grupos con al menos 1 valor > 0) ---")
    for a in arch_order:
        ga = [g for g in num_groups if g["arch"] == a]
        if not ga:
            continue
        feats = [group_num_features(g) for g in ga]
        print(
            f"    {a:16s} (n={len(ga):4d}) | sd_log={np.mean([f['sd_log'] for f in feats]):.3f} "
            f"| frac_zero={np.mean([f['frac_zero'] for f in feats]):.3f} "
            f"| rho_pos={np.mean([f['rho_pos'] for f in feats]):+.3f} "
            f"| ex_sum={100*np.mean([f['ex_sum'] for f in feats]):4.1f}%"
        )


# =============================================================================
# CHEQUEOS FORENSES DE SENSIBILIDAD Y CONFUSORES (PARTE 2)
# =============================================================================

def run_forensic_checks(clean_quipus, quipu_meta):
    print("\n" + "=" * 80)
    print("CHEQUEOS FORENSES DE SENSIBILIDAD Y CONTROL DE CONFUSORES")
    print("=" * 80)

    # 1) Compound vs non-W solid (removing W completely!) for:
    #    - group_first (pos=1, m>=3), group_last (pos=m, m>=3)
    #    - singletons (m=1) + blank rate & magnitude of m=1 compound vs m=1 solid
    #    - L1 numeric magnitude & blank rate
    #    - L2 vs L1 enrichment
    print("\n--- F1. Control excluyendo blanco sólido (W): Compuesto vs Sólido NO-W ---")
    quipu_groups = {}
    for qid, clist in clean_quipus.items():
        l1 = sorted([c for c in clist if c["okr_level"] == 1], key=lambda x: x["recorded_order"])
        gmap = defaultdict(list)
        for c in l1:
            if c["okr_group_id"] is not None:
                gmap[c["okr_group_id"]].append(c)
        quipu_groups[qid] = list(gmap.values())

    # 1a. Group first / last (m>=3) restricting to non-W cords
    for pos_lbl, pos_fn in [("group_first (pos=1, m>=3)", lambda i, m: i == 0),
                            ("group_last (pos=m, m>=3)", lambda i, m: i == m - 1)]:
        tables = []
        q_diffs = []
        q_contribs = []
        for qid, groups in quipu_groups.items():
            q_obs = q_exp = 0.0
            q_inf = False
            for g in groups:
                m = len(g)
                if m < 3:
                    continue
                sub = [(i, c) for i, c in enumerate(g) if c["cinfo"] is not None and not c["cinfo"]["is_w_solid"]]
                if len(sub) < 2:
                    continue
                a = b = cc = d = 0
                for i, cord in sub:
                    ic = cord["cinfo"]["is_compound"]
                    ip = pos_fn(i, m)
                    if ic and ip: a += 1
                    elif ic and not ip: b += 1
                    elif not ic and ip: cc += 1
                    else: d += 1
                tables.append((a, b, cc, d))
                if (a + b) > 0 and (cc + d) > 0 and (a + cc) > 0 and (b + d) > 0:
                    q_inf = True
                    q_obs += a
                    q_exp += (a + b) * (a + cc) / (a + b + cc + d)
            if q_inf:
                q_diffs.append(q_obs - q_exp)
                q_contribs.append((qid, q_obs - q_exp, q_obs, q_exp))
        cmh = cmh_test(tables)
        wil = wilcoxon_safe(q_diffs)
        top_q = sorted(q_contribs, key=lambda x: abs(x[1]), reverse=True)[:5]
        print(
            f"  {pos_lbl:26s} (sin W) | inf_grp={cmh['n_inf']:4d} | Obs={cmh['obs_a']:5.1f} Exp={cmh['exp_a']:5.1f} "
            f"| OR={cmh['or_val']:.3f} [{cmh['ci_lo']:.3f},{cmh['ci_hi']:.3f}] p_CMH={fmt_p(cmh['p']):>9s} "
            f"| q={wil['n']} (+{wil['n_pos']}/-{wil['n_neg']}) p_Wil={fmt_p(wil['p']):>9s}"
        )
        print("    Top quipus contribuyentes:", [(q, round(d, 1)) for q, d, _, _ in top_q])

    # 1b. Check top contributors to op_colon at group_last (m>=3) AND singleton (m=1)
    q_colon_last = []
    q_sing_diffs = []
    sing_blank_tab = []
    for qid, groups in quipu_groups.items():
        # op_colon at pos=m (m>=3)
        q_obs = q_exp = 0.0
        q_inf = False
        for g in groups:
            m = len(g)
            if m < 3:
                continue
            sub = [(i, c) for i, c in enumerate(g) if c["cinfo"] is not None]
            if len(sub) < 3:
                continue
            a = sum(1 for i, c in sub if c["cinfo"]["has_colon"] and i == m - 1)
            b = sum(1 for i, c in sub if c["cinfo"]["has_colon"] and i != m - 1)
            cc = sum(1 for i, c in sub if not c["cinfo"]["has_colon"] and i == m - 1)
            d = sum(1 for i, c in sub if not c["cinfo"]["has_colon"] and i != m - 1)
            if (a + b) > 0 and (cc + d) > 0 and (a + cc) > 0 and (b + d) > 0:
                q_inf = True
                q_obs += a
                q_exp += (a + b) * (a + cc) / (a + b + cc + d)
        if q_inf:
            q_colon_last.append((qid, q_obs - q_exp, q_obs, q_exp))

        # Singleton (m=1) compound rate vs non-singleton
        s_c = [c for g in groups if len(g) == 1 for c in g if c["cinfo"] is not None]
        ns_c = [c for g in groups if len(g) > 1 for c in g if c["cinfo"] is not None]
        if s_c and ns_c:
            sc_comp = sum(1 for c in s_c if c["cinfo"]["is_compound"])
            nsc_comp = sum(1 for c in ns_c if c["cinfo"]["is_compound"])
            if (sc_comp + nsc_comp) > 0 and (sc_comp + nsc_comp) < (len(s_c) + len(ns_c)):
                q_sing_diffs.append((qid, sc_comp / len(s_c) - nsc_comp / len(ns_c), sc_comp, len(s_c)))
        # Blank rate of singletons vs non-singletons (for compound singletons vs solid singletons)
        s_val = [c for c in s_c if c["val_num"] is not None]
        if len(s_val) >= 2:
            a = sum(1 for c in s_val if c["cinfo"]["is_compound"] and c["is_blank"])
            b = sum(1 for c in s_val if c["cinfo"]["is_compound"] and not c["is_blank"])
            cc = sum(1 for c in s_val if not c["cinfo"]["is_compound"] and c["is_blank"])
            d = sum(1 for c in s_val if not c["cinfo"]["is_compound"] and not c["is_blank"])
            sing_blank_tab.append((a, b, cc, d))

    top_cl = sorted(q_colon_last, key=lambda x: x[1], reverse=True)[:8]
    print("  Top quipus para ':' en pos=m (m>=3):", [(q, f"+{d:.1f} ({o:.0f}/{e:.1f})") for q, d, o, e in top_cl])
    # Leave-top-5-quipus-out check for op_colon at pos=m (m>=3)
    top5_cl = {q for q, _, _, _ in top_cl[:5]}
    tabs_loo = []
    for qid, groups in quipu_groups.items():
        if qid in top5_cl:
            continue
        for g in groups:
            m = len(g)
            if m < 3:
                continue
            sub = [(i, c) for i, c in enumerate(g) if c["cinfo"] is not None]
            if len(sub) < 3:
                continue
            a = sum(1 for i, c in sub if c["cinfo"]["has_colon"] and i == m - 1)
            b = sum(1 for i, c in sub if c["cinfo"]["has_colon"] and i != m - 1)
            cc = sum(1 for i, c in sub if not c["cinfo"]["has_colon"] and i == m - 1)
            d = sum(1 for i, c in sub if not c["cinfo"]["has_colon"] and i != m - 1)
            tabs_loo.append((a, b, cc, d))
    cmh_loo = cmh_test(tabs_loo)
    print(
        f"  ':' en pos=m SIN los 5 quipus más extremos: inf_grp={cmh_loo['n_inf']} | "
        f"Obs={cmh_loo['obs_a']:.1f} Exp={cmh_loo['exp_a']:.1f} | OR={cmh_loo['or_val']:.3f} p_CMH={fmt_p(cmh_loo['p'])}"
    )

    wil_sing = wilcoxon_safe([x[1] for x in q_sing_diffs])
    top_sing = sorted(q_sing_diffs, key=lambda x: x[2], reverse=True)[:8]
    print(
        f"  Singletons (m=1) compuesto vs m>1 (por quipu): q={wil_sing['n']} (+{wil_sing['n_pos']}/-{wil_sing['n_neg']}) "
        f"med_d={wil_sing['med']:+.3f} p_Wil={fmt_p(wil_sing['p'])}"
    )
    print("    Top quipus singletons compuestos:", [(q, f"{sc}/{tot}") for q, _, sc, tot in top_sing])
    # Singletons m=1 blank rate vs m>1 blank rate
    tab_m1_blk = []
    for qid, groups in quipu_groups.items():
        a = sum(1 for g in groups if len(g) == 1 for c in g if c["val_num"] is not None and c["is_blank"])
        b = sum(1 for g in groups if len(g) == 1 for c in g if c["val_num"] is not None and not c["is_blank"])
        cc = sum(1 for g in groups if len(g) > 1 for c in g if c["val_num"] is not None and c["is_blank"])
        d = sum(1 for g in groups if len(g) > 1 for c in g if c["val_num"] is not None and not c["is_blank"])
        tab_m1_blk.append((a, b, cc, d))
    cmh_m1_blk = cmh_test(tab_m1_blk)
    cmh_sb = cmh_test(sing_blank_tab)
    print(f"  Singletons (m=1) tasa blank vs m>1: OR={cmh_m1_blk['or_val']:.3f} p_CMH={fmt_p(cmh_m1_blk['p'])}")
    print(f"  Dentro de singletons (m=1), compuesto vs sólido blank: OR={cmh_sb['or_val']:.3f} p_CMH={fmt_p(cmh_sb['p'])}")

    # 1c. Magnitude & Blank: compound vs non-W solid
    blk_t, auc_all, auc_pos = [], [], []
    for qid, clist in clean_quipus.items():
        l1 = [c for c in clist if c["okr_level"] == 1 and c["cinfo"] is not None and c["val_num"] is not None]
        ga = [c for c in l1 if c["cinfo"]["is_compound"]]
        gb = [c for c in l1 if c["cinfo"]["is_solid"] and not c["cinfo"]["is_w_solid"]]
        if len(ga) < 2 or len(gb) < 2:
            continue
        a1 = sum(1 for c in ga if c["is_blank"])
        b1 = sum(1 for c in gb if c["is_blank"])
        blk_t.append((a1, len(ga) - a1, b1, len(gb) - b1))
        va = np.array([c["val_num"] for c in ga], dtype=float)
        vb = np.array([c["val_num"] for c in gb], dtype=float)
        auc_all.append(within_quipu_auc(va, vb) - 0.5)
        vap, vbp = va[va > 0], vb[vb > 0]
        if len(vap) >= 2 and len(vbp) >= 2:
            auc_pos.append(within_quipu_auc(vap, vbp) - 0.5)
    c_b = cmh_test(blk_t)
    w_a = wilcoxon_safe(auc_all)
    w_p = wilcoxon_safe(auc_pos)
    print(
        f"  Magnitud compuesto vs sólido NO-W: Blank OR={c_b['or_val']:.3f} p_CMH={fmt_p(c_b['p'])} | "
        f"All AUC={0.5+w_a['mean']:.3f} (q={w_a['n']}, p_Wil={fmt_p(w_a['p'])}) | "
        f"Pos AUC={0.5+w_p['mean']:.3f} (q={w_p['n']}, p_Wil={fmt_p(w_p['p'])})"
    )

    # 1d. L2 vs L1: compound vs non-W solid (removing W!)
    l2_tabs = []
    l2_diffs = []
    for qid, clist in clean_quipus.items():
        r2 = [c for c in clist if c["okr_level"] == 2 and c["cinfo"] is not None and not c["cinfo"]["is_w_solid"]]
        r1 = [c for c in clist if c["okr_level"] == 1 and c["cinfo"] is not None and not c["cinfo"]["is_w_solid"]]
        if r2 and r1:
            a = sum(1 for c in r2 if c["cinfo"]["is_compound"])
            b = len(r2) - a
            cc = sum(1 for c in r1 if c["cinfo"]["is_compound"])
            d = len(r1) - cc
            l2_tabs.append((a, b, cc, d))
            if (a + cc) > 0 and (b + d) > 0:
                l2_diffs.append(a / len(r2) - cc / len(r1))
    cmh_l2 = cmh_test(l2_tabs)
    wil_l2 = wilcoxon_safe(l2_diffs)
    print(
        f"  L2 vs L1 compuesto vs sólido NO-W: inf_q={cmh_l2['n_inf']} | OR={cmh_l2['or_val']:.3f} "
        f"[{cmh_l2['ci_lo']:.3f},{cmh_l2['ci_hi']:.3f}] p_CMH={fmt_p(cmh_l2['p'])} | p_Wil={fmt_p(wil_l2['p'])}"
    )

    # 2) Top-cords KB check: which quipus contribute?
    print("\n--- F2. Top-cords: desglose por quipu de KB y coincidencia de color con L1 ---")
    for qid, clist in clean_quipus.items():
        tc = [c for c in clist if c["is_top"] and c["cinfo"] is not None]
        if not tc:
            continue
        kb_t = sum(1 for c in tc if c["cinfo"]["raw"] == "KB")
        if kb_t > 0:
            l1c = [c for c in clist if c["okr_level"] == 1 and not c["is_top"] and c["cinfo"] is not None]
            kb_1 = sum(1 for c in l1c if c["cinfo"]["raw"] == "KB")
            print(f"    {qid}: top KB={kb_t}/{len(tc)}, L1 KB={kb_1}/{len(l1c)}")

    # 3) Spatial confounder check for 5D.1d: color <-> R/V and color <-> S/Z WITHIN OKR GROUPS!
    print("\n--- F3. Acoplamiento color <-> R/V y color <-> S/Z DENTRO DE GRUPOS OKR (control espacial) ---")
    B = 1000
    for lbl, bin_fn in [
        ("R vs V (dentro de grupos OKR)", lambda c: 1 if c["attachment"] == "R" else (0 if c["attachment"] == "V" else None)),
        ("Nudos S vs Z (dentro de grupos OKR)", lambda c: (1 if c["knots"]["S"] > c["knots"]["Z"] else (0 if c["knots"]["Z"] > c["knots"]["S"] else None)) if c["knots"] else None),
    ]:
        obs_g = 0.0
        perm_g = np.zeros(B)
        n_grp = 0
        n_q = set()
        for qid, groups in quipu_groups.items():
            for g in groups:
                sub = [(c["cinfo"]["raw"], bin_fn(c)) for c in g if c["cinfo"] is not None and bin_fn(c) is not None]
                if len(sub) < 4:
                    continue
                ys = np.array([b for _, b in sub], dtype=np.int32)
                if ys.min() == ys.max():
                    continue
                cols = [col for col, _ in sub]
                uniq = {col: i for i, col in enumerate(sorted(set(cols)))}
                if len(uniq) < 2:
                    continue
                xs = np.array([uniq[col] for col in cols], dtype=np.int32)
                n_grp += 1
                n_q.add(qid)
                obs_g += mutual_info_gstat(xs, ys)
                for b in range(B):
                    perm_g[b] += mutual_info_gstat(xs, RNG.permutation(ys))
        exp_g = float(np.mean(perm_g))
        z_g = (obs_g - exp_g) / max(float(np.std(perm_g)), 1e-9)
        p_g = (np.sum(perm_g >= obs_g - 1e-12) + 1) / (B + 1)
        print(f"  {lbl:38s}: grupos_inf={n_grp:3d} (en {len(n_q):2d} quipus) | G_obs={obs_g:.1f} vs G_exp={exp_g:.1f} ({obs_g/max(exp_g,1e-9):.2f}x) | z={z_g:+.2f} | p_perm={fmt_p(p_g)}")

    # Also check op_dash (-) <-> R/V contributors
    print("  Contribuyentes de op_dash (-) <-> R/V:")
    for qid, clist in clean_quipus.items():
        l1 = [c for c in clist if c["okr_level"] == 1 and c["cinfo"] is not None and c["attachment"] in ("R", "V")]
        if sum(1 for c in l1 if c["attachment"] == "R") >= 2 and sum(1 for c in l1 if c["attachment"] == "V") >= 2:
            dr = sum(1 for c in l1 if c["cinfo"]["has_dash"] and c["attachment"] == "R")
            dv = sum(1 for c in l1 if c["cinfo"]["has_dash"] and c["attachment"] == "V")
            if dr + dv >= 5:
                nr = sum(1 for c in l1 if c["attachment"] == "R")
                nv = sum(1 for c in l1 if c["attachment"] == "V")
                print(f"    {qid}: dash R={dr}, dash V={dv} (tot R={nr}, V={nv})")

    # 4) Deep dive into 5D.2: HEAD_MARKED, TAIL_MARKED, ABA!
    print("\n--- F4. Auditoría de arquetipos HEAD_MARKED, TAIL_MARKED y ABA ---")
    arch_groups = defaultdict(list)
    for qid, groups in quipu_groups.items():
        for g in groups:
            m = len(g)
            if 3 <= m <= 8 and all(c["cinfo"] is not None for c in g) and all(c["val_num"] is not None for c in g):
                vals = [c["val_num"] for c in g]
                if not any(v > 0 for v in vals):
                    continue
                sig = canonical_sig([c["cinfo"]["raw"] for c in g])
                arch = classify_archetype(sig)
                arch_groups[arch].append((qid, m, sig, [c["cinfo"]["raw"] for c in g], vals))

    # Check quipu diversity & per-quipu paired comparison HEAD_MARKED vs MONOCHROME
    hm = arch_groups["HEAD_MARKED"]
    tm = arch_groups["TAIL_MARKED"]
    mo = arch_groups["MONOCHROME"]
    print(f"  HEAD_MARKED (n={len(hm)}): en {len(set(x[0] for x in hm))} quipus | Top quipus: {Counter(x[0] for x in hm).most_common(8)}")
    print(f"  TAIL_MARKED (n={len(tm)}): en {len(set(x[0] for x in tm))} quipus | Top quipus: {Counter(x[0] for x in tm).most_common(8)}")

    # Per-quipu paired Wilcoxon for HEAD_MARKED d_log (pos1 - mean_rest) vs 0 AND vs same-quipu MONOCHROME!
    hm_by_q = defaultdict(list)
    mo_by_q = defaultdict(list)
    for qid, m, sig, cols, vals in hm:
        v = np.array(vals, dtype=float)
        hm_by_q[qid].append(math.log1p(v[0]) - float(np.mean(np.log1p(v[1:]))))
    for qid, m, sig, cols, vals in mo:
        v = np.array(vals, dtype=float)
        mo_by_q[qid].append(math.log1p(v[0]) - float(np.mean(np.log1p(v[1:]))))
    w_hm_q = wilcoxon_safe([float(np.mean(vs)) for vs in hm_by_q.values()])
    paired_hm_mo = [float(np.mean(hm_by_q[q]) - np.mean(mo_by_q[q])) for q in hm_by_q if q in mo_by_q]
    w_hm_mo = wilcoxon_safe(paired_hm_mo)
    print(
        f"  HEAD_MARKED por quipu (d_log pos1 vs resto): q={w_hm_q['n']} med={w_hm_q['med']:+.3f} "
        f"(+{w_hm_q['n_pos']}/-{w_hm_q['n_neg']}) p_Wil={fmt_p(w_hm_q['p'])}"
    )
    print(
        f"  HEAD_MARKED vs MONOCHROME mismo quipu: q={w_hm_mo['n']} med_d={w_hm_mo['med']:+.3f} "
        f"(+{w_hm_mo['n_pos']}/-{w_hm_mo['n_neg']}) p_Wil={fmt_p(w_hm_mo['p'])}"
    )

    # Which position holds the exact sum in TAIL_MARKED (ex_sum=24.3%) and HEAD_MARKED (ex_sum=20.5%)?
    for name, lst in [("HEAD_MARKED", hm), ("TAIL_MARKED", tm)]:
        pos_hits = Counter()
        examples = []
        for qid, m, sig, cols, vals in lst:
            v = np.array(vals, dtype=float)
            tot = np.sum(v)
            mx = np.max(v)
            if mx > 0 and mx == tot - mx:
                idxs = [i for i, x in enumerate(v) if x == mx]
                for ix in idxs:
                    lbl_p = "pos1" if ix == 0 else ("pos_m" if ix == m - 1 else "interior")
                    pos_hits[lbl_p] += 1
                if len(examples) < 6:
                    examples.append((qid, sig, cols, vals))
        print(f"  Exact-sum positions in {name}: {dict(pos_hits)} | Ejemplos: {examples[:4]}")

    # Check ABA (m=3) position-by-position values!
    aba = [x for x in arch_groups["ALTERNATING"] if x[2] == "ABA"]
    if aba:
        v1 = np.array([math.log1p(x[4][0]) for x in aba])
        v2 = np.array([math.log1p(x[4][1]) for x in aba])
        v3 = np.array([math.log1p(x[4][2]) for x in aba])
        print(
            f"  ABA (n={len(aba)} en {len(set(x[0] for x in aba))} quipus): "
            f"mean log1p(pos1)={np.mean(v1):.3f}, pos2={np.mean(v2):.3f}, pos3={np.mean(v3):.3f} | "
            f"p_Wil(pos1 vs pos2)={fmt_p(wilcoxon_safe(v1 - v2)['p'])}, "
            f"p_Wil(pos3 vs pos2)={fmt_p(wilcoxon_safe(v3 - v2)['p'])}, "
            f"p_Wil(pos1 vs pos3)={fmt_p(wilcoxon_safe(v1 - v3)['p'])}"
        )
        print("    Top quipus ABA:", Counter(x[0] for x in aba).most_common(6))


# =============================================================================
# MAIN
# =============================================================================

def main():
    import sys
    checks_only = "--checks-only" in sys.argv
    clean_quipus, cord_by_id, quipu_meta, u_stats = load_data()

    if checks_only:
        run_forensic_checks(clean_quipus, quipu_meta)
        return

    # Universe summary
    all_cords = [c for cl in clean_quipus.values() for c in cl]
    l1_cords = [c for c in all_cords if c["okr_level"] == 1]
    l2_cords = [c for c in all_cords if c["okr_level"] == 2]
    l3_cords = [c for c in all_cords if c["okr_level"] >= 3]
    top_cords = [c for c in all_cords if c["is_top"]]
    l1_col = [c for c in l1_cords if c["cinfo"] is not None]
    l1_solid = [c for c in l1_col if c["cinfo"]["is_solid"]]
    l1_comp = [c for c in l1_col if c["cinfo"]["is_compound"]]

    print("=" * 80)
    print("UNIVERSO ÍNTEGRO LIMPIO (Open Quipu Large, record_index=1)")
    print("=" * 80)
    print(f"  Quipus totales en BD (record_index=1): {u_stats['total_quipus']}")
    print(f"  Quipus en universo limpio (n_l1>=12, frac_broken<=0.25, sin 9 artefactos): {len(clean_quipus)}")
    print(f"  Total cuerdas en universo limpio: {len(all_cords)}")
    print(f"    L1={len(l1_cords)}, L2={len(l2_cords)}, L3+={len(l3_cords)}, Top-cords(T/lvl<0)={len(top_cords)}")
    print(f"  L1 con color válido: {len(l1_col)} ({100*len(l1_col)/len(l1_cords):.1f}%)")
    print(f"    Sólidos   : {len(l1_solid)} ({100*len(l1_solid)/len(l1_col):.1f}%) [de ellos W={sum(1 for c in l1_solid if c['cinfo']['is_w_solid'])} ({100*sum(1 for c in l1_solid if c['cinfo']['is_w_solid'])/len(l1_col):.1f}%)]")
    print(f"    Compuestos: {len(l1_comp)} ({100*len(l1_comp)/len(l1_col):.1f}%)")
    print(f"      ':' barber-pole : {sum(1 for c in l1_col if c['cinfo']['has_colon'])} ({100*sum(1 for c in l1_col if c['cinfo']['has_colon'])/len(l1_col):.1f}%)")
    print(f"      '-' moteado     : {sum(1 for c in l1_col if c['cinfo']['has_dash'])} ({100*sum(1 for c in l1_col if c['cinfo']['has_dash'])/len(l1_col):.1f}%)")
    print(f"      '|' segmentado  : {sum(1 for c in l1_col if c['cinfo']['has_pipe'])} ({100*sum(1 for c in l1_col if c['cinfo']['has_pipe'])/len(l1_col):.1f}%)")
    print(f"      '*'/'%' otros   : {sum(1 for c in l1_col if c['cinfo']['has_star'] or c['cinfo']['has_pct'])} ({100*sum(1 for c in l1_col if c['cinfo']['has_star'] or c['cinfo']['has_pct'])/len(l1_col):.1f}%)")
    print(f"    (Nota: alfanuméricos multicódigo tipo MBW sin operador en L1: {sum(1 for c in l1_col if c['is_alnum_multi'])})")

    run_test_5d1a(clean_quipus)
    run_test_5d1b(clean_quipus)
    run_test_5d1c(clean_quipus, cord_by_id)
    run_test_5d1d(clean_quipus)
    run_test_5d2(clean_quipus)
    run_forensic_checks(clean_quipus, quipu_meta)


if __name__ == "__main__":
    main()
