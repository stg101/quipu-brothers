#!/usr/bin/env python3
"""
Ronda 6 — Arquitectura de 6 Categorias Locales (Top Cords + M=6),
Desglose Padre-Subsidiarias Multicolor (L1 = sum L2), Microestructura de Cuotas
(Acoplamiento Color-Cuota + Cuartetos ABAB) y Evidencia Fisica del Algoritmo Constructivo
(Pre-instalacion de Cuerdas Cero en CORD_LENGTH, Grilla Posicional en START_POS y Canutos).

Lectura estrictamente en modo SOLO LECTURA sobre Open Quipu (large/quipus.sqlite).
No redistribuye el corpus oficial; exporta unicamente resumenes derivados pequenos
en recursos/equipo/hallazgos/H-010..H-012/datos/ y reporte en QUIPU_OUT_DIR.
"""

from __future__ import annotations

import csv
import json
import math
import os
import random
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LRG = REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite"
FALLBACK_LRG = REPO_ROOT.parent / "datos_quipus/fuentes/large.sqlite"
LRG_DB = Path(os.environ.get("QUIPU_LARGE_DB", str(DEFAULT_LRG if DEFAULT_LRG.exists() else FALLBACK_LRG)))

OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", str(REPO_ROOT.parent / "tmp_quipu_analisis" if os.name == "nt" else "/tmp/quipu-analisis")))
OUT_DIR.mkdir(parents=True, exist_ok=True)

H002_ARTIFACTS = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434",
}

RNG_SEED = 27112026
CENTROID_M6 = [0.061, 0.194, 0.105, 0.457, 0.089, 0.095]
HUANUCO_H6 = [360 / 1380, 440 / 1380, 240 / 1380, 180 / 1380, 40 / 1380, 120 / 1380]


def to_pos_float(val) -> float | None:
    if val is None or val == "":
        return None
    try:
        v = float(val)
        return v if v > 0 else None
    except (ValueError, TypeError):
        return None


