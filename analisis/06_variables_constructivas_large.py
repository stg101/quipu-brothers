#!/usr/bin/env python3
"""
Ronda 3 — Frente 3 (Antigravity)
Auditoría reproducible de variables constructivas ocultas en large/quipus.sqlite
sobre los 208 protocolo_multibloque (y 370 no-fragmentarios) íntegros (<= 25% rotas).

RESTRICCIÓN ABSOLUTA: SOLO LECTURA sobre el corpus en recursos/oficiales/data/.
"""

import importlib.util
import math
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_DATA = REPO_ROOT / "recursos" / "oficiales" / "data"
MED_DB = BASE_DATA / "medium" / "quipus.sqlite"
LRG_DB = BASE_DATA / "large" / "quipus.sqlite"

sys.path.insert(0, str(REPO_ROOT / "analisis"))
spec = importlib.util.spec_from_file_location(
    "tax_mod", REPO_ROOT / "analisis" / "03_taxonomia_y_auditoria_large.py"
)
tax_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tax_mod)

PREV_TOP8 = {"QU0552", "QU0184", "QU0223", "QU0032", "QU0171", "QU0452", "QU0051", "QU0442"}
H002_DISCARDED = {"QU0568", "QU0420", "QU0377", "QU0136", "QU0386", "QU0376", "QU0112", "QU0113"}


def binom_sf(k: int, n: int, p: float) -> float:
    if k <= 0:
        return 1.0
    if k > n or p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    total = 0.0
    log_p = math.log(p)
    log_q = math.log(1.0 - p)
    lg_n1 = math.lgamma(n + 1)
    for i in range(k, n + 1):
        lp = lg_n1 - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * log_p + (n - i) * log_q
        total += math.exp(lp)
    return min(1.0, total)


def preload_extended_large(lrg: sqlite3.Connection):
    cur = lrg.cursor()

    ocord = {}
    for tbl, prefix in [("okr_cord", "okr:cord:"), ("as1_as9_cord", "as1_as9:cord:")]:
        for r in cur.execute(
            f"""
            SELECT quipu_id, KHIPU_ID, CORD_ID, TWIST_ANGLE, THICKNESS, FIBER, TERMINATION,
                   PENDANT_FROM, ATTACHED_TO, ATTACHMENT_TYPE, CLUSTER_ID, CLUSTER_ORDINAL,
                   CORD_ORDINAL, ATTACH_POS, CORD_LENGTH, CORD_LEVEL, CORD_NOTES, TWIST,
                   CORD_CLASSIFICATION, INVESTIGATOR_CORD_NUM
            FROM {tbl}
            """
        ):
            ocord[f"{prefix}{r['CORD_ID']}"] = dict(r)

    knots_by_cid = defaultdict(list)
    for tbl, prefix in [("okr_knot", "okr:cord:"), ("as1_as9_knot", "as1_as9:cord:")]:
        for r in cur.execute(
            f"""
            SELECT CORD_ID, TYPE_CODE, DIRECTION, knot_value_type, CLUSTER_ID,
                   KNOT_ORDINAL, CLUSTER_ORDINAL, NUM_TURNS, AXIS_ORIENTATION
            FROM {tbl}
            """
        ):
            knots_by_cid[f"{prefix}{r['CORD_ID']}"].append(dict(r))

    kclusters_by_cid = defaultdict(list)
    for tbl, prefix in [("okr_knot_cluster", "okr:cord:"), ("as1_as9_knot_cluster", "as1_as9:cord:")]:
        for r in cur.execute(
            f"""
            SELECT CORD_ID, CLUSTER_ID, START_POS, END_POS, TOTAL_VALUE, ORDINAL, NUM_KNOTS, NOTES
            FROM {tbl}
            ORDER BY CORD_ID, ORDINAL, START_POS
            """
        ):
            kclusters_by_cid[f"{prefix}{r['CORD_ID']}"].append(dict(r))

    pcord_by_q = defaultdict(list)
    for r in cur.execute("SELECT * FROM okr_primary_cord"):
        pcord_by_q[r["quipu_id"]].append(dict(r))

    main_by_q = defaultdict(list)
    for r in cur.execute("SELECT * FROM okr_khipu_main"):
        main_by_q[r["quipu_id"]].append(dict(r))

    return {
        "ocord": ocord,
        "knots": knots_by_cid,
        "kclusters": kclusters_by_cid,
        "pcord": pcord_by_q,
        "main": main_by_q,
    }


