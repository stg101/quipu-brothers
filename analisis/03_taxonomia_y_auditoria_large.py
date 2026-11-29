#!/usr/bin/env python3
"""
Ronda 2 — Frente 3 (Antigravity)
Version 2: Bulk-loaded Medium + Large SQLite (solo lectura).
1. Taxonomia estructural de 587 fichas L1 (+ QU1001) con filtro anti-falsos-positivos.
2. Busqueda dirigida de protocolos de reparto (aritmetica limpia + tercios + gaps reales en Large
   + subsidiarias de ajuste + verificacion de integridad / artefactos de rotura o codificacion).
3. Diagnostico exhaustivo de QU0552 (PE037) y serie PE* / Huacho / Pachacamac / Sierra.
4. Ranking y matriz comparativa QU1001 vs Top 8 protocolos candidatos genuinos.
"""

import csv
import json
import math
import sqlite3
import statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_DATA = REPO_ROOT / "recursos" / "oficiales" / "data"
MED_DB = BASE_DATA / "medium" / "quipus.sqlite"
LRG_DB = BASE_DATA / "large" / "quipus.sqlite"
HUANUCO_CORDS = BASE_DATA / "modelo-huanuco" / "cords.csv"
HUANUCO_SPACING = BASE_DATA / "modelo-huanuco" / "model_group_spacing.csv"


