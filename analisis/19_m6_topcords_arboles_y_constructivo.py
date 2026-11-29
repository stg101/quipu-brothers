#!/usr/bin/env python3
"""
Script 19 — Consolidación y re-validación estricta (H-013, H-014, H-015):
  - H-013: Plantilla panregional M = 6 (control anti-museo 1 por museo + subsidiarias en ranuras 2–4)
           y Top Cords (T / L<0) sumadoras estrictamente adyacentes en universo limpio U1.
  - H-014: Árboles multicolores Padre L1 = sum Hijas L2 con corrección Bonferroni sobre las 186 fichas
           evaluables (20 000 permutaciones en top candidatos), acoplamiento Color–Cuota anti-Simpson
           (pareado intra-grupo y por quipu) y permutación real de cuartetos ABAB (todos y >= 10).
  - H-015: Evidencia física constructiva en Large sin circularidad:
           (a) acortamiento físico CORD_LENGTH frente a no_knots de borde e interiores, n_clusters y 1-clúster;
           (b) grilla métrica horizontal START_POS estrictamente NO circular (solo nudos S 10..90 vs L/E 1..9);
           (c) inventario completo de canutos (okr_canuto, destacando QU0368 24 x 4).

Modo estrictamente SOLO LECTURA sobre Open Quipu (recursos/oficiales/data/large/quipus.sqlite).
No redistribuye el corpus oficial; exporta únicamente tablas derivadas pequeñas en
recursos/equipo/hallazgos/H-013..H-015/datos/ y reporte JSON en QUIPU_OUT_DIR.
"""

from __future__ import annotations

import csv
import json
import math
import os
import random
import sqlite3
import statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LRG_DB = Path(os.environ.get("QUIPU_LARGE_DB", str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite")))
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)

H002_ARTIFACTS = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434",
}

RNG_SEED = 2026112819
CENTROID_M6 = [0.061, 0.194, 0.105, 0.457, 0.089, 0.095]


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
    if n < 2:
        return 0.0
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
        lp = (
            lfn
            - math.lgamma(x + 1)
            - math.lgamma(n - x + 1)
            + x * math.log(p)
            + (n - x) * math.log(1.0 - p)
        )
        total += math.exp(lp)
    return min(1.0, total)


def write_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def load_corpus(con: sqlite3.Connection):
    meta = {
        r["quipu_id"]: dict(r)
        for r in con.execute("SELECT quipu_id, alias, museum, provenance, okr_ids FROM quipu")
    }

    phys = {}
    for tbl, pfx in (("okr_cord", "okr:cord:"), ("as1_as9_cord", "as1_as9:cord:")):
        q = (
            f"SELECT '{pfx}' || CORD_ID AS cid, TERMINATION, CORD_LENGTH, ATTACHMENT_TYPE, TWIST "
            f"FROM {tbl}"
        )
        for r in con.execute(q):
            phys[r["cid"]] = dict(r)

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
        c["children"] = []
        by_id[c["cord_id"]] = c
        fichas[f"{c['quipu_id']}#{c['record_index']}"].append(c)

    for c in by_id.values():
        pid = c["parent_cord_id"]
        if pid and pid in by_id:
            by_id[pid]["children"].append(c)

    clean_fichas = set()
    frac_broken = {}
    for fkey, cords in fichas.items():
        qid = fkey.split("#")[0]
        l1 = [c for c in cords if c["okr_level"] == 1]
        fb = sum(1 for c in l1 if c["term"] == "B") / len(l1) if l1 else 1.0
        frac_broken[fkey] = fb
        if qid not in H002_ARTIFACTS and len(l1) >= 10 and fb <= 0.25:
            clean_fichas.add(fkey)

    return meta, fichas, by_id, clean_fichas, frac_broken