def analyze_binary_sequence(seq, val_a, val_b, min_side=4):
    clean = [(idx, x) for idx, x in enumerate(seq) if x in (val_a, val_b)]
    n = len(clean)
    ca = sum(1 for _, x in clean if x == val_a)
    cb = sum(1 for _, x in clean if x == val_b)
    if n == 0:
        return {
            "n_valid": 0, "ca": 0, "cb": 0, "transitions": 0,
            "clean_bipart": False, "near_bipart": False, "purity": 0.0,
            "errors": None, "best_split_cord": None, "pattern_dir": None, "runs": [],
        }

    vals = [x for _, x in clean]
    transitions = sum(1 for i in range(n - 1) if vals[i] != vals[i + 1])

    runs = []
    for x in vals:
        if not runs or runs[-1][0] != x:
            runs.append([x, 1])
        else:
            runs[-1][1] += 1

    clean_bipart = (transitions == 1 and ca >= min_side and cb >= min_side)

    best_purity = 0.0
    best_split_i = None
    best_dir = None
    best_errors = n
    if ca >= min_side and cb >= min_side:
        for k in range(min_side, n - min_side + 1):
            left, right = vals[:k], vals[k:]
            acc1 = (sum(1 for x in left if x == val_a) + sum(1 for x in right if x == val_b)) / n
            acc2 = (sum(1 for x in left if x == val_b) + sum(1 for x in right if x == val_a)) / n
            if acc1 >= acc2:
                acc, d = acc1, f"{val_a}->{val_b}"
            else:
                acc, d = acc2, f"{val_b}->{val_a}"
            errs = n - int(round(acc * n))
            if acc > best_purity:
                best_purity = acc
                best_split_i = clean[k - 1][0] + 1
                best_dir = d
                best_errors = errs

    near_bipart = (
        ca >= min_side
        and cb >= min_side
        and (clean_bipart or (best_purity >= 0.90 and best_errors <= 2))
    )

    return {
        "n_valid": n,
        "ca": ca,
        "cb": cb,
        "transitions": transitions,
        "clean_bipart": clean_bipart,
        "near_bipart": near_bipart,
        "purity": round(best_purity, 3),
        "errors": best_errors if best_split_i is not None else None,
        "best_split_cord": best_split_i,
        "pattern_dir": f"{vals[0]}->{vals[-1]}" if clean_bipart else best_dir,
        "runs": [(r[0], r[1]) for r in runs],
    }


