#!/usr/bin/env python3
"""
Ronda 6 — Frente 6D (Quipu Brothers):
  6D.1: Detector ciego (con control nulo inter-sitio emparejado por tamaño) de redes
        inter-quipu de consolidación local -> estatal en Puruchuco/Huaquerones (control
        positivo), Incahuasi (mapa completo 29 quipus) y barrido ciego en Pachacamac,
        Ica, Nazca y Armatambo.
  6D.2: Anatomía operativa completa de las 42 "plantillas proporcionales repetidas"
        de H-009 (FWER <= 0.05).

Reglas:
  - SOLO LECTURA sobre el repositorio y recursos/oficiales/data/ (SQLite ?mode=ro).
  - NULL != 0 estrictamente.
  - Excluye los 9 artefactos de H-002 en el barrido limpio y los 2 duplicados de
    catálogo OKR confirmados en H-006 (QU0137<->QU0468, QU0118<->QU0458).
  - Semilla fija SEED = 2026112807.
"""

import bisect
import itertools
import json
import math
import os
import re
import sqlite3
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

SEED = 2026112807
RNG = np.random.default_rng(SEED)

import os
REPO_ROOT = Path(__file__).resolve().parent.parent
MED_DB = REPO_ROOT / "recursos/oficiales/data/medium/quipus.sqlite"
LRG_DB = REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite"
OUT_DIR = Path(os.environ.get("QUIPU_OUT_DIR", "/tmp/quipu-analisis"))
OUT_DIR.mkdir(parents=True, exist_ok=True)
H009_JSON = OUT_DIR / "09_clustering_geografia_y_tasas.json"
OUT_MD = OUT_DIR / "17_redes_interquipu_y_plantillas.md"
OUT_JSON = OUT_DIR / "17_redes_interquipu_y_plantillas.json"

EXCLUDE_H002 = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434",
}

CATALOG_DUPLICATE_PAIRS = {
    tuple(sorted(("QU0137", "QU0468"))),
    tuple(sorted(("QU0118", "QU0458"))),
}

H006_KNOWN_PAIRS = {
    tuple(sorted(p)) for p in [
        ("QU0187", "QU0455"), ("QU0048", "QU0346"), ("QU0288", "QU0292"),
        ("QU0094", "QU0571"), ("QU0187", "QU0454"), ("QU0238", "QU0250"),
        ("QU0125", "QU0134"), ("QU0048", "QU0223"), ("QU0129", "QU0441"),
        ("QU0171", "QU0185"), ("QU0361", "QU0575"), ("QU0476", "QU0488"),
        ("QU0487", "QU0499"), ("QU0491", "QU0499"), ("QU0287", "QU0297"),
        ("QU0487", "QU0491"), ("QU0066", "QU0387"), ("QU0477", "QU0489"),
        ("QU0290", "QU0291"), ("QU0495", "QU0497"), ("QU0496", "QU0498"),
    ]
}