def run_h013_m6_and_topcords(meta, fichas, clean_fichas, frac_broken, rng: random.Random):
    # --- Parte A: Plantilla panregional M = 6 en fichas limpias U1 (control anti-museo + subsidiarias) ---
    m6_clean = []
    for fkey in sorted(clean_fichas):
        pends = [
            c for c in fichas[fkey]
            if c["okr_level"] == 1
            and c["okr_classification"] not in ("T", "M", "K")
            and (c["okr_group_id"] or 0) > 0
        ]
        gm = defaultdict(list)
        for p in pends:
            gm[p["okr_group_id"]].append(p)
        grps6 = [
            arr for arr in gm.values()
            if len(arr) == 6
            and all(x["total_value"] is not None for x in arr)
            and sum(x["total_value"] for x in arr) > 0
        ]
        if len(grps6) >= 3:
            slots = [sum(g[j]["total_value"] for g in grps6) for j in range(6)]
            tot = sum(slots)
            prof = [x / tot for x in slots]
            sub_slots = [sum(1 for g in grps6 if len(g[j]["children"]) > 0) for j in range(6)]
            qid = fkey.split("#")[0]
            m = meta.get(qid, {})
            m6_clean.append({
                "ficha": fkey,
                "quipu_id": qid,
                "museum": m.get("museum") or "SIN_MUSEO",
                "provenance": m.get("provenance") or "",
                "k_m6": len(grps6),
                "prof": prof,
                "r_centroid": pearson(prof, CENTROID_M6),
                "sub_slots": sub_slots,
            })

    def perm_cross_r(profs: list[list[float]], n_perm: int = 2000):
        n = len(profs)
        def mean_r(ps):
            rs = [pearson(ps[i], ps[j]) for i in range(n) for j in range(i + 1, n)]
            return sum(rs) / len(rs) if rs else 0.0
        obs = mean_r(profs)
        ge = 0
        nulls = []
        for _ in range(n_perm):
            sh = [rng.sample(p, len(p)) for p in profs]
            mr = mean_r(sh)
            nulls.append(mr)
            if mr >= obs:
                ge += 1
        return obs, statistics.mean(nulls), (1 + ge) / (n_perm + 1)

    obs_r_all, nul_r_all, p_r_all = perm_cross_r([x["prof"] for x in m6_clean], 2000)

    by_mus = defaultdict(list)
    for x in m6_clean:
        by_mus[x["museum"]].append(x)
    one_per_mus = [max(v, key=lambda z: z["k_m6"])["prof"] for v in by_mus.values()]
    obs_r_mus, nul_r_mus, p_r_mus = perm_cross_r(one_per_mus, 2000)

    cluster_m6 = [x for x in m6_clean if x["r_centroid"] >= 0.75]
    tot_subs_slot = [sum(x["sub_slots"][j] for x in cluster_m6) for j in range(6)]
    q_with_subs = [x for x in cluster_m6 if sum(x["sub_slots"]) > 0]
    q_234_dom = sum(
        1 for x in q_with_subs
        if (x["sub_slots"][1] + x["sub_slots"][2] + x["sub_slots"][3]) / sum(x["sub_slots"]) > 0.5
    )

    # --- Parte B: Top Cords (T / L<0) estrictamente ADYACENTES en fichas limpias U1 ---
    corpus_grp_sizes_u1 = Counter()
    for fkey in clean_fichas:
        pends = [
            c for c in fichas[fkey]
            if c["okr_level"] == 1
            and c["okr_classification"] not in ("T", "M", "K")
            and (c["okr_group_id"] or 0) > 0
        ]
        for sz in Counter(c["okr_group_id"] for c in pends).values():
            if sz >= 2:
                corpus_grp_sizes_u1[sz] += 1

    tc_u1_data = []
    tc_u1_grp_sizes = Counter()
    obs_adj_u1 = 0
    obs_adj_u1_m6 = 0
    tot_adj_tops_u1 = 0
    matched_sizes_u1 = Counter()
    rows_csv = []

    for fkey in sorted(fichas.keys()):
        cords = fichas[fkey]
        tops = [
            c for c in cords
            if (c["okr_classification"] == "T" or (c["okr_level"] or 0) < 0)
            and (c["total_value"] or 0) > 0
        ]
        if not tops:
            continue
        pends = [
            c for c in cords
            if c["okr_level"] == 1
            and c["okr_classification"] not in ("T", "M", "K")
            and (c["okr_group_id"] or 0) > 0
        ]
        gm = defaultdict(list)
        for p in pends:
            gm[p["okr_group_id"]].append(p)
        grps = []
        for gid, arr in gm.items():
            if len(arr) < 2:
                continue
            ords = [x["recorded_order"] for x in arr if x["recorded_order"] is not None]
            if not ords:
                continue
            grps.append({
                "gid": gid,
                "n": len(arr),
                "vals": [x["total_value"] or 0 for x in arr],
                "sum": sum(x["total_value"] or 0 for x in arr),
                "min_o": min(ords),
                "max_o": max(ords),
                "all_avail": all(x["total_value"] is not None for x in arr),
            })
        if not grps:
            continue

        is_u1 = fkey in clean_fichas
        pairs = []
        ex_adj = 0
        ex_adj_m6 = 0
        for t in tops:
            if t["recorded_order"] is None:
                continue
            adj_gs = [i for i, g in enumerate(grps) if t["recorded_order"] in (g["min_o"] - 1, g["max_o"] + 1)]
            if not adj_gs:
                continue
            pairs.append((t["total_value"], adj_gs))
            for gi in adj_gs:
                if grps[gi]["sum"] == t["total_value"]:
                    ex_adj += 1
                    if grps[gi]["n"] == 6:
                        ex_adj_m6 += 1
                    if is_u1:
                        obs_adj_u1 += 1
                        matched_sizes_u1[grps[gi]["n"]] += 1
                        if grps[gi]["n"] == 6:
                            obs_adj_u1_m6 += 1
                    break

        if is_u1 and pairs:
            tot_adj_tops_u1 += len(pairs)
            tc_u1_data.append((fkey, pairs, grps))
            for g in grps:
                tc_u1_grp_sizes[g["n"]] += 1

        if ex_adj > 0:
            qid, ridx = fkey.split("#")
            m = meta.get(qid, {})
            okr_list = json.loads(m.get("okr_ids", '["?"]'))
            kh = okr_list[int(ridx) - 1] if int(ridx) - 1 < len(okr_list) else "?"
            m6_comp = [g for g in grps if g["n"] == 6 and g["all_avail"] and g["sum"] > 0]
            r_c = ""
            if m6_comp:
                slots = [sum(g["vals"][j] for g in m6_comp) for j in range(6)]
                tot = sum(slots)
                r_c = f"{pearson([x / tot for x in slots], CENTROID_M6):.3f}"
            rows_csv.append({
                "quipu_id": qid,
                "kh_id": kh,
                "clean_u1": "si" if is_u1 else "no",
                "frac_broken": f"{frac_broken[fkey]:.2f}",
                "provenance": m.get("provenance") or "",
                "museum": m.get("museum") or "",
                "n_top_adyacentes": len(pairs),
                "n_exact_adyacentes": ex_adj,
                "n_exact_ady_m6": ex_adj_m6,
                "m6_grupos_completos": len(m6_comp),
                "r_centroide_m6": r_c,
            })

    rows_csv.sort(key=lambda r: (r["clean_u1"] != "si", -r["n_exact_ady_m6"], -r["n_exact_adyacentes"], r["quipu_id"]))

    n_perm_tc = 2000
    ge_tc = 0
    null_tc = []
    for _ in range(n_perm_tc):
        s = 0
        for _, pairs, grps in tc_u1_data:
            pool = [v for g in grps for v in g["vals"]]
            rng.shuffle(pool)
            gsums = []
            idx = 0
            for g in grps:
                gsums.append(sum(pool[idx: idx + g["n"]]))
                idx += g["n"]
            for tv, adj_gs in pairs:
                if any(gsums[gi] == tv for gi in adj_gs):
                    s += 1
        null_tc.append(s)
        if s >= obs_adj_u1:
            ge_tc += 1

    base_m6_u1 = corpus_grp_sizes_u1[6] / sum(corpus_grp_sizes_u1.values())
    base_m6_tc_u1 = tc_u1_grp_sizes[6] / sum(tc_u1_grp_sizes.values())
    p_binom_corpus = binom_upper_tail(obs_adj_u1_m6, obs_adj_u1, base_m6_u1)
    p_binom_tc = binom_upper_tail(obs_adj_u1_m6, obs_adj_u1, base_m6_tc_u1)

    return {
        "m6_clean_n": len(m6_clean),
        "m6_obs_mean_r": round(obs_r_all, 4),
        "m6_null_mean_r": round(nul_r_all, 4),
        "m6_p_perm": round(p_r_all, 4),
        "m6_one_per_museum_n": len(one_per_mus),
        "m6_one_per_museum_obs_r": round(obs_r_mus, 4),
        "m6_one_per_museum_p": round(p_r_mus, 4),
        "m6_cluster_r075_n": len(cluster_m6),
        "m6_cluster_subs_by_slot": tot_subs_slot,
        "m6_cluster_quipus_slots234_gt50": f"{q_234_dom}/{len(q_with_subs)}",
        "tc_u1_fichas": len(tc_u1_data),
        "tc_u1_adjacent_evaluated": tot_adj_tops_u1,
        "tc_u1_adjacent_exact": obs_adj_u1,
        "tc_u1_adjacent_null_mean": round(statistics.mean(null_tc), 2),
        "tc_u1_adjacent_p_perm": round((1 + ge_tc) / (n_perm_tc + 1), 4),
        "tc_u1_matched_sizes": dict(matched_sizes_u1),
        "tc_u1_m6_share_pct": round(100.0 * obs_adj_u1_m6 / obs_adj_u1, 1),
        "tc_u1_m6_base_u1_pct": round(100.0 * base_m6_u1, 2),
        "tc_u1_m6_base_within_tc_pct": round(100.0 * base_m6_tc_u1, 2),
        "tc_u1_p_binom_vs_u1": p_binom_corpus,
        "tc_u1_p_binom_vs_tc_fichas": p_binom_tc,
        "rows_csv": rows_csv,
    }