def analyze_vertical_shift(l1, ext_cache, min_side=4):
    first_pos_seq, hundreds_pos_seq, tens_pos_seq, units_pos_seq = [], [], [], []
    for idx, c in enumerate(l1, 1):
        cid = c["cord_id"]
        kcls = ext_cache["kclusters"].get(cid, [])
        valid_pos = [kc["START_POS"] for kc in kcls if kc["START_POS"] is not None and kc["START_POS"] > 0]
        if valid_pos:
            first_pos_seq.append((idx, min(valid_pos)))
        cl_pos = {kc["CLUSTER_ID"]: kc["START_POS"] for kc in kcls if kc["START_POS"] is not None and kc["START_POS"] > 0}
        h_pos, t_pos, u_pos = [], [], []
        for k in ext_cache["knots"].get(cid, []):
            pos = cl_pos.get(k["CLUSTER_ID"])
            if pos is None:
                continue
            kvt, tc = k["knot_value_type"], k["TYPE_CODE"]
            if kvt == 100:
                h_pos.append(pos)
            elif kvt == 10:
                t_pos.append(pos)
            elif tc in ("L", "E") or (kvt is not None and 1 <= kvt <= 9):
                u_pos.append(pos)
        if h_pos:
            hundreds_pos_seq.append((idx, min(h_pos)))
        if t_pos:
            tens_pos_seq.append((idx, min(t_pos)))
        if u_pos:
            units_pos_seq.append((idx, max(u_pos)))

    def best_step(pts, min_s=4):
        n = len(pts)
        if n < 2 * min_s:
            return None
        ys = [p[1] for p in pts]
        best = None
        for k in range(min_s, n - min_s + 1):
            a, b = ys[:k], ys[k:]
            med_a, med_b = statistics.median(a), statistics.median(b)
            delta = med_b - med_a
            mean_a, mean_b = statistics.mean(a), statistics.mean(b)
            var_a = statistics.variance(a) if len(a) > 1 else 0.0
            var_b = statistics.variance(b) if len(b) > 1 else 0.0
            t_stat = (mean_b - mean_a) / math.sqrt(var_a / len(a) + var_b / len(b) + 1e-6)
            if delta >= 0:
                wins = sum(1 for x in a for y in b if y > x) + 0.5 * sum(1 for x in a for y in b if y == x)
            else:
                wins = sum(1 for x in a for y in b if y < x) + 0.5 * sum(1 for x in a for y in b if y == x)
            auc = wins / (len(a) * len(b))
            score = abs(t_stat) * (1.0 if auc >= 0.80 else 0.5)
            cand = {
                "split_cord": pts[k - 1][0], "n_a": len(a), "n_b": len(b),
                "med_a": round(med_a, 2), "med_b": round(med_b, 2),
                "delta_cm": round(delta, 2), "t_stat": round(t_stat, 2),
                "auc": round(auc, 3), "score": score,
            }
            if best is None or cand["score"] > best["score"]:
                best = cand
        return best

    raw_best = best_step(first_pos_seq, min_side)
    ctrl_candidates = []
    for label, pts, ms in [("100s", hundreds_pos_seq, 3), ("10s", tens_pos_seq, 4), ("1s", units_pos_seq, 4)]:
        obj = best_step(pts, ms)
        if obj is not None:
            obj["tier"] = label
            ctrl_candidates.append(obj)
    ctrl_best = max(ctrl_candidates, key=lambda d: abs(d["delta_cm"]) * d["auc"]) if ctrl_candidates else None

    raw_clean = raw_best is not None and abs(raw_best["delta_cm"]) >= 2.5 and raw_best["auc"] >= 0.85 and abs(raw_best["t_stat"]) >= 3.5
    ctrl_clean = ctrl_best is not None and abs(ctrl_best["delta_cm"]) >= 2.5 and ctrl_best["auc"] >= 0.85 and abs(ctrl_best["t_stat"]) >= 3.5
    return {"n_pos": len(first_pos_seq), "raw_best": raw_best, "raw_clean": raw_clean, "ctrl_best": ctrl_best, "ctrl_clean": ctrl_clean}


def analyze_chromatic_and_closure(rec):
    l1 = rec["l1"]
    cols = [c["color_pattern"] or "" for c in l1]
    vals = [c["total_value"] for c in l1]

    grps = []
    cur_gid, cur_c = None, []
    for c in l1:
        gid = c["okr_group_id"]
        if gid != cur_gid:
            if cur_c:
                grps.append((cur_gid, cur_c))
            cur_gid, cur_c = gid, [c]
        else:
            cur_c.append(c)
    if cur_c:
        grps.append((cur_gid, cur_c))

    has_wkb_any = any("W:KB" in col or "KB:W" in col for col in cols)
    has_wkb_close = any("W:KB" in col or "KB:W" in col for col in cols[-4:])
    w_mb_grp_open = sum(1 for _, gc in grps if len(gc) >= 2 and gc[0]["color_pattern"] == "W" and gc[1]["color_pattern"] == "MB")

    def has_comp(s):
        return (":" in s) or ("|" in s)

    last_grp = grps[-1][1] if grps else []
    last_grp_size = len(last_grp)
    last_grp_vals = [c["total_value"] for c in last_grp if c["total_value"] is not None]
    phys_sep_close = (len(grps) >= 2 and 2 <= last_grp_size <= 4)

    tail2 = [v for v in vals[-2:] if v is not None and v > 0]
    tail4 = [v for v in vals[-4:] if v is not None and v > 0]
    sym_pair_tail2 = (len(tail2) == 2 and tail2[0] == tail2[1])
    sym_quartet_tail4 = False
    if len(tail4) == 4:
        c4 = Counter(tail4)
        if c4.most_common(1)[0][1] >= 3 or (len(c4) == 2 and all(v == 2 for v in c4.values())):
            sym_quartet_tail4 = True

    sym_last_grp = False
    if 2 <= len(last_grp_vals) <= 4 and all(v > 0 for v in last_grp_vals):
        cg = Counter(last_grp_vals)
        if len(last_grp_vals) == 2 and last_grp_vals[0] == last_grp_vals[1]:
            sym_last_grp = True
        elif len(last_grp_vals) in (3, 4) and (
            cg.most_common(1)[0][1] >= 3 or (len(last_grp_vals) == 4 and len(cg) == 2 and all(v == 2 for v in cg.values()))
        ):
            sym_last_grp = True

    comp_last4 = any(has_comp(c) for c in cols[-4:])
    sym_close = sym_pair_tail2 or sym_quartet_tail4 or sym_last_grp
    return {
        "has_wkb_any": has_wkb_any,
        "has_wkb_close": has_wkb_close,
        "w_mb_grp_open": w_mb_grp_open,
        "last_grp_size": last_grp_size,
        "phys_sep_close": phys_sep_close,
        "sym_close_any": sym_close,
        "comp_last4": comp_last4,
        "sym_close_phys_or_comp": sym_close and (phys_sep_close or comp_last4),
        "sym_close_phys_and_comp": sym_close and phys_sep_close and comp_last4,
        "tail4_vals": vals[-4:],
        "tail4_cols": cols[-4:],
    }