def connect_ro(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def pearson(a: list[float], b: list[float]) -> float:
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = sum((x - ma) ** 2 for x in a)
    db = sum((y - mb) ** 2 for y in b)
    return num / math.sqrt(da * db) if da > 0 and db > 0 else 0.0


def binom_upper_tail(k: int, n: int, p: float) -> float:
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    lfn = math.lgamma(n + 1)
    total = 0.0
    for x in range(k, n + 1):
        lp = lfn - math.lgamma(x + 1) - math.lgamma(n - x + 1) + x * math.log(p) + (n - x) * math.log(1.0 - p)
        total += math.exp(lp)
    return min(1.0, total)


def load_corpus(con: sqlite3.Connection):
    meta = {}
    for r in con.execute("SELECT quipu_id, alias, museum, provenance, okr_ids FROM quipu"):
        meta[r["quipu_id"]] = dict(r)

    phys = {}
    for tbl, pfx in (("okr_cord", "okr:cord:"), ("as1_as9_cord", "as1_as9:cord:")):
        q = f"SELECT '{pfx}' || CORD_ID AS cid, CORD_ID AS raw_id, TWIST, ATTACHMENT_TYPE, TERMINATION, CORD_LENGTH, CREATED_BY FROM {tbl}"
        for r in con.execute(q):
            phys[r["cid"]] = dict(r)

    kdir = defaultdict(lambda: {"S": 0, "Z": 0})
    for tbl, pfx in (("okr_knot", "okr:cord:"), ("as1_as9_knot", "as1_as9:cord:")):
        q = f"SELECT '{pfx}' || CORD_ID AS cid, DIRECTION, COUNT(*) AS n FROM {tbl} WHERE DIRECTION IN ('S','Z') GROUP BY CORD_ID, DIRECTION"
        for r in con.execute(q):
            kdir[r["cid"]][r["DIRECTION"]] += r["n"]

    fichas = defaultdict(list)
    by_id = {}
    q_cords = """
        SELECT cord_id, quipu_id, record_index, recorded_order, total_value, color_pattern,
               value_status, color_status, okr_level, parent_cord_id, okr_classification,
               okr_group_id, group_spacing_cm
        FROM cord
        ORDER BY quipu_id, record_index, okr_level, recorded_order, cord_id
    """
    for r in con.execute(q_cords):
        c = dict(r)
        p = phys.get(c["cord_id"], {})
        c["term"] = p.get("TERMINATION")
        c["len"] = to_pos_float(p.get("CORD_LENGTH"))
        c["attach"] = p.get("ATTACHMENT_TYPE") if p.get("ATTACHMENT_TYPE") in ("R", "V") else None
        c["twist"] = p.get("TWIST") if p.get("TWIST") in ("S", "Z") else None
        kd = kdir.get(c["cord_id"])
        c["kdir"] = ("S" if kd["S"] > 0 and kd["Z"] == 0 else ("Z" if kd["Z"] > 0 and kd["S"] == 0 else None)) if kd else None
        c["children"] = []
        by_id[c["cord_id"]] = c
        fichas[f"{c['quipu_id']}#{c['record_index']}"].append(c)

    for c in by_id.values():
        pid = c["parent_cord_id"]
        if pid and pid in by_id:
            by_id[pid]["children"].append(c)

    clean_fichas = set()
    for fkey, cords in fichas.items():
        qid = fkey.split("#")[0]
        if qid in H002_ARTIFACTS:
            continue
        l1 = [c for c in cords if c["okr_level"] == 1]
        if len(l1) < 10:
            continue
        n_brk = sum(1 for c in l1 if c["term"] == "B")
        if n_brk / len(l1) <= 0.25:
            clean_fichas.add(fkey)

    return meta, fichas, by_id, clean_fichas


def run_h010_topcords_and_m6(meta, fichas, rng: random.Random):
    # Corpus baseline of group sizes (m >= 2)
    corpus_grp_sizes = Counter()
    for cords in fichas.values():
        pends = [c for c in cords if c["okr_level"] == 1 and c["okr_classification"] not in ("T", "M", "K") and (c["okr_group_id"] or 0) > 0]
        gm = Counter(c["okr_group_id"] for c in pends)
        for sz in gm.values():
            if sz >= 2:
                corpus_grp_sizes[sz] += 1
    total_corpus_grps = sum(corpus_grp_sizes.values())
    m6_corpus_grps = corpus_grp_sizes[6]

    top_fichas = []
    exact_matches = 0
    near_matches = 0
    top_total = 0
    adj_exact = 0
    matched_sizes = Counter()
    rows_csv = []

    for fkey, cords in sorted(fichas.items()):
        tops = [c for c in cords if (c["okr_classification"] == "T" or c["okr_level"] == -1) and (c["total_value"] or 0) > 0]
        if not tops:
            continue
        pends = [c for c in cords if c["okr_level"] == 1 and c["okr_classification"] not in ("T", "M", "K") and (c["okr_group_id"] or 0) > 0]
        gm = defaultdict(list)
        for p in pends:
            gm[p["okr_group_id"]].append(p)
        groups = []
        for gid, arr in gm.items():
            if len(arr) < 2:
                continue
            s = sum(x["total_value"] or 0 for x in arr)
            if s <= 0:
                continue
            ords = [x["recorded_order"] for x in arr if x["recorded_order"] is not None]
            all_avail = all(x["total_value"] is not None or (x["value_status"] == "no_knots" and x["term"] != "B") for x in arr)
            groups.append({
                "gid": gid, "n": len(arr), "sum": s, "cords": arr,
                "min_ord": min(ords) if ords else -999,
                "max_ord": max(ords) if ords else -999,
                "all_avail": all_avail,
                "vec": [x["total_value"] or 0 for x in arr],
            })
        if not groups:
            continue
        top_fichas.append((fkey, tops, groups))

        ex_cnt = 0
        ex_m6 = 0
        nr_cnt = 0
        for t in tops:
            top_total += 1
            tv = t["total_value"]
            g_ex = next((g for g in groups if g["sum"] == tv), None)
            if g_ex:
                exact_matches += 1
                ex_cnt += 1
                matched_sizes[g_ex["n"]] += 1
                if g_ex["n"] == 6:
                    ex_m6 += 1
                if t["recorded_order"] is not None and t["recorded_order"] in (g_ex["min_ord"] - 1, g_ex["max_ord"] + 1):
                    adj_exact += 1
            if any(abs(g["sum"] - tv) <= max(1, 0.01 * tv) for g in groups):
                near_matches += 1
                nr_cnt += 1

        if ex_cnt > 0:
            qid, ridx = fkey.split("#")
            m = meta.get(qid, {})
            okr_list = json.loads(m.get("okr_ids", '["?"]'))
            kh = okr_list[int(ridx) - 1] if int(ridx) - 1 < len(okr_list) else "?"
            m6_comp = [g for g in groups if g["n"] == 6 and g["all_avail"] and g["sum"] > 0]
            r_c = ""
            r_h = ""
            prof_str = ""
            if m6_comp:
                slots = [sum(g["vec"][j] for g in m6_comp) for j in range(6)]
                tot = sum(slots)
                prof = [x / tot for x in slots]
                r_c = f"{pearson(prof, CENTROID_M6):.3f}"
                r_h = f"{pearson(prof, HUANUCO_H6):.3f}"
                prof_str = "-".join(str(round(100 * x)) for x in prof)
            rows_csv.append({
                "quipu_id": qid,
                "kh_id": kh,
                "provenance": m.get("provenance") or "",
                "museum": m.get("museum") or "",
                "n_top_cords": len(tops),
                "n_exact_group_sums": ex_cnt,
                "n_near_1pct_sums": nr_cnt,
                "n_exact_on_m6": ex_m6,
                "m6_complete_groups": len(m6_comp),
                "m6_profile_pct": prof_str,
                "r_centroid_m6": r_c,
                "r_huanuco_h6": r_h,
            })

    # Within-ficha permutation null (2000 perms)
    n_perm = 2000
    ge = 0
    null_sum = 0
    for _ in range(n_perm):
        sim = 0
        for _, tops, groups in top_fichas:
            pool = [c["total_value"] or 0 for g in groups for c in g["cords"]]
            rng.shuffle(pool)
            idx = 0
            sim_sums = set()
            for g in groups:
                sim_sums.add(sum(pool[idx: idx + g["n"]]))
                idx += g["n"]
            for t in tops:
                if t["total_value"] in sim_sums:
                    sim += 1
        null_sum += sim
        if sim >= exact_matches:
            ge += 1

    p_perm = (1 + ge) / (n_perm + 1)
    p_binom_m6 = binom_upper_tail(matched_sizes[6], exact_matches, m6_corpus_grps / total_corpus_grps)

    return {
        "top_cords_evaluated": top_total,
        "fichas_with_top": len(top_fichas),
        "exact_matches": exact_matches,
        "near_matches": near_matches,
        "adj_exact": adj_exact,
        "null_mean_exact": null_sum / n_perm,
        "p_perm_within_ficha": p_perm,
        "matched_sizes": dict(matched_sizes),
        "m6_corpus_pct": 100.0 * m6_corpus_grps / total_corpus_grps,
        "p_binom_m6_enrichment": p_binom_m6,
        "rows_csv": rows_csv,
    }


def run_h011_multicolor_trees_and_quotas(meta, fichas, clean_fichas, rng: random.Random):
    # 1) Parent-child color contrast & L1 == sum(L2) per-quipu test (5000 perms)
    sub_parent_pairs = 0
    sub_diff_col = 0
    l2_with_2plus_l3 = 0
    l2_eq_2plus_l3 = 0

    for fkey, cords in fichas.items():
        qid = fkey.split("#")[0]
        if qid in H002_ARTIFACTS:
            continue
        for c in cords:
            if c["okr_level"] == 1 and c["color_status"] == "complete" and c["color_pattern"]:
                for ch in c["children"]:
                    if ch["color_status"] == "complete" and ch["color_pattern"]:
                        sub_parent_pairs += 1
                        if ch["color_pattern"] != c["color_pattern"]:
                            sub_diff_col += 1
            if c["okr_level"] == 2 and (c["total_value"] or 0) > 0 and len(c["children"]) >= 2:
                if all(c3["total_value"] is not None or (c3["value_status"] == "no_knots" and c3["term"] != "B") for c3 in c["children"]):
                    s3 = sum(c3["total_value"] or 0 for c3 in c["children"])
                    if s3 > 0:
                        l2_with_2plus_l3 += 1
                        if s3 == c["total_value"]:
                            l2_eq_2plus_l3 += 1

    n_perm = 5000
    tree_rows = []
    for fkey, cords in sorted(fichas.items()):
        qid = fkey.split("#")[0]
        if qid in H002_ARTIFACTS:
            continue
        parents = []
        for c1 in cords:
            if c1["okr_level"] != 1 or not (c1["total_value"] and c1["total_value"] > 0) or not c1["children"]:
                continue
            if not all(ch["total_value"] is not None or (ch["value_status"] == "no_knots" and ch["term"] != "B") for ch in c1["children"]):
                continue
            s2 = sum(ch["total_value"] or 0 for ch in c1["children"])
            if s2 <= 0:
                continue
            parents.append((c1, s2))
        if len(parents) < 3:
            continue
        obs_eq = sum(1 for c1, s2 in parents if c1["total_value"] == s2)
        obs_multi = sum(1 for c1, s2 in parents if len(c1["children"]) >= 2 and c1["total_value"] == s2)
        if obs_eq < 2 and obs_multi < 1:
            continue

        all_l1 = [c["total_value"] for c in cords if c["okr_level"] == 1 and (c["total_value"] or 0) > 0]
        p_vals = [c1["total_value"] for c1, _ in parents]
        s2_vals = [s2 for _, s2 in parents]
        ge_p = 0
        ge_l1 = 0
        for _ in range(n_perm):
            sh_s2 = s2_vals[:]
            rng.shuffle(sh_s2)
            if sum(1 for pv, sv in zip(p_vals, sh_s2) if pv == sv) >= obs_eq:
                ge_p += 1
            sh_l1 = rng.sample(all_l1, len(s2_vals))
            if sum(1 for pv, sv in zip(sh_l1, s2_vals) if pv == sv) >= obs_eq:
                ge_l1 += 1
        p_in_p = (1 + ge_p) / (n_perm + 1)
        p_in_l1 = (1 + ge_l1) / (n_perm + 1)
        if p_in_l1 <= 0.01:
            m = meta.get(qid, {})
            ex_list = [
                f"#{c1['recorded_order']}({c1['color_pattern']})={c1['total_value']}==[{'+'.join(str(ch['total_value'] or 0) for ch in c1['children'])}]"
                for c1, s2 in parents if c1["total_value"] == s2
            ]
            tree_rows.append({
                "ficha": fkey,
                "alias": m.get("alias") or "",
                "provenance": m.get("provenance") or "",
                "clean_u1": "si" if fkey in clean_fichas else "no",
                "n_parents_eval": len(parents),
                "n_exact_sum": obs_eq,
                "n_exact_multi_child": obs_multi,
                "pct_exact": round(100.0 * obs_eq / len(parents), 1),
                "p_perm_parents": round(p_in_p, 4),
                "p_perm_all_l1": round(p_in_l1, 4),
                "ejemplos": "; ".join(ex_list[:3]),
            })
    tree_rows.sort(key=lambda r: (r["p_perm_all_l1"], -r["n_exact_multi_child"], -r["n_exact_sum"]))

    # 2) Intra-group color-quota coupling (mixed groups) & ABAB periodic quartets on clean corpus
    mixed_groups = []
    clean_abab = 0
    clean_abab_fichas = set()
    for fkey in sorted(clean_fichas):
        cords = fichas[fkey]
        pends = [c for c in cords if c["okr_level"] == 1 and c["okr_classification"] not in ("T", "M", "K") and (c["okr_group_id"] or 0) > 0]
        gm = defaultdict(list)
        for p in pends:
            gm[p["okr_group_id"]].append(p)
        for g in gm.values():
            for i in range(len(g) - 3):
                v0, v1, v2, v3 = g[i]["total_value"], g[i + 1]["total_value"], g[i + 2]["total_value"], g[i + 3]["total_value"]
                if (v0 or 0) > 0 and (v1 or 0) > 0 and v0 == v2 and v1 == v3 and v0 != v1:
                    clean_abab += 1
                    clean_abab_fichas.add(fkey)
            if len(g) >= 3:
                has_sc = False
                has_dc = False
                for i in range(len(g) - 1):
                    a, b = g[i], g[i + 1]
                    if a["color_status"] == "complete" and b["color_status"] == "complete" and a["color_pattern"] and b["color_pattern"]:
                        if (a["total_value"] or 0) > 0 and (b["total_value"] or 0) > 0:
                            if a["color_pattern"] == b["color_pattern"]:
                                has_sc = True
                            else:
                                has_dc = True
                if has_sc and has_dc:
                    mixed_groups.append(g)

    def eval_mixed(groups, perm=False):
        sc_p = dc_p = sc_eq = dc_eq = 0
        for g in groups:
            vals = [c["total_value"] for c in g]
            if perm:
                pos_idx = [idx for idx, v in enumerate(vals) if v is not None and v > 0]
                pos_vals = [vals[idx] for idx in pos_idx]
                rng.shuffle(pos_vals)
                vals = vals[:]
                for idx, nv in zip(pos_idx, pos_vals):
                    vals[idx] = nv
            for i in range(len(g) - 1):
                a, b = g[i], g[i + 1]
                if a["color_status"] != "complete" or b["color_status"] != "complete" or not a["color_pattern"] or not b["color_pattern"]:
                    continue
                va, vb = vals[i], vals[i + 1]
                if not (va and vb and va > 0 and vb > 0):
                    continue
                if a["color_pattern"] == b["color_pattern"]:
                    sc_p += 1
                    if va == vb:
                        sc_eq += 1
                else:
                    dc_p += 1
                    if va == vb:
                        dc_eq += 1
        return sc_p, dc_p, sc_eq, dc_eq, (sc_eq / sc_p) - (dc_eq / dc_p)

    sc_p, dc_p, sc_eq, dc_eq, obs_diff = eval_mixed(mixed_groups, perm=False)
    ge_mix = 0
    null_mix_sum = 0.0
    n_perm_mix = 2000
    for _ in range(n_perm_mix):
        _, _, _, _, d = eval_mixed(mixed_groups, perm=True)
        null_mix_sum += d
        if d >= obs_diff:
            ge_mix += 1

    return {
        "sub_parent_pairs": sub_parent_pairs,
        "sub_diff_col": sub_diff_col,
        "sub_diff_col_pct": 100.0 * sub_diff_col / sub_parent_pairs,
        "l2_with_2plus_l3": l2_with_2plus_l3,
        "l2_eq_2plus_l3": l2_eq_2plus_l3,
        "tree_rows": tree_rows,
        "clean_mixed_groups": len(mixed_groups),
        "sc_pairs": sc_p,
        "dc_pairs": dc_p,
        "sc_eq_pct": 100.0 * sc_eq / sc_p,
        "dc_eq_pct": 100.0 * dc_eq / dc_p,
        "obs_diff_pts": 100.0 * obs_diff,
        "null_diff_pts": 100.0 * (null_mix_sum / n_perm_mix),
        "p_perm_within_group": (1 + ge_mix) / (n_perm_mix + 1),
        "clean_abab_count": clean_abab,
        "clean_abab_fichas": len(clean_abab_fichas),
    }


def run_h012_constructive_physics(con: sqlite3.Connection, fichas, clean_fichas):
    # 1) Cord length pre-installation test on unbroken cords in clean_fichas
    q_blank = 0
    knotted_shorter = 0
    diffs_kb = []
    q_subs = 0
    subs_longer = 0
    q_corr = 0
    neg_corr = 0

    for fkey in sorted(clean_fichas):
        intact = [
            c for c in fichas[fkey]
            if c["okr_level"] == 1 and c["okr_classification"] != "T"
            and c["len"] is not None and c["term"] and c["term"] not in ("B", "U")
        ]
        if len(intact) < 10:
            continue
        knotted = [c for c in intact if (c["total_value"] or 0) > 0]
        blank = [c for c in intact if c["value_status"] == "no_knots"]
        if len(knotted) >= 3 and len(blank) >= 3:
            q_blank += 1
            mk = sum(c["len"] for c in knotted) / len(knotted)
            mb = sum(c["len"] for c in blank) / len(blank)
            if mk < mb:
                knotted_shorter += 1
            diffs_kb.append(mk - mb)

        w_sub = [c for c in intact if len(c["children"]) > 0]
        wo_sub = [c for c in intact if len(c["children"]) == 0]
        if len(w_sub) >= 3 and len(wo_sub) >= 3:
            q_subs += 1
            if (sum(c["len"] for c in w_sub) / len(w_sub)) > (sum(c["len"] for c in wo_sub) / len(wo_sub)):
                subs_longer += 1

        if len(knotted) >= 10:
            xs = [math.log10(c["total_value"]) for c in knotted]
            ys = [c["len"] for c in knotted]
            r = pearson(xs, ys)
            if r != 0.0:
                q_corr += 1
                if r < 0:
                    neg_corr += 1

    # 2) Single-cluster vertical place-value metric grid (START_POS in cm)
    kc_by_cord = defaultdict(list)
    q_kc = """
        SELECT kc.quipu_id, kc.CORD_ID, kc.START_POS, c.total_value AS cord_val
        FROM okr_knot_cluster kc
        JOIN cord c ON c.cord_id = ('okr:cord:' || kc.CORD_ID)
        WHERE c.okr_level = 1 AND kc.START_POS IS NOT NULL AND kc.START_POS > 0 AND c.total_value > 0
    """
    for r in con.execute(q_kc):
        sp = to_pos_float(r["START_POS"])
        if sp is not None and r["quipu_id"] not in H002_ARTIFACTS and r["cord_val"] < 1000:
            d = dict(r)
            d["START_POS"] = sp
            kc_by_cord[r["CORD_ID"]].append(d)

    single_tiers = defaultdict(lambda: {100: [], 10: [], 1: []})
    for arr in kc_by_cord.values():
        if len(arr) != 1:
            continue
        cv = arr[0]["cord_val"]
        qid = arr[0]["quipu_id"]
        pos = arr[0]["START_POS"]
        if cv % 100 == 0 and 100 <= cv <= 900:
            single_tiers[qid][100].append(pos)
        elif cv % 10 == 0 and 10 <= cv <= 90:
            single_tiers[qid][10].append(pos)
        elif 1 <= cv <= 9:
            single_tiers[qid][1].append(pos)

    q_10_1 = 0
    above_10_1 = 0
    aucs_10_1 = []
    auc95_10_1 = 0
    q_100_10 = 0
    above_100_10 = 0
    aucs_100_10 = []

    for qid, t in single_tiers.items():
        if len(t[10]) >= 3 and len(t[1]) >= 3:
            q_10_1 += 1
            if (sum(t[10]) / len(t[10])) < (sum(t[1]) / len(t[1])):
                above_10_1 += 1
            wins = sum(1.0 if x < y else (0.5 if x == y else 0.0) for x in t[10] for y in t[1])
            auc = wins / (len(t[10]) * len(t[1]))
            aucs_10_1.append(auc)
            if auc >= 0.95:
                auc95_10_1 += 1
        if len(t[100]) >= 2 and len(t[10]) >= 3:
            q_100_10 += 1
            if (sum(t[100]) / len(t[100])) < (sum(t[10]) / len(t[10])):
                above_100_10 += 1
            wins = sum(1.0 if x < y else (0.5 if x == y else 0.0) for x in t[100] for y in t[10])
            aucs_100_10.append(wins / (len(t[100]) * len(t[10])))

    # 3) QU0368 canutos summary
    canuto_368 = con.execute(
        "SELECT COUNT(*) AS n_cto, SUM(NUM_CORDS) AS sum_cords, MIN(NUM_CORDS) AS min_c, MAX(NUM_CORDS) AS max_c, ROUND(AVG(CANUTO_LENGTH),2) AS avg_len FROM okr_canuto WHERE quipu_id='QU0368'"
    ).fetchone()

    phys_csv = [
        {
            "prueba": "Pre-instalacion cuerdas cero (CORD_LENGTH anudadas < sin_nudos intactas)",
            "quipus_evaluados": q_blank,
            "quipus_positivos": knotted_shorter,
            "porcentaje": f"{100.0 * knotted_shorter / q_blank:.1f}%",
            "magnitud_efecto": f"{sum(diffs_kb) / len(diffs_kb):.2f} cm",
            "p_valor_binomial": f"{binom_upper_tail(knotted_shorter, q_blank, 0.5):.3e}",
        },
        {
            "prueba": "Acortamiento progresivo por magnitud (r(log10(valor), CORD_LENGTH) < 0)",
            "quipus_evaluados": q_corr,
            "quipus_positivos": neg_corr,
            "porcentaje": f"{100.0 * neg_corr / q_corr:.1f}%",
            "magnitud_efecto": "tendencia negativa intra-quipu",
            "p_valor_binomial": f"{binom_upper_tail(neg_corr, q_corr, 0.5):.3e}",
        },
        {
            "prueba": "Control: longitud en padres con subsidiarias vs sin subsidiarias",
            "quipus_evaluados": q_subs,
            "quipus_positivos": subs_longer,
            "porcentaje": f"{100.0 * subs_longer / q_subs:.1f}%",
            "magnitud_efecto": "sin pre-alargamiento por subsidiarias",
            "p_valor_binomial": f"{binom_upper_tail(subs_longer, q_subs, 0.5):.4f}",
        },
        {
            "prueba": "Grilla posicional en cluster unico: Decenas (10..90) arriba de Unidades (1..9)",
            "quipus_evaluados": q_10_1,
            "quipus_positivos": above_10_1,
            "porcentaje": f"{100.0 * above_10_1 / q_10_1:.1f}%",
            "magnitud_efecto": f"mean AUC = {sum(aucs_10_1)/len(aucs_10_1):.4f} ({auc95_10_1} con AUC>=0.95)",
            "p_valor_binomial": f"{binom_upper_tail(above_10_1, q_10_1, 0.5):.3e}",
        },
        {
            "prueba": "Grilla posicional en cluster unico: Centenas (100..900) arriba de Decenas (10..90)",
            "quipus_evaluados": q_100_10,
            "quipus_positivos": above_100_10,
            "porcentaje": f"{100.0 * above_100_10 / q_100_10:.1f}%",
            "magnitud_efecto": f"mean AUC = {sum(aucs_100_10)/len(aucs_100_10):.4f}",
            "p_valor_binomial": f"{binom_upper_tail(above_100_10, q_100_10, 0.5):.3e}",
        },
        {
            "prueba": "Empaquetado fisico con canutos tricolores en QU0368 (Valle de Pisco)",
            "quipus_evaluados": 1,
            "quipus_positivos": 1,
            "porcentaje": "100.0%",
            "magnitud_efecto": f"{canuto_368['n_cto']} canutos x {canuto_368['min_c']}..{canuto_368['max_c']} cuerdas = {canuto_368['sum_cords']} cuerdas ({canuto_368['avg_len']} cm)",
            "p_valor_binomial": "descriptivo_exacto",
        },
    ]
    return phys_csv


def write_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    if not LRG_DB.exists():
        raise FileNotFoundError(f"No se encontro large.sqlite en {LRG_DB}")
    rng = random.Random(RNG_SEED)
    con = connect_ro(LRG_DB)
    meta, fichas, _, clean_fichas = load_corpus(con)

    h10 = run_h010_topcords_and_m6(meta, fichas, rng)
    h11 = run_h011_multicolor_trees_and_quotas(meta, fichas, clean_fichas, rng)
    h12_csv = run_h012_constructive_physics(con, fichas, clean_fichas)

    hallazgos_dir = REPO_ROOT / "recursos/equipo/hallazgos"
    write_csv(
        hallazgos_dir / "H-010-arquitectura-6-categorias-y-top-cords/datos/top_cords_y_sextetos_m6.csv",
        h10["rows_csv"],
    )
    write_csv(
        hallazgos_dir / "H-011-arboles-multicolores-l2-y-microestructura-cuotas/datos/arboles_l1_suma_l2_multicolor.csv",
        h11["tree_rows"],
    )
    write_csv(
        hallazgos_dir / "H-012-algoritmo-constructivo-longitud-grilla-y-canutos/datos/evidencia_constructiva_large.csv",
        h12_csv,
    )

    summary = {
        "clean_fichas_count": len(clean_fichas),
        "H010": {k: v for k, v in h10.items() if k != "rows_csv"},
        "H011": {k: v for k, v in h11.items() if k != "tree_rows"},
        "H011_top_trees": h11["tree_rows"][:6],
        "H012": h12_csv,
    }
    out_json = OUT_DIR / "14_ronda6_resumen.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