def run_h014_trees_color_quota_abab(meta, fichas, clean_fichas, rng: random.Random):
    # 1) Giro de color padre->hija y techo L2->L3
    sub_parent_pairs = 0
    sub_diff_col = 0
    l2_2plus_l3 = 0
    l2_eq_l3 = 0
    for fkey, cords in fichas.items():
        if fkey.split("#")[0] in H002_ARTIFACTS:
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
                        l2_2plus_l3 += 1
                        if s3 == c["total_value"]:
                            l2_eq_l3 += 1

    # 2) Barrido completo sobre TODAS las fichas U1 elegibles (n_parents >= 3) + Bonferroni exacto (20 000 perms en top)
    eligible = []
    for fkey in sorted(clean_fichas):
        cords = fichas[fkey]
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
        if len(parents) >= 3:
            eligible.append((fkey, cords, parents))

    n_tested = len(eligible)
    screened = []
    for fkey, cords, parents in eligible:
        obs_eq = sum(1 for c1, s2 in parents if c1["total_value"] == s2)
        obs_multi = sum(1 for c1, s2 in parents if len(c1["children"]) >= 2 and c1["total_value"] == s2)
        if obs_eq == 0:
            continue
        pv = [c1["total_value"] for c1, _ in parents]
        sv = [s2 for _, s2 in parents]
        n_screen = 2000
        ge = 0
        for _ in range(n_screen):
            sh = sv[:]
            rng.shuffle(sh)
            if sum(1 for a, b in zip(pv, sh) if a == b) >= obs_eq:
                ge += 1
        p_screen = (1 + ge) / (n_screen + 1)
        if p_screen <= 0.02:
            screened.append((fkey, cords, parents, obs_eq, obs_multi, p_screen))

    tree_rows = []
    n_high = 20000
    for fkey, cords, parents, obs_eq, obs_multi, _ in screened:
        pv = [c1["total_value"] for c1, _ in parents]
        sv = [s2 for _, s2 in parents]
        all_l1 = [c["total_value"] for c in cords if c["okr_level"] == 1 and (c["total_value"] or 0) > 0]
        ge_p = ge_l1 = 0
        for _ in range(n_high):
            sh = sv[:]
            rng.shuffle(sh)
            if sum(1 for a, b in zip(pv, sh) if a == b) >= obs_eq:
                ge_p += 1
            sh1 = rng.sample(all_l1, len(sv))
            if sum(1 for a, b in zip(sh1, sv) if a == b) >= obs_eq:
                ge_l1 += 1
        p_p = (1 + ge_p) / (n_high + 1)
        p_l1 = (1 + ge_l1) / (n_high + 1)
        bonf_p = min(1.0, p_p * n_tested)

        mp = [(c1["total_value"], s2) for c1, s2 in parents if len(c1["children"]) >= 2]
        if mp and obs_multi > 0:
            mpv = [a for a, _ in mp]
            msv = [b for _, b in mp]
            ge_m = 0
            for _ in range(n_high):
                sh = msv[:]
                rng.shuffle(sh)
                if sum(1 for a, b in zip(mpv, sh) if a == b) >= obs_multi:
                    ge_m += 1
            p_multi = (1 + ge_m) / (n_high + 1)
            bonf_multi = min(1.0, p_multi * n_tested)
        else:
            p_multi = 1.0
            bonf_multi = 1.0

        qid = fkey.split("#")[0]
        m = meta.get(qid, {})
        ex_list = [
            f"#{c1['recorded_order']}({c1['color_pattern']})={c1['total_value']}==[{'+'.join(str(ch['total_value'] or 0) for ch in c1['children'])}]"
            for c1, s2 in parents if c1["total_value"] == s2
        ]
        tipo = "arbol_multihija" if (obs_multi >= 3 and bonf_multi <= 0.05) else (
            "espejo_1a1" if bonf_p <= 0.05 else "nominal_no_bonferroni"
        )
        tree_rows.append({
            "ficha": fkey,
            "alias": m.get("alias") or "",
            "provenance": m.get("provenance") or "",
            "n_parents_eval": len(parents),
            "n_exact_sum": obs_eq,
            "n_multi_parents": len(mp),
            "n_exact_multi_child": obs_multi,
            "p_perm_parents_20k": f"{p_p:.5f}",
            "bonf_186_parents": f"{bonf_p:.4f}",
            "p_perm_all_l1_20k": f"{p_l1:.5f}",
            "p_multi_perm_20k": f"{p_multi:.5f}",
            "bonf_186_multi": f"{bonf_multi:.4f}",
            "clasificacion": tipo,
            "ejemplos": "; ".join(ex_list[:3]),
        })
    tree_rows.sort(key=lambda r: (float(r["bonf_186_parents"]), -r["n_exact_multi_child"], -r["n_exact_sum"]))

    # 3) Acoplamiento Color-Cuota anti-Simpson (diferencia pareada intra-grupo y media por quipu)
    grp_diffs = []
    by_q_diffs = defaultdict(list)
    for fkey in sorted(clean_fichas):
        pends = [
            c for c in fichas[fkey]
            if c["okr_level"] == 1
            and c["okr_classification"] not in ("T", "M", "K")
            and (c["okr_group_id"] or 0) > 0
        ]
        gm = defaultdict(list)
        for p in pends:
            gm[p["okr_group_id"]].append(p)
        for g in gm.values():
            sc_p = dc_p = sc_eq = dc_eq = 0
            for i in range(len(g) - 1):
                a, b = g[i], g[i + 1]
                if a["color_status"] == "complete" and b["color_status"] == "complete" and a["color_pattern"] and b["color_pattern"]:
                    if (a["total_value"] or 0) > 0 and (b["total_value"] or 0) > 0:
                        if a["color_pattern"] == b["color_pattern"]:
                            sc_p += 1
                            if a["total_value"] == b["total_value"]:
                                sc_eq += 1
                        else:
                            dc_p += 1
                            if a["total_value"] == b["total_value"]:
                                dc_eq += 1
            if sc_p > 0 and dc_p > 0:
                d = (sc_eq / sc_p) - (dc_eq / dc_p)
                grp_diffs.append(d)
                by_q_diffs[fkey].append(d)

    pos_g = sum(1 for d in grp_diffs if d > 0)
    neg_g = sum(1 for d in grp_diffs if d < 0)
    q_means = [statistics.mean(ds) for ds in by_q_diffs.values()]
    pos_q = sum(1 for v in q_means if v > 0)
    neg_q = sum(1 for v in q_means if v < 0)

    # 4) Prueba permutacional REAL intra-grupo para cuartetos periódicos ABAB (1 000 perms)
    def run_abab(min_max_val: int, n_perm: int = 1000):
        grps_v = []
        obs = 0
        obs_q = set()
        for fkey in sorted(clean_fichas):
            pends = [
                c for c in fichas[fkey]
                if c["okr_level"] == 1
                and c["okr_classification"] not in ("T", "M", "K")
                and (c["okr_group_id"] or 0) > 0
            ]
            gm = defaultdict(list)
            for p in pends:
                gm[p["okr_group_id"]].append(p)
            for g in gm.values():
                if len(g) < 4:
                    continue
                vals = [c["total_value"] for c in g]
                grps_v.append(vals)
                for i in range(len(vals) - 3):
                    v0, v1, v2, v3 = vals[i], vals[i + 1], vals[i + 2], vals[i + 3]
                    if v0 and v1 and v0 > 0 and v1 > 0 and v0 == v2 and v1 == v3 and v0 != v1 and max(v0, v1) >= min_max_val:
                        obs += 1
                        obs_q.add(fkey)
        nulls = []
        ge = 0
        for _ in range(n_perm):
            cnt = 0
            for vals in grps_v:
                pos_i = [i for i, v in enumerate(vals) if v is not None and v > 0]
                pv = [vals[i] for i in pos_i]
                rng.shuffle(pv)
                nv = vals[:]
                for i, v in zip(pos_i, pv):
                    nv[i] = v
                for i in range(len(nv) - 3):
                    v0, v1, v2, v3 = nv[i], nv[i + 1], nv[i + 2], nv[i + 3]
                    if v0 and v1 and v0 > 0 and v1 > 0 and v0 == v2 and v1 == v3 and v0 != v1 and max(v0, v1) >= min_max_val:
                        cnt += 1
            nulls.append(cnt)
            if cnt >= obs:
                ge += 1
        return {"obs": obs, "fichas": len(obs_q), "null_mean": round(statistics.mean(nulls), 1), "p_perm": round((1 + ge) / (n_perm + 1), 4)}

    abab_all = run_abab(1, 1000)
    abab_ge10 = run_abab(10, 1000)

    return {
        "sub_parent_pairs": sub_parent_pairs,
        "sub_diff_col": sub_diff_col,
        "sub_diff_col_pct": round(100.0 * sub_diff_col / sub_parent_pairs, 2),
        "l2_2plus_l3": l2_2plus_l3,
        "l2_eq_l3": l2_eq_l3,
        "n_u1_fichas_tested": n_tested,
        "tree_rows": tree_rows,
        "color_quota_groups_n": len(grp_diffs),
        "color_quota_group_mean_pts": round(100.0 * statistics.mean(grp_diffs), 2),
        "color_quota_group_pos_neg": f"{pos_g}/{neg_g}",
        "color_quota_group_sign_p": binom_upper_tail(pos_g, pos_g + neg_g, 0.5),
        "color_quota_quipus_n": len(q_means),
        "color_quota_quipu_mean_pts": round(100.0 * statistics.mean(q_means), 2),
        "color_quota_quipu_pos_neg": f"{pos_q}/{neg_q}",
        "color_quota_quipu_sign_p": binom_upper_tail(pos_q, pos_q + neg_q, 0.5),
        "abab_all": abab_all,
        "abab_ge10": abab_ge10,
    }