def analyze_nondecimal_arithmetic(rec):
    l1, l2 = rec["l1"], rec["l2"]
    pos = [c["total_value"] for c in l1 if c["total_value"] is not None and c["total_value"] > 0]
    n = len(pos)
    if n < 8:
        return {
            "best_u": None, "best_u_frac": 0.0, "best_u_pval": 1.0,
            "best_nondec_u": None, "best_nondec_frac": 0.0, "best_nondec_pval": 1.0,
            "adj_sym_pairs": 0, "adj_sym_rate": 0.0,
            "ratio_2_1_adj": 0, "ratio_10_1_adj": 0, "ratio_10_1_sub": 0,
        }
    units = list(range(3, 61)) + [80, 100, 120, 150, 200]
    best_u, best_p, best_frac = None, 1.0, 0.0
    best_nd_u, best_nd_p, best_nd_frac = None, 1.0, 0.0
    for u in units:
        hits = sum(1 for v in pos if v % u == 0)
        frac = hits / n
        if frac < 0.35 or hits < 6:
            continue
        pval = binom_sf(hits, n, 1.0 / u)
        if pval < best_p or (pval == best_p and u > (best_u or 0)):
            best_p, best_u, best_frac = pval, u, frac
        if u % 10 != 0 and u != 5:
            non_m10_hits = sum(1 for v in pos if v % u == 0 and v % 10 != 0)
            if non_m10_hits >= 5 and (pval < best_nd_p or (pval == best_nd_p and u > (best_nd_u or 0))):
                best_nd_p, best_nd_u, best_nd_frac = pval, u, frac

    raw_vals = [c["total_value"] for c in l1]
    adj_pairs = adj_elig = r21 = r101 = 0
    for i in range(len(raw_vals) - 1):
        a, b = raw_vals[i], raw_vals[i + 1]
        if a and b and a > 0 and b > 0:
            adj_elig += 1
            if a == b:
                adj_pairs += 1
            hi, lo = max(a, b), min(a, b)
            if lo >= 5 and hi == 2 * lo:
                r21 += 1
            if lo >= 5 and hi == 10 * lo:
                r101 += 1

    l1_by_id = {c["cord_id"]: c for c in l1}
    r101_sub = 0
    for s in l2:
        sv = s["total_value"]
        p = l1_by_id.get(s["parent_cord_id"])
        if sv and sv > 0 and p and p["total_value"] and p["total_value"] == 10 * sv:
            r101_sub += 1

    return {
        "best_u": best_u, "best_u_frac": round(best_frac, 3), "best_u_pval": best_p,
        "best_nondec_u": best_nd_u, "best_nondec_frac": round(best_nd_frac, 3), "best_nondec_pval": best_nd_p,
        "adj_sym_pairs": adj_pairs, "adj_sym_rate": round(adj_pairs / max(1, adj_elig), 3),
        "ratio_2_1_adj": r21, "ratio_10_1_adj": r101, "ratio_10_1_sub": r101_sub,
    }