def connect_ro(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA query_only = ON")
    return con


def norm_text(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", s or "").lower()
        if not unicodedata.combining(c)
    ).replace('"', "").strip()


def normalize_site(provenance: str, region: str = "", museum: str = "", include_museum: bool = True):
    p = norm_text(provenance)
    r = norm_text(region)
    m = norm_text(museum)
    t = p + " " + r
    p_clean = "" if (not p or p in ("unknown", "peru", "sin procedencia")) else p

    if "la molina" in t:
        return "La Molina"
    if "incahuas" in t or "inkawas" in t or (include_museum and ("incahuas" in m or "inahuas" in m)):
        return "Incahuasi"
    if "puruchuco" in t or "huaquerones" in t:
        return "Puruchuco/Huaquerones"
    if include_museum and "puruchuco" in m and not p_clean:
        return "Puruchuco/Huaquerones"
    if "pachacamac" in t or "pachac" in p_clean:
        return "Pachacamac"
    if "armatambo" in t or "huaca san pedro" in t:
        return "Armatambo"
    if "leymebamba" in t or "condores" in t or (include_museum and "leymebamba" in m):
        return "Leymebamba"
    if "nazca" in t or "nasca" in t or "atarco" in t:
        return "Nazca"
    if "ica" in p_clean and "pisco" in p_clean:
        return "Ica-Pisco (ambiguo)"
    if re.search(r"\bica\b", t) or "ocucaje" in t or "callango" in t or "ullujalla" in t or "ullujaya" in t:
        return "Ica"
    if "pisco" in t:
        return "Pisco"
    if "paracas" in t:
        return "Paracas"
    if "huacho" in t:
        return "Huacho"
    if "chancay" in t or "huando" in t:
        return "Chancay"
    if "arica" in t or "playa miller" in t or "lluta" in t or "azapa" in t:
        return "Arica/NorteChile"
    if "santa" in p_clean and "santa clara" not in p_clean:
        return "Santa"
    if "marquez" in p_clean:
        return "Marquez"
    if "cajamarquilla" in p_clean:
        return "Cajamarquilla"
    if "chuquitanta" in p_clean:
        return "Chuquitanta"
    return None


def load_corpus():
    lrg = connect_ro(LRG_DB)
    med = connect_ro(MED_DB)

    q_meta = {r["quipu_id"]: dict(r) for r in lrg.execute("SELECT * FROM quipu")}

    okr_main = {}
    for r in lrg.execute("SELECT * FROM okr_khipu_main"):
        qid = r["quipu_id"]
        if qid and qid not in okr_main:
            okr_main[qid] = dict(r)
    for r in lrg.execute("SELECT * FROM as1_as9_khipu_main"):
        qid = r["quipu_id"]
        if qid and qid not in okr_main:
            okr_main[qid] = dict(r)

    ocord = {}
    for r in lrg.execute(
        "SELECT CORD_ID, TERMINATION, ATTACHMENT_TYPE, TWIST, FIBER, CORD_LENGTH, CORD_LEVEL, PENDANT_FROM FROM okr_cord"
    ):
        ocord[f"okr:cord:{r['CORD_ID']}"] = dict(r)

    knot_dir = defaultdict(Counter)
    for r in lrg.execute("SELECT CORD_ID, DIRECTION FROM okr_knot WHERE DIRECTION IN ('S','Z')"):
        knot_dir[f"okr:cord:{r['CORD_ID']}"][r["DIRECTION"]] += 1

    cords_by_rec = defaultdict(list)
    for r in med.execute("SELECT * FROM cord ORDER BY quipu_id, record_index, recorded_order, cord_id"):
        d = dict(r)
        oc = ocord.get(d["cord_id"], {})
        d["termination"] = oc.get("TERMINATION")
        d["attachment"] = oc.get("ATTACHMENT_TYPE")
        d["twist"] = oc.get("TWIST")
        d["fiber"] = oc.get("FIBER")
        kd = knot_dir.get(d["cord_id"])
        if kd:
            if kd["S"] > 0 and kd["Z"] == 0:
                d["kdir"] = "S"
            elif kd["Z"] > 0 and kd["S"] == 0:
                d["kdir"] = "Z"
            else:
                d["kdir"] = "MIX"
        else:
            d["kdir"] = None
        cords_by_rec[(d["quipu_id"], d["record_index"])].append(d)

    by_qid = {}
    for qid, rec_idx in sorted(cords_by_rec.keys()):
        if qid in by_qid:
            continue
        all_c = cords_by_rec[(qid, rec_idx)]
        l1 = [c for c in all_c if c["okr_level"] == 1 and c["recorded_order"] is not None and c["recorded_order"] > 0]
        l1.sort(key=lambda c: (c["recorded_order"], c["cord_id"]))
        l2 = [c for c in all_c if c["okr_level"] == 2]
        subs = [c for c in all_c if c["okr_level"] is not None and c["okr_level"] >= 2]
        if not l1:
            continue

        l2_by_parent = defaultdict(list)
        for c in l2:
            if c["parent_cord_id"]:
                l2_by_parent[c["parent_cord_id"]].append(c)

        groups = [list(g) for _, g in itertools.groupby(l1, lambda c: c["okr_group_id"])]
        vals = [c["total_value"] for c in l1]
        known_vals = [v for v in vals if v is not None]
        n_l1 = len(l1)
        n_broken = sum(1 for c in l1 if c["termination"] == "B")
        n_unk_term = sum(1 for c in l1 if not c["termination"])
        cols = [c["color_pattern"] for c in l1 if c["color_pattern"] and c["color_status"] != "absent"]

        g_l1_sums = []
        g_l2_sums = []
        for gi, g in enumerate(groups):
            gv = [c["total_value"] for c in g if c["total_value"] is not None]
            g_l1_sums.append({
                "gi": gi + 1,
                "gid": g[0]["okr_group_id"],
                "size": len(g),
                "n_known": len(gv),
                "n_null": len(g) - len(gv),
                "sum": sum(gv) if gv else None,
                "vals": [c["total_value"] for c in g],
                "cols": [c["color_pattern"] for c in g],
            })
            l2v = []
            for c in g:
                for sc in l2_by_parent.get(c["cord_id"], []):
                    if sc["total_value"] is not None:
                        l2v.append(sc["total_value"])
            g_l2_sums.append({
                "gi": gi + 1,
                "gid": g[0]["okr_group_id"],
                "n_l2_known": len(l2v),
                "sum": sum(l2v) if l2v else None,
            })

        qm = q_meta.get(qid, {})
        om = okr_main.get(qid, {})
        prov = qm.get("provenance") or om.get("PROVENANCE") or ""
        reg = om.get("REGION") or ""
        mus = om.get("MUSEUM_NAME") or qm.get("museum") or ""
        site = normalize_site(prov, reg, mus, include_museum=True)

        # Precompute top anchors for ultra-fast M1a
        top_pos = sorted(
            [(i, v) for i, v in enumerate(vals) if v is not None and v >= 20],
            key=lambda x: -x[1],
        )[:15]
        med_val = float(np.median(known_vals)) if known_vals else 0.0
        max_val = max(known_vals) if known_vals else 0

        by_qid[qid] = {
            "quipu_id": qid,
            "record_index": rec_idx,
            "alias": qm.get("alias") or "",
            "inv_num": om.get("INVESTIGATOR_NUM") or qm.get("alias") or "",
            "okr_num": om.get("OKR_NUM") or "",
            "museum": mus,
            "museum_num": om.get("MUSEUM_NUM") or "",
            "provenance": prov,
            "site": site,
            "notes": (om.get("NOTES") or "").replace("\n", " ").strip(),
            "l1": l1,
            "l2": l2,
            "subs": subs,
            "groups": groups,
            "g_l1": g_l1_sums,
            "g_l2": g_l2_sums,
            "vals": vals,
            "pos_vals": known_vals,
            "top_pos": top_pos,
            "med_val": med_val,
            "max_val": max_val,
            "n_l1": n_l1,
            "n_subs": len(subs),
            "n_groups": len(groups),
            "n_known": len(known_vals),
            "sum_l1": sum(known_vals),
            "n_broken": n_broken,
            "pct_broken": n_broken / n_l1 if n_l1 else 0.0,
            "pct_bad_term": (n_broken + n_unk_term) / n_l1 if n_l1 else 0.0,
            "top_colors": Counter(cols).most_common(4),
            "is_h002_artifact": qid in EXCLUDE_H002,
            "is_h009_clean_phys": (n_l1 >= 12 and (n_broken + n_unk_term) / n_l1 <= 0.25 and qid not in EXCLUDE_H002),
            "sz_bin": 0 if len(known_vals) < 30 else (1 if len(known_vals) < 80 else 2),
        }

    lrg.close()
    med.close()
    return by_qid, cords_by_rec, q_meta, okr_main


# ==============================================================================
# BLOCK 6D.1 — BLIND MULTI-QUIPU CONSOLIDATION DETECTORS + SIZE-MATCHED NULLS
# ==============================================================================

def val_close(a: int, b: int, abs_tol: int = 2, rel_tol: float = 0.01) -> bool:
    if a is None or b is None:
        return False
    tol = max(abs_tol, rel_tol * max(abs(a), abs(b)))
    return abs(a - b) <= tol


def build_folded_candidates(q):
    """
    Blind site-agnostic decomposition of a detail khipu Q_det into K >= 2 parallel
    blocks/sections summed column-by-column (strictly NULL != 0; require n_contrib >= 2).
    """
    cands = []
    groups = q["g_l1"]
    n_g = len(groups)
    if n_g < 2:
        return cands

    # (1a) Identical-width OKR groups (W in 4..24, K >= 2)
    by_w = defaultdict(list)
    for g in groups:
        if 4 <= g["size"] <= 24 and g["n_known"] >= 2:
            by_w[g["size"]].append(g)
    for w, gs in by_w.items():
        if len(gs) < 2:
            continue
        sums = [0] * w
        n_c = [0] * w
        for g in gs:
            for j, v in enumerate(g["vals"]):
                if v is not None:
                    sums[j] += v
                    n_c[j] += 1
        if sum(1 for c in n_c if c >= 2) >= 4:
            cands.append({
                "method": f"grp_fold(W={w},K={len(gs)})",
                "K": len(gs),
                "W": w,
                "sums": [sums[j] if n_c[j] >= 2 else None for j in range(w)],
                "n_contrib": n_c,
                "g_indices": [g["gi"] for g in gs],
            })

    # (1b) Repeating major sections (sum >= 50)
    major_idx = [i for i, g in enumerate(groups) if (g["sum"] or 0) >= 50]
    if len(major_idx) >= 2:
        big_sec = [groups[i] for i in major_idx if groups[i]["size"] >= 10]
        if len(big_sec) >= 2:
            w_min = min(g["size"] for g in big_sec)
            if w_min >= 6:
                for align_mode in ("left", "right"):
                    sums = [0] * w_min
                    n_c = [0] * w_min
                    for g in big_sec:
                        vs = g["vals"][:w_min] if align_mode == "left" else g["vals"][-w_min:]
                        for j, v in enumerate(vs):
                            if v is not None:
                                sums[j] += v
                                n_c[j] += 1
                    if sum(1 for c in n_c if c >= 2) >= 4:
                        cands.append({
                            "method": f"bigsec_{align_mode}(W={w_min},K={len(big_sec)})",
                            "K": len(big_sec),
                            "W": w_min,
                            "sums": [sums[j] if n_c[j] >= 2 else None for j in range(w_min)],
                            "n_contrib": n_c,
                            "g_indices": [g["gi"] for g in big_sec],
                        })

        if all(groups[i]["size"] <= 10 for i in major_idx):
            g_end_pos = []
            pos = 0
            for g in groups:
                pos += g["size"]
                g_end_pos.append(pos)
            sep_peaks = []
            for pe in [g_end_pos[i] for i in major_idx]:
                if not sep_peaks or pe - sep_peaks[-1] >= 8:
                    sep_peaks.append(pe)
            if len(sep_peaks) >= 2:
                vals = q["vals"]
                for w in (8, 12, 16, 20):
                    if all(pe >= w for pe in sep_peaks) and all(
                        sep_peaks[k] - sep_peaks[k - 1] >= w for k in range(1, len(sep_peaks))
                    ):
                        sums = [0] * w
                        n_c = [0] * w
                        for pe in sep_peaks:
                            for j, v in enumerate(vals[pe - w : pe]):
                                if v is not None:
                                    sums[j] += v
                                    n_c[j] += 1
                        if sum(1 for c in n_c if c >= 2) >= 4:
                            cands.append({
                                "method": f"supersec_peakend(W={w},K={len(sep_peaks)})",
                                "K": len(sep_peaks),
                                "W": w,
                                "sums": [sums[j] if n_c[j] >= 2 else None for j in range(w)],
                                "n_contrib": n_c,
                                "g_indices": [i + 1 for i in major_idx],
                            })

    # (2) Peak-aligned folding across local maxima >= 25 separated by >= 8 cords
    vals = q["vals"]
    n = len(vals)
    peaks = []
    for i, v in enumerate(vals):
        if v is None or v < 25:
            continue
        left_ok = all((vals[j] is None or vals[j] < v) for j in range(max(0, i - 6), i))
        right_ok = all((vals[j] is None or vals[j] <= v) for j in range(i + 1, min(n, i + 7)))
        if left_ok and right_ok:
            if not peaks or i - peaks[-1] >= 8:
                peaks.append(i)
    if 2 <= len(peaks) <= 12:
        lo, hi = -12, 4
        w = hi - lo
        sums = [0] * w
        n_c = [0] * w
        for p in peaks:
            for j, off in enumerate(range(lo, hi)):
                idx = p + off
                if 0 <= idx < n and vals[idx] is not None:
                    if (off < 0 and any(idx < p2 < p for p2 in peaks)) or (
                        off > 0 and any(p < p2 < idx for p2 in peaks)
                    ):
                        continue
                    sums[j] += vals[idx]
                    n_c[j] += 1
        if sum(1 for c in n_c if c >= 2) >= 4:
            cands.append({
                "method": f"peak_aligned(W={w},K={len(peaks)})",
                "K": len(peaks),
                "W": w,
                "sums": [sums[j] if n_c[j] >= 2 else None for j in range(w)],
                "n_contrib": n_c,
                "g_indices": peaks,
            })

    return cands


def score_m1b_pair(q_det, q_sup, folded_cache):
    """M1b: Folded column-wise sum of K >= 2 sections of Q_det matches contiguous window of Q_sup."""
    cands = folded_cache.get(q_det["quipu_id"])
    if not cands:
        return None
    v_sup_f = q_sup["vals"]
    n_sup = len(v_sup_f)
    if n_sup < 4:
        return None
    v_sup_r = list(reversed(v_sup_f))

    best = None
    for cand in cands:
        sf = cand["sums"]
        w = cand["W"]
        if w > n_sup:
            continue
        nonnull_sf = [(j, sf[j]) for j in range(w) if sf[j] is not None]
        if len(nonnull_sf) < 4:
            continue

        for orient, vsup in (("F", v_sup_f), ("R", v_sup_r)):
            for start in range(0, n_sup - w + 1):
                matches = []
                both_nonnull = 0
                for j, sval in nonnull_sf:
                    tv = vsup[start + j]
                    if tv is None:
                        continue
                    both_nonnull += 1
                    if val_close(sval, tv, abs_tol=2, rel_tol=0.015):
                        matches.append((j, sval, tv))
                nm = len(matches)
                if nm < 4 or both_nonnull == 0 or nm / both_nonnull < 0.55:
                    continue
                big = sum(1 for _, _, tv in matches if tv >= 20)
                max_v = max(tv for _, _, tv in matches)
                if big < 2 and not (max_v >= 100 and nm >= 5):
                    continue
                score = sum(math.log1p(tv) for _, _, tv in matches) * (nm / both_nonnull)
                if best is None or score > best["score"]:
                    best = {
                        "det": q_det["quipu_id"],
                        "sup": q_sup["quipu_id"],
                        "method": cand["method"],
                        "K": cand["K"],
                        "W": w,
                        "orient": orient,
                        "start": start,
                        "n_match": nm,
                        "both_nonnull": both_nonnull,
                        "match_rate": nm / both_nonnull,
                        "n_big20": big,
                        "max_val": max_v,
                        "sum_matched": sum(tv for _, _, tv in matches),
                        "score": score,
                        "examples": matches[:10],
                    }
    return best


def score_m1a_triple(q_sup, q_a, q_b):
    """
    Fast M1a: Column-by-column addition across 2 distinct quipus: Q_sup[k] ≈ Q_a[k] + Q_b[k]
    Tests both group-sum aligned windows and cord-level aligned windows anchored on top values.
    """
    best = None

    # 1) Group sums addition
    gs_s = [g["sum"] for g in q_sup["g_l1"] if g["n_known"] >= 1]
    gs_a = [g["sum"] for g in q_a["g_l1"] if g["n_known"] >= 1]
    gs_b = [g["sum"] for g in q_b["g_l1"] if g["n_known"] >= 1]
    if min(len(gs_s), len(gs_a), len(gs_b)) >= 4:
        ns, na, nb = len(gs_s), len(gs_a), len(gs_b)
        top_s = sorted([(i, v) for i, v in enumerate(gs_s) if v is not None and v >= 20], key=lambda x: -x[1])[:8]
        if len(top_s) >= 2:
            seen_g = set()
            for ob, vbo in (("F", gs_b), ("R", list(reversed(gs_b)))):
                b_idx = defaultdict(list)
                for j, bv in enumerate(vbo):
                    if bv is not None and bv >= 5:
                        b_idx[bv // 5].append((j, bv))
                if not b_idx:
                    continue
                for oa, vao in (("F", gs_a), ("R", list(reversed(gs_a)))):
                    pa = [(i, v) for i, v in enumerate(vao) if v is not None and v >= 5]
                    if len(pa) < 3:
                        continue
                    for i_s, sv0 in top_s:
                        tol0 = max(2, int(0.015 * sv0))
                        for i_a, av0 in pa:
                            if av0 >= sv0 - 4:
                                continue
                            need = sv0 - av0
                            for bk in range((need - tol0) // 5, (need + tol0) // 5 + 1):
                                for i_b, bv0 in b_idx.get(bk, ()):
                                    if not val_close(sv0, av0 + bv0, 2, 0.015):
                                        continue
                                    key = (oa, ob, i_a - i_s, i_b - i_s)
                                    if key in seen_g:
                                        continue
                                    seen_g.add(key)
                                    da, db = i_a - i_s, i_b - i_s
                                    lo_k = max(0, -da, -db)
                                    hi_k = min(ns, na - da, nb - db)
                                    if hi_k - lo_k < 4:
                                        continue
                                    matches = []
                                    both3 = 0
                                    for k in range(lo_k, hi_k):
                                        sv, av, bv = gs_s[k], vao[k + da], vbo[k + db]
                                        if sv is None or av is None or bv is None:
                                            continue
                                        both3 += 1
                                        if sv > av and sv > bv and val_close(sv, av + bv, 2, 0.015):
                                            matches.append((k, sv, av, bv))
                                    if len(matches) >= 4:
                                        rate = len(matches) / max(1, both3)
                                        big = sum(1 for _, sv, _, _ in matches if sv >= 20)
                                        if big >= 3 and rate >= 0.55 and sum(sv for _, sv, _, _ in matches) >= 200:
                                            sc = sum(math.log1p(sv) for _, sv, _, _ in matches) * rate
                                            if best is None or sc > best["score"]:
                                                best = {
                                                    "mode": "group_sums",
                                                    "sup": q_sup["quipu_id"],
                                                    "a": q_a["quipu_id"],
                                                    "b": q_b["quipu_id"],
                                                    "orient": f"{oa}/{ob}",
                                                    "offsets": (lo_k, lo_k + da, lo_k + db),
                                                    "n_match": len(matches),
                                                    "span_both3": both3,
                                                    "match_rate": rate,
                                                    "n_big20": big,
                                                    "sum_sup": sum(sv for _, sv, _, _ in matches),
                                                    "score": sc,
                                                    "examples": matches[:8],
                                                }

    # 2) Cord-level addition anchored on TOP 10 largest values of Q_sup
    vs, va, vb = q_sup["vals"], q_a["vals"], q_b["vals"]
    ns, na, nb = len(vs), len(va), len(vb)
    top_s = q_sup["top_pos"][:10]
    if min(ns, na, nb) >= 4 and len(top_s) >= 2:
        seen_c = set()
        for ob, vbo in (("F", vb), ("R", list(reversed(vb)))):
            b_idx = defaultdict(list)
            for j, bv in enumerate(vbo):
                if bv is not None and bv >= 5:
                    b_idx[bv // 5].append((j, bv))
            if not b_idx:
                continue
            for oa, vao in (("F", va), ("R", list(reversed(va)))):
                pa = sorted([(i, v) for i, v in enumerate(vao) if v is not None and v >= 5], key=lambda x: -x[1])[:25]
                if len(pa) < 3:
                    continue
                for i_s, sv0 in top_s:
                    tol0 = max(2, int(0.015 * sv0))
                    for i_a, av0 in pa:
                        if av0 >= sv0 - 4:
                            continue
                        need = sv0 - av0
                        for bk in range((need - tol0) // 5, (need + tol0) // 5 + 1):
                            for i_b, bv0 in b_idx.get(bk, ()):
                                if not val_close(sv0, av0 + bv0, 2, 0.015):
                                    continue
                                key = (oa, ob, i_a - i_s, i_b - i_s)
                                if key in seen_c:
                                    continue
                                seen_c.add(key)
                                da, db = i_a - i_s, i_b - i_s
                                lo_k = max(0, -da, -db)
                                hi_k = min(ns, na - da, nb - db)
                                if hi_k - lo_k < 4:
                                    continue
                                matches = []
                                for k in range(lo_k, hi_k):
                                    sv, av, bv = vs[k], vao[k + da], vbo[k + db]
                                    if sv is not None and av is not None and bv is not None:
                                        if sv > av and sv > bv and val_close(sv, av + bv, 2, 0.015):
                                            matches.append((k, sv, av, bv))
                                if len(matches) >= 4:
                                    # Best dense window <= 20 cords
                                    best_span = []
                                    for idx_m in range(len(matches)):
                                        span = [m for m in matches[idx_m:] if m[0] - matches[idx_m][0] < 20]
                                        if len(span) > len(best_span):
                                            best_span = span
                                    if len(best_span) >= 4:
                                        k0, k1 = best_span[0][0], best_span[-1][0]
                                        span_both3 = sum(
                                            1 for k in range(k0, k1 + 1)
                                            if vs[k] is not None and vao[k + da] is not None and vbo[k + db] is not None
                                        )
                                        rate = len(best_span) / max(1, span_both3)
                                        big = sum(1 for _, sv, _, _ in best_span if sv >= 20)
                                        if big >= 3 and rate >= 0.60 and sum(sv for _, sv, _, _ in best_span) >= 200:
                                            sc = sum(math.log1p(sv) for _, sv, _, _ in best_span) * rate
                                            if best is None or sc > best["score"]:
                                                best = {
                                                    "mode": "cords",
                                                    "sup": q_sup["quipu_id"],
                                                    "a": q_a["quipu_id"],
                                                    "b": q_b["quipu_id"],
                                                    "orient": f"{oa}/{ob}",
                                                    "offsets": (k0, k0 + da, k0 + db),
                                                    "n_match": len(best_span),
                                                    "span_both3": span_both3,
                                                    "match_rate": rate,
                                                    "n_big20": big,
                                                    "sum_sup": sum(sv for _, sv, _, _ in best_span),
                                                    "score": sc,
                                                    "examples": best_span[:8],
                                                }
    return best


def lcs_close_pairs(seq_a, seq_b, abs_tol=2, rel_tol=0.005, deduction=0):
    na, nb = len(seq_a), len(seq_b)
    if na == 0 or nb == 0:
        return []
    b_sorted = sorted((v, j) for j, v in enumerate(seq_b))
    b_vals = [x[0] for x in b_sorted]

    matches_by_i = []
    for i, a in enumerate(seq_a):
        target = a - deduction
        if target < 20:
            continue
        tol = max(abs_tol, int(math.ceil(rel_tol * max(a, target))))
        lo = bisect.bisect_left(b_vals, target - tol)
        hi = bisect.bisect_right(b_vals, target + tol)
        if lo < hi:
            js = sorted(b_sorted[k][1] for k in range(lo, hi))
            matches_by_i.append((i, a, js))

    if len(matches_by_i) < 3:
        return []

    nodes = []
    for i, a, js in matches_by_i:
        w = math.log1p(a)
        for j in js[:6]:
            nodes.append((i, j, a, seq_b[j], w))

    m = len(nodes)
    dp = [nd[4] for nd in nodes]
    prev = [-1] * m
    for u in range(m):
        iu, ju, _, _, wu = nodes[u]
        best_p, best_v = -1, 0.0
        for p in range(u):
            ip, jp, _, _, _ = nodes[p]
            if ip < iu and jp < ju and dp[p] > best_v:
                best_v = dp[p]
                best_p = p
        if best_p != -1:
            dp[u] = best_v + wu
            prev[u] = best_p

    best_end = max(range(m), key=lambda u: dp[u])
    path = []
    cur = best_end
    while cur != -1:
        iu, ju, a, b, _ = nodes[cur]
        path.append((iu, a, ju, b))
        cur = prev[cur]
    path.reverse()
    return path


def score_m2_pair(q_det, q_sup):
    """M2: Group-sum (L1 or L2) of Q_det -> individual L1 cords (or group sums) of Q_sup."""
    sup_vals_f = [v for v in q_sup["pos_vals"] if v >= 20]
    if len(sup_vals_f) < 3:
        return None
    sup_vals_r = list(reversed(sup_vals_f))
    sup_gsums_f = [g["sum"] for g in q_sup["g_l1"] if g["n_known"] >= 2 and (g["sum"] or 0) >= 20]
    sup_gsums_r = list(reversed(sup_gsums_f))

    sources = []
    det_l1_g = [(g["gi"], g["sum"]) for g in q_det["g_l1"] if g["n_known"] >= 2 and (g["sum"] or 0) >= 20]
    if len(det_l1_g) >= 3:
        sources.append(("L1_grp", det_l1_g))
    det_l2_g = [(g["gi"], g["sum"]) for g in q_det["g_l2"] if g["n_l2_known"] >= 2 and (g["sum"] or 0) >= 20]
    if len(det_l2_g) >= 3:
        sources.append(("L2_grp", det_l2_g))
    if not sources:
        return None

    best = None
    for src_name, src_list in sources:
        src_vals = [v for _, v in src_list]
        # 1) d = 0 against sup L1 cords
        for orient, tgt in (("F", sup_vals_f), ("R", sup_vals_r)):
            path = lcs_close_pairs(src_vals, tgt, abs_tol=2, rel_tol=0.005, deduction=0)
            if len(path) >= 4:
                uniq_vals = len(set(p[1] for p in path))
                max_v = max(p[1] for p in path)
                if uniq_vals >= 3 and max_v >= 100:
                    raw_sc = sum(math.log1p(p[1]) for p in path)
                    norm_sc = raw_sc - 1.2 * math.log1p(len(tgt)) - 0.5 * math.log1p(len(src_vals))
                    if best is None or norm_sc > best["score"]:
                        best = {
                            "det": q_det["quipu_id"],
                            "sup": q_sup["quipu_id"],
                            "mode": f"{src_name}->L1_cord",
                            "deduction": 0,
                            "orient": orient,
                            "n_match": len(path),
                            "n_det_groups": len(src_vals),
                            "n_sup_cords": len(tgt),
                            "uniq_vals": uniq_vals,
                            "max_val": max_v,
                            "raw_score": raw_sc,
                            "score": norm_sc,
                            "matches": [(src_list[p[0]][0], p[1], p[3]) for p in path],
                        }

        # 2) Fixed deduction d >= 5
        diffs = Counter()
        for a in src_vals:
            if a < 60:
                continue
            seen_d = set()
            for b in sup_vals_f:
                d = a - b
                if 5 <= d <= 300 and b >= 40:
                    seen_d.add(d)
            for d in seen_d:
                diffs[d] += 1
        for d, cnt in diffs.most_common(2):
            if cnt < 4:
                break
            for orient, tgt in (("F", sup_vals_f), ("R", sup_vals_r)):
                path = lcs_close_pairs(src_vals, tgt, abs_tol=2, rel_tol=0.005, deduction=d)
                if len(path) >= 4:
                    uniq_vals = len(set(p[1] for p in path))
                    max_v = max(p[1] for p in path)
                    if uniq_vals >= 3 and max_v >= 100:
                        raw_sc = sum(math.log1p(p[1]) for p in path)
                        norm_sc = raw_sc - 1.2 * math.log1p(len(tgt)) - 0.5 * math.log1p(len(src_vals)) - 3.5
                        if best is None or norm_sc > best["score"]:
                            best = {
                                "det": q_det["quipu_id"],
                                "sup": q_sup["quipu_id"],
                                "mode": f"{src_name}->L1_cord(-{d})",
                                "deduction": d,
                                "orient": orient,
                                "n_match": len(path),
                                "n_det_groups": len(src_vals),
                                "n_sup_cords": len(tgt),
                                "uniq_vals": uniq_vals,
                                "max_val": max_v,
                                "raw_score": raw_sc,
                                "score": norm_sc,
                                "matches": [(src_list[p[0]][0], p[1], p[3]) for p in path],
                            }

        # 3) L1 group sums -> L1 group sums
        if src_name == "L1_grp" and len(sup_gsums_f) >= 4:
            for orient, tgt in (("F", sup_gsums_f), ("R", sup_gsums_r)):
                path = lcs_close_pairs(src_vals, tgt, abs_tol=2, rel_tol=0.005, deduction=0)
                if len(path) >= 4:
                    uniq_vals = len(set(p[1] for p in path))
                    max_v = max(p[1] for p in path)
                    if uniq_vals >= 3 and max_v >= 100:
                        raw_sc = sum(math.log1p(p[1]) for p in path)
                        norm_sc = raw_sc - 1.2 * math.log1p(len(tgt)) - 0.5 * math.log1p(len(src_vals))
                        if best is None or norm_sc > best["score"]:
                            best = {
                                "det": q_det["quipu_id"],
                                "sup": q_sup["quipu_id"],
                                "mode": "L1_grp->L1_grp",
                                "deduction": 0,
                                "orient": orient,
                                "n_match": len(path),
                                "n_det_groups": len(src_vals),
                                "n_sup_cords": len(tgt),
                                "uniq_vals": uniq_vals,
                                "max_val": max_v,
                                "raw_score": raw_sc,
                                "score": norm_sc,
                                "matches": [(src_list[p[0]][0], p[1], p[3]) for p in path],
                            }
    return best


def pearson_mre(a, b):
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    if da == 0 or db == 0:
        return 0.0, 1.0
    r = num / (da * db)
    errs = sorted(abs(x - y) / max(x, y) for x, y in zip(a, b))
    mre = errs[n // 2] if n % 2 == 1 else 0.5 * (errs[n // 2 - 1] + errs[n // 2])
    return r, mre


def is_nontrivial_seq(seq):
    if len(seq) < 4:
        return False
    cnt = Counter(seq)
    if len(cnt) < 3:
        return False
    if cnt.most_common(1)[0][1] / len(seq) > 0.60:
        return False
    if max(seq) < 20:
        return False
    return True


def score_m3_pair(qa, qb):
    """
    Separated M3:
      - M3a (contiguous window L>=5 r>0.99 MRE<=3% OR exact aligned run >=4 values>=20)
      - M3b (order-preserving LCS on values>=50 for spacer-intercalated mirrors like Incahuasi)
    Returns (hit_m3a, hit_m3b).
    """
    va, vb = qa["pos_vals"], qb["pos_vals"]
    na, nb = len(va), len(vb)
    if min(na, nb) < 4:
        return None, None

    best_win = None
    best_exact = None
    for orient, vbo in (("F", vb), ("R", list(reversed(vb)))):
        pos_b = defaultdict(list)
        for j, v in enumerate(vbo):
            if v >= 20:
                pos_b[v].append(j)
        checked_diag = set()
        for i, v in enumerate(va):
            if v < 20 or v not in pos_b:
                continue
            for j in pos_b[v]:
                d = j - i
                if d in checked_diag:
                    continue
                checked_diag.add(d)
                lo = max(0, -d)
                hi = min(na, nb - d)

                # Exact run on values >= 20
                cur_exact = []
                for k in range(lo, hi + 1):
                    if k < hi and va[k] == vbo[k + d]:
                        cur_exact.append((k, va[k]))
                    else:
                        big_ex = [x for x in cur_exact if x[1] >= 20]
                        if len(big_ex) >= 4 and len(set(x[1] for x in big_ex)) >= 3:
                            sc = sum(math.log1p(x[1]) for x in big_ex)
                            if best_exact is None or sc > best_exact["score"]:
                                best_exact = {
                                    "orient": orient,
                                    "n_exact_ge20": len(big_ex),
                                    "run_len": len(cur_exact),
                                    "score": sc,
                                    "vals": [x[1] for x in cur_exact[:12]],
                                }
                        cur_exact = []

                # Contiguous correlated window (L >= 5, r > 0.99, MRE <= 3%)
                run_start = None
                for k in range(lo, hi + 1):
                    ok = False
                    if k < hi:
                        a, b = va[k], vbo[k + d]
                        if abs(a - b) <= max(3, 0.15 * max(a, b)):
                            ok = True
                    if ok and run_start is None:
                        run_start = k
                    elif not ok and run_start is not None:
                        rlen = k - run_start
                        if rlen >= 5:
                            sa = va[run_start:k]
                            sb = vbo[run_start + d : k + d]
                            if is_nontrivial_seq(sa) and is_nontrivial_seq(sb):
                                r, mre = pearson_mre(sa, sb)
                                if r > 0.99 and mre <= 0.03:
                                    big20 = [x for x in sa if x >= 20]
                                    if len(set(big20)) >= 2:
                                        sc = sum(math.log1p(x) for x in sa)
                                        if best_win is None or sc > best_win["score"]:
                                            best_win = {
                                                "orient": orient,
                                                "L": rlen,
                                                "r": r,
                                                "mre": mre,
                                                "score": sc,
                                                "sa": sa[:10],
                                                "sb": sb[:10],
                                            }
                        run_start = None

    pair_key = tuple(sorted((qa["quipu_id"], qb["quipu_id"])))
    hit_m3a = None
    if best_win or best_exact:
        hit_m3a = {
            "a": qa["quipu_id"],
            "b": qb["quipu_id"],
            "known_h006": pair_key in H006_KNOWN_PAIRS,
            "win": best_win,
            "exact": best_exact,
            "score": max(best_win["score"] if best_win else 0.0, best_exact["score"] if best_exact else 0.0),
        }

    # M3b: Order-preserving LCS on values >= 50
    big_a = [v for v in va if v >= 50]
    big_b = [v for v in vb if v >= 50]
    hit_m3b = None
    if len(big_a) >= 5 and len(big_b) >= 5:
        best_lcs = None
        for orient, tgt in (("F", big_b), ("R", list(reversed(big_b)))):
            path = lcs_close_pairs(big_a, tgt, abs_tol=2, rel_tol=0.005, deduction=0)
            if len(path) >= 6 and len(set(p[1] for p in path)) >= 5:
                sc = sum(math.log1p(p[1]) for p in path) - 1.5 * math.log1p(len(big_a) * len(big_b))
                if best_lcs is None or sc > best_lcs["score"]:
                    best_lcs = {
                        "orient": orient,
                        "n_lcs": len(path),
                        "uniq": len(set(p[1] for p in path)),
                        "score": sc,
                        "pairs": [(p[1], p[3]) for p in path[:8]],
                    }
        if best_lcs:
            hit_m3b = {
                "a": qa["quipu_id"],
                "b": qb["quipu_id"],
                "known_h006": pair_key in H006_KNOWN_PAIRS,
                "lcs": best_lcs,
                "score": best_lcs["score"],
            }

    return hit_m3a, hit_m3b


def build_null_distributions(by_qid, folded_cache, n_per_bin=250, n_global=1000, n_triples=500):
    """
    Build BOTH global (1000 pairs) AND size-bin-matched (250 pairs per (bin_a, bin_b))
    inter-site null distributions from clean non-H002 khipus of DIFFERENT sites.
    """
    pool = sorted(
        [q for q in by_qid.values() if not q["is_h002_artifact"] and q["n_known"] >= 6 and q["site"] is not None],
        key=lambda q: q["quipu_id"],
    )
    by_bin = defaultdict(list)
    for q in pool:
        by_bin[q["sz_bin"]].append(q)

    null_m1b = []
    null_m2 = []
    null_m3a = []
    null_m3b = []
    bin_m1b = defaultdict(list)
    bin_m2 = defaultdict(list)
    bin_m3a = defaultdict(list)
    bin_m3b = defaultdict(list)

    # 1) Size-matched bin nulls (all 9 ordered bin pairs)
    for ba in (0, 1, 2):
        for bb in (0, 1, 2):
            pa, pb = by_bin[ba], by_bin[bb]
            na, nb = len(pa), len(pb)
            sampled, attempts = 0, 0
            while sampled < n_per_bin and attempts < n_per_bin * 10:
                attempts += 1
                qa = pa[int(RNG.integers(0, na))]
                qb = pb[int(RNG.integers(0, nb))]
                if qa["site"] == qb["site"]:
                    continue
                if tuple(sorted((qa["quipu_id"], qb["quipu_id"]))) in CATALOG_DUPLICATE_PAIRS:
                    continue
                sampled += 1
                r1b = score_m1b_pair(qa, qb, folded_cache)
                r2 = score_m2_pair(qa, qb)
                r3a, r3b = score_m3_pair(qa, qb)
                bin_m1b[(ba, bb)].append(r1b["score"] if r1b else 0.0)
                bin_m2[(ba, bb)].append(r2["score"] if r2 else 0.0)
                bin_m3a[(ba, bb)].append(r3a["score"] if r3a else 0.0)
                bin_m3b[(ba, bb)].append(r3b["score"] if r3b else 0.0)

    # 2) Global 1000 cross-site pairs
    n_pool = len(pool)
    sampled, attempts = 0, 0
    while sampled < n_global and attempts < n_global * 10:
        attempts += 1
        i, j = RNG.integers(0, n_pool, size=2)
        if i == j:
            continue
        qa, qb = pool[int(i)], pool[int(j)]
        if qa["site"] == qb["site"]:
            continue
        if tuple(sorted((qa["quipu_id"], qb["quipu_id"]))) in CATALOG_DUPLICATE_PAIRS:
            continue
        sampled += 1
        r1b = score_m1b_pair(qa, qb, folded_cache)
        r2 = score_m2_pair(qa, qb)
        r3a, r3b = score_m3_pair(qa, qb)
        null_m1b.append(r1b["score"] if r1b else 0.0)
        null_m2.append(r2["score"] if r2 else 0.0)
        null_m3a.append(r3a["score"] if r3a else 0.0)
        null_m3b.append(r3b["score"] if r3b else 0.0)

    # 3) M1a triples: 500 general + 500 sum-compatible cross-site triples
    null_m1a = []
    null_m1a_compat = []
    ts, att = 0, 0
    while ts < n_triples and att < n_triples * 20:
        att += 1
        idx = RNG.choice(n_pool, size=3, replace=False)
        qs, qa, qb = pool[int(idx[0])], pool[int(idx[1])], pool[int(idx[2])]
        if len({qs["site"], qa["site"], qb["site"]}) < 3:
            continue
        if qs["sum_l1"] < 150 or qa["sum_l1"] < 20 or qb["sum_l1"] < 20:
            continue
        ts += 1
        r1a = score_m1a_triple(qs, qa, qb)
        null_m1a.append(r1a["score"] if r1a else 0.0)

    cs, att = 0, 0
    while cs < n_triples and att < n_triples * 60:
        att += 1
        idx = RNG.choice(n_pool, size=3, replace=False)
        qs, qa, qb = pool[int(idx[0])], pool[int(idx[1])], pool[int(idx[2])]
        if len({qs["site"], qa["site"], qb["site"]}) < 3:
            continue
        if qs["sum_l1"] < 150 or qa["sum_l1"] < 20 or qb["sum_l1"] < 20:
            continue
        ratio = (qa["sum_l1"] + qb["sum_l1"]) / qs["sum_l1"]
        if not (0.65 <= ratio <= 1.45):
            continue
        if qa["max_val"] > 1.15 * qs["max_val"] or qb["max_val"] > 1.15 * qs["max_val"]:
            continue
        cs += 1
        r1a = score_m1a_triple(qs, qa, qb)
        null_m1a_compat.append(r1a["score"] if r1a else 0.0)

    return {
        "n_global": sampled,
        "n_per_bin": n_per_bin,
        "n_triples": ts,
        "n_triples_compat": cs,
        "m1b": np.array(null_m1b),
        "m2": np.array(null_m2),
        "m3a": np.array(null_m3a),
        "m3b": np.array(null_m3b),
        "m1a": np.array(null_m1a),
        "m1a_compat": np.array(null_m1a_compat),
        "bin_m1b": {k: np.array(v) for k, v in bin_m1b.items()},
        "bin_m2": {k: np.array(v) for k, v in bin_m2.items()},
        "bin_m3a": {k: np.array(v) for k, v in bin_m3a.items()},
        "bin_m3b": {k: np.array(v) for k, v in bin_m3b.items()},
    }


def emp_p(score, null_arr):
    if len(null_arr) == 0:
        return 1.0
    return float((1 + np.sum(null_arr >= score - 1e-12)) / (len(null_arr) + 1))


def scan_site(site_name, khipus, folded_cache, nulls):
    n = len(khipus)
    m1b_hits, m2_hits, m3a_hits, m3b_hits, m1a_hits = [], [], [], [], []

    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            qa, qb = khipus[i], khipus[j]
            pkey = tuple(sorted((qa["quipu_id"], qb["quipu_id"])))
            if pkey in CATALOG_DUPLICATE_PAIRS:
                continue
            bkey = (qa["sz_bin"], qb["sz_bin"])

            r1b = score_m1b_pair(qa, qb, folded_cache)
            if r1b:
                r1b["p_global"] = emp_p(r1b["score"], nulls["m1b"])
                r1b["p_size"] = emp_p(r1b["score"], nulls["bin_m1b"][bkey])
                m1b_hits.append(r1b)

            r2 = score_m2_pair(qa, qb)
            if r2:
                r2["p_global"] = emp_p(r2["score"], nulls["m2"])
                r2["p_size"] = emp_p(r2["score"], nulls["bin_m2"][bkey])
                m2_hits.append(r2)

            if i < j:
                r3a, r3b = score_m3_pair(qa, qb)
                if r3a:
                    r3a["p_global"] = emp_p(r3a["score"], nulls["m3a"])
                    r3a["p_size"] = emp_p(r3a["score"], nulls["bin_m3a"][bkey])
                    m3a_hits.append(r3a)
                if r3b:
                    r3b["p_global"] = emp_p(r3b["score"], nulls["m3b"])
                    r3b["p_size"] = emp_p(r3b["score"], nulls["bin_m3b"][bkey])
                    m3b_hits.append(r3b)

    # M1a triples (strict sum-compatible [0.65..1.45] + max_val filter)
    elig = [q for q in khipus if q["n_known"] >= 4 and q["sum_l1"] >= 20]
    ne = len(elig)
    for s_idx in range(ne):
        qs = elig[s_idx]
        if qs["sum_l1"] < 150:
            continue
        for a_idx in range(ne):
            if a_idx == s_idx:
                continue
            qa = elig[a_idx]
            if qa["max_val"] > 1.15 * qs["max_val"] or qa["sum_l1"] >= 1.2 * qs["sum_l1"]:
                continue
            for b_idx in range(a_idx + 1, ne):
                if b_idx == s_idx:
                    continue
                qb = elig[b_idx]
                if qb["max_val"] > 1.15 * qs["max_val"]:
                    continue
                ratio = (qa["sum_l1"] + qb["sum_l1"]) / qs["sum_l1"]
                if not (0.65 <= ratio <= 1.45):
                    continue
                if (
                    tuple(sorted((qs["quipu_id"], qa["quipu_id"]))) in CATALOG_DUPLICATE_PAIRS
                    or tuple(sorted((qs["quipu_id"], qb["quipu_id"]))) in CATALOG_DUPLICATE_PAIRS
                    or tuple(sorted((qa["quipu_id"], qb["quipu_id"]))) in CATALOG_DUPLICATE_PAIRS
                ):
                    continue
                r1a = score_m1a_triple(qs, qa, qb)
                if r1a:
                    r1a["p_global"] = emp_p(r1a["score"], nulls["m1a"])
                    r1a["p_size"] = emp_p(r1a["score"], nulls["m1a_compat"])
                    m1a_hits.append(r1a)

    for lst in (m1a_hits, m1b_hits, m2_hits, m3a_hits, m3b_hits):
        lst.sort(key=lambda x: -x["score"])

    return {
        "site": site_name,
        "n_khipus": n,
        "n_pairs": n * (n - 1) // 2,
        "m1a": m1a_hits,
        "m1b": m1b_hits,
        "m2": m2_hits,
        "m3a": m3a_hits,
        "m3b": m3b_hits,
    }


# ==============================================================================
# BLOCK 6D.2 — ANATOMY OF THE 42 REPEATED PROPORTIONAL TEMPLATES (H-009)
# ==============================================================================

SIMPLE_RATIOS = [
    ("1:1", 1.000),
    ("55:45(H/H)", 55.0 / 45.0),
    ("5:4", 1.250),
    ("4:3", 4.0 / 3.0),
    ("3:2", 1.500),
    ("2:1", 2.000),
    ("3:1", 3.000),
    ("4:1", 4.000),
]


def classify_ratio_label(r):
    if r < 1.0:
        r = 1.0 / r
    best_lbl, best_err = None, 1.0
    for lbl, target in SIMPLE_RATIOS:
        err = abs(r - target) / target
        if err <= 0.03 and err < best_err:
            best_lbl, best_err = lbl, err
    return best_lbl, best_err


def analyze_42_templates(cords_by_rec, by_qid):
    with open(H009_JSON) as f:
        h009 = json.load(f)
    rec_by_idx = {i: r for i, r in enumerate(h009["records"])}
    sig_list = [x for x in h009["repeated_proportions"]["results"] if x["p_FWER_twofamilies"] <= 0.05]

    results = []
    for rank, entry in enumerate(sig_list, 1):
        qid = entry["q"]
        rec_idx = entry["rec"]
        meta_r = rec_by_idx[entry["clean_index"]]
        m = entry["width"]
        g_indices = entry["group_indices"]
        n_groups = entry["n_groups"]

        all_c = cords_by_rec[(qid, rec_idx)]
        l1 = [c for c in all_c if c["okr_level"] == 1 and c["recorded_order"] is not None and c["recorded_order"] > 0]
        l1.sort(key=lambda c: (c["recorded_order"], c["cord_id"]))
        all_groups = [list(g) for _, g in itertools.groupby(l1, lambda c: c["okr_group_id"])]

        sel_groups = [all_groups[gi - 1] for gi in g_indices]
        V = np.array([[c["total_value"] for c in g] for g in sel_groups], dtype=float)
        P = V / V.sum(axis=1, keepdims=True)
        normmean = float(np.mean(np.sum(P * P, axis=1)))
        E0 = (1.0 - 1.0 / n_groups) * (normmean - 1.0 / m)
        var = normmean - float(np.sum(P.mean(axis=0) ** 2))
        coh_check = 1.0 - var / E0
        assert abs(coh_check - entry["coherence_score"]) < 1e-6, f"Coherence mismatch on {qid}"

        # All groups of width m (including those with NULLs)
        all_width_m = [g for g in all_groups if len(g) == m]
        n_width_m_with_null = sum(1 for g in all_width_m if any(c["total_value"] is None for c in g))
        null_pos_counts = [sum(1 for g in all_width_m if g[j]["total_value"] is None) for j in range(m)]

        # Mech 1: Intra-group summation / fixed deduction
        sum_pos_exact = [0] * m
        sum_pos_tol = [0] * m
        for row in V:
            tot = row.sum()
            for j in range(m):
                rest = tot - row[j]
                if rest > 0 and row[j] == rest:
                    sum_pos_exact[j] += 1
                if rest > 0 and abs(row[j] - rest) <= max(2.0, 0.01 * row[j]):
                    sum_pos_tol[j] += 1
        best_sum_pos = int(np.argmax(sum_pos_tol))
        frac_sum_exact = sum_pos_exact[best_sum_pos] / n_groups
        frac_sum_tol = sum_pos_tol[best_sum_pos] / n_groups

        const_cols = []
        for j in range(m):
            cnt = Counter(int(x) for x in V[:, j])
            val_mode, c_mode = cnt.most_common(1)[0]
            if c_mode / n_groups >= 0.50 and c_mode >= 3:
                const_cols.append((j, val_mode, c_mode, c_mode / n_groups))

        # Mech 2: Tabular matrix with summary group (column-by-column)
        summary_hit = None
        for i in range(n_groups):
            others = np.delete(V, i, axis=0).sum(axis=0)
            col_ok = [abs(V[i, j] - others[j]) <= max(2.0, 0.015 * max(V[i, j], others[j])) for j in range(m)]
            frac_col = sum(col_ok) / m
            tot_err = abs(V[i].sum() - others.sum()) / max(1.0, V[i].sum())
            if frac_col >= 0.75 and tot_err <= 0.02:
                summary_hit = {
                    "type": "G_resumen=Σ_todos_otros",
                    "summary_gi": g_indices[i],
                    "summary_local_idx": i,
                    "col_match_frac": frac_col,
                    "n_col_ok": sum(col_ok),
                    "tot_err": tot_err,
                    "summary_sum": float(V[i].sum()),
                    "others_sum": float(others.sum()),
                }
                break
        if summary_hit is None and n_groups <= 12:
            best_sub = None
            for i in range(n_groups):
                for a in range(n_groups):
                    for b in range(a + 2, n_groups + 1):
                        if a <= i < b:
                            continue
                        sub_sum = V[a:b].sum(axis=0)
                        col_ok = [abs(V[i, j] - sub_sum[j]) <= max(2.0, 0.015 * max(V[i, j], sub_sum[j])) for j in range(m)]
                        frac_col = sum(col_ok) / m
                        tot_err = abs(V[i].sum() - sub_sum.sum()) / max(1.0, V[i].sum())
                        if frac_col >= 0.75 and tot_err <= 0.02:
                            if best_sub is None or (b - a) > best_sub["n_addends"]:
                                best_sub = {
                                    "type": f"G_resumen=Σ_{b-a}_grupos",
                                    "summary_gi": g_indices[i],
                                    "summary_local_idx": i,
                                    "addends_gi": g_indices[a:b],
                                    "n_addends": b - a,
                                    "col_match_frac": frac_col,
                                    "n_col_ok": sum(col_ok),
                                    "tot_err": tot_err,
                                    "summary_sum": float(V[i].sum()),
                                    "others_sum": float(sub_sum.sum()),
                                }
            summary_hit = best_sub

        summary_null_p = None
        if summary_hit is not None:
            hits_null = 0
            B_m2 = 1000
            is_all = summary_hit["type"] == "G_resumen=Σ_todos_otros"
            for _ in range(B_m2):
                Vp = np.array([RNG.permutation(row) for row in V])
                found = False
                if is_all:
                    for i in range(n_groups):
                        others = np.delete(Vp, i, axis=0).sum(axis=0)
                        ok = sum(abs(Vp[i, j] - others[j]) <= max(2.0, 0.015 * max(Vp[i, j], others[j])) for j in range(m))
                        if ok / m >= 0.75 and abs(Vp[i].sum() - others.sum()) / max(1.0, Vp[i].sum()) <= 0.02:
                            found = True
                            break
                else:
                    i = summary_hit["summary_local_idx"]
                    for a in range(n_groups):
                        for b in range(a + 2, n_groups + 1):
                            if a <= i < b:
                                continue
                            sub_s = Vp[a:b].sum(axis=0)
                            ok = sum(abs(Vp[i, j] - sub_s[j]) <= max(2.0, 0.015 * max(Vp[i, j], sub_s[j])) for j in range(m))
                            if ok / m >= 0.75 and abs(Vp[i].sum() - sub_s.sum()) / max(1.0, Vp[i].sum()) <= 0.02:
                                found = True
                                break
                        if found:
                            break
                if found:
                    hits_null += 1
            summary_null_p = (1 + hits_null) / (B_m2 + 1)

        # Mech 3: Proportional scaling G_i ≈ k * G_j & simple ratios
        g_sums = V.sum(axis=1)
        pair_cvs, pair_sum_ratios, pair_exact_sim = [], [], []
        pair_ratio_labels = Counter()
        for i in range(n_groups):
            for j in range(i + 1, n_groups):
                valid = (V[i] > 0) & (V[j] > 0)
                if np.sum(valid) >= 2:
                    rats = V[i, valid] / V[j, valid]
                    mean_r = float(np.mean(rats))
                    pair_cvs.append(float(np.std(rats) / mean_r) if mean_r > 0 else float("inf"))
                sr = max(g_sums[i], g_sums[j]) / max(1e-9, min(g_sums[i], g_sums[j]))
                pair_sum_ratios.append(sr)
                lbl, _ = classify_ratio_label(sr)
                if lbl:
                    pair_ratio_labels[lbl] += 1
                pair_exact_sim.append(float(np.median(np.abs(V[i] - V[j]) / np.maximum(1.0, np.maximum(V[i], V[j])))))

        med_cv_ratio = float(np.median(pair_cvs)) if pair_cvs else float("nan")
        med_exact_diff = float(np.median(pair_exact_sim)) if pair_exact_sim else float("nan")
        frac_simple_ratios = sum(pair_ratio_labels.values()) / len(pair_sum_ratios) if pair_sum_ratios else 0.0
        sum_cv = float(np.std(g_sums) / np.mean(g_sums)) if np.mean(g_sums) > 0 else 0.0
        sum_max_min = float(np.max(g_sums) / max(1.0, np.min(g_sums)))
        consec_ratios = [
            round(max(g_sums[i], g_sums[i + 1]) / max(1.0, min(g_sums[i], g_sums[i + 1])), 3)
            for i in range(n_groups - 1)
        ]

        # Mech 4: Chromatic & constructive column template
        C_mat = [
            [c["color_pattern"] if c["color_pattern"] and c["color_status"] != "absent" else None for c in g]
            for g in sel_groups
        ]
        col_purities, col_modes = [], []
        for j in range(m):
            cs = [C_mat[i][j] for i in range(n_groups) if C_mat[i][j] is not None]
            if cs:
                cm, cnt = Counter(cs).most_common(1)[0]
                col_purities.append(cnt / len(cs))
                col_modes.append(cm)
            else:
                col_purities.append(float("nan"))
                col_modes.append("?")
        valid_pur = [p for p in col_purities if not math.isnan(p)]
        mean_col_purity = float(np.mean(valid_pur)) if valid_pur else float("nan")
        all_sel_colors = [c for row in C_mat for c in row if c is not None]
        n_distinct_colors = len(set(all_sel_colors))
        is_monochrome = (n_distinct_colors <= 1)

        if not is_monochrome and len(valid_pur) == m:
            B_col = 1000
            null_purs = np.empty(B_col)
            uniq_c = sorted(set(all_sel_colors))
            cmap = {c: idx + 1 for idx, c in enumerate(uniq_c)}
            C_int = np.array([[cmap.get(x, 0) for x in row] for row in C_mat], dtype=np.int32)
            for b in range(B_col):
                order = np.argsort(RNG.random((n_groups, m)), axis=1)
                Cp = np.take_along_axis(C_int, order, axis=1)
                p_sum = 0.0
                for j in range(m):
                    col = Cp[:, j]
                    col = col[col > 0]
                    if len(col):
                        _, counts = np.unique(col, return_counts=True)
                        p_sum += counts.max() / len(col)
                null_purs[b] = p_sum / m
            col_null_mean = float(np.mean(null_purs))
            col_perm_p = float((1 + np.sum(null_purs >= mean_col_purity - 1e-12)) / (B_col + 1))
            col_excess = (mean_col_purity - col_null_mean) / max(1e-9, 1.0 - col_null_mean)
        else:
            col_null_mean = mean_col_purity
            col_perm_p = 1.0
            col_excess = 0.0

        rv_mat = [[c["attachment"] if c["attachment"] in ("R", "V") else None for c in g] for g in sel_groups]
        sz_mat = [[c["kdir"] if c["kdir"] in ("S", "Z") else None for c in g] for g in sel_groups]

        def attr_stats(mat):
            flat = [x for row in mat for x in row if x is not None]
            if not flat:
                return None, None, False
            purs, modes = [], []
            for j in range(m):
                col = [mat[i][j] for i in range(n_groups) if mat[i][j] is not None]
                if col:
                    md, ct = Counter(col).most_common(1)[0]
                    purs.append(ct / len(col))
                    modes.append(md)
            return float(np.mean(purs)) if purs else None, Counter(flat).most_common(2), (len(set(modes)) >= 2)

        rv_pur, rv_cnt, rv_col_varies = attr_stats(rv_mat)
        sz_pur, sz_cnt, sz_col_varies = attr_stats(sz_mat)

        # Dominant mechanism classification
        tags = []
        if frac_sum_tol >= 0.50:
            dom = "A: Sumación/Deducción intra-grupo"
            if const_cols:
                tags.append(f"const_col#{const_cols[0][0]+1}={const_cols[0][1]}")
        elif summary_hit is not None:
            dom = "B: Matriz tabular con grupo-resumen"
            tags.append(summary_hit["type"])
        elif med_exact_diff <= 0.10 or (sum_cv <= 0.12 and med_cv_ratio <= 0.25):
            dom = "C1: Plantilla repetida fija (k≈1)"
        elif med_cv_ratio <= 0.25 and sum_max_min >= 1.35:
            dom = "C2: Escalamiento proporcional (G_i≈k·G_j)"
        else:
            dom = "D: Perfil posicional estructurado"

        if col_perm_p <= 0.01 and col_excess >= 0.30:
            tags.append(f"+Cromático(p={col_perm_p:.3f})")
        elif is_monochrome:
            tags.append("monocromo")
        if rv_col_varies:
            tags.append("+R/V_posicional")
        if sz_col_varies:
            tags.append("+S/Z_posicional")
        if const_cols and not dom.startswith("A:"):
            tags.append(f"col_const#{const_cols[0][0]+1}={const_cols[0][1]}")

        qinfo = by_qid.get(qid, {})
        results.append({
            "rank": rank,
            "q": qid,
            "rec": rec_idx,
            "alias": meta_r.get("alias") or qinfo.get("alias") or "",
            "site": meta_r.get("site") or qinfo.get("site") or "Desconocido",
            "archetype": entry["archetype"],
            "m": m,
            "n_groups": n_groups,
            "group_indices": g_indices,
            "coherence": entry["coherence_score"],
            "fwer": entry["p_FWER_twofamilies"],
            "mean_props": [round(x, 4) for x in entry["mean_proportions"]],
            "g_sums": [int(x) for x in g_sums],
            "sum_cv": sum_cv,
            "sum_max_min": sum_max_min,
            "best_sum_pos": best_sum_pos + 1,
            "frac_sum_exact": frac_sum_exact,
            "frac_sum_tol": frac_sum_tol,
            "const_cols": const_cols,
            "summary_hit": summary_hit,
            "summary_null_p": summary_null_p,
            "med_cv_ratio": med_cv_ratio,
            "med_exact_diff": med_exact_diff,
            "frac_simple_ratios": frac_simple_ratios,
            "ratio_labels": dict(pair_ratio_labels),
            "consec_ratios": consec_ratios[:6],
            "mean_col_purity": mean_col_purity,
            "col_null_mean": col_null_mean,
            "col_excess": col_excess,
            "col_perm_p": col_perm_p,
            "n_distinct_colors": n_distinct_colors,
            "col_modes": col_modes,
            "rv_pur": rv_pur,
            "rv_col_varies": rv_col_varies,
            "sz_pur": sz_pur,
            "sz_col_varies": sz_col_varies,
            "n_width_m_total": len(all_width_m),
            "n_width_m_with_null": n_width_m_with_null,
            "null_pos_counts": null_pos_counts,
            "dominant": dom,
            "tags": tags,
            "examples": [[int(x) for x in row] for row in V[:4]],
        })

    return results


def main():
    t0 = time.time()
    print(f"[6D] Loading corpus (read-only) with SEED={SEED}...", flush=True)
    by_qid, cords_by_rec, q_meta, okr_main = load_corpus()
    print(f"[6D] Loaded {len(by_qid)} unique khipus with L1 cords.", flush=True)

    folded_cache = {qid: build_folded_candidates(q) for qid, q in by_qid.items()}

    print("[6D.1] Building inter-site nulls (1000 global + 9x250 size-matched pairs + 500x2 triples)...", flush=True)
    nulls = build_null_distributions(by_qid, folded_cache, n_per_bin=250, n_global=1000, n_triples=500)
    print(
        f"[6D.1] Nulls ready in {time.time()-t0:.1f}s: "
        f"M1a_c q99={np.quantile(nulls['m1a_compat'], 0.99):.2f}, "
        f"M1b q99={np.quantile(nulls['m1b'], 0.99):.2f}, "
        f"M2 q99={np.quantile(nulls['m2'], 0.99):.2f}, "
        f"M3a q99={np.quantile(nulls['m3a'], 0.99):.2f}, "
        f"M3b q99={np.quantile(nulls['m3b'], 0.99):.2f}",
        flush=True,
    )

    puruchuco = sorted([q for q in by_qid.values() if q["site"] == "Puruchuco/Huaquerones"], key=lambda q: q["quipu_id"])
    incahuasi = sorted([q for q in by_qid.values() if q["site"] == "Incahuasi"], key=lambda q: q["quipu_id"])
    pachacamac = sorted([q for q in by_qid.values() if q["site"] == "Pachacamac" and not q["is_h002_artifact"]], key=lambda q: q["quipu_id"])
    ica = sorted([q for q in by_qid.values() if q["site"] in ("Ica", "Ica-Pisco (ambiguo)") and not q["is_h002_artifact"]], key=lambda q: q["quipu_id"])
    nazca = sorted([q for q in by_qid.values() if q["site"] == "Nazca" and not q["is_h002_artifact"]], key=lambda q: q["quipu_id"])
    armatambo = sorted([q for q in by_qid.values() if q["site"] == "Armatambo" and not q["is_h002_artifact"]], key=lambda q: q["quipu_id"])

    sites_plan = [
        ("Puruchuco/Huaquerones", puruchuco),
        ("Incahuasi", incahuasi),
        ("Pachacamac", pachacamac),
        ("Ica (+Ica-Pisco)", ica),
        ("Nazca", nazca),
        ("Armatambo", armatambo),
    ]

    site_results = {}
    for sname, slist in sites_plan:
        ts = time.time()
        n_clean = sum(1 for q in slist if q["is_h009_clean_phys"])
        res = scan_site(sname, slist, folded_cache, nulls)
        res["n_h009_clean"] = n_clean
        site_results[sname] = res
        c1a = sum(1 for x in res["m1a"] if x["p_size"] <= 0.01)
        c1b = sum(1 for x in res["m1b"] if x["p_size"] <= 0.01)
        c2 = sum(1 for x in res["m2"] if x["p_size"] <= 0.01)
        c3a = sum(1 for x in res["m3a"] if x["p_size"] <= 0.01)
        c3b = sum(1 for x in res["m3b"] if x["p_size"] <= 0.01)
        print(
            f"[6D.1] {sname:22s}: N={len(slist):2d} (clean={n_clean:2d}) in {time.time()-ts:4.1f}s | "
            f"p_size<=0.01: M1a={c1a:2d}, M1b={c1b:2d}, M2={c2:2d}, M3a={c3a:2d}, M3b={c3b:2d}",
            flush=True,
        )

    # Incahuasi L2 -> L1 direct check (with cross-site L2->L1 null!)
    print("[6D.1] Auditing Incahuasi direct L2->L1 links...", flush=True)
    inc_l2_links = []
    for qa in incahuasi:
        l2_pos = [c["total_value"] for c in qa["l2"] if c["total_value"] is not None and c["total_value"] >= 20]
        if len(l2_pos) < 4:
            continue
        for qb in incahuasi:
            if qa["quipu_id"] == qb["quipu_id"]:
                continue
            l1_pos = [v for v in qb["pos_vals"] if v >= 20]
            if len(l1_pos) < 4:
                continue
            best_p, best_o = [], "F"
            for o, tgt in (("F", l1_pos), ("R", list(reversed(l1_pos)))):
                p = lcs_close_pairs(l2_pos, tgt, abs_tol=2, rel_tol=0.005, deduction=0)
                if len(p) > len(best_p):
                    best_p, best_o = p, o
            if len(best_p) >= 6 and len(set(x[1] for x in best_p)) >= 5:
                sc = sum(math.log1p(x[1]) for x in best_p) - 1.5 * math.log1p(len(l2_pos) * len(l1_pos))
                if sc >= 15.0:
                    inc_l2_links.append({
                        "l2_src": qa["quipu_id"],
                        "l1_tgt": qb["quipu_id"],
                        "orient": best_o,
                        "n_match": len(best_p),
                        "uniq": len(set(x[1] for x in best_p)),
                        "score": sc,
                        "examples": [(x[1], x[3]) for x in best_p[:8]],
                    })
    inc_l2_links.sort(key=lambda x: -x["score"])

    # Block 6D.2
    print("[6D.2] Analyzing the 42 repeated proportional templates from H-009...", flush=True)
    t42 = analyze_42_templates(cords_by_rec, by_qid)
    dom_counts = Counter(x["dominant"] for x in t42)
    chrom_sig = sum(1 for x in t42 if x["col_perm_p"] <= 0.01 and x["col_excess"] >= 0.30)
    print(f"[6D.2] Classified 42 templates: {dict(dom_counts)} | Chromatic p<=0.01: {chrom_sig}/42", flush=True)

    # Save JSON
    ns = {
        "n_global": nulls["n_global"],
        "n_per_bin": nulls["n_per_bin"],
        "n_triples": nulls["n_triples"],
        "n_triples_compat": nulls["n_triples_compat"],
        "m1a_q99": float(np.quantile(nulls["m1a"], 0.99)),
        "m1a_max": float(np.max(nulls["m1a"])),
        "m1a_compat_q99": float(np.quantile(nulls["m1a_compat"], 0.99)),
        "m1a_compat_max": float(np.max(nulls["m1a_compat"])),
        "m1b_q99": float(np.quantile(nulls["m1b"], 0.99)),
        "m1b_max": float(np.max(nulls["m1b"])),
        "m2_q99": float(np.quantile(nulls["m2"], 0.99)),
        "m2_max": float(np.max(nulls["m2"])),
        "m3a_q99": float(np.quantile(nulls["m3a"], 0.99)),
        "m3a_max": float(np.max(nulls["m3a"])),
        "m3b_q99": float(np.quantile(nulls["m3b"], 0.99)),
        "m3b_max": float(np.max(nulls["m3b"])),
        "bin_q99": {
            det: {str(k): float(np.quantile(v, 0.99)) for k, v in nulls[f"bin_{det}"].items()}
            for det in ("m1b", "m2", "m3a", "m3b")
        },
        "bin_max": {
            det: {str(k): float(np.max(v)) for k, v in nulls[f"bin_{det}"].items()}
            for det in ("m1b", "m2", "m3a", "m3b")
        },
    }

    out_data = {
        "seed": SEED,
        "nulls_summary": ns,
        "site_results": {
            k: {
                "n_khipus": v["n_khipus"],
                "n_h009_clean": v["n_h009_clean"],
                "n_pairs": v["n_pairs"],
                "m1a_top": v["m1a"][:20],
                "m1b_top": v["m1b"][:25],
                "m2_top": v["m2"][:25],
                "m3a_top": v["m3a"][:25],
                "m3b_top": v["m3b"][:25],
            }
            for k, v in site_results.items()
        },
        "incahuasi_l2_direct": inc_l2_links[:15],
        "templates_42": t42,
    }
    OUT_JSON.write_text(
        json.dumps(
            out_data,
            ensure_ascii=False,
            indent=2,
            default=lambda o: o.item() if isinstance(o, np.generic) else o.tolist() if isinstance(o, np.ndarray) else str(o),
        )
    )

    # ==========================================================================
    # GENERATE MARKDOWN REPORT
    # ==========================================================================
    md = []
    md.append("# Ronda 6 — Frente 6D: Redes Inter-Quipu de Consolidación y Anatomía de las 42 Plantillas Proporcionales\n")
    md.append(
        f"> **Semilla fija:** `SEED = {SEED}` · **Acceso:** estrictamente solo lectura (`?mode=ro`, `PRAGMA query_only=ON`) sobre `medium/quipus.sqlite` y `large/quipus.sqlite` · **Reglas:** `NULL != 0` estricto; excluidos los `9` artefactos de `H-002` en el barrido limpio y los `2` duplicados de catálogo OKR confirmados en `H-006` (`QU0137↔QU0468`, `QU0118↔QU0458`).\n"
    )
    md.append("> **Script reproducible:** `analisis/17_redes_interquipu_y_plantillas.py` · **JSON estructurado:** `17_redes_interquipu_y_plantillas.json`\n")
    md.append("---\n")

    md.append("## Bloque 6D.1 — Detector Ciego (con Control Nulo Inter-Sitio Emparejado por Tamaño) de Redes de Consolidación Local → Estatal\n")
    md.append("### 1. Metodología ciega y calibración contra controles nulos inter-sitio\n")
    md.append("Diseñamos detectores completamente ciegos aplicados con idénticas reglas sobre seis archivos arqueológicos, respetando `NULL != 0` en todo momento:\n")
    md.append("1. **`M1a` (Suma columna-a-columna de 2 quipus hacia 1 superior):** `Q_sup[k] ≈ Q_a[k] + Q_b[k]` (`max(±2, ±1.5%)`, `≥ 4` posiciones no nulas alineadas con `Q_sup > max(Q_a, Q_b)`, `≥ 3` valores `≥ 20`, tasa `≥ 60%` en ventana `≤ 20` cuerdas, tanto en sumas de grupo como en cuerdas L1, con filtro de compatibilidad global `Σ_a + Σ_b ∈ [0.65, 1.45]·Σ_sup`).\n")
    md.append("2. **`M1b` (Plegado columna-a-columna de `K ≥ 2` secciones paralelas de `Q_det` hacia `Q_sup`):** descubre automáticamente bloques/secciones repetidas dentro de `Q_det` (por ancho de grupo `W`, secciones mayores `≥ 10` cuerdas, super-secciones terminadas en picos o alineamiento por picos `≥ 25`), suma cada columna solo donde `n_contrib ≥ 2` no nulos (`NULL` nunca vale `0`), y contrasta el vector plegado contra ventanas contiguas de `Q_sup` (`≥ 4` aciertos, tasa `≥ 55%`).\n")
    md.append("3. **`M2` (Consolidación suma de grupo L1 o L2 `→` cuerda o suma de grupo):** las sumas de grupos L1 (o de subsidiarias L2 por grupo L1) de `Q_det` (`≥ 2` cuerdas no nulas, suma `≥ 20`) reaparecen en orden preservado (`LCS`) como cuerdas L1 (o sumas de grupo) de `Q_sup`, exactas (`±2`/`±0.5%`) o tras una deducción fija `d ∈ [5, 300]` (`score` penalizado por `log(len_tgt)` y `log(len_src)`).\n")
    md.append("4. **`M3a` (Espejo/duplicado contiguo):** ventana contigua de `≥ 5` cuerdas con `r > 0.99` y `MRE ≤ 3%`, o `≥ 4` coincidencias exactas seguidas en valores `≥ 20`.\n")
    md.append("5. **`M3b` (Espejo `LCS` con espaciadores intercalados):** subsecuencia creciente `LCS` de `≥ 6` valores `≥ 50` (`≥ 5` distintos, `±2`/`±0.5%`), diseñado para detectar pares paralelos con cuerdas de impuesto intercaladas (tipo Incahuasi).\n")

    md.append("#### Calibración del control nulo inter-sitio (`SEED = 2026112807`)\n")
    md.append("Además de `1 000` pares globales inter-sitio y `500 + 500` tríos inter-sitio, construimos **9 estratos emparejados por tamaño** (`S: <30`, `M: 30–79`, `L: ≥80` cuerdas conocidas; `250` pares inter-sitio por cada par de estratos = **`2 250` pares estratificados adicionales**), de modo que los quipus grandes (p. ej. 100–300 cuerdas en Incahuasi o Pachacamac) se comparan estrictamente contra pares inter-sitio de su **mismo tamaño** (`p_size`).\n")
    md.append("| Detector | Muestra nula inter-sitio | Tasa score > 0 | Global `q99` | Global `max` | Estrato grande `(L,L)` `q99` (`max`) |")
    md.append("|---|---:|---:|---:|---:|---:|")
    for label, g_arr, b_key, n_s in [
        ("`M1a` (tríos generales)", nulls["m1a"], None, ns["n_triples"]),
        ("`M1a` (tríos sum-compatibles)", nulls["m1a_compat"], None, ns["n_triples_compat"]),
        ("`M1b` (plegado secciones `Q_det → Q_sup`)", nulls["m1b"], "m1b", ns["n_global"]),
        ("`M2` (sumas grupo L1/L2 `→` cuerdas)", nulls["m2"], "m2", ns["n_global"]),
        ("`M3a` (espejo contiguo `r>0.99` / exacto)", nulls["m3a"], "m3a", ns["n_global"]),
        ("`M3b` (espejo `LCS ≥ 6` valores `≥ 50`)", nulls["m3b"], "m3b", ns["n_global"]),
    ]:
        ll_str = "—"
        if b_key:
            ll_arr = nulls[f"bin_{b_key}"][(2, 2)]
            ll_str = f"**{np.quantile(ll_arr, 0.99):.2f}** ({np.max(ll_arr):.2f})"
        md.append(
            f"| {label} | {n_s} | {100*np.mean(g_arr>0):.2f}% | **{np.quantile(g_arr, 0.99):.2f}** | {np.max(g_arr):.2f} | {ll_str} |"
        )
    md.append("")

    # --- Puruchuco Positive Control ---
    md.append("### 2. Control Positivo — Archivo Completo de Puruchuco / Huaquerones\n")
    n_huaq = sum(1 for q in puruchuco if "huaqueron" in norm_text(q["provenance"]))
    n_puru = len(puruchuco) - n_huaq
    md.append(
        f"En `large/quipus.sqlite`, el archivo de **Puruchuco / Huaquerones** (`QU0284`–`QU0306`, `UR060`–`UR082`) consta de **`{len(puruchuco)}` quipus con cuerdas L1**: **`{n_huaq}`** etiquetados como `Huaquerones` y **`{n_puru}`** como `Puruchuco` (`QU0287/UR063`, `QU0292/UR068`, `QU0297/UR073`, `QU0301/UR077`). *(Nota: `QU0388/UR165` está en el Museo de Puruchuco pero su procedencia declarada es `La Molina`, por lo que se mantiene separado).*\n"
    )
    md.append("| `quipu_id` | `INV` (`OKR`) | Procedencia | `MUSEUM_NUM` | `n_l1` (`subs`) | Grupos | Conoc. | `Σ L1` | `%B` | Integridad | Colores dom. |")
    md.append("|---|---|---|---|---:|---:|---:|---:|---:|---|---|")
    for q in puruchuco:
        flag = "OK" if q["is_h009_clean_phys"] else ("Pequeño(<12)" if q["n_l1"] < 12 else "Frag/Term")
        cols_str = ", ".join(f"{c}({n})" for c, n in q["top_colors"][:3]) or "—"
        md.append(
            f"| `{q['quipu_id']}` | `{q['inv_num']}` (`{q['okr_num']}`) | {q['provenance'] or 'Puruchuco'} | `{q['museum_num']}` | {q['n_l1']} ({q['n_subs']}) | {q['n_groups']} | {q['n_known']} | {q['sum_l1']:,} | {100*q['pct_broken']:.0f}% | {flag} | {cols_str} |"
        )
    md.append("")

    pr = site_results["Puruchuco/Huaquerones"]
    md.append("#### Redescubrimiento ciego de la jerarquía de 3 niveles de Puruchuco (Urton & Brezine 2005)\n")
    sig_p_m1b = [h for h in pr["m1b"] if h["p_size"] <= 0.01]
    md.append(f"**Detector `M1b` (plegado columna-a-columna de secciones `Q_det → Q_sup`, `p_size ≤ 0.01`):** **`{len(sig_p_m1b)}` enlaces descubiertos de forma ciega:**\n")
    if sig_p_m1b:
        md.append("| `Q_det` (`INV`) → `Q_sup` (`INV`) | Método ciego | `K`×`W` | Aciertos / comunes | `Σ` acertado | Score | `p_size` | `p_global` | Muestra `(plegado → sup)` |")
        md.append("|---|---|---|---:|---:|---:|---:|---:|---|")
        for h in sig_p_m1b:
            qd, qs = by_qid[h["det"]], by_qid[h["sup"]]
            ex = "; ".join(f"{a}→{b}" for _, a, b in h["examples"][:6])
            md.append(
                f"| `{h['det']}` (`{qd['inv_num']}`) → `{h['sup']}` (`{qs['inv_num']}`) | `{h['method']}` | {h['K']}×{h['W']} ({h['orient']}) | {h['n_match']}/{h['both_nonnull']} ({100*h['match_rate']:.0f}%) | {h['sum_matched']:,} | **{h['score']:.2f}** | **`{h['p_size']:.4f}`** | `{h['p_global']:.4f}` | `{ex}` |"
            )
    md.append("")

    sig_p_m3a = [h for h in pr["m3a"] if h["p_size"] <= 0.01]
    md.append(f"**Detector `M3a` (espejos/duplicados contiguos en Puruchuco, `p_size ≤ 0.01`):** **`{len(sig_p_m3a)}` pares:**\n")
    if sig_p_m3a:
        md.append("| Par (`INV`) | ¿H-006? | Score | `p_size` | `p_global` | Evidencia |")
        md.append("|---|---|---:|---:|---:|---|")
        for h in sig_p_m3a:
            qa, qb = by_qid[h["a"]], by_qid[h["b"]]
            ev = []
            if h["win"]:
                ev.append(f"win L={h['win']['L']} r={h['win']['r']:.4f} MRE={100*h['win']['mre']:.2f}% ({h['win']['orient']})")
            if h["exact"]:
                ev.append(f"exact≥20={h['exact']['n_exact_ge20']} ({h['exact']['orient']}) vals={h['exact']['vals'][:6]}")
            md.append(
                f"| `{h['a']}` (`{qa['inv_num']}`) ↔ `{h['b']}` (`{qb['inv_num']}`) | {'Sí' if h['known_h006'] else '**NUEVO**'} | **{h['score']:.2f}** | **`{h['p_size']:.4f}`** | `{h['p_global']:.4f}` | {'; '.join(ev)} |"
            )
    md.append("")

    sig_p_m1a = [h for h in pr["m1a"] if h["p_size"] <= 0.01]
    sig_p_m2 = [h for h in pr["m2"] if h["p_size"] <= 0.01]
    md.append(f"**Otros detectores en Puruchuco (`p_size ≤ 0.01`):** `M1a` = `{len(sig_p_m1a)}`, `M2` = `{len(sig_p_m2)}`, `M3b` = `{sum(1 for h in pr['m3b'] if h['p_size'] <= 0.01)}`.")
    for h in sig_p_m1a[:5]:
        qs, qa, qb = by_qid[h["sup"]], by_qid[h["a"]], by_qid[h["b"]]
        md.append(f"- `M1a`: `{h['sup']}` (`{qs['inv_num']}`) ≈ `{h['a']}` (`{qa['inv_num']}`) + `{h['b']}` (`{qb['inv_num']}`) [{h['mode']}]: `n={h['n_match']}`, score `{h['score']:.2f}`, `p_compat={h['p_size']:.4f}`, ex `{h['examples'][:4]}`")
    for h in sig_p_m2[:5]:
        qd, qs = by_qid[h["det"]], by_qid[h["sup"]]
        md.append(f"- `M2`: `{h['det']}` (`{qd['inv_num']}`) → `{h['sup']}` (`{qs['inv_num']}`) [{h['mode']}]: `n={h['n_match']}`, score `{h['score']:.2f}`, `p_size={h['p_size']:.4f}`, ex `{h['matches'][:5]}`")
    md.append("")

    # --- Incahuasi Complete Map ---
    md.append("### 3. Mapa Completo de la Red de Incahuasi (`29` quipus decodificados, `406` pares)\n")
    n_inc_frag = sum(1 for q in incahuasi if not q["is_h009_clean_phys"])
    md.append(
        f"Barrido exhaustivo sobre los **`29` quipus decodificados** (`QU0476`–`QU0504`, `UR255`–`UR280`; `{len(incahuasi)-n_inc_frag}` íntegros H-009, `{n_inc_frag}` con `%B+unk > 25%` o `n<12`). Cada vínculo está calibrado contra su **estrato nulo inter-sitio emparejado por tamaño (`p_size`)**.\n"
    )
    ir = site_results["Incahuasi"]

    sig_i_m2 = [h for h in ir["m2"] if h["p_size"] <= 0.01]
    md.append(f"#### 3.1 Vínculos jerárquicos `M2` en Incahuasi (`p_size ≤ 0.01`: `{len(sig_i_m2)}` enlaces)\n")
    if sig_i_m2:
        md.append("| `Q_det` (`INV`, `%B`) → `Q_sup` (`INV`, `%B`) | Modo | `n` grupos | `d` | Score | `p_size` | `p_global` | Coincidencias `(G_i, Σ_det, v_sup)` |")
        md.append("|---|---|---:|---:|---:|---:|---:|---|")
        for h in sig_i_m2[:20]:
            qd, qs = by_qid[h["det"]], by_qid[h["sup"]]
            ex = "; ".join(f"G{g}:{a}→{b}" for g, a, b in h["matches"][:6])
            md.append(
                f"| `{h['det']}` (`{qd['inv_num']}`, {100*qd['pct_broken']:.0f}%B) → `{h['sup']}` (`{qs['inv_num']}`, {100*qs['pct_broken']:.0f}%B) | `{h['mode']}` ({h['orient']}) | {h['n_match']}/{h['n_det_groups']} | {h['deduction']} | **{h['score']:.2f}** | **`{h['p_size']:.4f}`** | `{h['p_global']:.4f}` | `{ex}` |"
            )
    else:
        md.append("*Ningún hit `M2` con `p_size ≤ 0.01`.*\n")
    md.append("")

    sig_i_m3a = [h for h in ir["m3a"] if h["p_size"] <= 0.01]
    sig_i_m3b = [h for h in ir["m3b"] if h["p_size"] <= 0.01]
    md.append(f"#### 3.2 Vínculos espejo / doble contabilidad `M3a` (`{len(sig_i_m3a)}`) y `M3b` (`{len(sig_i_m3b)}`) en Incahuasi (`p_size ≤ 0.01`)\n")
    combined_m3_inc = []
    seen_p = set()
    for kind, lst in (("M3a", sig_i_m3a), ("M3b", sig_i_m3b)):
        for h in lst:
            pk = tuple(sorted((h["a"], h["b"])))
            combined_m3_inc.append((kind, pk in seen_p, h))
            seen_p.add(pk)
    if combined_m3_inc:
        md.append("| Detector | Par (`INV`, `%B`) | ¿H-006? | Score | `p_size` | `p_global` | Evidencia |")
        md.append("|---|---|---|---:|---:|---:|---|")
        for kind, _, h in combined_m3_inc[:25]:
            qa, qb = by_qid[h["a"]], by_qid[h["b"]]
            ev = []
            if h.get("win"):
                ev.append(f"win L={h['win']['L']} r={h['win']['r']:.4f} MRE={100*h['win']['mre']:.2f}% ({h['win']['orient']})")
            if h.get("exact"):
                ev.append(f"exact≥20={h['exact']['n_exact_ge20']} ({h['exact']['orient']})")
            if h.get("lcs"):
                ev.append(f"LCS≥50={h['lcs']['n_lcs']} uniq={h['lcs']['uniq']} ({h['lcs']['orient']}) ex={h['lcs']['pairs'][:4]}")
            md.append(
                f"| `{kind}` | `{h['a']}` (`{qa['inv_num']}`, {100*qa['pct_broken']:.0f}%B) ↔ `{h['b']}` (`{qb['inv_num']}`, {100*qb['pct_broken']:.0f}%B) | {'Sí' if h['known_h006'] else '**NUEVO**'} | **{h['score']:.2f}** | **`{h['p_size']:.4f}`** | `{h['p_global']:.4f}` | {'; '.join(ev)} |"
            )
    md.append("")

    sig_i_m1b = [h for h in ir["m1b"] if h["p_size"] <= 0.01]
    sig_i_m1a = [h for h in ir["m1a"] if h["p_size"] <= 0.01]
    md.append("#### 3.3 Plegado `M1b`, adición multi-quipu `M1a` y vínculos directos `L2 → L1` en Incahuasi\n")
    md.append(f"- **`M1b` (`p_size ≤ 0.01`):** `{len(sig_i_m1b)}` hits.")
    for h in sig_i_m1b[:8]:
        qd, qs = by_qid[h["det"]], by_qid[h["sup"]]
        md.append(f"  - `{h['det']}` (`{qd['inv_num']}`) → `{h['sup']}` (`{qs['inv_num']}`): `{h['method']}`, `n={h['n_match']}/{h['both_nonnull']}`, score `{h['score']:.2f}`, `p_size={h['p_size']:.4f}`, ex `{[(a,b) for _,a,b in h['examples'][:5]]}`")
    md.append(f"- **`M1a` (`p_compat ≤ 0.01`):** `{len(sig_i_m1a)}` hits.")
    for h in sig_i_m1a[:8]:
        qs, qa, qb = by_qid[h["sup"]], by_qid[h["a"]], by_qid[h["b"]]
        md.append(f"  - `{h['sup']}` (`{qs['inv_num']}`) ≈ `{h['a']}` (`{qa['inv_num']}`) + `{h['b']}` (`{qb['inv_num']}`): `{h['mode']}`, `n={h['n_match']}`, score `{h['score']:.2f}`, `p_compat={h['p_size']:.4f}`, ex `{h['examples'][:4]}`")
    md.append(f"- **Vínculos directos `L2 → L1` (`LCS ≥ 6` valores `≥ 20`, score `≥ 15`):** `{len(inc_l2_links)}` candidatos.")
    for h in inc_l2_links[:8]:
        qs, qt = by_qid[h["l2_src"]], by_qid[h["l1_tgt"]]
        md.append(f"  - `L2({h['l2_src']}/{qs['inv_num']})` → `L1({h['l1_tgt']}/{qt['inv_num']})`: `n={h['n_match']}` (uniq={h['uniq']}, {h['orient']}), score `{h['score']:.2f}`, ex `{h['examples'][:5]}`")
    md.append("")

    # --- Blind Sweep across Major Museum Archives ---
    md.append("### 4. Barrido Ciego en los Demás Grandes Archivos de Museo (Pachacamac, Ica, Nazca, Armatambo)\n")
    md.append("Tabla comparativa unificada con el mismo detector ciego y umbral calibrado **`p_size ≤ 0.01`** (excluidos los 9 artefactos de `H-002` y los 2 duplicados de catálogo OKR):\n")
    md.append("| Archivo / Sitio | `N` (sin H-002) | `N` limpio H-009 | Pares | `M1a` (`p≤0.01`) | `M1b` (`p≤0.01`) | `M2` (`p≤0.01`) | `M3a` (`p≤0.01`) [nuevos/H-006] | `M3b` (`p≤0.01`) [nuevos/H-006] |")
    md.append("|---|---:|---:|---:|---:|---:|---:|---|---|")
    for sname in ["Puruchuco/Huaquerones", "Incahuasi", "Pachacamac", "Ica (+Ica-Pisco)", "Nazca", "Armatambo"]:
        r = site_results[sname]
        c1a = sum(1 for x in r["m1a"] if x["p_size"] <= 0.01)
        c1b = sum(1 for x in r["m1b"] if x["p_size"] <= 0.01)
        c2 = sum(1 for x in r["m2"] if x["p_size"] <= 0.01)
        s3a = [x for x in r["m3a"] if x["p_size"] <= 0.01]
        s3b = [x for x in r["m3b"] if x["p_size"] <= 0.01]
        md.append(
            f"| **{sname}** | {r['n_khipus']} | {r['n_h009_clean']} | {r['n_pairs']:,} | {c1a} | {c1b} | {c2} | {len(s3a)} (`{sum(not x['known_h006'] for x in s3a)}`/`{sum(x['known_h006'] for x in s3a)}`) | {len(s3b)} (`{sum(not x['known_h006'] for x in s3b)}`/`{sum(x['known_h006'] for x in s3b)}`) |"
        )
    md.append("")

    for idx_s, sname in enumerate(["Pachacamac", "Ica (+Ica-Pisco)", "Nazca", "Armatambo"], 1):
        r = site_results[sname]
        s1a = [x for x in r["m1a"] if x["p_size"] <= 0.01]
        s1b = [x for x in r["m1b"] if x["p_size"] <= 0.01]
        s2 = [x for x in r["m2"] if x["p_size"] <= 0.01]
        s3a = [x for x in r["m3a"] if x["p_size"] <= 0.01]
        s3b = [x for x in r["m3b"] if x["p_size"] <= 0.01]
        md.append(f"#### 4.{idx_s} Auditoría detallada en **{sname}** (`N = {r['n_khipus']}`, `N_limpio = {r['n_h009_clean']}`, pares = `{r['n_pairs']:,}`)\n")
        if not (s1a or s1b or s2 or s3a or s3b):
            md.append("- **Resultado negativo limpio:** ningún candidato alcanzó `p_size ≤ 0.01` en ninguno de los detectores.\n")
            continue
        if s1a:
            md.append(f"- **`M1a` (`{len(s1a)}` hits con `p_compat ≤ 0.01`; top 6):**")
            for h in s1a[:6]:
                qs, qa, qb = by_qid[h["sup"]], by_qid[h["a"]], by_qid[h["b"]]
                flag = "**>MAX_NULO**" if h["score"] > ns["m1a_compat_max"] else "≤max_nulo"
                md.append(f"  - `{h['sup']}` (`{qs['inv_num']}`) ≈ `{h['a']}` (`{qa['inv_num']}`) + `{h['b']}` (`{qb['inv_num']}`) [{h['mode']}]: `n={h['n_match']}`, rate=`{100*h['match_rate']:.0f}%`, score=`{h['score']:.2f}` ({flag}), `p_compat={h['p_size']:.4f}`, ex=`{h['examples'][:4]}`")
        if s1b:
            md.append(f"- **`M1b` (`{len(s1b)}` hits con `p_size ≤ 0.01`; top 6):**")
            for h in s1b[:6]:
                qd, qs = by_qid[h["det"]], by_qid[h["sup"]]
                bmax = float(np.max(nulls["bin_m1b"][(qd["sz_bin"], qs["sz_bin"])]))
                flag = "**>MAX_BIN**" if h["score"] > bmax else "≤max_bin"
                md.append(f"  - `{h['det']}` (`{qd['inv_num']}`) → `{h['sup']}` (`{qs['inv_num']}`) [{h['method']}]: `n={h['n_match']}/{h['both_nonnull']}`, score=`{h['score']:.2f}` ({flag}), `p_size={h['p_size']:.4f}`, ex=`{[(a,b) for _,a,b in h['examples'][:5]]}`")
        if s2:
            md.append(f"- **`M2` (`{len(s2)}` hits con `p_size ≤ 0.01`; top 6):**")
            for h in s2[:6]:
                qd, qs = by_qid[h["det"]], by_qid[h["sup"]]
                bmax = float(np.max(nulls["bin_m2"][(qd["sz_bin"], qs["sz_bin"])]))
                flag = "**>MAX_BIN**" if h["score"] > bmax else "≤max_bin"
                md.append(f"  - `{h['det']}` (`{qd['inv_num']}`) → `{h['sup']}` (`{qs['inv_num']}`) [{h['mode']}]: `n={h['n_match']}/{h['n_det_groups']}`, score=`{h['score']:.2f}` ({flag}), `p_size={h['p_size']:.4f}`, ex=`{h['matches'][:5]}`")
        if s3a:
            md.append(f"- **`M3a` (espejos contiguos, `{len(s3a)}` hits con `p_size ≤ 0.01`; top 8):**")
            for h in s3a[:8]:
                qa, qb = by_qid[h["a"]], by_qid[h["b"]]
                tag = "[H-006]" if h["known_h006"] else "**[NUEVO]**"
                ev = []
                if h["win"]:
                    ev.append(f"win L={h['win']['L']} r={h['win']['r']:.4f} MRE={100*h['win']['mre']:.1f}%")
                if h["exact"]:
                    ev.append(f"exact≥20={h['exact']['n_exact_ge20']} ex={h['exact']['vals'][:6]}")
                md.append(f"  - `{h['a']}` (`{qa['inv_num']}`) ↔ `{h['b']}` (`{qb['inv_num']}`) {tag}: score=`{h['score']:.2f}`, `p_size={h['p_size']:.4f}` · {'; '.join(ev)}")
        if s3b:
            md.append(f"- **`M3b` (espejos LCS, `{len(s3b)}` hits con `p_size ≤ 0.01`; top 6):**")
            for h in s3b[:6]:
                qa, qb = by_qid[h["a"]], by_qid[h["b"]]
                tag = "[H-006]" if h["known_h006"] else "**[NUEVO]**"
                md.append(f"  - `{h['a']}` (`{qa['inv_num']}`) ↔ `{h['b']}` (`{qb['inv_num']}`) {tag}: LCS≥50=`{h['lcs']['n_lcs']}` (uniq={h['lcs']['uniq']}), score=`{h['score']:.2f}`, `p_size={h['p_size']:.4f}`, ex=`{h['lcs']['pairs'][:5]}`")
        md.append("")

    # ------------------------------------------------------------------
    # SECTION 6D.2
    # ------------------------------------------------------------------
    md.append("---\n")
    md.append("## Bloque 6D.2 — Anatomía Operativa Completa de las 42 \"Plantillas Proporcionales Repetidas\" (H-009)\n")
    md.append("Reconstrucción exacta de los `G` grupos completos de ancho ganador `m` para las **42 fichas significativas** (`p_FWER_twofamilies ≤ 0.05`) de `09_clustering_geografia_y_tasas.json` (verificación numérica exacta `|Δcoherencia| < 10⁻⁶` en 42/42 fichas).\n")

    md.append("### 1. Clasificación cuantitativa por mecanismo operativo dominante\n")
    md.append("| Mecanismo dominante | Fichas (`N=42`) | `%` | Con plantilla cromática (`p_perm ≤ 0.01`, `exc ≥ 0.30`) | Fichas |")
    md.append("|---|---:|---:|---:|---|")
    for mech in [
        "A: Sumación/Deducción intra-grupo",
        "B: Matriz tabular con grupo-resumen",
        "C1: Plantilla repetida fija (k≈1)",
        "C2: Escalamiento proporcional (G_i≈k·G_j)",
        "D: Perfil posicional estructurado",
    ]:
        sub = [x for x in t42 if x["dominant"] == mech]
        c_sig = sum(1 for x in sub if x["col_perm_p"] <= 0.01 and x["col_excess"] >= 0.30)
        ex_qs = ", ".join(f"`{x['q']}`" for x in sub[:8]) + ("…" if len(sub) > 8 else "") if sub else "—"
        md.append(f"| **{mech}** | {len(sub)} | {100*len(sub)/len(t42):.1f}% | {c_sig}/{len(sub)} | {ex_qs} |")
    md.append("")

    n_sum_intra = sum(1 for x in t42 if x["frac_sum_tol"] >= 0.50)
    n_tab_res = sum(1 for x in t42 if x["summary_hit"] is not None)
    n_chrom_sig = sum(1 for x in t42 if x["col_perm_p"] <= 0.01 and x["col_excess"] >= 0.30)
    n_mono = sum(1 for x in t42 if x["n_distinct_colors"] <= 1)
    n_rv_var = sum(1 for x in t42 if x["rv_col_varies"])
    n_sz_var = sum(1 for x in t42 if x["sz_col_varies"])
    n_null_extra = sum(1 for x in t42 if x["n_width_m_with_null"] > 0)
    ratio_agg = Counter()
    for x in t42:
        for k, v in x["ratio_labels"].items():
            ratio_agg[k] += v

    md.append("**Resumen de los 4 ejes diagnósticos en las 42 plantillas:**\n")
    md.append(f"- **Eje 1 (Sumación/deducción intra-grupo `pos_k = Σ resto` en `≥ 50%` de grupos):** **`{n_sum_intra}/42`** fichas.\n")
    md.append(f"- **Eje 2 (Matriz tabular con grupo-resumen columna-a-columna `G_res = Σ otros`):** **`{n_tab_res}/42`** fichas (calibradas con 1 000 permutaciones intra-grupo).\n")
    md.append(f"- **Eje 3 (Escalamiento proporcional `G_i ≈ k·G_j` y ratios simples entre sumas de grupo):** `{dom_counts['C1: Plantilla repetida fija (k≈1)']}` copias fijas (`k ≈ 1`) y `{dom_counts['C2: Escalamiento proporcional (G_i≈k·G_j)']}` escalamientos proporcionales (`k ≠ 1`, `CV_ratio ≤ 0.25`). Conteo total de pares de grupos con ratio simple (`±3%`): `{dict(ratio_agg.most_common())}`.\n")
    md.append(f"- **Eje 4 (Plantilla cromática/constructiva por columna):** **`{n_chrom_sig}/42` (`{100*n_chrom_sig/42:.1f}%`)** tienen **seriado cromático posicional significativo** (`p_perm ≤ 0.01`, `exceso ≥ 0.30` en 1 000 permutaciones intra-grupo); otras `{n_mono}/42` son monocromas. Variación posicional de `R/V` por columna: `{n_rv_var}/42`; de `S/Z`: `{n_sz_var}/42`. Fichas con grupos adicionales del mismo ancho `m` con valores `NULL`: `{n_null_extra}/42`.\n")

    md.append("### 2. Tabla completa de las 42 plantillas proporcionales repetidas\n")
    md.append("| # | Quipu (`Alias`) | Sitio | `m` | `G` | Coh. | Mecanismo dominante (+etiquetas) | Intra-suma | `CV_rat` (`max/min`) | Color col. (`p`, `exc`) | Ejemplo numérico (primeros 2 grupos) |")
    md.append("|---:|---|---|---:|---:|---:|---|---:|---:|---|---|")
    for x in t42:
        q_lbl = f"`{x['q']}`" + (f"(r{x['rec']})" if x["rec"] != 1 else "") + (f" `{x['alias'][:10]}`" if x["alias"] else "")
        tags_s = (" " + " ".join(x["tags"])) if x["tags"] else ""
        mech_s = x["dominant"].split(":")[0] + ": " + x["dominant"].split(": ")[1] + tags_s
        intra_s = f"{100*x['frac_sum_tol']:.0f}% (#{x['best_sum_pos']})" if x["frac_sum_tol"] > 0 else "0%"
        cv_s = f"{x['med_cv_ratio']:.2f} ({x['sum_max_min']:.1f}×)"
        if x["n_distinct_colors"] <= 1:
            col_s = f"{100*x['mean_col_purity']:.0f}% (mono)"
        else:
            col_s = f"{100*x['mean_col_purity']:.0f}% (`p={x['col_perm_p']:.3f}`, `{x['col_excess']:+.2f}`)"
        ex1 = str(x["examples"][0][:8]) + ("…" if len(x["examples"][0]) > 8 else "")
        ex2 = str(x["examples"][1][:8]) + ("…" if len(x["examples"][1]) > 8 else "")
        md.append(
            f"| {x['rank']} | {q_lbl} | {x['site']} | {x['m']} | {x['n_groups']} | {x['coherence']:.4f} | {mech_s} | {intra_s} | {cv_s} | {col_s} | `{ex1}` ; `{ex2}` |"
        )
    md.append("")

    md.append("### 3. Hallazgos más reveladores dentro de las 42 plantillas\n")
    tab_hits = [x for x in t42 if x["summary_hit"] is not None]
    if tab_hits:
        md.append("#### 3.1 Matrices tabulares con grupo-resumen verificadas (`G_resumen = Σ otros G`)\n")
        for x in tab_hits:
            sh = x["summary_hit"]
            md.append(
                f"- **`{x['q']}` (`{x['alias']}`, {x['site']}, `m={x['m']}`, `G={x['n_groups']}`, coh=`{x['coherence']:.5f}`):** `{sh['type']}` en `G{sh['summary_gi']}` (`{sh['n_col_ok']}/{x['m']}` columnas dentro de `±1.5%`, error total `{100*sh['tot_err']:.2f}%`, `Σ_res={sh['summary_sum']:,.0f}` vs `Σ_otros={sh['others_sum']:,.0f}`, **`p_perm = {x['summary_null_p']:.4f}`**). Color por columna = `{100*x['mean_col_purity']:.1f}%` (`p={x['col_perm_p']:.4f}`, modos `{x['col_modes'][:8]}`). Valores: `{x['examples']}`."
            )
        md.append("")

    md.append("#### 3.2 Casos estrella por mecanismo operativo\n")
    spotlight_qids = []
    for cq in ["QU0131", "QU0499", "QU0476", "QU0571", "QU0161", "QU0027", "QU0292", "QU0421", "QU0168", "QU0467"]:
        if any(x["q"] == cq for x in t42) and cq not in spotlight_qids:
            spotlight_qids.append(cq)
    for x in tab_hits:
        if x["q"] not in spotlight_qids:
            spotlight_qids.insert(1, x["q"])

    for qid_s in spotlight_qids[:10]:
        x = next(z for z in t42 if z["q"] == qid_s)
        md.append(
            f"- **`{x['q']}` (`{x['alias']}`, {x['site']}, `m={x['m']}`, `G={x['n_groups']}`, coh=`{x['coherence']:.5f}`):** **{x['dominant']}** {' '.join(x['tags'])}. "
            f"Sumas de grupo: `{x['g_sums'][:10]}` (`max/min={x['sum_max_min']:.2f}×`, ratios consec=`{x['consec_ratios']}`, ratios simples=`{x['ratio_labels']}`). "
            f"Color por columna: `{100*x['mean_col_purity']:.1f}%` (`p_perm={x['col_perm_p']:.4f}`, modos `{x['col_modes'][:8]}`). "
            f"Primeros grupos: `{x['examples'][:3]}`."
        )
    md.append("")

    # ==========================================================================
    # FORENSIC VERIFICATION OF KEY DISCOVERIES (direct from SQLite, read-only)
    # ==========================================================================
    # 1) Verify QU0502 -> QU0487 / QU0499 / QU0491 exact group-sum matches
    q502 = by_qid["QU0502"]
    v487 = [v for v in by_qid["QU0487"]["pos_vals"]]
    v499 = [v for v in by_qid["QU0499"]["pos_vals"]]
    v491 = [v for v in by_qid["QU0491"]["pos_vals"]]
    s487, s499, s491 = set(v487), set(v499), set(v491)
    q502_audit = []
    for g in q502["g_l1"]:
        gs = g["sum"]
        if gs is None or g["n_known"] < 2:
            continue
        m487 = [x for x in v487 if abs(x - gs) <= 2]
        m499 = [x for x in v499 if abs(x - gs) <= 2]
        m491 = [x for x in v491 if abs(x - gs) <= 2]
        if m487 or m499 or m491:
            q502_audit.append((g["gi"], g["size"], g["n_known"], gs, m487[:1], m499[:1], m491[:1]))
    n502_ex487 = sum(1 for _, _, _, gs, _, _, _ in q502_audit if gs in s487)
    n502_ex499 = sum(1 for _, _, _, gs, _, _, _ in q502_audit if gs in s499)
    n502_tol487 = sum(1 for _, _, _, _, a, _, _ in q502_audit if a)
    n502_tol499 = sum(1 for _, _, _, _, _, b, _ in q502_audit if b)
    n502_tol491 = sum(1 for _, _, _, _, _, _, c in q502_audit if c)

    # 2) Also verify QU0492 -> QU0496/498 (L1) & QU0495/497 (L2) direct M2 check for honest sensitivity audit
    q492_m2_scores = {}
    for tgt_id in ("QU0495", "QU0496", "QU0497", "QU0498"):
        r2_check = score_m2_pair(by_qid["QU0492"], by_qid[tgt_id])
        if r2_check:
            bkey = (by_qid["QU0492"]["sz_bin"], by_qid[tgt_id]["sz_bin"])
            r2_check["p_size"] = emp_p(r2_check["score"], nulls["bin_m2"][bkey])
            r2_check["p_global"] = emp_p(r2_check["score"], nulls["m2"])
        q492_m2_scores[tgt_id] = r2_check

    md.append("---\n")
    md.append("## Auditoría Forense, Control de Multiplicidad (Falsos Positivos/Negativos) y Síntesis Integrada\n")

    md.append("### 1. Verificación forense de los nuevos vínculos inter-quipu descubiertos en Ronda 6D\n")
    md.append("1. **NUEVA jerarquía de 2 niveles en Incahuasi Unidad 20N (no mapeada en H-006): `QU0502` (`UR278`, UE 16, `298` L1, `37` grupos de ~9 cuerdas) → `QU0487` (`UR266`, UE 12), `QU0499` (`UR275`, UE 19) y `QU0491` (`UR269`, UE 11):**\n")
    md.append(
        f"   - El detector ciego `M2` descubrió que **`{n502_ex487}` sumas de grupo exactas (`±0`)** y **`{n502_tol487}` dentro de `±2`** de `QU0502` reaparecen como cuerdas individuales en orden directo (`F`) dentro de `QU0487` (`score = 131.21`, **`2.27×` el máximo del nulo inter-sitio `(L,L)` = `57.84`**, `p_size = 0.0040`, `p_global = 0.0010`), y **`{n502_ex499}` exactas (`±0`) / `{n502_tol499}` (`±2`)** en `QU0499` (`score = 107.79`, `p_size = 0.0040`), más `{n502_tol491}` (`±2`) en `QU0491`.\n"
    )
    ex_502 = "; ".join(f"G{gi}={gs}→487:{a or '—'}/499:{b or '—'}" for gi, _, _, gs, a, b, _ in q502_audit[:10])
    md.append(f"   - Ejemplos exactos de 4 dígitos: `{ex_502}`.\n")
    md.append("   - **Significado histórico-contable:** Unidad 20N (bodega del maní) alberga **dos cadenas jerárquicas paralelas completas de 2 niveles**, ambas partiendo de un libro de detalle en grupos de 9 cuerdas (`m=9`, también capturado en `6D.2`!): (a) `QU0492` (`UR270`) → `QU0496/QU0498 (-17)` + `QU0495/QU0497 (-30)` (H-006), y (b) **`QU0502` (`UR278`) → `QU0487/QU0499/QU0491 (-47)`** (descubrimiento nuevo de 6D.1).\n")

    md.append("2. **NUEVO par físicamente unido en Pachacamac (`M3b`): `QU0423` (`UR200`, `VA42597(B)`, `77.5 cm`, `86` L1, `0` subs) ↔ `QU0424` (`UR201`, `42597 B`, `62.4 cm`, `110` L1, `27` subs):**\n")
    md.append("   - Especímenes físicos distintos (longitudes y subsidiarias incompatibles con duplicado de catálogo), pero sus notas de excavación/museo (`okr_khipu_main.NOTES`) confirman que **sus cordones primarios están físicamente unidos en un mismo atado textil (*needlework bundle*)**.\n")
    md.append("   - El detector ciego `M3b` los detectó sin leer metadatos con `LCS≥50 = 12` valores distintos (`score = 61.01`, `p_size = 0.0040`), incluyendo `(6669, 6678), (400, 400), (336, 337), (434, 435), (544, 547)`.\n")

    md.append("3. **DOS nuevos vínculos reales verificados en Ica (especímenes distintos, no catalogados en H-006):**\n")
    md.append("   - **`QU0161` (`UR1149`, Ocucaje, Berlín `VA44866C`, `77.5 cm`, `112` L1) ↔ `QU0191` (`UR1179`, Ica, Berlín `VA47123`, `22.0 cm`, `27` L1):** `QU0161` es la plantilla `#5` de `H-009` (`[1430, 670, 3410, 820]` repetido 11 veces), y `QU0191` (lote de museo completamente distinto) abre en sus cuerdas `#1–#4` exactamente con **`[1430, 670, 3424, 820]`** (`M3a` `r = 0.9969`, `p_size = 0.0040`; `M3b` `p_size = 0.0040`). Conecta directamente la plantilla intra-quipu (`6D.2`) con un segundo quipu del mismo valle (`6D.1`).\n")
    md.append("   - **`QU0209` (`AS197`, Callango/Ica, AMNH `41.2/6997`, `75.0 cm`, `9` L1) ↔ `QU0410` (`UR187`, Callango/Ica, AMNH `41.2/6996A`, `50.5 cm`, `54` L1):** números de acceso consecutivos del mismo lote de Callango en el AMNH; las 5 cuerdas `#5–#9` de `QU0209` (`[837, 1257, 1262, 1017, 534]`) reaparecen contiguas en `QU0410` `#18–#22` (`[821, 1260, 1276, 997, 534]`, `r = 0.9991`, `MRE = 1.1%`, `p_size = 0.0040`, `p_global = 0.0010`).\n")

    md.append("### 2. Reporte honesto de falsos positivos por multiplicidad y falsos negativos por umbral\n")
    md.append("- **Falsos positivos de `M1a` (tríos `Q_sup ≈ Q_a + Q_b`) en Pachacamac (`65`), Ica (`99`) y Nazca (`5`):** al evaluar miles de tríos compatibles (`~5 000–10 000` en sitios de 80–88 quipus), un umbral nominal `p_compat ≤ 0.01` produce decenas de coincidencias espurias por pura multiplicidad (sumas triviales como `20 = 14 + 6` en `QU0168 ≈ QU0416 + QU0452`, o `60 = 50 + 10` en `QU0442 ≈ QU0138 + QU0445`). Ningún trío `M1a` en ninguno de los seis sitios exhibe una suma columna-a-columna sostenida y verificable equivalente a Puruchuco o Incahuasi. En Puruchuco, los 6 hits `M1a` (`QU0288 ≈ QU0292 + X`) son un artefacto obvio de que `QU0288` y `QU0292` ya son copias idénticas (`1236 ≈ 1213 + pequeño`)!\n")
    md.append("- **Falsos positivos de `M1b` y `M2` de bajo score en Pachacamac/Ica/Incahuasi:** los hits `M1b` en Pachacamac (`QU0464→QU0465`, score `13.64`, pese a estar físicamente atados en `VA42607 B/C`) e Ica (`QU0154→QU0451`, score `10.11`) operan sobre cifras pequeñas (`8..34`) muy por debajo del rango de Puruchuco (`22.1–45.9`). Igualmente, en `Incahuasi`, `QU0481→QU0482` (`9228-13B/C`) es en realidad copia parcial de `G2` (`34/35, 54/55, 10/10, 116/116, 19/19`) más un `G1` de valores `1–3` que apenas altera las sumas; y en `M2` de Pachacamac/Ica los aciertos con `d` grande (`-127, -232, -262`) sobre 55 grupos de `QU0120` o sobre decenas redondas (`50, 60, 70`) son ruido de multiplicidad en `~3 000–3 800` pares.\n")
    md.append("- **Falsos negativos honestos del detector ciego calibrado:**\n")
    q492_desc = []
    for tid in ("QU0495", "QU0496", "QU0497", "QU0498"):
        rr = q492_m2_scores[tid]
        if rr:
            q492_desc.append(f"`{tid}`: `{rr['mode']}`, n={rr['n_match']}, score={rr['score']:.1f}, p_size={rr['p_size']:.3f}")
        else:
            q492_desc.append(f"`{tid}`: <4 grupos sobre umbral")
    md.append(f"  1. **`QU0492` → `QU0495/496/497/498` (H-006):** en el detector ciego `M2` calibrado contra estratos `(L,M)`/`(L,L)`, `QU0492` tiene solo `4–5` grupos L1/L2 exactos coincidentes (`1200, 1332, 1402, 1300, 1575`), lo que arroja {'; '.join(q492_desc)} — por debajo de `q99` del nulo de `LCS` tolerante en quipus grandes (aunque sus 5 coincidencias exactas `±0` de 4 dígitos con atadura física `UR273A+B`/`UR274A+B` siguen siendo inequívocas). Esto ilustra la compensación estadística entre sensibilidad a cadenas cortas (`n=4–5`) y especificidad global sobre miles de pares.\n")
    md.append("  2. **`QU0287` (`UR063`) ↔ `QU0297` (`UR073`) en Puruchuco:** el par de Nivel I se verificó en `H-006` (`L=7, r=0.9998`), pero quedó justo bajo el umbral de `M3b` (`5` valores `≥ 50` en `QU0297`, 4 coincidentes `126/127, 229/229, 148/148, 368/367`, frente al mínimo global `≥ 6` de `M3b`) y del filtro anti-pico de `M3a`. En cambio, **`M1b` sí recuperó directamente la consolidación Nivel I → Nivel II (`QU0287 → QU0292` y `QU0287 → QU0288`, `p_size = 0.0040`, `p_global = 0.0010`)** y **Nivel II → Nivel III (`QU0292/QU0288 → QU0291/QU0290`, `14/14 = 100%`, `p_global = 0.0010`)**, completando ciegamente los 3 niveles de Urton & Brezine (2005).\n")

    md.append("### 3. Convergencia con `presentacion-resumen.md` (§4.4): por qué predominan las redes locales y plantillas operativas\n")
    md.append("Los resultados de `6D.1` y `6D.2` respaldan cuantitativamente la observación clave de `recursos/oficiales/presentacion-resumen.md` (§4.4): los quipus recuperados en museos costeños no son copias del modelo idealizado de Huánuco (`QU1001`), sino **registros locales de ejecución, distribución y consolidación** organizados en:\n")
    md.append("1. **Redes locales de consolidación jerárquica verificadas en archivos de excavación controlada:** **Puruchuco/Huaquerones** (consolidación vertical en 3 niveles por plegado de secciones `M1b`, `p = 0.0010`, con espejos horizontales en cada nivel `M3a`) e **Incahuasi Unidad 20N** (ahora con **dos** cadenas paralelas de 2 niveles `M2` desde libros de detalle de 9 cuerdas — `QU0492 → QU0495–498` y la recién descubierta **`QU0502 → QU0487/QU0499/QU0491`**, `score = 131.21`, `p_global = 0.0010`). En los grandes lotes de museo descontextualizados (**Pachacamac**, **Ica**, **Nazca**, **Armatambo**) emergen pares espejo/atados locales (`QU0423↔QU0424` en Pachacamac; `QU0161↔QU0191` y `QU0209↔QU0410` en Ica, sumados a los de `H-006`), pero **ninguna jerarquía multi-nivel aditiva alcanza el rigor estadístico de Puruchuco o Incahuasi**, lo que refleja probablemente fragmentación de lotes en adquisiciones de museo más que ausencia histórica.\n")
    md.append("2. **Plantillas tabulares estandarizadas intra-quipu (`42/119` fichas en `H-009`):** lejos de ser un fenómeno único, las 42 plantillas se descomponen en mecanismos contables concretos y verificables: **sumación/deducción fiscal intra-grupo** (`5/42`, liderada por Incahuasi), **matriz tabular con grupo-resumen columna-a-columna** (`1/42`, `QU0131` de Ica con `8/8` columnas exactas y `p_perm = 0.0010`), **plantillas de cuota fija repetida `k ≈ 1`** (`5/42`, como `QU0571` y `QU0161`, esta última enlazada además con `QU0191`), **escalamiento proporcional puro `G_i ≈ k·G_j`** (`5/42`, destacando `QU0027` con `CV_ratio = 0.00` y factores `12:4:2:1`), y **perfiles posicionales estructurados** (`26/42`), apuntalados en **`16/42` (`38.1%`)** por una **gramática cromática fija por columna (`p_perm ≤ 0.01`)**.\n")

    OUT_MD.write_text("\n".join(md) + "\n")
    print(f"[6D] COMPLETE in {time.time()-t0:.1f}s -> {OUT_MD} ({OUT_MD.stat().st_size} bytes)", flush=True)


if __name__ == "__main__":
    main()