def connect_ro(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def load_huanuco():
    cords_l1 = []
    cords_l2 = []
    order_to_grp = {}
    with open(HUANUCO_SPACING, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            gid = int(row["model_group"])
            for o in range(int(row["first_order"]), int(row["last_order"]) + 1):
                order_to_grp[o] = gid

    with open(HUANUCO_CORDS, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            lvl = int(row["okr_level"])
            val = int(row["total_value"]) if row["total_value"] else None
            ord_i = int(row["recorded_order"])
            sp = float(row["group_spacing_cm"]) if row["group_spacing_cm"] else None
            rec = {
                "cord_id": row["cord_id"],
                "recorded_order": ord_i,
                "total_value": val,
                "color_pattern": row["color_pattern"] or None,
                "value_status": row["value_status"],
                "color_status": row["color_status"],
                "okr_level": lvl,
                "parent_cord_id": row["parent_cord_id"] or None,
                "okr_classification": row["okr_classification"] or None,
                "okr_group_id": order_to_grp.get(ord_i) if lvl == 1 else None,
                "group_spacing_cm": sp,
            }
            if lvl == 1:
                cords_l1.append(rec)
            elif lvl == 2:
                cords_l2.append(rec)

    return {
        "key": ("QU1001", 1),
        "quipu_id": "QU1001",
        "record_index": 1,
        "alias": "Modelo Huánuco",
        "museum": "Referencia etnohistórica (Visita de 1549; reconstrucción didáctica)",
        "provenance": "Huánuco (Sierra Central)",
        "okr_ids": "[]",
        "l1": sorted(cords_l1, key=lambda x: x["recorded_order"]),
        "l2": cords_l2,
        "top_neg": [],
    }


def load_medium_records(conn: sqlite3.Connection):
    cur = conn.cursor()
    quipu_meta = {r["quipu_id"]: dict(r) for r in cur.execute("SELECT * FROM quipu").fetchall()}
    by_key = defaultdict(lambda: {"l1": [], "l2": [], "top_neg": []})
    for r in cur.execute(
        """
        SELECT cord_id, quipu_id, record_index, recorded_order, total_value,
               color_pattern, value_status, color_status, okr_level,
               parent_cord_id, okr_classification, okr_group_id, group_spacing_cm
        FROM cord
        ORDER BY quipu_id, record_index, recorded_order
        """
    ):
        d = dict(r)
        key = (d["quipu_id"], d["record_index"])
        lvl = d["okr_level"]
        if lvl == 1:
            by_key[key]["l1"].append(d)
        elif lvl == 2:
            by_key[key]["l2"].append(d)
        elif lvl is not None and lvl < 0:
            by_key[key]["top_neg"].append(d)

    records = []
    for key, buckets in sorted(by_key.items()):
        if not buckets["l1"]:
            continue
        qid, ridx = key
        meta = quipu_meta.get(qid, {})
        records.append(
            {
                "key": key,
                "quipu_id": qid,
                "record_index": ridx,
                "alias": meta.get("alias"),
                "museum": meta.get("museum"),
                "provenance": meta.get("provenance"),
                "okr_ids": meta.get("okr_ids"),
                "l1": buckets["l1"],
                "l2": buckets["l2"],
                "top_neg": buckets["top_neg"],
            }
        )
    return records


def preload_large_cache(lrg: sqlite3.Connection):
    cur = lrg.cursor()
    main_by_q = defaultdict(list)
    for r in cur.execute("SELECT * FROM okr_khipu_main"):
        main_by_q[r["quipu_id"]].append(dict(r))

    pcord_by_q = defaultdict(list)
    for r in cur.execute("SELECT * FROM okr_primary_cord"):
        pcord_by_q[r["quipu_id"]].append(dict(r))

    clusters_by_q = defaultdict(list)
    for r in cur.execute(
        "SELECT quipu_id, CLUSTER_ID, ORDINAL, START_POSITION, END_POSITION, NUM_CORDS, CLUSTER_LEVEL, SPACING, BEG_CORD, END_CORD FROM okr_cord_cluster WHERE CLUSTER_LEVEL=1 ORDER BY quipu_id, ORDINAL"
    ):
        clusters_by_q[r["quipu_id"]].append(dict(r))

    # Map okr:cord:<CORD_ID> -> okr_cord row
    ocord_by_cid = {}
    for r in cur.execute(
        "SELECT quipu_id, CORD_ID, CORD_LENGTH, TERMINATION, ATTACHMENT_TYPE, TWIST, FIBER, ATTACH_POS, CORD_NOTES FROM okr_cord"
    ):
        ocord_by_cid[f"okr:cord:{r['CORD_ID']}"] = dict(r)

    # Map okr:cord:<CORD_ID> -> knot directions & types
    knots_by_cid = defaultdict(list)
    for r in cur.execute("SELECT CORD_ID, TYPE_CODE, DIRECTION, knot_value_type FROM okr_knot"):
        knots_by_cid[f"okr:cord:{r['CORD_ID']}"].append((r["TYPE_CODE"], r["DIRECTION"], r["knot_value_type"]))

    # Also check as1_as9 tables if any
    for r in cur.execute("SELECT * FROM as1_as9_khipu_main"):
        if r["quipu_id"] not in main_by_q:
            main_by_q[r["quipu_id"]].append(dict(r))

    return {
        "main": main_by_q,
        "pcord": pcord_by_q,
        "clusters": clusters_by_q,
        "ocord": ocord_by_cid,
        "knots": knots_by_cid,
    }


def detect_summation(rec):
    l1 = rec["l1"]
    top_neg = rec["top_neg"]
    n = len(l1)
    vals = [c["total_value"] for c in l1]

    t_l1 = [c for c in l1 if c["okr_classification"] in ("T", "TPA")]
    t_neg_vals = [c for c in top_neg if c["total_value"] is not None]
    n_top_explicit = len(t_l1) + len(top_neg)

    l1_total = sum(v for v in vals if v is not None)
    grp_sums = defaultdict(int)
    grp_nonnull = defaultdict(int)
    for c in l1:
        if c["okr_group_id"] is not None and c["total_value"] is not None:
            grp_sums[c["okr_group_id"]] += c["total_value"]
            grp_nonnull[c["okr_group_id"]] += 1

    top_sum_matches = 0
    for tc in t_l1 + t_neg_vals:
        tv = tc["total_value"]
        if tv is None or tv <= 2:
            continue
        if l1_total > 0 and abs(tv - l1_total) <= 1:
            top_sum_matches += 1
            continue
        for gid, gs in grp_sums.items():
            if grp_nonnull[gid] >= 2 and abs(tv - gs) <= 1:
                top_sum_matches += 1
                break

    adj_matches = 0
    for i, v in enumerate(vals):
        if v is None or v < 5:
            continue
        found = False
        for w in range(2, 9):
            if i >= w:
                pos = [x for x in vals[i - w : i] if x is not None and x > 0]
                if len(pos) >= 2 and sum(pos) == v and max(pos) < v:
                    if len(pos) >= 3 or v >= 20 or l1[i]["okr_classification"] in ("T", "TPA"):
                        found = True
                        break
            if i + w < n:
                pos = [x for x in vals[i + 1 : i + 1 + w] if x is not None and x > 0]
                if len(pos) >= 2 and sum(pos) == v and max(pos) < v:
                    if len(pos) >= 3 or v >= 20 or l1[i]["okr_classification"] in ("T", "TPA"):
                        found = True
                        break
        if found:
            adj_matches += 1

    by_grp = defaultdict(list)
    for c in l1:
        if c["okr_group_id"] is not None:
            by_grp[c["okr_group_id"]].append(c["total_value"])
    grp_internal_matches = 0
    grp_eligible = 0
    for gid, gvals in by_grp.items():
        pos = [x for x in gvals if x is not None and x > 0]
        if len(pos) >= 3:
            grp_eligible += 1
            if gvals[0] is not None and gvals[0] >= 5 and gvals[0] == sum(x for x in gvals[1:] if x is not None):
                grp_internal_matches += 1
            elif gvals[-1] is not None and gvals[-1] >= 5 and gvals[-1] == sum(x for x in gvals[:-1] if x is not None):
                grp_internal_matches += 1

    has_strong_top = (n_top_explicit >= 2) or (n_top_explicit >= 1 and top_sum_matches >= 1)
    has_strong_internal = (
        (grp_internal_matches >= 3 and grp_eligible >= 3 and grp_internal_matches / grp_eligible >= 0.4)
        or (adj_matches >= 4 and adj_matches / max(1, sum(1 for x in vals if x is not None)) >= 0.12)
        or (len(t_l1) >= 2 and adj_matches >= 2)
    )
    is_summation = has_strong_top or has_strong_internal or (len(t_neg_vals) >= 1 and len(top_neg) >= 1)

    return {
        "is_summation": is_summation,
        "has_any_top": n_top_explicit >= 1,
        "n_top_l1": len(t_l1),
        "n_top_neg": len(top_neg),
        "top_sum_matches": top_sum_matches,
        "adj_matches": adj_matches,
        "grp_internal_matches": grp_internal_matches,
        "grp_eligible": grp_eligible,
    }


def detect_color_periodicity(rec):
    l1 = rec["l1"]
    n = len(l1)
    cols = [c["color_pattern"] for c in l1]
    valid_cols = [c for c in cols if c is not None]
    if len(valid_cols) < 8:
        return {"is_seriado": False, "best_k": None, "lag_k": 0.0, "excess_k": 0.0, "lag_1": 0.0, "hhi": 1.0, "grp_rep_rate": 0.0}

    counts = Counter(valid_cols)
    total_v = len(valid_cols)
    hhi = sum((cnt / total_v) ** 2 for cnt in counts.values())
    max_col_frac = counts.most_common(1)[0][1] / total_v

    def lag_match(k):
        pairs = hits = 0
        for i in range(n - k):
            if cols[i] is not None and cols[i + k] is not None:
                pairs += 1
                if cols[i] == cols[i + k]:
                    hits += 1
        return (hits / pairs) if pairs >= 4 else 0.0

    lag1 = lag_match(1)
    best_k, best_excess, best_lag = None, -1.0, 0.0
    for k in range(2, 11):
        if n < 2 * k + 2:
            continue
        lk = lag_match(k)
        modal_colors = []
        for r in range(k):
            sub = [cols[i] for i in range(r, n, k) if cols[i] is not None]
            if sub:
                modal_colors.append(Counter(sub).most_common(1)[0][0])
        excess = lk - hhi
        if len(set(modal_colors)) >= 2 and excess > best_excess:
            best_excess, best_k, best_lag = excess, k, lk

    grps = []
    cur_gid, cur_seq = None, []
    for c in l1:
        gid = c["okr_group_id"]
        if gid != cur_gid:
            if cur_seq:
                grps.append((cur_gid, cur_seq))
            cur_gid, cur_seq = gid, [c["color_pattern"]]
        else:
            cur_seq.append(c["color_pattern"])
    if cur_seq:
        grps.append((cur_gid, cur_seq))

    same_size_pairs = rep_hits = rep_positions = 0
    grp_sizes = Counter(len(seq) for _, seq in grps if 2 <= len(seq) <= 10)
    modal_gsize = grp_sizes.most_common(1)[0][0] if grp_sizes else None

    for i in range(len(grps) - 1):
        s1, s2 = grps[i][1], grps[i + 1][1]
        if 2 <= len(s1) <= 10 and len(s1) == len(s2):
            if len(set(x for x in s1 if x)) >= 2 or len(set(x for x in s2 if x)) >= 2:
                same_size_pairs += 1
                for a, b in zip(s1, s2):
                    if a is not None and b is not None:
                        rep_positions += 1
                        if a == b:
                            rep_hits += 1

    grp_rep_rate = (rep_hits / rep_positions) if rep_positions >= 6 else 0.0
    grp_excess = grp_rep_rate - hhi

    cond_global = (
        best_k is not None
        and max_col_frac < 0.80
        and best_lag >= 0.48
        and best_excess >= 0.22
        and best_lag >= lag1 + 0.10
        and n >= 2.5 * best_k
    )
    cond_group = (
        same_size_pairs >= 2
        and max_col_frac < 0.80
        and grp_rep_rate >= 0.60
        and grp_excess >= 0.22
        and grp_rep_rate >= lag1 + 0.10
    )

    return {
        "is_seriado": cond_global or cond_group,
        "best_k": best_k if cond_global else (modal_gsize if cond_group else best_k),
        "lag_k": round(best_lag, 3),
        "excess_k": round(best_excess, 3),
        "lag_1": round(lag1, 3),
        "hhi": round(hhi, 3),
        "grp_rep_rate": round(grp_rep_rate, 3),
    }


def match_thirds(v: int, num_unit: int) -> bool:
    """True if integer v equals floor or ceil of k * (num_unit / 3) for integer k >= 1."""
    step = num_unit / 3.0
    k = round(v / step)
    return k >= 1 and abs(v - k * step) <= 0.68


def analyze_record_full(rec, cache):
    l1 = rec["l1"]
    l2 = rec["l2"]
    qid = rec["quipu_id"]
    n_l1 = len(l1)
    vals = [c["total_value"] for c in l1 if c["total_value"] is not None]
    n_val = len(vals)
    frac_val = n_val / n_l1 if n_l1 else 0.0
    med_val = statistics.median(vals) if vals else 0.0
    sum_l1 = sum(vals)

    # OKR groups in order
    grps = []
    cur_gid, cur_cords = None, []
    for c in l1:
        gid = c["okr_group_id"]
        if gid != cur_gid:
            if cur_cords:
                grps.append((cur_gid, cur_cords))
            cur_gid, cur_cords = gid, [c]
        else:
            cur_cords.append(c)
    if cur_cords:
        grps.append((cur_gid, cur_cords))
    n_groups = len(grps)

    # Color bands
    bands = []
    for c in l1:
        col = c["color_pattern"]
        if not bands or bands[-1][0] != col:
            bands.append([col, 1])
        else:
            bands[-1][1] += 1
    n_bands = len(bands)
    n_bands_ge2 = sum(1 for b in bands if b[1] >= 2)
    distinct_colors = len(set(c["color_pattern"] for c in l1 if c["color_pattern"] is not None))

    # --- Large DB physical enrichment ---
    main_rows = cache["main"].get(qid, [])
    main_m = main_rows[0] if main_rows else {}
    pcord_rows = cache["pcord"].get(qid, [])
    pcord = pcord_rows[0] if pcord_rows else {}
    notes = (main_m.get("NOTES") or "").strip()
    notes_lower = notes.lower()
    coding_artifact_flag = (
        ("cannot read" in notes_lower)
        or ("extra zero" in notes_lower)
        or ("unclear whether they correspond to tens" in notes_lower)
    )

    # Broken cord stats & knot direction S/Z & knot types on L1
    term_counts = Counter()
    att_counts = Counter()
    dir_seq = []
    knot_types = Counter()
    intact_vals = []
    for c in l1:
        oc = cache["ocord"].get(c["cord_id"])
        term = oc["TERMINATION"] if oc else None
        att = oc["ATTACHMENT_TYPE"] if oc else None
        term_counts[term] += 1
        att_counts[att] += 1
        if term != "B" and c["total_value"] is not None:
            intact_vals.append(c["total_value"])
        ks = cache["knots"].get(c["cord_id"], [])
        dirs = set()
        for tc, dr, kvt in ks:
            knot_types[tc] += 1
            if dr in ("S", "Z"):
                dirs.add(dr)
        if len(dirs) == 1:
            dir_seq.append(next(iter(dirs)))
        elif len(dirs) > 1:
            dir_seq.append("MIX")
        else:
            dir_seq.append(None)

    n_broken = term_counts.get("B", 0)
    frac_broken = n_broken / n_l1 if n_l1 else 0.0
    nz_dirs = [d for d in dir_seq if d in ("S", "Z")]
    dir_counts = Counter(nz_dirs)
    dir_transitions = sum(1 for i in range(len(nz_dirs) - 1) if nz_dirs[i] != nz_dirs[i + 1])
    clean_sz_bipart = (
        dir_counts.get("S", 0) >= 5
        and dir_counts.get("Z", 0) >= 5
        and dir_transitions == 1
    )

    # --- True physical gaps from Large okr_cord_cluster vs Medium spacing ---
    # Build cluster lookup by CLUSTER_ID
    cl_rows = cache["clusters"].get(qid, [])
    cl_by_id = {cl["CLUSTER_ID"]: cl for cl in cl_rows}
    span_eq_sp = 0
    for cl in cl_rows:
        st, en, sp = cl["START_POSITION"], cl["END_POSITION"], cl["SPACING"]
        if st is not None and en is not None and sp is not None and sp > 0 and abs((en - st) - sp) < 0.05:
            span_eq_sp += 1
    is_span_encoded = (len(cl_rows) >= 2 and span_eq_sp >= max(2, int(0.6 * len(cl_rows))))

    # Compute gap after each group gi (0 .. n_groups-2)
    grp_med_sp = []
    grp_true_gap = []
    for gi, (gid, gcords) in enumerate(grps):
        sps = [c["group_spacing_cm"] for c in gcords if c["group_spacing_cm"] is not None]
        med_sp = sps[0] if sps else None
        grp_med_sp.append(med_sp)

        tgap = None
        if gi < n_groups - 1:
            c1 = cl_by_id.get(gid)
            c2 = cl_by_id.get(grps[gi + 1][0])
            if c1 and c2 and c1["END_POSITION"] is not None and c2["START_POSITION"] is not None:
                tgap = round(c2["START_POSITION"] - c1["END_POSITION"], 2)
                # Special case like QU0552 where cluster 6 has 2 cords spanning 9.3cm (9.7 to 19.0)
            elif med_sp is not None and not is_span_encoded:
                tgap = med_sp
        grp_true_gap.append(tgap)

    # Also check internal cluster span anomaly (like QU0552 cluster 6: 2 cords spanning 9.3 cm!)
    internal_span_gap = None
    for gi, (gid, gcords) in enumerate(grps):
        cl = cl_by_id.get(gid)
        if cl and cl["START_POSITION"] is not None and cl["END_POSITION"] is not None and len(gcords) <= 3:
            span = round(cl["END_POSITION"] - cl["START_POSITION"], 2)
            if span >= 5.0 and (internal_span_gap is None or span > internal_span_gap[1]):
                internal_span_gap = (gi, span, cl["START_POSITION"], cl["END_POSITION"], len(gcords))

    # Best physical bipartition using TRUE inter-cluster gaps (falling back to Medium for QU1001)
    bipart_true = None
    valid_tgaps = [(gi, g) for gi, g in enumerate(grp_true_gap[:-1]) if g is not None and g >= 0]
    if qid == "QU1001":
        valid_tgaps = [(gi, s) for gi, s in enumerate(grp_med_sp[:-1]) if s is not None and s >= 0]

    if valid_tgaps:
        pos_tgaps = [g for _, g in valid_tgaps if g > 0]
        med_tg = statistics.median(pos_tgaps) if pos_tgaps else 0.5
        best_gi, best_tg = max(valid_tgaps, key=lambda t: t[1])
        if best_tg >= 2.0:
            left_c = [c for _, gc in grps[: best_gi + 1] for c in gc]
            right_c = [c for _, gc in grps[best_gi + 1 :] for c in gc]
            ls = sum(c["total_value"] for c in left_c if c["total_value"] is not None)
            rs = sum(c["total_value"] for c in right_c if c["total_value"] is not None)
            bipart_true = {
                "source": "true_gap",
                "gap_cm": best_tg,
                "gap_ratio": round(best_tg / max(med_tg, 0.5), 2),
                "split_after_grp": best_gi + 1,
                "left_n": len(left_c),
                "right_n": len(right_c),
                "left_grps": best_gi + 1,
                "right_grps": n_groups - (best_gi + 1),
                "left_sum": ls,
                "right_sum": rs,
                "left_pct": round(100 * ls / sum_l1, 1) if sum_l1 else 0.0,
                "right_pct": round(100 * rs / sum_l1, 1) if sum_l1 else 0.0,
            }

    # If QU0552-like internal span gap is larger than true inter-cluster gap, record it too
    bipart_effective = bipart_true
    if internal_span_gap is not None:
        igi, ispan, ist, ien, inc = internal_span_gap
        if bipart_effective is None or ispan > bipart_effective["gap_cm"]:
            left_c = [c for _, gc in grps[: igi + 1] for c in gc]
            right_c = [c for _, gc in grps[igi + 1 :] for c in gc]
            ls = sum(c["total_value"] for c in left_c if c["total_value"] is not None)
            rs = sum(c["total_value"] for c in right_c if c["total_value"] is not None)
            bipart_effective = {
                "source": f"intra_cluster_gap(grp{igi+1}:{ist}-{ien}cm)",
                "gap_cm": ispan,
                "gap_ratio": round(ispan / max(0.5, statistics.median([s for s in grp_med_sp if s and s > 0] or [0.5])), 2),
                "split_after_grp": igi + 1,
                "left_n": len(left_c),
                "right_n": len(right_c),
                "left_grps": igi + 1,
                "right_grps": n_groups - (igi + 1),
                "left_sum": ls,
                "right_sum": rs,
                "left_pct": round(100 * ls / sum_l1, 1) if sum_l1 else 0.0,
                "right_pct": round(100 * rs / sum_l1, 1) if sum_l1 else 0.0,
            }

    # --- Clean arithmetic / dominant base unit ---
    pos_vals = [v for v in vals if v > 0]
    n_pos = len(pos_vals)
    int_bases = [5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 500]
    base_exact = {u: (sum(1 for v in pos_vals if v % u == 0) / n_pos if n_pos else 0.0) for u in int_bases}

    # Also test halves of u (for u >= 20 -> step u/2 >= 10, e.g. u=40 halves=20, u=100 halves=50)
    dominant_exact_u = None
    dominant_exact_frac = 0.0
    for u in reversed(int_bases):
        if base_exact[u] >= 0.60:
            dominant_exact_u = u
            dominant_exact_frac = base_exact[u]
            break

    # Thirds arithmetic check (with proper floor/ceil tolerance 0.68!)
    non_m10 = [v for v in pos_vals if v % 10 != 0]
    n_thirds_100 = sum(1 for v in pos_vals if match_thirds(v, 100))
    n_thirds_400 = sum(1 for v in pos_vals if match_thirds(v, 400))
    n_non_m10_thirds_100 = sum(1 for v in non_m10 if match_thirds(v, 100))
    n_non_m10_thirds_400 = sum(1 for v in non_m10 if match_thirds(v, 400))
    thirds_among_non_m10 = (n_non_m10_thirds_100 / len(non_m10)) if len(non_m10) >= 4 else 0.0
    mult10_or_thirds100 = (
        sum(1 for v in pos_vals if (v % 10 == 0 or match_thirds(v, 100))) / n_pos if n_pos else 0.0
    )
    mult20_or_thirds400 = (
        sum(1 for v in pos_vals if (v % 20 == 0 or match_thirds(v, 400))) / n_pos if n_pos else 0.0
    )

    is_thirds_protocol = (
        len(non_m10) >= 4
        and thirds_among_non_m10 >= 0.70
        and mult10_or_thirds100 >= 0.80
    )

    # Check if m10 is intact-verified (not purely broken cords)
    intact_pos = [v for v in intact_vals if v > 0]
    intact_m10 = (sum(1 for v in intact_pos if v % 10 == 0) / len(intact_pos)) if intact_pos else base_exact[10]

    # Build clean label
    if is_thirds_protocol:
        clean_label = f"tercios(400/3,100/3)+m20 ({mult10_or_thirds100*100:.0f}%; {n_non_m10_thirds_100}/{len(non_m10)} no-m10)"
    elif dominant_exact_u is not None:
        clean_label = f"u={dominant_exact_u} ({dominant_exact_frac*100:.0f}%)"
    elif base_exact[10] >= 0.45:
        clean_label = f"parcial m10 ({base_exact[10]*100:.0f}%)"
    else:
        clean_label = "ninguna"

    # --- Subsidiaries (L2) and adjustment subsidiaries ---
    l1_by_id = {c["cord_id"]: c for c in l1}
    l2_with_val = [s for s in l2 if s["total_value"] is not None]
    adj_subs = []
    all_sub_ratios = []
    for s in l2_with_val:
        p = l1_by_id.get(s["parent_cord_id"])
        if p and p["total_value"] and p["total_value"] > 0:
            ratio = s["total_value"] / p["total_value"]
            all_sub_ratios.append((p["recorded_order"], p["total_value"], s["total_value"], round(ratio, 3)))
            if 0 < ratio <= 0.30:
                adj_subs.append((p["recorded_order"], p["total_value"], s["total_value"], round(ratio, 3)))

    # 4-6 categories structure
    has_4_6_grps_total = 4 <= n_groups <= 7
    has_4_6_grps_side = (
        bipart_effective is not None
        and (4 <= bipart_effective["left_grps"] <= 6 or 4 <= bipart_effective["right_grps"] <= 6)
    )
    has_4_6_color_cats = 4 <= distinct_colors <= 7 and n_bands <= int(n_l1 * 0.75)

    # Multi-block criterion (for Task 1)
    max_sp_any = max([s for s in grp_med_sp if s is not None] or [0.0])
    is_multiblock = (n_groups >= 2) or (max_sp_any >= 2.0) or (n_bands_ge2 >= 2 and distinct_colors >= 2)

    return {
        "n_l1": n_l1,
        "n_val": n_val,
        "frac_val": round(frac_val, 3),
        "med_val": med_val,
        "sum_l1": sum_l1,
        "n_groups": n_groups,
        "group_sizes": [len(gc) for _, gc in grps],
        "group_sums": [sum(c["total_value"] for c in gc if c["total_value"] is not None) for _, gc in grps],
        "distinct_colors": distinct_colors,
        "n_bands": n_bands,
        "n_bands_ge2": n_bands_ge2,
        "is_multiblock": is_multiblock,
        "is_span_encoded": is_span_encoded,
        "bipart_true": bipart_true,
        "bipart_eff": bipart_effective,
        "internal_span_gap": internal_span_gap,
        "base_exact": base_exact,
        "dominant_exact_u": dominant_exact_u,
        "dominant_exact_frac": round(dominant_exact_frac, 3),
        "is_thirds_protocol": is_thirds_protocol,
        "n_thirds_100": n_thirds_100,
        "n_thirds_400": n_thirds_400,
        "thirds_among_non_m10": round(thirds_among_non_m10, 3),
        "mult10_or_thirds100": round(mult10_or_thirds100, 3),
        "mult20_or_thirds400": round(mult20_or_thirds400, 3),
        "intact_m10": round(intact_m10, 3),
        "clean_label": clean_label,
        "n_l2": len(l2),
        "n_l2_val": len(l2_with_val),
        "sum_l2": sum(s["total_value"] for s in l2_with_val),
        "n_adj_subs": len(adj_subs),
        "n_adj_parents": len(set(x[0] for x in adj_subs)),
        "adj_subs": adj_subs,
        "has_4_6_grps_total": has_4_6_grps_total,
        "has_4_6_grps_side": has_4_6_grps_side,
        "has_4_6_color_cats": has_4_6_color_cats,
        # Large DB fields
        "region": main_m.get("REGION"),
        "inv_num": main_m.get("INVESTIGATOR_NUM"),
        "complete": main_m.get("COMPLETE"),
        "pcord_len": pcord.get("PCORD_LENGTH"),
        "fiber": pcord.get("FIBER"),
        "notes": notes,
        "coding_artifact_flag": coding_artifact_flag,
        "n_broken": n_broken,
        "frac_broken": round(frac_broken, 3),
        "term_counts": dict(term_counts),
        "knot_types": dict(knot_types),
        "dir_counts": dict(dir_counts),
        "dir_transitions": dir_transitions,
        "clean_sz_bipart": clean_sz_bipart,
        "has_unit_knots": (knot_types.get("L", 0) + knot_types.get("E", 0)) > 0,
    }


def classify_record(sum_info, ser_info, struct):
    if struct["n_l1"] < 12 or struct["frac_val"] < 0.60:
        return "fragmentario_escaso"
    if struct["med_val"] <= 2:
        return "tally_plano"
    if sum_info["is_summation"]:
        return "sumacion"
    if ser_info["is_seriado"]:
        return "seriado_cromatico"
    if struct["is_multiblock"]:
        return "protocolo_multibloque"
    return "no_seriado_plano"


def score_protocol(x):
    """Transparent, decomposed Huánuco-protocol similarity score (max 11.0), penalizing Large-DB artifacts."""
    st = x["struct"]
    # Artifact / integrity check
    artifact_penalty = 0.0
    if st["coding_artifact_flag"]:
        artifact_penalty += 3.5
    if st["frac_broken"] >= 0.50:
        artifact_penalty += 2.5
    elif st["frac_broken"] >= 0.30:
        artifact_penalty += 1.0

    # 1. Clean arithmetic / dominant base unit (0..3.5)
    arith_pts = 0.0
    if st["is_thirds_protocol"]:
        arith_pts = 2.5 + st["mult10_or_thirds100"]  # up to 3.5
    elif st["dominant_exact_u"] is not None:
        if st["dominant_exact_u"] >= 40:
            arith_pts = 2.3 + st["dominant_exact_frac"]
        elif st["dominant_exact_u"] >= 20:
            arith_pts = 2.0 + st["dominant_exact_frac"]
        elif st["dominant_exact_u"] >= 10:
            arith_pts = 1.5 + st["dominant_exact_frac"]
        else:
            arith_pts = 0.8 + 0.5 * st["dominant_exact_frac"]
    elif st["base_exact"][10] >= 0.40:
        arith_pts = 0.8 * st["base_exact"][10] / 0.60
    elif st["base_exact"][5] >= 0.45:
        arith_pts = 0.5

    # 2. Adjustment subsidiaries (0..2.5)
    sub_pts = 0.0
    if st["n_adj_subs"] >= 2:
        sub_pts = 2.0 + min(0.5, 0.1 * (st["n_adj_subs"] - 2))
    elif st["n_adj_subs"] == 1:
        sub_pts = 1.2
    elif st["n_l2_val"] >= 2:
        sub_pts = 0.4

    # 3. Genuine physical gap bipartition OR clean S/Z bipartition (0..2.5)
    gap_pts = 0.0
    bp = st["bipart_eff"]
    if bp is not None and bp["left_n"] >= 4 and bp["right_n"] >= 4:
        if bp["gap_cm"] >= 5.0 and bp["gap_ratio"] >= 3.0:
            gap_pts = 2.0
        elif bp["gap_cm"] >= 3.0 and bp["gap_ratio"] >= 2.0:
            gap_pts = 1.4
        elif bp["gap_cm"] >= 2.0:
            gap_pts = 0.8
    if st["clean_sz_bipart"]:
        gap_pts += 0.5

    # 4. 4-6 categories subdivision (0..1.5)
    cat_pts = 0.0
    if st["has_4_6_grps_side"]:
        cat_pts = 1.5
    elif st["has_4_6_grps_total"]:
        cat_pts = 1.2
    elif st["has_4_6_color_cats"]:
        cat_pts = 0.8

    # 5. Comparable scale & value magnitude (0..1.0)
    scale_pts = 0.0
    if 16 <= st["n_l1"] <= 65:
        scale_pts += 0.5
    elif 14 <= st["n_l1"] <= 100:
        scale_pts += 0.25
    if st["med_val"] >= 20:
        scale_pts += 0.5
    elif st["med_val"] >= 10:
        scale_pts += 0.25

    total = round(arith_pts + sub_pts + gap_pts + cat_pts + scale_pts - artifact_penalty, 2)
    return (total, round(arith_pts, 2), round(sub_pts, 2), round(gap_pts, 2), round(cat_pts, 2), round(scale_pts, 2), round(artifact_penalty, 2))


def main():
    med = connect_ro(MED_DB)
    lrg = connect_ro(LRG_DB)
    cache = preload_large_cache(lrg)
    records = load_medium_records(med)
    huanuco = load_huanuco()

    analyzed = []
    for rec in [huanuco] + records:
        sm = detect_summation(rec)
        sr = detect_color_periodicity(rec)
        st = analyze_record_full(rec, cache)
        arch = classify_record(sm, sr, st)
        analyzed.append({"rec": rec, "sum": sm, "ser": sr, "struct": st, "archetype": arch})

    huanuco_res = analyzed[0]
    corpus_res = analyzed[1:]

    print("=== 1. TAXONOMIA DE 587 FICHAS L1 ===")
    arch_counts = Counter(x["archetype"] for x in corpus_res)
    for k, v in arch_counts.most_common():
        print(f"  {k:<25}: {v:3d} ({100*v/len(corpus_res):5.1f}%)")
    print(f"  QU1001 score: {score_protocol(huanuco_res)} | arch={huanuco_res['archetype']}")

    print("\n=== 2. BUSQUEDA DE ARITMETICA DE TERCIOS EN TODO EL CORPUS (587) ===")
    for x in corpus_res:
        st = x["struct"]
        if st["n_val"] >= 10 and (st["is_thirds_protocol"] or (st["thirds_among_non_m10"] >= 0.45 and st["n_thirds_100"] >= 5)):
            rec = x["rec"]
            print(
                f"  {rec['quipu_id']} ({rec['alias']}) arch={x['archetype']:<21} n={st['n_l1']:3d} "
                f"m10={st['base_exact'][10]*100:4.0f}% t100={st['n_thirds_100']}/{st['n_val']} t400={st['n_thirds_400']}/{st['n_val']} "
                f"t_non_m10={st['thirds_among_non_m10']*100:4.0f}% m10_or_t100={st['mult10_or_thirds100']*100:4.0f}% prov={rec['provenance']}"
            )

    print("\n=== 3. BIPARTICION LIMPIA DE DIRECCION DE NUDOS (S vs Z, transitions=1, S>=5 & Z>=5) ===")
    for x in corpus_res:
        st = x["struct"]
        if st["clean_sz_bipart"]:
            rec = x["rec"]
            print(
                f"  {rec['quipu_id']} ({rec['alias']}) arch={x['archetype']:<21} n={st['n_l1']:3d} "
                f"dirs={st['dir_counts']} grps={st['n_groups']:2d} clean={st['clean_label']} "
                f"adj={st['n_adj_subs']}/{st['n_l2_val']} prov={rec['provenance']}"
            )

    print("\n=== 4. TOP 25 CANDIDATOS PROTOCOLO (CORREGIDO CON LARGE DB + TERCIOS + INTEGRIDAD) ===")
    pool = [
        x for x in corpus_res
        if x["archetype"] in ("protocolo_multibloque", "no_seriado_plano") and x["struct"]["n_l1"] >= 14
    ]
    scored = [(score_protocol(x), x) for x in pool]
    scored.sort(key=lambda t: (-t[0][0], -t[0][1], -t[0][2]))

    for rank, (sc, x) in enumerate(scored[:25], 1):
        tot, ap, sp, gp, cp, scp, pen = sc
        st = x["struct"]
        rec = x["rec"]
        bp = st["bipart_eff"]
        bp_s = f"{bp['gap_cm']}cm({bp['left_n']}|{bp['right_n']},{bp['left_pct']}%|{bp['right_pct']}%)" if bp else "-"
        print(
            f"{rank:2d}. {rec['quipu_id']} ({str(rec['alias']):<16}) tot={tot:5.2f} "
            f"[ar={ap:.1f} sb={sp:.1f} gp={gp:.1f} ct={cp:.1f} sc={scp:.1f} -pen={pen:.1f}] "
            f"n={st['n_l1']:3d} grps={st['n_groups']:2d} med={st['med_val']:6.1f} "
            f"clean={st['clean_label']:<26} adj={st['n_adj_subs']:2d}/{st['n_l2_val']:2d} "
            f"brk={st['frac_broken']*100:3.0f}% bp={bp_s} prov={rec['provenance']}"
        )

    print("\n=== 5. TOP 20 POR ARITMETICA LIMPIA PURA (u>=10 o tercios, intactos brk<40%, no artefacto) ===")
    clean_pool = [
        x for x in pool
        if not x["struct"]["coding_artifact_flag"]
        and x["struct"]["frac_broken"] < 0.40
        and (
            x["struct"]["is_thirds_protocol"]
            or (x["struct"]["dominant_exact_u"] is not None and x["struct"]["dominant_exact_u"] >= 10)
            or x["struct"]["base_exact"][10] >= 0.50
        )
    ]
    clean_scored = [(score_protocol(x), x) for x in clean_pool]
    clean_scored.sort(key=lambda t: (-t[0][0], -t[0][1]))
    print(f"Clean & intact arithmetic protocols in pool: {len(clean_scored)}")
    for rank, (sc, x) in enumerate(clean_scored[:25], 1):
        tot, ap, sp, gp, cp, scp, pen = sc
        st = x["struct"]
        rec = x["rec"]
        bp = st["bipart_eff"]
        bp_s = f"{bp['gap_cm']}cm({bp['left_n']}|{bp['right_n']},{bp['left_pct']}%|{bp['right_pct']}%)" if bp else "-"
        print(
            f"{rank:2d}. {rec['quipu_id']} ({str(rec['alias']):<16}) tot={tot:5.2f} "
            f"n={st['n_l1']:3d} grps={st['n_groups']:2d} med={st['med_val']:6.1f} "
            f"clean={st['clean_label']:<30} m10={st['base_exact'][10]*100:3.0f}% m20={st['base_exact'][20]*100:3.0f}% "
            f"adj={st['n_adj_subs']:2d}/{st['n_l2_val']:2d} brk={st['frac_broken']*100:3.0f}% bp={bp_s} "
            f"dirs={st['dir_counts']} prov={rec['provenance']}"
        )

    print("\n=== 6. DETALLE DE CANDIDATOS CLAVE (PARA MATRIZ TOP 8) ===")
    inspect_ids = [
        "QU1001", "QU0552", "QU0184", "QU0442", "QU0136", "QU0386",
        "QU0223", "QU0452", "QU0032", "QU0171", "QU0469", "QU0524", "QU0528",
        "QU0051", "QU0055", "QU0479", "QU0162", "QU0417", "QU0376", "QU0568", "QU0420"
    ]
    # Also add any from clean_scored[:15] not yet in inspect_ids
    for _, x in clean_scored[:15]:
        if x["rec"]["quipu_id"] not in inspect_ids:
            inspect_ids.append(x["rec"]["quipu_id"])

    by_qid = {x["rec"]["quipu_id"]: x for x in analyzed if x["rec"]["record_index"] == 1}
    for qid in inspect_ids:
        x = by_qid.get(qid)
        if not x:
            continue
        rec = x["rec"]
        st = x["struct"]
        sc = score_protocol(x)
        bp = st["bipart_eff"]
        print(f"\n>>> {qid} ({rec['alias']}) | arch={x['archetype']} | score={sc}")
        print(f"    prov={rec['provenance']} | reg={st['region']} | museum={rec['museum']} | inv={st['inv_num']}")
        print(f"    n_l1={st['n_l1']} (val={st['n_val']}, {st['frac_val']*100:.0f}%), med={st['med_val']}, sum={st['sum_l1']}, grps={st['n_groups']} sizes={st['group_sizes']}")
        print(f"    grp_sums={st['group_sums']}")
        print(f"    clean={st['clean_label']} | m5={st['base_exact'][5]*100:.0f}% m10={st['base_exact'][10]*100:.0f}% m20={st['base_exact'][20]*100:.0f}% m40={st['base_exact'][40]*100:.0f}% m50={st['base_exact'][50]*100:.0f}% m60={st['base_exact'][60]*100:.0f}% m100={st['base_exact'][100]*100:.0f}%")
        print(f"    bipart_eff={bp} | span_encoded={st['is_span_encoded']}")
        print(f"    adj_subs={st['n_adj_subs']}/{st['n_l2_val']} (parents={st['n_adj_parents']}) sample={st['adj_subs'][:8]}")
        print(f"    large: pcord={st['pcord_len']}cm fib={st['fiber']} brk={st['n_broken']}/{st['n_l1']}({st['frac_broken']*100:.0f}%) dirs={st['dir_counts']}(tr={st['dir_transitions']}) ktypes={st['knot_types']} artifact={st['coding_artifact_flag']}")
        if st["notes"]:
            print(f"    notes={st['notes'][:220].replace(chr(10), ' ')}")
        # Color profile
        cols_cnt = Counter(c["color_pattern"] for c in rec["l1"]).most_common(8)
        print(f"    colors({st['distinct_colors']}, bands={st['n_bands']}): {cols_cnt}")

    # Save structured JSON summary in /tmp for quick verification
    med.close()
    lrg.close()


if __name__ == "__main__":
    main()