def main():
    med = tax_mod.connect_ro(MED_DB)
    lrg = tax_mod.connect_ro(LRG_DB)
    cache = tax_mod.preload_large_cache(lrg)
    ext = preload_extended_large(lrg)
    records = tax_mod.load_medium_records(med)

    items = []
    for rec in records:
        sm = tax_mod.detect_summation(rec)
        sr = tax_mod.detect_color_periodicity(rec)
        st = tax_mod.analyze_record_full(rec, cache)
        arch = tax_mod.classify_record(sm, sr, st)
        l1 = rec["l1"]

        att_seq = [ext["ocord"].get(c["cord_id"], {}).get("ATTACHMENT_TYPE") for c in l1]
        att_seq = [x if x in ("R", "V") else None for x in att_seq]
        tw_seq = [ext["ocord"].get(c["cord_id"], {}).get("TWIST") for c in l1]
        tw_seq = [x if x in ("S", "Z") else None for x in tw_seq]
        fb_seq = [ext["ocord"].get(c["cord_id"], {}).get("FIBER") for c in l1]
        fb_seq = [x if x and x not in ("", "X") else None for x in fb_seq]
        kd_seq, ax_seq = [], []
        for c in l1:
            ks = ext["knots"].get(c["cord_id"], [])
            ds = {k["DIRECTION"] for k in ks if k["DIRECTION"] in ("S", "Z")}
            kd_seq.append(next(iter(ds)) if len(ds) == 1 else ("MIX" if len(ds) > 1 else None))
            axs = {k["AXIS_ORIENTATION"] for k in ks if k["AXIS_ORIENTATION"] in ("AXD", "AXU")}
            ax_seq.append(next(iter(axs)) if len(axs) == 1 else ("MIX" if len(axs) > 1 else None))

        fb_counts = Counter(x for x in fb_seq if x)
        if len(fb_counts) >= 2:
            top2 = [k for k, _ in fb_counts.most_common(2)]
            fb_res = analyze_binary_sequence(fb_seq, top2[0], top2[1], 4)
            fb_res["pair"] = f"{top2[0]}/{top2[1]}"
        else:
            fb_res = {"n_valid": sum(fb_counts.values()), "clean_bipart": False, "near_bipart": False, "pair": None}

        # Flag ampliado de artefacto: H-002 + notas + nudos TF (>50% TF)
        kt = st["knot_types"]
        total_k = sum(kt.values())
        is_tf_artifact = (total_k > 0 and kt.get("TF", 0) / total_k >= 0.50)
        is_artifact = st["coding_artifact_flag"] or (rec["quipu_id"] in H002_DISCARDED) or is_tf_artifact

        items.append({
            "rec": rec, "arch": arch, "struct": st, "is_artifact": is_artifact, "is_tf_artifact": is_tf_artifact,
            "att": analyze_binary_sequence(att_seq, "R", "V", 4),
            "twist": analyze_binary_sequence(tw_seq, "S", "Z", 4),
            "fiber": fb_res, "fiber_counts": dict(fb_counts),
            "kdir": analyze_binary_sequence(kd_seq, "S", "Z", 4),
            "axis": analyze_binary_sequence(ax_seq, "AXD", "AXU", 4),
            "vshift": analyze_vertical_shift(l1, ext, 4),
            "chrom": analyze_chromatic_and_closure(rec),
            "arith": analyze_nondecimal_arithmetic(rec),
            "score_r2": tax_mod.score_protocol({"struct": st}),
        })

    nonfrag_intact = [x for x in items if x["arch"] != "fragmentario_escaso" and x["struct"]["frac_broken"] <= 0.25 and not x["is_artifact"]]
    proto_raw = [x for x in items if x["arch"] == "protocolo_multibloque" and x["struct"]["frac_broken"] <= 0.25]
    proto_clean = [x for x in proto_raw if not x["is_artifact"]]

    print(f"Resumen cohortes:")
    print(f"  587 fichas L1 | 370 no-fragmentarias | {len(nonfrag_intact)} no-frag íntegras limpias")
    print(f"  208 protocolo_multibloque | {len(proto_raw)} con frac_broken<=0.25 | {len(proto_clean)} limpios (excl. artefactos H-002 + QU0434 TF)")
    excl = [x["rec"]["quipu_id"] for x in proto_raw if x["is_artifact"]]
    print(f"  Excluidos por artefacto dentro de <=25% rotas: {excl}")

    for name, coh in [("no_frag_intact_clean", nonfrag_intact), ("proto_intact_clean", proto_clean)]:
        print(f"\n[{name} N={len(coh)}]")
        print("  ATT R/V >=8:", sum(x["att"]["n_valid"] >= 8 for x in coh),
              "| mix:", sum(x["att"]["ca"] >= 1 and x["att"]["cb"] >= 1 for x in coh),
              "| clean(tr=1,>=4):", sum(x["att"]["clean_bipart"] for x in coh),
              "| near:", sum(x["att"]["near_bipart"] for x in coh))
        print("  TWIST S/Z >=8:", sum(x["twist"]["n_valid"] >= 8 for x in coh),
              "| mix:", sum(x["twist"]["ca"] >= 1 and x["twist"]["cb"] >= 1 for x in coh),
              "| clean:", sum(x["twist"]["clean_bipart"] for x in coh),
              "| near:", sum(x["twist"]["near_bipart"] for x in coh))
        print("  FIBER >=8:", sum(x["fiber"]["n_valid"] >= 8 for x in coh),
              "| mix:", sum(len(x["fiber_counts"]) >= 2 for x in coh),
              "| clean:", sum(x["fiber"]["clean_bipart"] for x in coh))
        print("  KDIR S/Z >=8:", sum(x["kdir"]["n_valid"] >= 8 for x in coh),
              "| clean:", sum(x["kdir"]["clean_bipart"] for x in coh),
              "| near:", sum(x["kdir"]["near_bipart"] for x in coh))
        print("  AXIS >=8:", sum(x["axis"]["n_valid"] >= 8 for x in coh),
              "| clean:", sum(x["axis"]["clean_bipart"] for x in coh))
        print("  VSHIFT raw_clean:", sum(x["vshift"]["raw_clean"] for x in coh),
              "| ctrl_clean:", sum(x["vshift"]["ctrl_clean"] for x in coh))
        print("  CHROM W:KB_any:", sum(x["chrom"]["has_wkb_any"] for x in coh),
              "| W:KB_close:", sum(x["chrom"]["has_wkb_close"] for x in coh),
              "| W->MB>=2:", sum(x["chrom"]["w_mb_grp_open"] >= 2 for x in coh),
              "| sym_close:", sum(x["chrom"]["sym_close_any"] for x in coh),
              "| sym+(sep|comp):", sum(x["chrom"]["sym_close_phys_or_comp"] for x in coh),
              "| sym+sep+comp:", sum(x["chrom"]["sym_close_phys_and_comp"] for x in coh))

    # Matriz consolidada de Top 8 finalistas (Top 5 propuesto + 3 finalistas/alternativos)
    by_qid = {x["rec"]["quipu_id"]: x for x in items}
    finalists = ["QU0552", "QU0184", "QU0442", "QU0032", "QU0051", "QU0505", "QU0452", "QU0244", "QU0223", "QU0171"]
    print("\n=== MATRIZ FINALISTAS (LARGE CONSTRUCTIVE EVIDENCE) ===")
    for q in finalists:
        x = by_qid[q]
        r, st, a, tw, kd, vs, ch, ar = x["rec"], x["struct"], x["att"], x["twist"], x["kdir"], x["vshift"], x["chrom"], x["arith"]
        bp = st["bipart_eff"]
        bp_s = f"{bp['gap_cm']}cm(@{bp['left_n']}|{bp['right_n']})" if bp else "ninguno"
        vs_s = f"{vs['ctrl_best']['tier']}:{vs['ctrl_best']['delta_cm']:+.1f}cm(auc={vs['ctrl_best']['auc']},@{vs['ctrl_best']['split_cord']})" if vs["ctrl_best"] else "NA"
        vs_r = f"raw:{vs['raw_best']['delta_cm']:+.1f}cm(auc={vs['raw_best']['auc']})" if vs["raw_best"] else "NA"
        print(f"{q} ({r['alias']}) | n={st['n_l1']} int={100-st['frac_broken']*100:.0f}% | "
              f"ATT=R{a['ca']}/V{a['cb']}(tr={a['transitions']}) | TW=S{tw['ca']}/Z{tw['cb']} | "
              f"KD=S{kd['ca']}/Z{kd['cb']}(tr={kd['transitions']}) | {vs_s} / {vs_r} | "
              f"GAP={bp_s} | m10={st['base_exact'][10]*100:.0f}% u={ar['best_u']}({ar['best_u_frac']*100:.0f}%) | "
              f"subs={st['n_adj_subs']}/{st['n_l2_val']} | W:KB_cl={ch['has_wkb_close']} sym_cl={ch['sym_close_phys_and_comp']} | prov={r['provenance']}")

    med.close()
    lrg.close()


if __name__ == "__main__":
    main()