def run_h015_constructive_physics(con: sqlite3.Connection, fichas, clean_fichas):
    n_clusters_map = Counter()
    for r in con.execute("SELECT 'okr:cord:' || CORD_ID, COUNT(*) FROM okr_knot_cluster GROUP BY CORD_ID"):
        n_clusters_map[r[0]] = r[1]

    q_all = k_all = 0
    diffs_all = []
    q_bord = k_bord = 0
    diffs_bord = []
    q_int = k_int = 0
    diffs_int = []
    q_subs = subs_longer = 0
    q_ncl = neg_ncl = 0
    q_1cl = neg_1cl = 0

    for fkey in sorted(clean_fichas):
        l1 = [c for c in fichas[fkey] if c["okr_level"] == 1 and c["okr_classification"] != "T"]
        gm = defaultdict(list)
        for c in l1:
            if (c["okr_group_id"] or 0) > 0:
                gm[c["okr_group_id"]].append(c["cord_id"])
        bords = set()
        for arr in gm.values():
            bords.add(arr[0])
            bords.add(arr[-1])

        intact = [c for c in l1 if c["len"] is not None and c["term"] and c["term"] not in ("B", "U")]
        if len(intact) < 10:
            continue
        knotted = [c for c in intact if (c["total_value"] or 0) > 0]
        blank = [c for c in intact if c["value_status"] == "no_knots"]
        nk_bord = [c for c in blank if c["cord_id"] in bords]
        nk_int = [c for c in blank if c["cord_id"] not in bords]

        if len(knotted) >= 3 and len(blank) >= 3:
            q_all += 1
            d = statistics.mean(c["len"] for c in knotted) - statistics.mean(c["len"] for c in blank)
            diffs_all.append(d)
            if d < 0:
                k_all += 1
        if len(knotted) >= 3 and len(nk_bord) >= 2:
            q_bord += 1
            d = statistics.mean(c["len"] for c in knotted) - statistics.mean(c["len"] for c in nk_bord)
            diffs_bord.append(d)
            if d < 0:
                k_bord += 1
        if len(knotted) >= 3 and len(nk_int) >= 2:
            q_int += 1
            d = statistics.mean(c["len"] for c in knotted) - statistics.mean(c["len"] for c in nk_int)
            diffs_int.append(d)
            if d < 0:
                k_int += 1

        w_sub = [c for c in intact if len(c["children"]) > 0]
        wo_sub = [c for c in intact if len(c["children"]) == 0]
        if len(w_sub) >= 3 and len(wo_sub) >= 3:
            q_subs += 1
            if statistics.mean(c["len"] for c in w_sub) > statistics.mean(c["len"] for c in wo_sub):
                subs_longer += 1

        kc_all = [c for c in knotted if n_clusters_map.get(c["cord_id"], 0) >= 1]
        if len(kc_all) >= 10:
            r = pearson([n_clusters_map[c["cord_id"]] for c in kc_all], [c["len"] for c in kc_all])
            if r != 0.0:
                q_ncl += 1
                if r < 0:
                    neg_ncl += 1

        k1 = [c for c in knotted if n_clusters_map.get(c["cord_id"], 0) == 1]
        if len(k1) >= 8:
            r = pearson([math.log10(c["total_value"]) for c in k1], [c["len"] for c in k1])
            if r != 0.0:
                q_1cl += 1
                if r < 0:
                    neg_1cl += 1

    # Grilla métrica horizontal START_POS estrictamente NO CIRCULAR: solo S (10..90) vs L/E (1..9)
    ktypes_by_cord = defaultdict(set)
    for r in con.execute("SELECT CORD_ID, TYPE_CODE FROM okr_knot"):
        if r[1]:
            ktypes_by_cord[r[0]].add(r[1])

    kc_by_cord = defaultdict(list)
    for r in con.execute("""
        SELECT kc.quipu_id, kc.CORD_ID, kc.START_POS, c.total_value AS cord_val
        FROM okr_knot_cluster kc
        JOIN cord c ON c.cord_id = ('okr:cord:' || kc.CORD_ID)
        WHERE c.okr_level = 1 AND kc.START_POS IS NOT NULL AND kc.START_POS > 0 AND c.total_value > 0
    """):
        sp = to_pos_float(r["START_POS"])
        if sp is not None and r["quipu_id"] not in H002_ARTIFACTS and r["cord_val"] < 1000:
            kc_by_cord[r["CORD_ID"]].append((r["quipu_id"], sp, r["cord_val"]))

    strict_tiers = defaultdict(lambda: {"S10": [], "LE1": []})
    for cid, arr in kc_by_cord.items():
        if len(arr) != 1:
            continue
        qid, sp, cv = arr[0]
        kts = tuple(sorted(ktypes_by_cord.get(cid, set())))
        if cv % 10 == 0 and 10 <= cv <= 90 and kts == ("S",):
            strict_tiers[qid]["S10"].append(sp)
        elif 1 <= cv <= 9 and len(kts) > 0 and set(kts).issubset({"L", "E"}):
            strict_tiers[qid]["LE1"].append(sp)

    q_strict = above_strict = auc95_strict = 0
    aucs_strict = []
    for qid, t in strict_tiers.items():
        if len(t["S10"]) >= 3 and len(t["LE1"]) >= 3:
            q_strict += 1
            if statistics.mean(t["S10"]) < statistics.mean(t["LE1"]):
                above_strict += 1
            wins = sum(1.0 if x < y else (0.5 if x == y else 0.0) for x in t["S10"] for y in t["LE1"])
            auc = wins / (len(t["S10"]) * len(t["LE1"]))
            aucs_strict.append(auc)
            if auc >= 0.95:
                auc95_strict += 1

    # Canutos en okr_canuto (completo: QU0368 + otros KHIPU_ID sin quipu_id mapeado)
    canuto_368 = con.execute(
        "SELECT COUNT(*) AS n_cto, SUM(NUM_CORDS) AS sum_cords, MIN(NUM_CORDS) AS min_c, MAX(NUM_CORDS) AS max_c, ROUND(AVG(CANUTO_LENGTH),2) AS avg_len FROM okr_canuto WHERE quipu_id='QU0368'"
    ).fetchone()
    canuto_other = con.execute(
        "SELECT COUNT(DISTINCT KHIPU_ID) AS n_khipus, COUNT(*) AS n_cto FROM okr_canuto WHERE quipu_id IS NULL"
    ).fetchone()

    phys_csv = [
        {
            "prueba": "Pre-corte uniforme (CORD_LENGTH anudadas < no_knots intactas, global U1)",
            "quipus_evaluados": q_all,
            "quipus_positivos": k_all,
            "porcentaje": f"{100.0 * k_all / q_all:.1f}%",
            "magnitud_efecto": f"{statistics.mean(diffs_all):.2f} cm",
            "p_valor_binomial": f"{binom_upper_tail(k_all, q_all, 0.5):.3e}",
        },
        {
            "prueba": "Pre-corte uniforme vs no_knots de BORDE de grupo (intactas)",
            "quipus_evaluados": q_bord,
            "quipus_positivos": k_bord,
            "porcentaje": f"{100.0 * k_bord / q_bord:.1f}%",
            "magnitud_efecto": f"{statistics.mean(diffs_bord):.2f} cm",
            "p_valor_binomial": f"{binom_upper_tail(k_bord, q_bord, 0.5):.3e}",
        },
        {
            "prueba": "Pre-corte uniforme vs no_knots INTERIORES de grupo (intactas)",
            "quipus_evaluados": q_int,
            "quipus_positivos": k_int,
            "porcentaje": f"{100.0 * k_int / q_int:.1f}%",
            "magnitud_efecto": f"{statistics.mean(diffs_int):.2f} cm",
            "p_valor_binomial": f"{binom_upper_tail(k_int, q_int, 0.5):.3e}",
        },
        {
            "prueba": "Consumo físico de cuerda: r(n_clusters, CORD_LENGTH) < 0 intra-quipu",
            "quipus_evaluados": q_ncl,
            "quipus_positivos": neg_ncl,
            "porcentaje": f"{100.0 * neg_ncl / q_ncl:.1f}%",
            "magnitud_efecto": "más clústeres => cuerda más corta",
            "p_valor_binomial": f"{binom_upper_tail(neg_ncl, q_ncl, 0.5):.3e}",
        },
        {
            "prueba": "Consumo físico fijando 1 solo clúster: r(log10(val), CORD_LENGTH) < 0",
            "quipus_evaluados": q_1cl,
            "quipus_positivos": neg_1cl,
            "porcentaje": f"{100.0 * neg_1cl / q_1cl:.1f}%",
            "magnitud_efecto": "más vueltas en 1 clúster => cuerda más corta",
            "p_valor_binomial": f"{binom_upper_tail(neg_1cl, q_1cl, 0.5):.3e}",
        },
        {
            "prueba": "Control negativo: longitud en padres con subsidiarias > sin subsidiarias",
            "quipus_evaluados": q_subs,
            "quipus_positivos": subs_longer,
            "porcentaje": f"{100.0 * subs_longer / q_subs:.1f}%",
            "magnitud_efecto": "sin pre-alargamiento por subsidiarias",
            "p_valor_binomial": f"{binom_upper_tail(subs_longer, q_subs, 0.5):.4f}",
        },
        {
            "prueba": "Grilla métrica NO circular (clúster único: solo S 10..90 arriba de solo L/E 1..9)",
            "quipus_evaluados": q_strict,
            "quipus_positivos": above_strict,
            "porcentaje": f"{100.0 * above_strict / q_strict:.1f}%",
            "magnitud_efecto": f"mean AUC = {statistics.mean(aucs_strict):.4f} ({auc95_strict} con AUC>=0.95)",
            "p_valor_binomial": f"{binom_upper_tail(above_strict, q_strict, 0.5):.3e}",
        },
        {
            "prueba": "Canutos en okr_canuto: QU0368 (Pisco) + inventario de 7 KHIPU_ID sin mapear",
            "quipus_evaluados": 1 + canuto_other["n_khipus"],
            "quipus_positivos": 1,
            "porcentaje": "descriptivo",
            "magnitud_efecto": f"QU0368: {canuto_368['n_cto']} x {canuto_368['min_c']}..{canuto_368['max_c']} = {canuto_368['sum_cords']} cuerdas ({canuto_368['avg_len']} cm); otros {canuto_other['n_khipus']} KHIPU_ID ({canuto_other['n_cto']} canutos)",
            "p_valor_binomial": "descriptivo_exacto",
        },
    ]
    return phys_csv


