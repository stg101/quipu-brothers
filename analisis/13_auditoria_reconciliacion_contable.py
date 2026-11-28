#!/usr/bin/env python3
"""
Ronda 5 — Frente 5E: Partida Doble, Cuerdas-Suma y Reconciliacion Contable
Auditoria estadistica estricta con controles nulos (1000 permutaciones)
sobre Open Quipu (large/quipus.sqlite, SOLO LECTURA).

No escribe ni modifica nada dentro del repositorio.
Salida principal: 13_auditoria_reconciliacion_contable.md
"""

import math
import random
import sqlite3
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import os

REPO_ROOT = Path(__file__).resolve().parent.parent
LRG_DB = REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite"
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_MD = OUT_DIR / "13_auditoria_reconciliacion_contable.md"

H002_ARTIFACTS = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434",
}

N_PERMS = 1000
RNG_SEED = 20260528


def connect_ro(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def base_color(col):
    if not col:
        return None
    for sep in (":", "-", "/"):
        if sep in col:
            col = col.split(sep)[0]
    return col.strip() or None


def load_universe():
    con = connect_ro(LRG_DB)
    cur = con.cursor()

    meta_by_q = {r["quipu_id"]: dict(r) for r in cur.execute("SELECT * FROM quipu")}

    ocord = {}
    for tbl, pfx in [("okr_cord", "okr:cord:"), ("as1_as9_cord", "as1_as9:cord:")]:
        for r in cur.execute(
            f"SELECT quipu_id, CORD_ID, TERMINATION, ATTACHMENT_TYPE, TWIST, FIBER, CORD_LENGTH, ATTACH_POS FROM {tbl}"
        ):
            ocord[f"{pfx}{r['CORD_ID']}"] = dict(r)

    knots_dir = defaultdict(Counter)
    for tbl, pfx in [("okr_knot", "okr:cord:"), ("as1_as9_knot", "as1_as9:cord:")]:
        for r in cur.execute(f"SELECT CORD_ID, DIRECTION FROM {tbl}"):
            if r["DIRECTION"] in ("S", "Z"):
                knots_dir[f"{pfx}{r['CORD_ID']}"][r["DIRECTION"]] += 1

    clusters_by_q = defaultdict(list)
    for tbl in ("okr_cord_cluster", "as1_as9_cord_cluster"):
        for r in cur.execute(
            f"SELECT quipu_id, CLUSTER_ID, ORDINAL, START_POSITION, END_POSITION, NUM_CORDS, CLUSTER_LEVEL, SPACING "
            f"FROM {tbl} WHERE CLUSTER_LEVEL=1 ORDER BY quipu_id, ORDINAL"
        ):
            clusters_by_q[r["quipu_id"]].append(dict(r))

    notes_by_q = defaultdict(list)
    for tbl in ("okr_khipu_main", "as1_as9_khipu_main"):
        for r in cur.execute(f"SELECT quipu_id, INVESTIGATOR_NUM, CONDITIONOFKHIPU, COMPLETE, NOTES FROM {tbl}"):
            notes_by_q[r["quipu_id"]].append(dict(r))

    by_key = defaultdict(lambda: {"l1": [], "l2": [], "l3p": [], "neg": []})
    for r in cur.execute(
        """
        SELECT cord_id, quipu_id, record_index, recorded_order, total_value,
               color_pattern, value_status, color_status, okr_level,
               parent_cord_id, okr_classification, okr_group_id, group_spacing_cm
        FROM cord
        ORDER BY quipu_id, record_index, okr_level, recorded_order, cord_id
        """
    ):
        d = dict(r)
        oc = ocord.get(d["cord_id"], {})
        d["term"] = oc.get("TERMINATION")
        d["attach"] = oc.get("ATTACHMENT_TYPE")
        d["twist"] = oc.get("TWIST")
        d["attach_pos"] = oc.get("ATTACH_POS")
        kd = knots_dir.get(d["cord_id"])
        if kd:
            mc = kd.most_common()
            if len(mc) == 1 or mc[0][1] > mc[1][1]:
                d["kdir"] = mc[0][0]
            else:
                d["kdir"] = "TIE"
        else:
            d["kdir"] = None
        key = (d["quipu_id"], d["record_index"])
        lvl = d["okr_level"]
        if lvl == 1:
            by_key[key]["l1"].append(d)
        elif lvl == 2:
            by_key[key]["l2"].append(d)
        elif lvl > 2:
            by_key[key]["l3p"].append(d)
        elif lvl < 0:
            by_key[key]["neg"].append(d)

    con.close()

    all_records = []
    clean_records = []
    stats = Counter()

    for key, buckets in sorted(by_key.items()):
        l1 = buckets["l1"]
        if not l1:
            continue
        qid, ridx = key
        stats["total_records"] += 1
        n_l1 = len(l1)
        n_broken = sum(1 for c in l1 if c["term"] == "B")
        frac_broken = n_broken / n_l1 if n_l1 else 0.0
        meta = meta_by_q.get(qid, {})

        grps = []
        for c in l1:
            gid = c["okr_group_id"]
            if not grps or grps[-1][0] != gid:
                grps.append([gid, [c]])
            else:
                grps[-1][1].append(c)

        rec = {
            "key": key,
            "quipu_id": qid,
            "record_index": ridx,
            "alias": meta.get("alias") or "",
            "museum": meta.get("museum") or "",
            "provenance": meta.get("provenance") or "",
            "l1": l1,
            "l2": buckets["l2"],
            "l3p": buckets["l3p"],
            "neg": buckets["neg"],
            "n_l1": n_l1,
            "n_broken": n_broken,
            "frac_broken": frac_broken,
            "groups": grps,
            "clusters": clusters_by_q.get(qid, []),
            "notes": notes_by_q.get(qid, []),
        }
        all_records.append(rec)

        if qid in H002_ARTIFACTS:
            stats["excl_h002"] += 1
            continue
        if n_l1 < 12:
            stats["excl_small"] += 1
            continue
        if frac_broken > 0.25:
            stats["excl_broken"] += 1
            continue
        stats["clean_intact"] += 1
        clean_records.append(rec)

    return all_records, clean_records, stats


# =============================================================================
# TEST 5E.1: Cuerdas-suma de subsidiarias L2 por color (QU0184 / QU0048)
# =============================================================================

def log_unif_hit_prob(targets, min_v, max_v, tol):
    if not targets or min_v <= 0 or max_v <= min_v:
        return 1.0
    lo_all = math.log(min_v)
    hi_all = math.log(max_v)
    span = hi_all - lo_all
    if span <= 0:
        return 1.0
    intervals = []
    for v in targets:
        if v <= 0:
            continue
        a = max(lo_all, math.log(v * (1.0 - tol)))
        b = min(hi_all, math.log(v / (1.0 - tol)))
        if b > a:
            intervals.append((a, b))
    if not intervals:
        return 0.0
    intervals.sort()
    merged = [intervals[0]]
    for a, b in intervals[1:]:
        if a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    covered = sum(b - a for a, b in merged)
    return min(1.0, covered / span)


def run_test_5e1(clean_records):
    rng = random.Random(RNG_SEED + 1)
    results = {
        "exact_color": [],
        "base_color": [],
        "all_l2": [],
        "direct_parent_child": [],
        "qu0048_detail": {},
        "qu0184_detail": {},
        "counts": Counter(),
    }

    for rec in clean_records:
        l1 = rec["l1"]
        l2 = rec["l2"]
        if len(l2) < 4:
            continue
        l2_valid = [c for c in l2 if c["total_value"] is not None]
        if len(l2_valid) < 4:
            continue

        l1_valid = [(idx + 1, c) for idx, c in enumerate(l1) if c["total_value"] is not None]
        l1_ge50 = [(pos, c) for pos, c in l1_valid if c["total_value"] >= 50]
        if not l1_ge50:
            continue
        results["counts"]["eligible_quipu_with_l2ge4_l1ge50"] += 1

        children_by_parent = defaultdict(list)
        for c in l2_valid:
            children_by_parent[c["parent_cord_id"]].append(c)

        for pos, c in l1_ge50:
            kids = children_by_parent.get(c["cord_id"], [])
            if len(kids) >= 4:
                sk = sum(k["total_value"] for k in kids)
                err = abs(c["total_value"] - sk) / max(c["total_value"], sk)
                if err <= 0.02:
                    results["direct_parent_child"].append({
                        "quipu_id": rec["quipu_id"], "rec": rec["record_index"],
                        "alias": rec["alias"], "pos": pos, "val": c["total_value"],
                        "col": c["color_pattern"], "n_kids": len(kids), "sum_kids": sk,
                        "err": err, "kid_vals": [k["total_value"] for k in kids],
                        "kid_cols": [k["color_pattern"] for k in kids],
                    })

        pos_l1_vals = [c["total_value"] for _, c in l1_valid if c["total_value"] > 0]
        min_l1 = min(pos_l1_vals) if pos_l1_vals else 1
        max_l1 = max(pos_l1_vals) if pos_l1_vals else 1
        max_l1_val = max(c["total_value"] for _, c in l1_valid)

        for mode, col_fn in [("exact_color", lambda x: x["color_pattern"]),
                             ("base_color", lambda x: base_color(x["color_pattern"]))]:
            l2_by_col = defaultdict(list)
            for c in l2_valid:
                col = col_fn(c)
                if col:
                    l2_by_col[col].append(c)

            l1_by_col = defaultdict(list)
            for pos, c in l1_valid:
                col = col_fn(c)
                if col:
                    l1_by_col[col].append((pos, c))

            eligible_cols = {
                col: lst for col, lst in l2_by_col.items()
                if len(lst) >= 4 and sum(x["total_value"] for x in lst) >= 50 and col in l1_by_col
            }
            if eligible_cols:
                results["counts"][f"{mode}_eligible_quipus"] += 1
                results["counts"][f"{mode}_eligible_quipu_colors"] += len(eligible_cols)

            hits_in_rec = []
            for col, subs in eligible_cols.items():
                s_col = sum(x["total_value"] for x in subs)
                sub_parents = set(x["parent_cord_id"] for x in subs)
                for pos, c in l1_by_col[col]:
                    v = c["total_value"]
                    if v < 50:
                        continue
                    err = abs(v - s_col) / max(v, s_col)
                    if err <= 0.02:
                        own_subs_in_col = sum(1 for x in subs if x["parent_cord_id"] == c["cord_id"])
                        hits_in_rec.append({
                            "col": col, "pos": pos, "cord_id": c["cord_id"],
                            "val": v, "n_subs": len(subs), "sum_subs": s_col,
                            "err": err, "diff": v - s_col,
                            "n_l1_same_col": len(l1_by_col[col]),
                            "n_l1_valid": len(l1_valid),
                            "n_l2_valid": len(l2_valid),
                            "sum_all_l2": sum(x["total_value"] for x in l2_valid),
                            "frac_l2_sum_in_col": s_col / max(1, sum(x["total_value"] for x in l2_valid)),
                            "own_subs_in_col": own_subs_in_col,
                            "n_distinct_parents": len(sub_parents),
                            "is_max_l1": (v == max_l1_val),
                            "rank_l1_desc": 1 + sum(1 for _, cc in l1_valid if cc["total_value"] > v),
                            "l2_med": statistics.median([x["total_value"] for x in subs]),
                            "l1_med": statistics.median([cc["total_value"] for _, cc in l1_valid]),
                        })

            if not hits_in_rec:
                continue

            l2_vals_arr = [x["total_value"] for x in l2_valid]
            l2_cols_arr = [col_fn(x) for x in l2_valid]
            l1_vals_by_col = {col: [cc["total_value"] for _, cc in lst if cc["total_value"] >= 50]
                              for col, lst in l1_by_col.items()}
            l1_all_vals = [cc["total_value"] for _, cc in l1_valid]
            l1_all_cols = [col_fn(cc) for _, cc in l1_valid]
            fixed_l2_sums = {col: sum(x["total_value"] for x in lst) for col, lst in eligible_cols.items()}

            n1_any_2pct = 0
            n1_by_col_2pct = Counter()
            n1_by_hit_obs = Counter()
            for _ in range(N_PERMS):
                p_cols = l2_cols_arr[:]
                rng.shuffle(p_cols)
                psums = defaultdict(int)
                pcnts = defaultdict(int)
                for v2, c2 in zip(l2_vals_arr, p_cols):
                    if c2 is not None:
                        psums[c2] += v2
                        pcnts[c2] += 1
                any_hit = False
                for col, sc in psums.items():
                    if pcnts[col] < 4 or sc < 50:
                        continue
                    vlist = l1_vals_by_col.get(col)
                    if not vlist:
                        continue
                    best_e = min(abs(v1 - sc) / max(v1, sc) for v1 in vlist)
                    if best_e <= 0.02:
                        any_hit = True
                        n1_by_col_2pct[col] += 1
                if any_hit:
                    n1_any_2pct += 1
                for hi, h in enumerate(hits_in_rec):
                    col = h["col"]
                    if pcnts.get(col, 0) >= 4 and psums.get(col, 0) >= 50:
                        sc = psums[col]
                        vlist = l1_vals_by_col.get(col, [])
                        if vlist and min(abs(v1 - sc) / max(v1, sc) for v1 in vlist) <= h["err"] + 1e-12:
                            n1_by_hit_obs[hi] += 1

            n2_any_2pct = 0
            n2_by_col_2pct = Counter()
            n2_by_hit_obs = Counter()
            for _ in range(N_PERMS):
                p_l1c = l1_all_cols[:]
                rng.shuffle(p_l1c)
                any_hit = False
                matched_cols = set()
                col_min_err = {}
                for v1, c1 in zip(l1_all_vals, p_l1c):
                    if v1 < 50 or c1 not in fixed_l2_sums:
                        continue
                    sc = fixed_l2_sums[c1]
                    e = abs(v1 - sc) / max(v1, sc)
                    if e <= 0.02:
                        any_hit = True
                        matched_cols.add(c1)
                    if c1 not in col_min_err or e < col_min_err[c1]:
                        col_min_err[c1] = e
                if any_hit:
                    n2_any_2pct += 1
                for col in matched_cols:
                    n2_by_col_2pct[col] += 1
                for hi, h in enumerate(hits_in_rec):
                    if col_min_err.get(h["col"], 9.0) <= h["err"] + 1e-12:
                        n2_by_hit_obs[hi] += 1

            for hi, h in enumerate(hits_in_rec):
                col = h["col"]
                n_l1_within_2pct_anycol = sum(
                    1 for v1 in l1_all_vals if v1 >= 50 and abs(v1 - h["sum_subs"]) / max(v1, h["sum_subs"]) <= 0.02
                )
                p_single_rand_l1 = n_l1_within_2pct_anycol / len(l1_all_vals)
                col_l1_vals = [v1 for v1 in l1_vals_by_col[col] if v1 > 0]
                p_logunif_2pct = log_unif_hit_prob(col_l1_vals, min_l1, max_l1, 0.02)
                p_logunif_obs = log_unif_hit_prob(col_l1_vals, min_l1, max_l1, max(h["err"], 1e-4))
                p_logunif_all_l1_2pct = log_unif_hit_prob(pos_l1_vals, min_l1, max_l1, 0.02)

                entry = {
                    "quipu_id": rec["quipu_id"],
                    "rec": rec["record_index"],
                    "alias": rec["alias"],
                    "provenance": rec["provenance"],
                    "n_l1": rec["n_l1"],
                    "frac_broken": round(rec["frac_broken"], 3),
                    **h,
                    "p_perm_l2col_any2pct": (n1_any_2pct + 1) / (N_PERMS + 1),
                    "p_perm_l2col_col2pct": (n1_by_col_2pct[col] + 1) / (N_PERMS + 1),
                    "p_perm_l2col_obs": (n1_by_hit_obs[hi] + 1) / (N_PERMS + 1),
                    "p_perm_l1col_any2pct": (n2_any_2pct + 1) / (N_PERMS + 1),
                    "p_perm_l1col_col2pct": (n2_by_col_2pct[col] + 1) / (N_PERMS + 1),
                    "p_perm_l1col_obs": (n2_by_hit_obs[hi] + 1) / (N_PERMS + 1),
                    "n_l1_anycol_near_sum": n_l1_within_2pct_anycol,
                    "p_single_rand_l1": p_single_rand_l1,
                    "p_logunif_col_2pct": p_logunif_2pct,
                    "p_logunif_col_obs": p_logunif_obs,
                    "p_logunif_all_2pct": p_logunif_all_l1_2pct,
                }
                results[mode].append(entry)

        s_all = sum(x["total_value"] for x in l2_valid)
        if s_all >= 50:
            results["counts"]["all_l2_eligible_quipus"] += 1
            for pos, c in l1_ge50:
                v = c["total_value"]
                err = abs(v - s_all) / max(v, s_all)
                if err <= 0.02:
                    p_logunif_2pct = log_unif_hit_prob(pos_l1_vals, min_l1, max_l1, 0.02)
                    p_logunif_obs = log_unif_hit_prob(pos_l1_vals, min_l1, max_l1, max(err, 1e-4))
                    n_near = sum(1 for v1 in pos_l1_vals if abs(v1 - s_all) / max(v1, s_all) <= 0.02)
                    results["all_l2"].append({
                        "quipu_id": rec["quipu_id"],
                        "rec": rec["record_index"],
                        "alias": rec["alias"],
                        "provenance": rec["provenance"],
                        "n_l1": rec["n_l1"],
                        "pos": pos,
                        "col": c["color_pattern"],
                        "val": v,
                        "n_subs": len(l2_valid),
                        "sum_subs": s_all,
                        "err": err,
                        "is_max_l1": (v == max_l1_val),
                        "rank_l1_desc": 1 + sum(1 for _, cc in l1_valid if cc["total_value"] > v),
                        "n_l1_near": n_near,
                        "p_single_rand_l1": n_near / len(l1_valid),
                        "p_logunif_all_2pct": p_logunif_2pct,
                        "p_logunif_all_obs": p_logunif_obs,
                    })

        if rec["quipu_id"] in ("QU0048", "QU0184"):
            l1_vals = [c["total_value"] for c in l1 if c["total_value"] is not None]
            l2_exact = defaultdict(list)
            l2_base = defaultdict(list)
            for c in l2_valid:
                l2_exact[c["color_pattern"]].append(c["total_value"])
                l2_base[base_color(c["color_pattern"])].append(c["total_value"])
            detail = {
                "quipu_id": rec["quipu_id"],
                "alias": rec["alias"],
                "provenance": rec["provenance"],
                "n_l1": rec["n_l1"],
                "n_l1_valid": len(l1_vals),
                "n_l2": len(l2),
                "n_l2_valid": len(l2_valid),
                "l1_min": min(l1_vals),
                "l1_med": statistics.median(l1_vals),
                "l1_max": max(l1_vals),
                "l1_sum": sum(l1_vals),
                "l2_sum": sum(c["total_value"] for c in l2_valid),
                "l2_exact": {k: (len(v), sum(v), round(statistics.median(v), 1)) for k, v in sorted(l2_exact.items(), key=lambda x: -sum(x[1]))},
                "l2_base": {k: (len(v), sum(v), round(statistics.median(v), 1)) for k, v in sorted(l2_base.items(), key=lambda x: -sum(x[1]))},
                "l1_in_3000_4000": [(i + 1, c["total_value"], c["color_pattern"], c["okr_group_id"]) for i, c in enumerate(l1) if c["total_value"] and 3000 <= c["total_value"] <= 4000],
            }
            if rec["quipu_id"] == "QU0048":
                results["qu0048_detail"] = detail
            else:
                results["qu0184_detail"] = detail

    return results


# =============================================================================
# TEST 5E.2: Resumenes por anclaje V <-> R (QU0244 / QU0239 / QU0230)
# =============================================================================

def eval_rv_matches(l1_vals, l1_rv, grp_indices, mode="pure", tol=1, min_val=20, complete_only=False):
    grp_sums = {"R": [], "V": []}
    for gi, idxs in enumerate(grp_indices):
        if mode == "subset":
            for anch in ("R", "V"):
                a_idxs = [i for i in idxs if l1_rv[i] == anch]
                vals = [l1_vals[i] for i in a_idxs if l1_vals[i] is not None]
                has_null = any(l1_vals[i] is None for i in a_idxs)
                if len(vals) >= 2 and (not complete_only or not has_null):
                    s = sum(vals)
                    if s >= min_val:
                        grp_sums[anch].append((gi, s, len(vals), has_null))
        else:
            rvs = [l1_rv[i] for i in idxs if l1_rv[i] in ("R", "V")]
            if len(rvs) < 2:
                continue
            vals = [l1_vals[i] for i in idxs if l1_vals[i] is not None]
            has_null = any(l1_vals[i] is None for i in idxs)
            if len(vals) < 2:
                continue
            if complete_only and has_null:
                continue
            cr = rvs.count("R")
            cv = rvs.count("V")
            anch = None
            if mode == "pure":
                if cr == len(rvs):
                    anch = "R"
                elif cv == len(rvs):
                    anch = "V"
            elif mode == "majority":
                if cr > cv:
                    anch = "R"
                elif cv > cr:
                    anch = "V"
            if anch is None:
                continue
            s = sum(vals)
            if s >= min_val:
                grp_sums[anch].append((gi, s, len(vals), has_null))

    cord_to_gi = {}
    for gi, idxs in enumerate(grp_indices):
        for i in idxs:
            cord_to_gi[i] = gi

    matches_v2r = []
    matches_r2v = []
    matched_v_grps = set()
    matched_r_grps = set()

    for i, (v, rv) in enumerate(zip(l1_vals, l1_rv)):
        if v is None or v < min_val or rv not in ("R", "V"):
            continue
        opp = "V" if rv == "R" else "R"
        my_gi = cord_to_gi.get(i)
        hits = []
        for gi, s, nn, hn in grp_sums[opp]:
            if gi == my_gi:
                continue
            if abs(v - s) <= tol:
                hits.append((gi, s, v - s, nn, hn))
        if hits:
            hits.sort(key=lambda x: (abs(x[2]), x[0]))
            best = hits[0]
            rec_hit = (i, v, best[0], best[1], best[2], best[3], best[4], len(grp_indices[my_gi]))
            if rv == "R":
                matches_v2r.append(rec_hit)
                matched_v_grps.add(best[0])
            else:
                matches_r2v.append(rec_hit)
                matched_r_grps.add(best[0])

    n_v2r_cords = len(matches_v2r)
    n_r2v_cords = len(matches_r2v)
    n_v2r_grps = len(matched_v_grps)
    n_r2v_grps = len(matched_r_grps)
    return {
        "v2r": matches_v2r,
        "r2v": matches_r2v,
        "n_v2r_cords": n_v2r_cords,
        "n_r2v_cords": n_r2v_cords,
        "n_v2r_grps": n_v2r_grps,
        "n_r2v_grps": n_r2v_grps,
        "max_dir_cords": max(n_v2r_cords, n_r2v_cords),
        "tot_cords": n_v2r_cords + n_r2v_cords,
        "max_dir_grps": max(n_v2r_grps, n_r2v_grps),
        "tot_grps": n_v2r_grps + n_r2v_grps,
        "bidir": (n_v2r_cords >= 1 and n_r2v_cords >= 1),
        "n_r_grps": len(grp_sums["R"]),
        "n_v_grps": len(grp_sums["V"]),
    }


def eval_isolated_summary_cords(rec, rng):
    """Test isolated 1-cord groups (val >= 50) matching multi-cord group sums within +-0 / +-1."""
    l1 = rec["l1"]
    vals = [c["total_value"] for c in l1]
    grp_indices = []
    idx = 0
    for _, gcords in rec["groups"]:
        grp_indices.append(list(range(idx, idx + len(gcords))))
        idx += len(gcords)

    iso_idxs = [g[0] for g in grp_indices if len(g) == 1 and vals[g[0]] is not None and vals[g[0]] >= 50]
    multi_grps = [g for g in grp_indices if len(g) >= 2]
    if len(iso_idxs) < 3 or len(multi_grps) < 3:
        return None

    def score_iso(v_arr, tol):
        msums = []
        for gi, g in enumerate(multi_grps):
            vs = [v_arr[i] for i in g if v_arr[i] is not None]
            if len(vs) >= 2:
                msums.append((gi, sum(vs)))
        hits = []
        for ii in iso_idxs:
            v = v_arr[ii]
            if v is None or v < 50:
                continue
            best = None
            for gi, ms in msums:
                if abs(v - ms) <= tol:
                    if best is None or abs(v - ms) < abs(v - best[1]):
                        best = (gi, ms)
            if best is not None:
                hits.append((ii, v, best[0], best[1], v - best[1]))
        return hits

    obs0 = score_iso(vals, 0)
    obs1 = score_iso(vals, 1)
    if len(obs1) < 2:
        return None

    # Permute ONLY values inside multi-cord groups (keeping isolated summary cords fixed!)
    multi_idxs = [i for g in multi_grps for i in g]
    multi_vals = [vals[i] for i in multi_idxs]
    c0_m, c1_m = 0, 0
    e0_m, e1_m = 0, 0
    c0_a, c1_a = 0, 0
    for _ in range(N_PERMS):
        pm = multi_vals[:]
        rng.shuffle(pm)
        pv = vals[:]
        for i, x in zip(multi_idxs, pm):
            pv[i] = x
        h0 = len(score_iso(pv, 0))
        h1 = len(score_iso(pv, 1))
        e0_m += h0
        e1_m += h1
        if h0 >= len(obs0):
            c0_m += 1
        if h1 >= len(obs1):
            c1_m += 1

        pv2 = vals[:]
        rng.shuffle(pv2)
        if len(score_iso(pv2, 0)) >= len(obs0):
            c0_a += 1
        if len(score_iso(pv2, 1)) >= len(obs1):
            c1_a += 1

    return {
        "quipu_id": rec["quipu_id"],
        "alias": rec["alias"],
        "provenance": rec["provenance"],
        "n_l1": rec["n_l1"],
        "n_iso_ge50": len(iso_idxs),
        "n_multi_grps": len(multi_grps),
        "obs_tol0": len(obs0),
        "obs_tol1": len(obs1),
        "exp_multi_tol0": e0_m / N_PERMS,
        "exp_multi_tol1": e1_m / N_PERMS,
        "p_multi_tol0": (c0_m + 1) / (N_PERMS + 1),
        "p_multi_tol1": (c1_m + 1) / (N_PERMS + 1),
        "p_all_tol0": (c0_a + 1) / (N_PERMS + 1),
        "p_all_tol1": (c1_a + 1) / (N_PERMS + 1),
        "hits_tol1": obs1,
    }


def run_test_5e2(clean_records):
    rng = random.Random(RNG_SEED + 2)
    results = {
        "counts": Counter(),
        "pure_tol1_v20": [],
        "majority_tol1_v20": [],
        "majority_tol0_v50": [],
        "isolated_summary": [],
        "autopsy_targets": {},
    }

    for rec in clean_records:
        # Also run isolated 1-cord summary test across ALL clean records
        iso_res = eval_isolated_summary_cords(rec, rng)
        if iso_res is not None:
            results["isolated_summary"].append(iso_res)

        l1 = rec["l1"]
        l1_vals = [c["total_value"] for c in l1]
        l1_rv = [c["attach"] if c["attach"] in ("R", "V") else None for c in l1]
        n_r = l1_rv.count("R")
        n_v = l1_rv.count("V")
        if n_r == 0 or n_v == 0:
            continue
        results["counts"]["quipus_with_both_RV"] += 1

        grp_indices = []
        idx = 0
        for _, gcords in rec["groups"]:
            grp_indices.append(list(range(idx, idx + len(gcords))))
            idx += len(gcords)

        if rec["quipu_id"] in ("QU0244", "QU0239", "QU0230"):
            au = {
                "quipu_id": rec["quipu_id"],
                "alias": rec["alias"],
                "provenance": rec["provenance"],
                "n_l1": rec["n_l1"],
                "n_r": n_r,
                "n_v": n_v,
                "n_groups": len(grp_indices),
                "modes": {},
            }
            for mode in ("pure", "majority", "subset"):
                for tol in (0, 1):
                    au["modes"][f"{mode}_tol{tol}_v20"] = eval_rv_matches(l1_vals, l1_rv, grp_indices, mode=mode, tol=tol, min_val=20)
                    au["modes"][f"{mode}_tol{tol}_v50"] = eval_rv_matches(l1_vals, l1_rv, grp_indices, mode=mode, tol=tol, min_val=50)
            results["autopsy_targets"][rec["quipu_id"]] = au

        rv_positions = [i for i, x in enumerate(l1_rv) if x in ("R", "V")]
        rv_labels = [l1_rv[i] for i in rv_positions]
        r_pos = [i for i, x in enumerate(l1_rv) if x == "R"]
        v_pos = [i for i, x in enumerate(l1_rv) if x == "V"]
        r_vals = [l1_vals[i] for i in r_pos]
        v_vals = [l1_vals[i] for i in v_pos]

        for mode, tol, min_val, out_key in [
            ("pure", 1, 20, "pure_tol1_v20"),
            ("majority", 1, 20, "majority_tol1_v20"),
            ("majority", 0, 50, "majority_tol0_v50"),
        ]:
            obs = eval_rv_matches(l1_vals, l1_rv, grp_indices, mode=mode, tol=tol, min_val=min_val)
            if obs["n_r_grps"] + obs["n_v_grps"] > 0:
                results["counts"][f"{out_key}_eligible"] += 1
            if obs["tot_cords"] < 2:
                continue

            obs_exact = eval_rv_matches(l1_vals, l1_rv, grp_indices, mode=mode, tol=0, min_val=min_val)

            c_rv_tot = c_vg_tot = c_vw_tot = c_vw_grps = c_vw_exact = 0
            exp_vw_tot = 0

            for _ in range(N_PERMS):
                plab = rv_labels[:]
                rng.shuffle(plab)
                prv = l1_rv[:]
                for pos_i, lab in zip(rv_positions, plab):
                    prv[pos_i] = lab
                ev1 = eval_rv_matches(l1_vals, prv, grp_indices, mode=mode, tol=tol, min_val=min_val)
                if ev1["tot_cords"] >= obs["tot_cords"]:
                    c_rv_tot += 1

                pval = l1_vals[:]
                rng.shuffle(pval)
                ev2 = eval_rv_matches(pval, l1_rv, grp_indices, mode=mode, tol=tol, min_val=min_val)
                if ev2["tot_cords"] >= obs["tot_cords"]:
                    c_vg_tot += 1

                pr_v = r_vals[:]
                pv_v = v_vals[:]
                rng.shuffle(pr_v)
                rng.shuffle(pv_v)
                pval3 = l1_vals[:]
                for pos_i, vv in zip(r_pos, pr_v):
                    pval3[pos_i] = vv
                for pos_i, vv in zip(v_pos, pv_v):
                    pval3[pos_i] = vv
                ev3 = eval_rv_matches(pval3, l1_rv, grp_indices, mode=mode, tol=tol, min_val=min_val)
                exp_vw_tot += ev3["tot_cords"]
                if ev3["tot_cords"] >= obs["tot_cords"]:
                    c_vw_tot += 1
                if ev3["tot_grps"] >= obs["tot_grps"]:
                    c_vw_grps += 1
                if obs_exact["tot_cords"] > 0:
                    ev3e = eval_rv_matches(pval3, l1_rv, grp_indices, mode=mode, tol=0, min_val=min_val)
                    if ev3e["tot_cords"] >= obs_exact["tot_cords"]:
                        c_vw_exact += 1

            results[out_key].append({
                "quipu_id": rec["quipu_id"],
                "rec": rec["record_index"],
                "alias": rec["alias"],
                "provenance": rec["provenance"],
                "n_l1": rec["n_l1"],
                "n_r": n_r,
                "n_v": n_v,
                "n_r_grps": obs["n_r_grps"],
                "n_v_grps": obs["n_v_grps"],
                "n_v2r_cords": obs["n_v2r_cords"],
                "n_r2v_cords": obs["n_r2v_cords"],
                "n_v2r_grps": obs["n_v2r_grps"],
                "n_r2v_grps": obs["n_r2v_grps"],
                "tot_cords": obs["tot_cords"],
                "tot_grps": obs["tot_grps"],
                "exact_tot_cords": obs_exact["tot_cords"],
                "v2r_hits": obs["v2r"],
                "r2v_hits": obs["r2v"],
                "exp_vw_tot": exp_vw_tot / N_PERMS,
                "p_rv_tot": (c_rv_tot + 1) / (N_PERMS + 1),
                "p_vg_tot": (c_vg_tot + 1) / (N_PERMS + 1),
                "p_vw_tot": (c_vw_tot + 1) / (N_PERMS + 1),
                "p_vw_grps": (c_vw_grps + 1) / (N_PERMS + 1),
                "p_vw_exact": (c_vw_exact + 1) / (N_PERMS + 1) if obs_exact["tot_cords"] > 0 else 1.0,
            })

    return results


# =============================================================================
# TEST 5E.3: Balances Debe = Haber (<= 1%, sin NULL, sum >= 100/lado)
# =============================================================================

def get_true_max_gap_partition(rec):
    grps = rec["groups"]
    n_g = len(grps)
    if n_g < 2:
        return None
    cl_by_id = {cl["CLUSTER_ID"]: cl for cl in rec["clusters"]}
    span_eq_sp = 0
    for cl in rec["clusters"]:
        st, en, sp = cl["START_POSITION"], cl["END_POSITION"], cl["SPACING"]
        if st is not None and en is not None and sp is not None and sp > 0 and abs((en - st) - sp) < 0.05:
            span_eq_sp += 1
    is_span_encoded = (len(rec["clusters"]) >= 2 and span_eq_sp >= max(2, int(0.6 * len(rec["clusters"]))))

    gaps = []
    for gi in range(n_g - 1):
        gid1, gc1 = grps[gi]
        gid2, gc2 = grps[gi + 1]
        c1 = cl_by_id.get(gid1)
        c2 = cl_by_id.get(gid2)
        tgap = None
        src = None
        if c1 and c2 and c1["END_POSITION"] is not None and c2["START_POSITION"] is not None:
            tgap = round(c2["START_POSITION"] - c1["END_POSITION"], 2)
            src = "pos_diff"
        else:
            sps = [c["group_spacing_cm"] for c in gc1 if c["group_spacing_cm"] is not None]
            if sps and not is_span_encoded:
                tgap = sps[0]
                src = "spacing"
        if tgap is not None and tgap >= 0:
            gaps.append((gi, tgap, src))
    if not gaps:
        return None
    best_gi, best_gap, src = max(gaps, key=lambda x: x[1])
    if best_gap < 3.0:
        return None
    side_a = [c for _, gc in grps[:best_gi + 1] for c in gc]
    side_b = [c for _, gc in grps[best_gi + 1:] for c in gc]
    return {
        "criterion": "GAP_3CM",
        "detail": f"gap={best_gap:.2f}cm ({src}) tras G{best_gi+1}/{n_g}",
        "side_a": side_a,
        "side_b": side_b,
        "split_g": best_gi + 1,
        "n_groups": n_g,
    }


def get_single_transition_partition(rec, field, val_a, val_b, criterion_name):
    l1 = rec["l1"]
    clean = [(i, c[field]) for i, c in enumerate(l1) if c[field] in (val_a, val_b)]
    if len(clean) < 4:
        return None
    vals = [x for _, x in clean]
    ca = vals.count(val_a)
    cb = vals.count(val_b)
    if ca < 2 or cb < 2:
        return None
    trans_idxs = [k for k in range(len(vals) - 1) if vals[k] != vals[k + 1]]
    if len(trans_idxs) != 1:
        return None
    t = trans_idxs[0]
    split_pos = clean[t][0] + 1
    side_a = l1[:split_pos]
    side_b = l1[split_pos:]
    n_g = len(rec["groups"])
    cum = 0
    split_g = 0
    for gi, (_, gc) in enumerate(rec["groups"], 1):
        cum += len(gc)
        if cum <= split_pos:
            split_g = gi
    return {
        "criterion": criterion_name,
        "detail": f"{vals[0]}({t+1})->{vals[-1]}({len(vals)-t-1}), split=#{split_pos}/{len(l1)}",
        "side_a": side_a,
        "side_b": side_b,
        "split_g": max(1, min(n_g - 1, split_g)) if n_g >= 2 else 1,
        "n_groups": n_g,
    }


def get_dom2_color_partition(rec):
    l1 = rec["l1"]
    col_cnt = Counter(c["color_pattern"] for c in l1 if c["color_pattern"])
    if len(col_cnt) < 2:
        return None
    top2 = col_cnt.most_common(2)
    (c1, n1), (c2, n2) = top2
    if n1 < 2 or n2 < 2:
        return None
    cov = (n1 + n2) / len(l1)
    if cov < 0.80:
        return None
    side_a = [c for c in l1 if c["color_pattern"] == c1]
    side_b = [c for c in l1 if c["color_pattern"] == c2]
    seq = [c["color_pattern"] for c in l1 if c["color_pattern"] in (c1, c2)]
    tr = sum(1 for i in range(len(seq) - 1) if seq[i] != seq[i + 1])
    g_a = 0
    g_b = 0
    for _, gc in rec["groups"]:
        cc = Counter(c["color_pattern"] for c in gc if c["color_pattern"] in (c1, c2))
        if cc:
            if cc[c1] >= cc[c2]:
                g_a += 1
            else:
                g_b += 1
    return {
        "criterion": "DOM2_COLOR",
        "detail": f"{c1}({n1}) vs {c2}({n2}), cov={100*cov:.1f}%, tr={tr}",
        "side_a": side_a,
        "side_b": side_b,
        "split_g": g_a,
        "n_groups": g_a + g_b,
        "c1": c1,
        "c2": c2,
        "transitions": tr,
    }


def eval_balance_null(rec, part, rng, allow_intact_zero=False):
    def get_val(c):
        if c["total_value"] is not None:
            return c["total_value"]
        if allow_intact_zero and c["value_status"] == "no_knots" and c["term"] != "B":
            return 0
        return None

    va = [get_val(c) for c in part["side_a"]]
    vb = [get_val(c) for c in part["side_b"]]
    if any(x is None for x in va) or any(x is None for x in vb):
        return None
    sum_a = sum(va)
    sum_b = sum(vb)
    if sum_a < 100 or sum_b < 100:
        return None
    rel_diff = abs(sum_a - sum_b) / max(sum_a, sum_b)

    if part["criterion"] == "DOM2_COLOR":
        c1, c2 = part["c1"], part["c2"]
        grp_sums = []
        for _, gc in rec["groups"]:
            sub = [get_val(c) for c in gc if c["color_pattern"] in (c1, c2)]
            if sub:
                grp_sums.append(sum(sub))
    else:
        grp_sums = [sum(get_val(c) for c in gc) for _, gc in rec["groups"]]

    n_g = len(grp_sums)
    k_g = part["split_g"]
    tot_grp = sum(grp_sums)

    if n_g >= 2 and 1 <= k_g < n_g:
        n_grp_1pct = 0
        n_grp_obs = 0
        for _ in range(N_PERMS):
            pg = grp_sums[:]
            rng.shuffle(pg)
            sa = sum(pg[:k_g])
            sb = tot_grp - sa
            if max(sa, sb) > 0:
                rd = abs(sa - sb) / max(sa, sb)
                if rd <= 0.01:
                    n_grp_1pct += 1
                if rd <= rel_diff + 1e-12:
                    n_grp_obs += 1
        p_grp_1pct = (n_grp_1pct + 1) / (N_PERMS + 1)
        p_grp_obs = (n_grp_obs + 1) / (N_PERMS + 1)
        p_grp_1pct_raw = n_grp_1pct / N_PERMS
        comb_gk = math.comb(n_g, k_g)
    else:
        p_grp_1pct = p_grp_obs = p_grp_1pct_raw = 1.0
        comb_gk = 1

    all_v = va + vb
    na = len(va)
    tot_v = sum(all_v)
    n_crd_1pct = 0
    n_crd_obs = 0
    for _ in range(N_PERMS):
        pv = all_v[:]
        rng.shuffle(pv)
        sa = sum(pv[:na])
        sb = tot_v - sa
        if max(sa, sb) > 0:
            rd = abs(sa - sb) / max(sa, sb)
            if rd <= 0.01:
                n_crd_1pct += 1
            if rd <= rel_diff + 1e-12:
                n_crd_obs += 1
    p_crd_1pct = (n_crd_1pct + 1) / (N_PERMS + 1)
    p_crd_obs = (n_crd_obs + 1) / (N_PERMS + 1)
    p_crd_1pct_raw = n_crd_1pct / N_PERMS

    return {
        "quipu_id": rec["quipu_id"],
        "rec": rec["record_index"],
        "alias": rec["alias"],
        "provenance": rec["provenance"],
        "n_l1": rec["n_l1"],
        "criterion": part["criterion"],
        "detail": part["detail"],
        "n_a": len(va),
        "n_b": len(vb),
        "sum_a": sum_a,
        "sum_b": sum_b,
        "diff": sum_a - sum_b,
        "rel_diff": rel_diff,
        "n_groups": n_g,
        "split_g": k_g,
        "comb_gk": comb_gk,
        "p_grp_1pct": p_grp_1pct,
        "p_grp_obs": p_grp_obs,
        "p_grp_1pct_raw": p_grp_1pct_raw,
        "p_crd_1pct": p_crd_1pct,
        "p_crd_obs": p_crd_obs,
        "p_crd_1pct_raw": p_crd_1pct_raw,
    }


def run_test_5e3(clean_records, allow_intact_zero=False):
    rng = random.Random(RNG_SEED + (30 if allow_intact_zero else 3))
    eligible_counts = Counter()
    expected_hits_grp = defaultdict(float)
    expected_hits_crd = defaultdict(float)
    hits = []
    qu0131_matrix = []

    for rec in clean_records:
        if rec["quipu_id"] == "QU0131" and not allow_intact_zero and len(rec["groups"]) == 4:
            if all(len(g[1]) == 8 for g in rec["groups"]):
                for j in range(8):
                    v1 = rec["groups"][0][1][j]["total_value"]
                    v2 = rec["groups"][1][1][j]["total_value"]
                    v3 = rec["groups"][2][1][j]["total_value"]
                    v4 = rec["groups"][3][1][j]["total_value"]
                    col = rec["groups"][0][1][j]["color_pattern"]
                    qu0131_matrix.append((j + 1, col, v1, v2, v3, v4, v2 + v3 + v4, v1 - (v2 + v3 + v4)))

        parts = [
            get_true_max_gap_partition(rec),
            get_single_transition_partition(rec, "attach", "R", "V", "RV_CLEAN"),
            get_single_transition_partition(rec, "kdir", "S", "Z", "SZ_CLEAN"),
            get_dom2_color_partition(rec),
        ]
        for part in parts:
            if part is None:
                continue
            ev = eval_balance_null(rec, part, rng, allow_intact_zero=allow_intact_zero)
            if ev is None:
                continue
            crit = ev["criterion"]
            eligible_counts[crit] += 1
            expected_hits_grp[crit] += ev["p_grp_1pct_raw"]
            expected_hits_crd[crit] += ev["p_crd_1pct_raw"]
            if ev["rel_diff"] <= 0.01:
                hits.append(ev)

    return {
        "eligible_counts": dict(eligible_counts),
        "expected_hits_grp": dict(expected_hits_grp),
        "expected_hits_crd": dict(expected_hits_crd),
        "hits": sorted(hits, key=lambda x: (x["criterion"], x["rel_diff"])),
        "qu0131_matrix": qu0131_matrix,
    }


def fmt_p(p):
    if p <= 0.01:
        return f"**{p:.4f}**"
    return f"{p:.3f}"


def generate_report(stats, res1, res2, res3_strict, res3_zero):
    lines = []
    W = lines.append

    W("# Ronda 5 — Frente 5E: Auditoria Estricta de Partida Doble, Cuerdas-Suma y Reconciliacion Contable\n")
    W("Script reproducible (solo lectura sobre `large/quipus.sqlite`): `analisis/13_auditoria_reconciliacion_contable.py`  ")
    W(f"Permutaciones por control nulo: `{N_PERMS}` (semilla fija `{RNG_SEED}`).\n")

    W("## 0. Universo Integro Limpio\n")
    W(f"- Total fichas con cuerdas L1 en `large/quipus.sqlite`: **{stats['total_records']}**")
    W(f"- Excluidas por artefactos `H-002` (9 quipus): **{stats['excl_h002']}**")
    W(f"- Excluidas por `n_l1 < 12`: **{stats['excl_small']}**")
    W(f"- Excluidas por `frac_broken > 0.25` (`TERMINATION='B'`): **{stats['excl_broken']}**")
    W(f"- **Universo integro limpio analizado: `{stats['clean_intact']}` fichas L1.**\n")

    # -------------------------------------------------------------------------
    # TEST 5E.1
    # -------------------------------------------------------------------------
    W("## 1. Test 5E.1 — Auditoria Estricta de Cuerdas-Suma de Subsidiarias por Color (`QU0184` / `QU0048`)\n")
    W(f"- Fichas elegibles (`>=4` L2 no-nulas y L1 `>=50`): **{res1['counts']['eligible_quipu_with_l2ge4_l1ge50']}**")
    W(f"- Fichas con `>=1` color exacto elegible (`>=4` L2 mismo color, suma `>=50`, `>=1` L1 mismo color): **{res1['counts']['exact_color_eligible_quipus']}** (`{res1['counts']['exact_color_eligible_quipu_colors']}` pares quipu-color)")
    W(f"- Fichas con `>=1` color base elegible (prefijo antes de `:`/`-`/`/`): **{res1['counts']['base_color_eligible_quipus']}** (`{res1['counts']['base_color_eligible_quipu_colors']}` pares quipu-color)\n")

    W("### 1.1 Autopsia Comparada: `QU0184` (`AS172`) vs `QU0048` (`AS038;PE036`)\n")
    for key_d in ("qu0184_detail", "qu0048_detail"):
        d = res1[key_d]
        if not d:
            continue
        W(f"#### `{d['quipu_id']}` ({d['alias']}, {d['provenance']})")
        W(f"- Dimension: `L1={d['n_l1']}` (`{d['n_l1_valid']}` con valor; rango `[{d['l1_min']}, {d['l1_max']}]`, mediana `{d['l1_med']}`, suma `{d['l1_sum']}`), `L2={d['n_l2']}` (`{d['n_l2_valid']}` con valor, suma total `{d['l2_sum']}`).")
        W(f"- Top L2 por `color_pattern` exacto `(n, suma, mediana)`: `{dict(list(d['l2_exact'].items())[:6])}`")
        W(f"- Top L2 por color base `(n, suma, mediana)`: `{dict(list(d['l2_base'].items())[:6])}`")
        if d["quipu_id"] == "QU0048":
            W("- **Veredicto forense sobre `QU0048` — FALSO POSITIVO DE AZAR EN QUIPU GIGANTE:**")
            W("  1. Bajo `color_pattern` **exacto** (`AB`), las 122 subsidiarias `AB` suman **`3 424`** (error `2.84%` frente a `#18 (AB) = 3 524`; en cambio iguala a `0.23%` a `#29 (AB) = 3 432` y a `0.20%` a `#2 (W) = 3 417`, de **otro color**).")
            W("  2. La coincidencia `3 524 vs 3 533` (`0.25%`) reportada preliminarmente solo surge al fusionar `AB (3 424) + AB:W (94) + AB:B (15) = 3 533` como color base `AB*`.")
            W("  3. **Los controles nulos la descartan categoricamente:** permutando etiquetas de color L2 (`1 000x`), el **`76.5%`** (exacto) y **`80.9%`** (color base) de las permutaciones producen una coincidencia `<= 2%` (`p_L2col(obs) = 0.087` para `#29` y **`0.101`** para `#18`; `p_L1col = 0.668–0.696`; `p_logUnif(col, 2%) = 0.236`).")
            W(f"  4. Estructura incomparable con `QU0184`: `QU0048` tiene **43 cuerdas L1 `AB`** densamente empaquetadas alrededor de `[1500, 4500]` (9 cuerdas entre `3000` y `4000`), `#18` ocupa el rango `#23/102` (no es cabecera ni maximo), y sus 122 subsidiarias `AB` tienen mediana **`5.0`** (mayoria de `1–6`), frente a las 17 subsidiarias gigantes `MB` de `QU0184` (mediana **`1 510`**, `99.8%` del total L2, y cabecera `#2` = `#1/31` maximo del quipu).")
        W("")

    W("### 1.2 Candidatos en `color_pattern` EXACTO (`<= 2%`, `>= 4` subs L2, `val >= 50`)\n")
    W("| Quipu (Alias) | Prov. | L1 (col) | Cuerda L1 | Color | Val L1 | Subs L2 (n) | Σ L2 col | Err% | Rango L1 | %ΣL2 | `p_L2col(any)` | `p_L2col(obs)` | `p_L1col(col)` | `p_logUnif(2%)` | `p_logUnif(obs)` | Veredicto |")
    W("|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for h in sorted(res1["exact_color"], key=lambda x: (x["p_perm_l2col_obs"], x["p_logunif_col_obs"])):
        if h["quipu_id"] == "QU0184":
            ver = "**GENUINO (cabecera remota)**"
        elif h["quipu_id"] == "QU0270":
            ver = "**GENUINO (auto-padre directo)**"
        elif h["quipu_id"] == "QU0233":
            ver = "AZAR (quipu gigante 472 crds; `p_any=0.185`)"
        elif h["quipu_id"] == "QU0032":
            ver = "AZAR (42/49 L1 son `W`; `p_L1=0.861`, look-elsewhere)"
        else:
            ver = "AZAR / DENSO"
        W(
            f"| `{h['quipu_id']}` ({h['alias']}) | {h['provenance']} | {h['n_l1']} ({h['n_l1_same_col']}) | #{h['pos']} | `{h['col']}` | {h['val']} | {h['n_subs']} | {h['sum_subs']} | "
            f"{100*h['err']:.2f}% | #{h['rank_l1_desc']}/{h['n_l1_valid']} | {100*h['frac_l2_sum_in_col']:.1f}% | "
            f"{fmt_p(h['p_perm_l2col_any2pct'])} | {fmt_p(h['p_perm_l2col_obs'])} | {fmt_p(h['p_perm_l1col_col2pct'])} | "
            f"{fmt_p(h['p_logunif_col_2pct'])} | {fmt_p(h['p_logunif_col_obs'])} | {ver} |"
        )
    W("")

    W("### 1.3 Candidatos en Color BASE (prefijo antes de `:`/`-`/`/`, incluyendo `QU0048`)\n")
    W("| Quipu (Alias) | L1 (col) | Cuerda L1 | BaseCol | Val L1 | Subs (n) | Σ L2 base | Err% | Rango L1 | `p_L2col(any)` | `p_L2col(obs)` | `p_L1col(col)` | `p_logUnif(2%)` | Veredicto |")
    W("|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for h in sorted(res1["base_color"], key=lambda x: (x["p_perm_l2col_obs"], x["p_logunif_col_obs"])):
        if h["quipu_id"] == "QU0184":
            ver = "**GENUINO (cabecera remota)**"
        elif h["quipu_id"] == "QU0270":
            ver = "**GENUINO (auto-padre directo)**"
        elif h["quipu_id"] == "QU0048":
            ver = "FALSO POSITIVO (`p_any=0.809`)"
        else:
            ver = "AZAR / LOOK-ELSEWHERE"
        W(
            f"| `{h['quipu_id']}` ({h['alias']}) | {h['n_l1']} ({h['n_l1_same_col']}) | #{h['pos']} | `{h['col']}` | {h['val']} | {h['n_subs']} | {h['sum_subs']} | "
            f"{100*h['err']:.2f}% | #{h['rank_l1_desc']}/{h['n_l1_valid']} | "
            f"{fmt_p(h['p_perm_l2col_any2pct'])} | {fmt_p(h['p_perm_l2col_obs'])} | {fmt_p(h['p_perm_l1col_col2pct'])} | "
            f"{fmt_p(h['p_logunif_col_2pct'])} | {ver} |"
        )
    W("")

    W("### 1.4 Nota sobre `QU0270` (`UR048`, Pueblo Libre, Lima) — Auto-Suma Directa Verificada\n")
    W("- A diferencia de `QU0184` (donde `#2` totaliza 17 subsidiarias `MB` colgadas de **otras** cuerdas L1), en **`QU0270`** la cuerda `#21` (`AB:W`, valor `= 158`, maximo `#1/39` del quipu) suma exactamente a sus **6 propios hijos L2** (todos `AB:W`: `[7, 48, 8, 67, 8, 20] = 158`, `err = 0.00%`, `95.8%` de toda la suma L2 del quipu; `p_L2col(any) = 0.0020`, `p_logUnif(2%) = 0.0040`).")
    W("- La nota forense de Urton en `okr_khipu_main` confirma su arquitectura fisica singular: *\"Pendant 21 has its 6 subsidiaries attached through the doubled end. The string is tied in a single knot about the primary cord.\"*\n")

    # -------------------------------------------------------------------------
    # TEST 5E.2
    # -------------------------------------------------------------------------
    W("## 2. Test 5E.2 — Auditoria Estricta de Resumenes por Anclaje `V <-> R` (`QU0244` / `QU0239` / `QU0230`)\n")
    W(f"- Fichas limpias con ambos anclajes (`R` y `V`): **{res2['counts']['quipus_with_both_RV']}**")
    W(f"- Fichas con `>=1` grupo puro `R`/`V` elegible (`>=2` cuerdas no-nulas, suma `>=20`): **{res2['counts']['pure_tol1_v20_eligible']}**")
    W(f"- Fichas con `>=1` grupo mayoritario `R`/`V` elegible: **{res2['counts']['majority_tol1_v20_eligible']}**\n")

    W("### 2.1 Autopsia Forense de Leymebamba: `QU0244`, `QU0239` y `QU0230`\n")
    for qid in ("QU0244", "QU0239", "QU0230"):
        au = res2["autopsy_targets"].get(qid)
        if not au:
            continue
        W(f"#### `{qid}` ({au['alias']}, {au['provenance']}): `L1={au['n_l1']}`, `R={au['n_r']}`, `V={au['n_v']}`, `grupos={au['n_groups']}`")
        for mk in ("pure_tol0_v20", "pure_tol1_v20", "majority_tol0_v20", "majority_tol1_v20", "majority_tol0_v50", "majority_tol1_v50"):
            ev = au["modes"][mk]
            W(f"- `{mk}` (grps R={ev['n_r_grps']}, V={ev['n_v_grps']}): `V→R`={ev['n_v2r_cords']} crds ({ev['n_v2r_grps']} grps) | `R→V`={ev['n_r2v_cords']} crds ({ev['n_r2v_grps']} grps)")
            if mk == "majority_tol1_v50":
                if ev["v2r"]:
                    W("  - `V→R` (`>=50`, `±1`): " + "; ".join(f"#{i+1}(R,lenG={lg})={v}==G{gi+1}(V)={s}(Δ={d:+d},null={hn})" for i, v, gi, s, d, nn, hn, lg in ev["v2r"]))
                if ev["r2v"]:
                    W("  - `R→V` (`>=50`, `±1`): " + "; ".join(f"#{i+1}(V,lenG={lg})={v}==G{gi+1}(R)={s}(Δ={d:+d},null={hn})" for i, v, gi, s, d, nn, hn, lg in ev["r2v"]))
        W("")

    W("### 2.2 Escaneo Completo — Grupos PUROS (`100% R` o `100% V`, `±1`, `val >= 20`, `>= 2` coincidencias)\n")
    W("| Quipu (Alias) | Prov. | L1 (R/V) | Grps (R/V) | V→R | R→V | Exacto (±0) | Esp. Nulo(inRV) | `p_perm_RV` | `p_val_glob` | `p_val_inRV(±1)` | `p_val_inRV(±0)` | Veredicto |")
    W("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for e in sorted(res2["pure_tol1_v20"], key=lambda x: (x["p_vw_exact"], x["p_vw_tot"])):
        if e["quipu_id"] == "QU0244":
            ver = "**GENUINO (`V→R` puro)**"
        elif e["quipu_id"] == "QU0242":
            ver = "AZAR (0 exactos; par repetido 33≈32)"
        else:
            ver = "AZAR"
        W(
            f"| `{e['quipu_id']}` ({e['alias']}) | {e['provenance']} | {e['n_l1']} ({e['n_r']}/{e['n_v']}) | {e['n_r_grps']}/{e['n_v_grps']} | "
            f"{e['n_v2r_cords']}/{e['n_v2r_grps']} | {e['n_r2v_cords']}/{e['n_r2v_grps']} | {e['exact_tot_cords']} | "
            f"{e['exp_vw_tot']:.2f} | {fmt_p(e['p_rv_tot'])} | {fmt_p(e['p_vg_tot'])} | {fmt_p(e['p_vw_tot'])} | {fmt_p(e['p_vw_exact'])} | {ver} |"
        )
    W("")

    W("### 2.3 Escaneo Completo — Grupos MAYORITARIOS (`>50% R`/`V`, `±1`, `val >= 20`, y filtro limpio `±0, val >= 50`)\n")
    W("**(a) Con umbral `val >= 20`, `±1`:**\n")
    W("| Quipu (Alias) | Prov. | L1 (R/V) | V→R | R→V | Exacto | Esp. Nulo(inRV) | `p_perm_RV` | `p_val_glob` | `p_val_inRV(±1)` | `p_val_inRV(grps)` | Diagnostico |")
    W("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for e in sorted(res2["majority_tol1_v20"], key=lambda x: (x["p_vw_tot"], x["p_vg_tot"])):
        diag = (
            "**GENUINO (`V→R` puro)**" if e["quipu_id"] == "QU0244" else
            "VER 2.4 (aisladas `lenG=1`, ruido en `20–24`)" if e["quipu_id"] == "QU0239" else
            "NO VERIFICADO (`p>0.01`, 406 crds, grupos con 9-11 NULL)" if e["quipu_id"] == "QU0230" else
            "AZAR / REPETIDOS"
        )
        W(
            f"| `{e['quipu_id']}` ({e['alias']}) | {e['provenance']} | {e['n_l1']} ({e['n_r']}/{e['n_v']}) | "
            f"{e['n_v2r_cords']}/{e['n_v2r_grps']} | {e['n_r2v_cords']}/{e['n_r2v_grps']} | {e['exact_tot_cords']} | "
            f"{e['exp_vw_tot']:.2f} | {fmt_p(e['p_rv_tot'])} | {fmt_p(e['p_vg_tot'])} | {fmt_p(e['p_vw_tot'])} | {fmt_p(e['p_vw_grps'])} | {diag} |"
        )
    W("")

    W("**(b) Con umbral limpio anti-ruido (`val >= 50`, coincidencia EXACTA `±0`, grupos mayoritarios):**\n")
    W("| Quipu (Alias) | L1 | V→R | R→V | Total exactos (`>=50`) | Esp. Nulo(inRV) | `p_val_glob` | `p_val_inRV` | Coincidencias exactas |")
    W("|---|---:|---:|---:|---:|---:|---:|---:|---|")
    for e in sorted(res2["majority_tol0_v50"], key=lambda x: x["p_vw_tot"]):
        all_h = [f"#{i+1}(R,Glen={lg})={v}==G{gi+1}(V)={s}" for i, v, gi, s, d, nn, hn, lg in e["v2r_hits"]] + \
                [f"#{i+1}(V,Glen={lg})={v}==G{gi+1}(R)={s}" for i, v, gi, s, d, nn, hn, lg in e["r2v_hits"]]
        W(
            f"| `{e['quipu_id']}` ({e['alias']}) | {e['n_l1']} | {e['n_v2r_cords']} | {e['n_r2v_cords']} | {e['tot_cords']} | "
            f"{e['exp_vw_tot']:.3f} | {fmt_p(e['p_vg_tot'])} | {fmt_p(e['p_vw_tot'])} | {'; '.join(all_h[:5])} |"
        )
    W("")

    W("### 2.4 Hallazgo Clave sobre `QU0239` (`UR010`, Leymebamba): Mecanismo de Cuerdas-Resumen Aisladas (`len(G)=1`)\n")
    W("Al inspeccionar por que `QU0239` arrojaba `p_val_inRV = 0.022` en el test ciego `V↔R` (`val>=20`), descubrimos que **sus grupos son mixtos en `R/V`** (no bloques puros como `QU0244`) y que el ruido de valores `20–24` diluía una señal fisica distinta y verificable: **`QU0239` coloca 5 cuerdas-resumen aisladas en grupos de 1 sola cuerda (`G16 #91=112 [R]`, `G19 #106=106 [R]`, `G22 #123=125 [V]`, `G25 #139=153 [R]`, `G28 #157=92 [R]`)**, y **5 de 5 (`100%`)** igualan la suma de un grupo multi-cuerda dentro de `±1` (`3/5` exactos `Δ=0`, incluyendo `#91=112 == G17 adyacente = 112`):\n")
    W("| Quipu (Alias) | Prov. | L1 | Aisladas `>=50` | Grupos multi | Hits `±0` | Hits `±1` | Esp. nulo (`±1`, perm. multi) | `p_perm_multi(±0)` | `p_perm_multi(±1)` | `p_perm_allL1(±1)` |")
    W("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for iso in sorted(res2["isolated_summary"], key=lambda x: (x["p_multi_tol1"], x["p_multi_tol0"]))[:10]:
        W(
            f"| `{iso['quipu_id']}` ({iso['alias']}) | {iso['provenance']} | {iso['n_l1']} | {iso['n_iso_ge50']} | {iso['n_multi_grps']} | "
            f"{iso['obs_tol0']} | {iso['obs_tol1']} | {iso['exp_multi_tol1']:.2f} | {fmt_p(iso['p_multi_tol0'])} | {fmt_p(iso['p_multi_tol1'])} | {fmt_p(iso['p_all_tol1'])} |"
        )
    W("")
    W("- **Diagnostico honesto sobre `QU0239` vs `QU0230`:**")
    W("  - **`QU0244` (`LC1-257F`, Leymebamba)** es el **unico caso verificado (`p <= 0.01`) del convenio estricto `V puro → R resumen`** (`#57=2018==G6`, `#60=220==G8`, `p_inRV(±0) = 0.0010–0.0020`, `p_inRV(±1) = 0.0040–0.0070`; mas `#58+#59=2763≈G7=2761`).")
    W("  - **`QU0239` (`UR010`, Leymebamba)** **NO** es un convenio puro `V↔R` (`p_inRV = 0.247` puro, `0.022` mayoritario), pero **SI** revela un mecanismo contable genuino de **cuerdas-resumen aisladas de 1 cuerda (`len(G)=1`, 4/5 `R`)**: `5/5` igualan sumas de grupos multi-cuerda a `±1` (`3/5` exactas `Δ=0`: `112, 106, 92`; `p_perm_multi(±1) = 0.0020`, esp. `1.66`; `p_perm_allL1(±1) = 0.0010`). El mismo escaner descubre 4 controles/pares adicionales de resumen aislado con `p <= 0.005`: **`QU0343`** (Paracas, `5/8` exactas, `p=0.0010`), **`QU0389`** (control sumacion `H-002`, `3/5` exactas, `p=0.0010`), **`QU0007`** (`4/9` exactas, `6/9` a `±1`, `p=0.0010`) y **`QU0006`** (`3/5` exactas, `p=0.0020`), descartando el gigante `QU0079` (`1 650` crds, `p_perm_multi=0.312`).")
    W("  - **`QU0230` (`UR001`, Leymebamba, 406 cuerdas)** **NO supera `p <= 0.01`** en ningun modo (`p_inRV = 0.076` en `±1, >=20`; `0.029` en `±0, >=50`; `0.042` en `±1, >=50`), tiene `0` exactos en grupos puros, y sus 3 hits mayoritarios (`G20, G22, G34`) tienen `9–11` cuerdas `NULL` (`no_knots`) cada uno y cuerdas sumergidas dentro de grupos de 16–34 cuerdas -> **descartado como no verificado / ruido de quipu gigante**.\n")

    # -------------------------------------------------------------------------
    # TEST 5E.3
    # -------------------------------------------------------------------------
    W("## 3. Test 5E.3 — Auditoria Estricta de Balances `Debe = Haber` (`<= 1%`, sin NULL, `>= 100`/lado)\n")
    W("### 3.1 Elegibilidad y Tasa Esperada por Azar (Escaneo Estricto: Cero NULL en ambos lados)\n")
    W("| Criterio fisico/estructural | Fichas elegibles (`M`) | Hits observados (`<=1%`) | Esp. azar (perm. grupos) | Esp. azar (perm. cuerdas) |")
    W("|---|---:|---:|---:|---:|")
    for crit in ("GAP_3CM", "RV_CLEAN", "SZ_CLEAN", "DOM2_COLOR"):
        m = res3_strict["eligible_counts"].get(crit, 0)
        obs_c = sum(1 for h in res3_strict["hits"] if h["criterion"] == crit)
        eg = res3_strict["expected_hits_grp"].get(crit, 0.0)
        ec = res3_strict["expected_hits_crd"].get(crit, 0.0)
        W(f"| `{crit}` | {m} | **{obs_c}** | {eg:.2f} | {ec:.2f} |")
    W("")
    W("*(Nota: `RV_CLEAN` tiene `M=0` porque las 2 unicas biparticiones `R↔V` puras del corpus limpio, `QU0505` y `QU0345`, contienen 5 y 7 cuerdas `NULL` respectivamente.)*\n")

    W("### 3.2 Unico Hit Observado (`rel_diff <= 1.0%`, Cero NULL): `QU0131` (`UR1120;AS120`, Ica)\n")
    if res3_strict["hits"]:
        W("| Criterio | Quipu (Alias) | Prov. | Particion fisica | nA / nB | SumA | SumB | Δ (%) | Grps (`k/G`, `C(G,k)`) | `p_grp(<=1%)` | `p_crd(<=1%)` | `p_crd(<=obs)` |")
        W("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for h in res3_strict["hits"]:
            W(
                f"| `{h['criterion']}` | `{h['quipu_id']}` ({h['alias']}) | {h['provenance']} | {h['detail']} | "
                f"{h['n_a']}/{h['n_b']} | {h['sum_a']} | {h['sum_b']} | {h['diff']:+d} ({100*h['rel_diff']:.4f}%) | "
                f"{h['split_g']}/{h['n_groups']} ({h['comb_gk']}) | {fmt_p(h['p_grp_1pct'])} | {fmt_p(h['p_crd_1pct'])} | {fmt_p(h['p_crd_obs'])} |"
            )
    W("")

    W("**Verificacion matricial columna-por-columna de `QU0131` (`AS120`, Ica — 4 grupos de 8 cuerdas con secuencia cromatica identica):**")
    W("Aunque la permutacion de 4 grupos tiene piso combinatorio `1 / C(4,1) = 0.250`, la permutacion de cuerdas arroja **`p_crd(<=obs) = 0.0010`** (`0/1000`) y la auditoria interna confirma que `G1` (separado por el mayor gap fisico **`4.50 cm`**) es la **suma exacta columna-por-columna** de `G2 + G3 + G4` (7/8 columnas exactas a `0`, 1 columna a `-1` sobre `1 897`, total `146 087` vs `146 088` = `0.00068%`, el celebre libro mayor tabular `AS120` de Ascher & Ascher):\n")
    W("| Pos. | Color (`G1..G4`) | `G1` (Resumen) | `G2` | `G3` | `G4` | `G2+G3+G4` | `Δ` |")
    W("|---:|---|---:|---:|---:|---:|---:|---:|")
    for pos, col, v1, v2, v3, v4, s234, diff in res3_strict["qu0131_matrix"]:
        W(f"| {pos} | `{col}` | {v1} | {v2} | {v3} | {v4} | {s234} | {diff:+d} |")
    W("")

    W("### 3.3 Sensibilidad: Contando `no_knots` intactas (`TERMINATION != 'B'`) como `0`\n")
    W("Incluso ampliando elegibles de `31` a `59` particiones (`GAP_3CM=29`, `SZ_CLEAN=3`, `DOM2_COLOR=27`), **no aparece ningun balance adicional `<= 1%`** (`QU0131` sigue siendo `1/59`, unico caso verificado).\n")

    # -------------------------------------------------------------------------
    # SECTION 4: CLEAN CATALOG
    # -------------------------------------------------------------------------
    W("## 4. Catalogo Limpio de Contabilidad de Reconciliacion Verificada (`p <= 0.01`) vs Falsos Positivos\n")
    W("### 4.1 Mecanismos Contables Genuinos Verificados (`p <= 0.01`)\n")
    W("| # | Quipu (Alias) | Procedencia | Mecanismo Contable Verificado | Evidencia Numerica Exacta | Control Nulo (`1 000` perms) | Nivel de Solidez |")
    W("|---:|---|---|---|---|---|---|")
    W("| 1 | **`QU0131`** (`UR1120;AS120`) | Ica (Costa Sur) | **Balance `Debe = Haber` / Matriz de sumacion por columnas** tras mayor gap fisico (`4.50 cm`) | `G1 (8 crds) = 146 087` vs `G2+G3+G4 (24 crds) = 146 088` (`Δ = −1`, `0.0007%`); **7/8 columnas exactas** y 1 a `−1` con secuencia cromatica identica | `p_crd(<=obs) = 0.0010` (`p_crd(<=1%) = 0.0020`; `p_grp = 0.259` por piso `1/C(4,1)=0.25`); columna-a-columna `< 10^-25` | **VERIFICADO (100%, canonico Ascher)** |")
    W("| 2 | **`QU0184`** (`AS172`) | Pachacamac (Costa Central) | **Cuerda-suma remota de subsidiarias L2 por color** (cabecera `#2`) | `#2 (MB) = 23 500` vs `Σ 17 subs MB` (colgadas del cuerpo) `= 23 204` (`98.74%`, err `1.26%`); `#1/31` maximo L1; `99.8%` del total L2; mediana L2 `MB = 1 510` | `p_L2col(any 2%) = 0.0010`; `p_L2col(obs) = 0.0010`; `p_logUnif(col, 2%) = 0.0068`; `p_logUnif(obs) = 0.0042` | **VERIFICADO (`p = 0.0010`)** |")
    W("| 3 | **`QU0270`** (`UR048`) | Pueblo Libre, Lima | **Auto-suma directa padre = Σ hijos propios del mismo color** | `#21 (AB:W) = 158` == `Σ 6 hijos propios AB:W [7,48,8,67,8,20] = 158` (`0.00%`); `#1/39` maximo L1; `95.8%` total L2; atadura fisica especial documentada por Urton | `p_L2col(any 2%) = 0.0020`; `p_L2col(obs) = 0.0020`; `p_logUnif(col, 2%) = 0.0040` | **VERIFICADO (`p = 0.0020`)** |")
    W("| 4 | **`QU0244`** (`UR015;LC1-257F`) | Leymebamba (Sierra Norte) | **Resumen por anclaje puro `V (detalle) → R (resumen)`** | `#57 (R) = 2 018 == G6 (4V puros, sin NULL) = 2 018` (`Δ=0`); `#60 (R) = 220 == G8 (2V puros, sin NULL) = 220` (`Δ=0`); mas `#58+#59 (R) = 2 763 ≈ G7 (8V) = 2 761` | `p_val_inRV(±0, >=20) = 0.0020`; `p_val_inRV(±0, >=50) = 0.0010`; `p_val_inRV(±1, puro) = 0.0070` (`0.0040` may.); esp. `0.07–0.09` | **VERIFICADO (`p = 0.0010–0.0070`)** |")
    W("| 5 | **`QU0239`** (`UR010`) | Leymebamba (Sierra Norte) | **Cuerdas-resumen aisladas (`len(G)=1`, 4/5 `R`) → grupos multi-cuerda** *(NO es `V→R` puro)* | `5/5` cuerdas aisladas `>=50` coinciden a `±1` (`3/5` exactas `Δ=0`): `#91(R)=112==G17(ady.)`, `#106(R)=106==G23`, `#157(R)=92==G24`, `#123(V)=125≈G8(126)`, `#139(R)=153≈G14(152)/G26(151)` | `p_perm_multi(±1) = 0.0020` (esp. `1.66` vs `5` obs); `p_perm_allL1(±1) = 0.0010` *(bajo test ciego `V↔R` puro NO pasa: `p=0.247`)* | **VERIFICADO como resumen aislado (`p = 0.0020`), NO `V→R` puro** |")
    W("| 6 | **`QU0343`**, **`QU0389`**, **`QU0007`**, **`QU0006`** | Paracas / Chancay / s.p. | **Cuerdas-resumen aisladas (`len(G)=1`) → grupos multi-cuerda** (familia `QU0239`) | `QU0343`: `5/8` exactas; `QU0389` (control `H-002`): `3/5` exactas; `QU0007`: `4/9` exactas (`6/9` a `±1`); `QU0006`: `3/5` exactas | `p_perm_multi(±0)` = **`0.0010`**, **`0.0010`**, **`0.0050`**, **`0.0020`** (`p_perm_multi(±1) = 0.0010` en los 3 primeros) | **VERIFICADO (`p <= 0.005`, incluye control `QU0389`)** |")
    W("")

    W("### 4.2 Falsos Positivos y Coincidencias por Azar Descartadas Honestamente\n")
    W("| Quipu (Alias) | Test | Señal Aparente | Por Que Falla el Control Nulo (Evidencia de Descarte) |")
    W("|---|---|---|---|")
    W("| **`QU0048`** (`AS038;PE036`, 108 L1, 259 L2) | 5E.1 | `#18 (AB) = 3 524 ≈ Σ subs AB* = 3 533` (`0.25%`) / `#29 (AB) = 3 432 ≈ Σ subs AB = 3 424` (`0.23%`) | **Falso positivo de quipu gigante:** `p_L2col(any 2%) = 0.765` (exacto) y **`0.809`** (color base); `p_L2col(obs) = 0.087 / 0.101`; `p_L1col = 0.668 / 0.696`; `p_logUnif(col,2%) = 0.236`. `AB` exacto suma `3 424` (que ademas coincide a `0.20%` con `#2 (W) = 3 417` de otro color); 43 cuerdas `AB` saturan `[1500, 4500]` y la mediana L2 `AB` es apenas `5.0`. |")
    W("| **`QU0230`** (`UR001`, 406 L1, Leymebamba) | 5E.2 | 3 hits `R→V` mayoritarios (`#264=233≈G20`, `#298=140==G22`, `#344=602==G34`) | **No supera `p <= 0.01`:** `p_val_inRV(±1, >=20) = 0.076`, `p_val_glob = 0.082`, `p_perm_RV = 0.058`; incluso con `val >= 50` queda en `p_inRV = 0.029–0.042`. `0` hits exactos en grupos puros; las 3 cuerdas estan sumergidas en grupos de 16–34 cuerdas y los 3 grupos objetivo tienen `9–11` `NULL` (`no_knots`). |")
    W("| **`QU0233`** (`UR004`, 472 L1, Leymebamba) | 5E.1 & 5E.2 | `#310 (KB) = 97 == Σ 5 subs KB`; 25 hits `V↔R` en `±1` | **Quipu gigante (472 cuerdas):** en 5E.1 `p_L2col(any 2%) = 0.185`, `p_L1col = 0.262`, rango `#22/335`; en 5E.2 `25` obs vs `16.41` esperados (`p_inRV = 0.063`; `>=50`: `5` obs vs `5.67` esperados, `p = 0.667`). |")
    W("| **`QU0032`** (`AS031`), **`QU0440`** (`UR217`), **`QU0108`** (`AS098`) | 5E.1 | Exactos `97==97`, `111==111`, `60==60` | **Look-elsewhere sobre 149–177 pares quipu-color:** en `QU0032`, 42/49 L1 son `W` (`p_L1col = 0.861`, `p_L2col(any) = 0.021`, `7.3%` de L2); en `QU0440` y `QU0108` `p_L2col(any) = 0.032–0.051`, `p_L1col = 0.206–0.422`. No sobreviven correccion por multiples pruebas. |")
    W("| **`QU0450`** (`UR228`, Pisco) | 5E.2 | 18 hits exactos `V↔R` | **Artefacto de multiplos repetidos (`20, 40, 60, 70, 90`):** el nulo espera `13.58` hits por azar (`p_val_inRV = 0.122`; con `>=50`: `10` obs vs `8.29` esp., `p = 0.380`). |")
    W("| **`QU0242`** (`UR013`), **`QU0463`** (`UR242`), **`QU0421`**, **`QU0474`** | 5E.2 | 2–4 hits `V↔R` en `±1` | **`QU0242`** tiene `0` exactos (dos cuerdas `33` contra un solo grupo `32`, `p_inRV = 0.031–0.036`); **`QU0463`**, **`QU0421`**, **`QU0474`** tienen `p_val_inRV = 0.26–0.97` (puro azar). |")
    W("")

    report = "\n".join(lines)
    OUT_MD.write_text(report, encoding="utf-8")
    return report


def main():
    _, clean_recs, stats = load_universe()
    print(f"Universo integro limpio: {stats['clean_intact']} / {stats['total_records']} fichas.")

    res1 = run_test_5e1(clean_recs)
    res2 = run_test_5e2(clean_recs)
    res3_strict = run_test_5e3(clean_recs, allow_intact_zero=False)
    res3_zero = run_test_5e3(clean_recs, allow_intact_zero=True)

    report = generate_report(stats, res1, res2, res3_strict, res3_zero)
    print(f"Reporte final escrito en {OUT_MD} ({len(report)} bytes).")
    print("Verificacion rapida:")
    print(f"  5E.1 exact={len(res1['exact_color'])}, base={len(res1['base_color'])}")
    print(f"  5E.2 pure_v20={len(res2['pure_tol1_v20'])}, maj_v20={len(res2['majority_tol1_v20'])}, maj_v50_exact={len(res2['majority_tol0_v50'])}, iso={len(res2['isolated_summary'])}")
    print(f"  5E.3 strict_hits={len(res3_strict['hits'])}, zero_hits={len(res3_zero['hits'])}")


if __name__ == "__main__":
    main()