def main():
    if not LRG_DB.exists():
        raise FileNotFoundError(f"No se encontró large/quipus.sqlite en {LRG_DB}")
    rng = random.Random(RNG_SEED)
    con = connect_ro(LRG_DB)
    meta, fichas, _, clean_fichas, frac_broken = load_corpus(con)

    h13 = run_h013_m6_and_topcords(meta, fichas, clean_fichas, frac_broken, rng)
    h14 = run_h014_trees_color_quota_abab(meta, fichas, clean_fichas, rng)
    h15_csv = run_h015_constructive_physics(con, fichas, clean_fichas)

    hdir = REPO_ROOT / "recursos/equipo/hallazgos"
    write_csv(hdir / "H-013-plantilla-m6-y-top-cords-adyacentes/datos/m6_y_top_cords_limpios.csv", h13["rows_csv"])
    write_csv(hdir / "H-014-arboles-multicolores-l2-y-microestructura/datos/arboles_l1_l2_bonferroni.csv", h14["tree_rows"])
    write_csv(hdir / "H-015-evidencia-fisica-constructiva-large/datos/evidencia_constructiva_revalidada.csv", h15_csv)

    summary = {
        "clean_u1_fichas": len(clean_fichas),
        "H013": {k: v for k, v in h13.items() if k != "rows_csv"},
        "H014": {k: v for k, v in h14.items() if k != "tree_rows"},
        "H014_top_trees": h14["tree_rows"][:6],
        "H015": h15_csv,
    }
    (OUT_DIR / "19_m6_topcords_arboles_y_constructivo.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    con.close()


if __name__ == "__main__":
    main()
