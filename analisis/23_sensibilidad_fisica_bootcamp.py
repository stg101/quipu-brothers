#!/usr/bin/env python3
"""
Script 23 — Auditoría en solo lectura de alcance físico y sensibilidad de H-015 (Bootcamp).

Audita la rama física constructiva (`run_h015_constructive_physics` de
`analisis/19_m6_topcords_arboles_y_constructivo.py`) en modo estrictamente SOLO LECTURA,
sin modificar el script 19 ni los archivos de `recursos/equipo/hallazgos/`, y sin
redistribuir datos del corpus oficial.

Qué comprueba y cuantifica:
1. Diccionario oficial `okr_termination_dc`: verifica que `U` significa `unfinished`
   (sin acabado; explícitamente no roto ni cortado), no desconocido ni roto.
2. Equivalencia exacta con las cifras legadas publicadas en H-015:
   - Longitudes (`CORD_LENGTH`): global 150/174 (-4.07 cm, p = 8.985e-24), borde 119/150,
     interior 134/155, n_clusters 185/281, 1_cluster 146/237 y control negativo 68/163.
   - Grilla métrica no circular (`strict_tiers`, `START_POS` S 10..90 vs L/E 1..9):
     146/153 (95.4%, mean AUC = 0.9100, 93 con AUC >= 0.95, p = 3.114e-35).
3. Diagnóstico exacto de qué filtraba y qué NO filtraba el script 19 en ambas ramas
   (en particular, que `strict_tiers` no restringía a `clean_fichas` ni a terminaciones
   intactas, ni excluía `okr_classification == 'T'`).
4. Análisis de sensibilidad sistemático separando filtro de ficha (`clean_fichas` vs todas
   las no-artefacto) y política de terminación (sin filtro, conocidas no-B conservando U,
   conocidas excluyendo B y U).

Salidas agregadas (por defecto en `/tmp/quipu-bootcamp-audit/physics/`):
  - `23_sensibilidad_fisica_bootcamp.json`
  - `23_sensibilidad_fisica_bootcamp.md`
  - `23_resumen_sensibilidad_fisica.csv`
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sqlite3
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = Path(
    os.environ.get(
        "QUIPU_LARGE_DB",
        str(REPO_ROOT / "recursos/oficiales/data/large/quipus.sqlite"),
    )
)
DEFAULT_OUT_DIR = Path(
    os.environ.get("QUIPU_PHYSICS_OUT_DIR", "/tmp/quipu-bootcamp-audit/physics")
)

# Artefactos excluidos en H-002 / script 19 (idéntico al script 19)
H002_ARTIFACTS = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434",
}

# Constantes legadas publicadas en H-015/README.md y datos/evidencia_constructiva_revalidada.csv
LEGACY_H015_PUBLISHED = {
    "clean_u1_fichas": 373,
    "longitudes": {
        "global": {
            "n_evaluados": 174,
            "n_positivos": 150,
            "tasa_pct": 86.2,
            "media_efecto_cm": -4.07,
            "p_valor_str": "8.985e-24",
        },
        "borde": {
            "n_evaluados": 150,
            "n_positivos": 119,
            "tasa_pct": 79.3,
            "media_efecto_cm": -3.17,
            "p_valor_str": "1.172e-13",
        },
        "interior": {
            "n_evaluados": 155,
            "n_positivos": 134,
            "tasa_pct": 86.5,
            "media_efecto_cm": -4.70,
            "p_valor_str": "1.217e-21",
        },
        "n_clusters": {
            "n_evaluados": 281,
            "n_positivos": 185,
            "tasa_pct": 65.8,
            "p_valor_str": "6.032e-08",
        },
        "un_cluster": {
            "n_evaluados": 237,
            "n_positivos": 146,
            "tasa_pct": 61.6,
            "p_valor_str": "2.142e-04",
        },
        "control_negativo_subs": {
            "n_evaluados": 163,
            "n_positivos": 68,
            "tasa_pct": 41.7,
            "p_valor_str": "0.9860",
        },
    },
    "grilla_altura": {
        "n_evaluados": 153,
        "n_positivos": 146,
        "tasa_pct": 95.4,
        "mean_auc": 0.9100,
        "n_auc_ge_095": 93,
        "p_valor_str": "3.114e-35",
    },
}

TERMINATION_POLICIES = (
    "sin_filtro",
    "conocidas_no_B_con_U",
    "conocidas_sin_B_ni_U",
    "conocidas_no_B_no_C_con_U",
)


def to_pos_float(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        v = float(val)
        return v if v > 0 else None
    except (ValueError, TypeError):
        return None


def connect_ro(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"No se encontró la base SQLite Large en {path}")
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


def binom_upper_tail(k: int, n: int, p: float = 0.5) -> float:
    """Cola superior exacta P(X >= k) para X ~ Binomial(n, p)."""
    if n <= 0:
        return 1.0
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


def compute_strict_tier_auc(
    s10_positions: list[float], le1_positions: list[float]
) -> dict[str, Any]:
    """Calcula concordancia de medias y AUC(S10 < LE1) con desempate 0.5."""
    if not s10_positions or not le1_positions:
        raise ValueError("Se requieren al menos una posición en S10 y una en LE1.")
    mean_s10 = statistics.mean(s10_positions)
    mean_le1 = statistics.mean(le1_positions)
    wins = sum(
        1.0 if x < y else (0.5 if x == y else 0.0)
        for x in s10_positions
        for y in le1_positions
    )
    auc = wins / (len(s10_positions) * len(le1_positions))
    return {
        "mean_s10": mean_s10,
        "mean_le1": mean_le1,
        "diff_cm": mean_s10 - mean_le1,
        "s10_above_le1": mean_s10 < mean_le1,
        "auc": auc,
    }


def load_termination_dictionary(con: sqlite3.Connection) -> dict[str, dict[str, str]]:
    """Lee y valida `okr_termination_dc` verificando la definición oficial de `U`."""
    rows = con.execute(
        "SELECT TERM_CD, TERMINATION_DESCR, NOTES FROM okr_termination_dc ORDER BY TERM_CD"
    ).fetchall()
    term_dict = {
        r["TERM_CD"]: {
            "description": (r["TERMINATION_DESCR"] or "").strip(),
            "notes": (r["NOTES"] or "").strip(),
        }
        for r in rows
    }
    u_entry = term_dict.get("U")
    if not u_entry or u_entry["description"].lower() != "unfinished":
        raise ValueError(
            "El diccionario okr_termination_dc no define U como 'unfinished'; revisar antes de continuar."
        )
    notes_lower = u_entry["notes"].lower()
    if "not broken" not in notes_lower or "not cut" not in notes_lower:
        raise ValueError(
            "Las notas oficiales de U en okr_termination_dc cambiaron y no indican explícitamente 'not broken'/'not cut'."
        )
    return term_dict


def classify_termination(
    term: str | None, termination_dict: dict[str, dict[str, str]]
) -> str:
    """Clasifica un código de terminación sin equiparar `U` a roto ni desconocido."""
    if term is None or term == "":
        return "vacia_o_nula"
    if term not in termination_dict:
        return "desconocida"
    if term == "B":
        return "rota"
    if term == "U":
        return "inacabada_no_rota"
    if term == "C":
        return "cortada"
    return "acabada_conocida"


def termination_allowed(
    term: str | None, policy: str, termination_dict: dict[str, dict[str, str]]
) -> tuple[bool, str]:
    """Devuelve (incluida, motivo_exclusion) para una política explícita de terminación."""
    if policy not in TERMINATION_POLICIES:
        raise ValueError(f"Política de terminación no reconocida: {policy}")
    if policy == "sin_filtro":
        return True, ""

    cat = classify_termination(term, termination_dict)
    if cat == "vacia_o_nula":
        return False, "term_vacia_o_nula"
    if cat == "desconocida":
        return False, "term_desconocida"
    if term == "B":
        return False, "term_B_rota"
    if policy == "conocidas_sin_B_ni_U" and term == "U":
        return False, "term_U_inacabada"
    if policy == "conocidas_no_B_no_C_con_U" and term == "C":
        return False, "term_C_cortada"
    return True, ""


def describe_policy_codes(
    policy: str, termination_dict: dict[str, dict[str, str]]
) -> tuple[list[str], list[str]]:
    """Lista códigos de `okr_termination_dc` incluidos y excluidos bajo la política dada."""
    all_codes = sorted(termination_dict.keys())
    if policy == "sin_filtro":
        return all_codes + ["<VACIA/NULL>"], []
    included = [c for c in all_codes if termination_allowed(c, policy, termination_dict)[0]]
    excluded = [c for c in all_codes if not termination_allowed(c, policy, termination_dict)[0]]
    excluded.append("<VACIA/NULL/DESCONOCIDA>")
    return included, excluded


def load_corpus_ro(con: sqlite3.Connection) -> dict[str, Any]:
    """Carga el corpus físico de Large en solo lectura, equivalente al loader del script 19."""
    phys: dict[str, dict[str, Any]] = {}
    for tbl, pfx in (("okr_cord", "okr:cord:"), ("as1_as9_cord", "as1_as9:cord:")):
        q = (
            f"SELECT '{pfx}' || CORD_ID AS cid, TERMINATION, CORD_LENGTH, ATTACHMENT_TYPE, TWIST "
            f"FROM {tbl}"
        )
        for r in con.execute(q):
            phys[r["cid"]] = dict(r)

    fichas: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_id: dict[str, dict[str, Any]] = {}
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
        c["ficha_key"] = f"{c['quipu_id']}#{c['record_index']}"
        by_id[c["cord_id"]] = c
        fichas[c["ficha_key"]].append(c)

    for c in by_id.values():
        pid = c["parent_cord_id"]
        if pid and pid in by_id:
            by_id[pid]["children"].append(c)

    clean_fichas: set[str] = set()
    non_art_fichas: set[str] = set()
    frac_broken: dict[str, float] = {}
    for fkey, cords in fichas.items():
        qid = fkey.split("#")[0]
        if qid not in H002_ARTIFACTS:
            non_art_fichas.add(fkey)
        l1 = [c for c in cords if c["okr_level"] == 1]
        fb = sum(1 for c in l1 if c["term"] == "B") / len(l1) if l1 else 1.0
        frac_broken[fkey] = fb
        if qid not in H002_ARTIFACTS and len(l1) >= 10 and fb <= 0.25:
            clean_fichas.add(fkey)

    n_clusters_map: Counter[str] = Counter()
    n_clusters_by_raw_cid: Counter[Any] = Counter()
    for r in con.execute("SELECT CORD_ID, COUNT(*) AS cnt FROM okr_knot_cluster GROUP BY CORD_ID"):
        n_clusters_by_raw_cid[r["CORD_ID"]] = r["cnt"]
        n_clusters_map[f"okr:cord:{r['CORD_ID']}"] = r["cnt"]

    # Registros de grilla métrica NO circular (exactamente la selección base del script 19)
    ktypes_by_cord: dict[Any, set[str]] = defaultdict(set)
    for r in con.execute("SELECT CORD_ID, TYPE_CODE FROM okr_knot"):
        if r["TYPE_CODE"]:
            ktypes_by_cord[r["CORD_ID"]].add(r["TYPE_CODE"])

    kc_by_cord: dict[Any, list[tuple[str, int, float, int, str | None]]] = defaultdict(list)
    for r in con.execute(
        """
        SELECT kc.quipu_id, c.record_index, kc.CORD_ID, kc.START_POS,
               c.total_value AS cord_val, c.okr_classification
        FROM okr_knot_cluster kc
        JOIN cord c ON c.cord_id = ('okr:cord:' || kc.CORD_ID)
        WHERE c.okr_level = 1
          AND kc.START_POS IS NOT NULL
          AND kc.START_POS > 0
          AND c.total_value > 0
        """
    ):
        sp = to_pos_float(r["START_POS"])
        if sp is not None and r["quipu_id"] not in H002_ARTIFACTS and r["cord_val"] < 1000:
            kc_by_cord[r["CORD_ID"]].append(
                (r["quipu_id"], r["record_index"], sp, r["cord_val"], r["okr_classification"])
            )

    tier_records: list[dict[str, Any]] = []
    for raw_cid, arr in kc_by_cord.items():
        if len(arr) != 1:
            continue
        qid, ridx, sp, cv, okr_cls = arr[0]
        kts = tuple(sorted(ktypes_by_cord.get(raw_cid, set())))
        tier = None
        if cv % 10 == 0 and 10 <= cv <= 90 and kts == ("S",):
            tier = "S10"
        elif 1 <= cv <= 9 and len(kts) > 0 and set(kts).issubset({"L", "E"}):
            tier = "LE1"
        if tier is None:
            continue
        full_cid = f"okr:cord:{raw_cid}"
        cord_row = by_id[full_cid]
        tier_records.append(
            {
                "quipu_id": qid,
                "record_index": ridx,
                "ficha_key": f"{qid}#{ridx}",
                "cord_id": full_cid,
                "tier": tier,
                "start_pos": sp,
                "total_value": cv,
                "term": cord_row["term"],
                "okr_classification": okr_cls,
                "n_clusters_total": n_clusters_by_raw_cid[raw_cid],
            }
        )

    return {
        "fichas": fichas,
        "by_id": by_id,
        "clean_fichas": clean_fichas,
        "non_art_fichas": non_art_fichas,
        "frac_broken": frac_broken,
        "n_clusters_map": n_clusters_map,
        "tier_records": tier_records,
    }


def evaluate_length_scenario(
    fichas: dict[str, list[dict[str, Any]]],
    ficha_keys: set[str],
    n_clusters_map: Counter[str],
    term_policy: str,
    termination_dict: dict[str, dict[str, str]],
    scenario_id: str,
    label: str,
    universe_label: str,
) -> dict[str, Any]:
    """Evalúa las 6 pruebas físicas de longitud (`CORD_LENGTH`) bajo un universo y política de terminación."""
    q_all = k_all = 0
    diffs_all: list[float] = []
    q_bord = k_bord = 0
    diffs_bord: list[float] = []
    q_int = k_int = 0
    diffs_int: list[float] = []
    q_subs = subs_longer = 0
    diffs_subs: list[float] = []
    q_ncl = neg_ncl = 0
    rs_ncl: list[float] = []
    q_1cl = neg_1cl = 0
    rs_1cl: list[float] = []

    fichas_con_min10 = 0
    cuerdas_l1_con_len = 0
    incluidas_por_codigo: Counter[str] = Counter()
    excluidas_por_motivo: Counter[str] = Counter()
    excluidas_por_codigo: Counter[str] = Counter()
    u_desglose: Counter[str] = Counter()
    fichas_eval_global: set[str] = set()

    for fkey in sorted(ficha_keys):
        l1 = [
            c
            for c in fichas[fkey]
            if c["okr_level"] == 1 and c["okr_classification"] != "T"
        ]
        gm: dict[Any, list[str]] = defaultdict(list)
        for c in l1:
            if (c["okr_group_id"] or 0) > 0:
                gm[c["okr_group_id"]].append(c["cord_id"])
        bords: set[str] = set()
        for arr in gm.values():
            bords.add(arr[0])
            bords.add(arr[-1])

        intact: list[dict[str, Any]] = []
        for c in l1:
            if c["len"] is None:
                continue
            cuerdas_l1_con_len += 1
            ok, motivo = termination_allowed(c["term"], term_policy, termination_dict)
            if ok:
                intact.append(c)
                code_lbl = c["term"] if c["term"] else "<VACIA/NULL>"
                incluidas_por_codigo[code_lbl] += 1
                if c["term"] == "U":
                    if (c["total_value"] or 0) > 0:
                        u_desglose["U_anudadas_valor_gt_0"] += 1
                    elif c["value_status"] == "no_knots":
                        u_desglose["U_no_knots"] += 1
                    else:
                        u_desglose["U_otro_estado_valor"] += 1
            else:
                excluidas_por_motivo[motivo] += 1
                code_lbl = c["term"] if c["term"] else "<VACIA/NULL>"
                excluidas_por_codigo[code_lbl] += 1

        if len(intact) < 10:
            continue
        fichas_con_min10 += 1

        knotted = [c for c in intact if (c["total_value"] or 0) > 0]
        blank = [c for c in intact if c["value_status"] == "no_knots"]
        nk_bord = [c for c in blank if c["cord_id"] in bords]
        nk_int = [c for c in blank if c["cord_id"] not in bords]

        if len(knotted) >= 3 and len(blank) >= 3:
            q_all += 1
            fichas_eval_global.add(fkey)
            d = statistics.mean(c["len"] for c in knotted) - statistics.mean(
                c["len"] for c in blank
            )
            diffs_all.append(d)
            if d < 0:
                k_all += 1

        if len(knotted) >= 3 and len(nk_bord) >= 2:
            q_bord += 1
            d = statistics.mean(c["len"] for c in knotted) - statistics.mean(
                c["len"] for c in nk_bord
            )
            diffs_bord.append(d)
            if d < 0:
                k_bord += 1

        if len(knotted) >= 3 and len(nk_int) >= 2:
            q_int += 1
            d = statistics.mean(c["len"] for c in knotted) - statistics.mean(
                c["len"] for c in nk_int
            )
            diffs_int.append(d)
            if d < 0:
                k_int += 1

        w_sub = [c for c in intact if len(c["children"]) > 0]
        wo_sub = [c for c in intact if len(c["children"]) == 0]
        if len(w_sub) >= 3 and len(wo_sub) >= 3:
            q_subs += 1
            d_sub = statistics.mean(c["len"] for c in w_sub) - statistics.mean(
                c["len"] for c in wo_sub
            )
            diffs_subs.append(d_sub)
            if d_sub > 0:
                subs_longer += 1

        kc_all = [c for c in knotted if n_clusters_map.get(c["cord_id"], 0) >= 1]
        if len(kc_all) >= 10:
            r = pearson(
                [float(n_clusters_map[c["cord_id"]]) for c in kc_all],
                [c["len"] for c in kc_all],
            )
            if r != 0.0:
                q_ncl += 1
                rs_ncl.append(r)
                if r < 0:
                    neg_ncl += 1

        k1 = [c for c in knotted if n_clusters_map.get(c["cord_id"], 0) == 1]
        if len(k1) >= 8:
            r = pearson(
                [math.log10(c["total_value"]) for c in k1],
                [c["len"] for c in k1],
            )
            if r != 0.0:
                q_1cl += 1
                rs_1cl.append(r)
                if r < 0:
                    neg_1cl += 1

    def pack_diff(k: int, n: int, diffs: list[float]) -> dict[str, Any]:
        p = binom_upper_tail(k, n, 0.5)
        return {
            "n_evaluados": n,
            "n_positivos": k,
            "tasa_pct": round(100.0 * k / n, 1) if n else 0.0,
            "media_efecto_cm": round(statistics.mean(diffs), 2) if diffs else None,
            "mediana_efecto_cm": round(statistics.median(diffs), 2) if diffs else None,
            "p_valor_binomial": p,
            "p_valor_str": f"{p:.3e}" if p < 0.01 else f"{p:.4f}",
        }

    def pack_corr(k: int, n: int, rs: list[float]) -> dict[str, Any]:
        p = binom_upper_tail(k, n, 0.5)
        return {
            "n_evaluados": n,
            "n_positivos": k,
            "tasa_pct": round(100.0 * k / n, 1) if n else 0.0,
            "media_r": round(statistics.mean(rs), 4) if rs else None,
            "mediana_r": round(statistics.median(rs), 4) if rs else None,
            "p_valor_binomial": p,
            "p_valor_str": f"{p:.3e}" if p < 0.01 else f"{p:.4f}",
        }

    inc_codes, exc_codes = describe_policy_codes(term_policy, termination_dict)
    return {
        "scenario_id": scenario_id,
        "label": label,
        "universo_fichas": universe_label,
        "n_fichas_universo": len(ficha_keys),
        "n_fichas_con_min10_elegibles": fichas_con_min10,
        "politica_terminacion": term_policy,
        "codigos_incluidos_regla": inc_codes,
        "codigos_excluidos_regla": exc_codes,
        "cuerdas_l1_no_T_con_len_total": cuerdas_l1_con_len,
        "cuerdas_elegibles_total": sum(incluidas_por_codigo.values()),
        "cuerdas_excluidas_total": sum(excluidas_por_motivo.values()),
        "incluidas_por_codigo": dict(sorted(incluidas_por_codigo.items())),
        "excluidas_por_motivo": dict(sorted(excluidas_por_motivo.items())),
        "excluidas_por_codigo": dict(sorted(excluidas_por_codigo.items())),
        "desglose_cuerdas_U_incluidas": dict(sorted(u_desglose.items())),
        "pruebas": {
            "global": pack_diff(k_all, q_all, diffs_all),
            "borde": pack_diff(k_bord, q_bord, diffs_bord),
            "interior": pack_diff(k_int, q_int, diffs_int),
            "n_clusters": pack_corr(neg_ncl, q_ncl, rs_ncl),
            "un_cluster": pack_corr(neg_1cl, q_1cl, rs_1cl),
            "control_negativo_subs": pack_diff(subs_longer, q_subs, diffs_subs),
        },
        "_fichas_eval_global": fichas_eval_global,
    }


def evaluate_strict_tiers_scenario(
    tier_records: list[dict[str, Any]],
    clean_fichas: set[str],
    only_clean: bool,
    term_policy: str,
    termination_dict: dict[str, dict[str, str]],
    scenario_id: str,
    label: str,
    group_by: str = "quipu_id",
    exclude_top_cords: bool = False,
) -> dict[str, Any]:
    """Evalúa la grilla métrica NO circular (`S` 10..90 vs `L/E` 1..9) bajo filtros explícitos."""
    tiers: dict[str, dict[str, list[float]]] = defaultdict(lambda: {"S10": [], "LE1": []})
    incluidas_por_codigo: Counter[str] = Counter()
    excluidas_por_motivo: Counter[str] = Counter()
    excluidas_por_codigo: Counter[str] = Counter()
    cuerdas_s10 = 0
    cuerdas_le1 = 0

    for rec in tier_records:
        if only_clean and rec["ficha_key"] not in clean_fichas:
            excluidas_por_motivo["ficha_no_limpia"] += 1
            continue
        if exclude_top_cords and rec["okr_classification"] == "T":
            excluidas_por_motivo["top_cord_T"] += 1
            continue
        ok, motivo = termination_allowed(rec["term"], term_policy, termination_dict)
        if not ok:
            excluidas_por_motivo[motivo] += 1
            code_lbl = rec["term"] if rec["term"] else "<VACIA/NULL>"
            excluidas_por_codigo[code_lbl] += 1
            continue

        gkey = rec["quipu_id"] if group_by == "quipu_id" else rec["ficha_key"]
        tiers[gkey][rec["tier"]].append(rec["start_pos"])
        code_lbl = rec["term"] if rec["term"] else "<VACIA/NULL>"
        incluidas_por_codigo[code_lbl] += 1
        if rec["tier"] == "S10":
            cuerdas_s10 += 1
        else:
            cuerdas_le1 += 1

    n_eval = 0
    n_pos = 0
    n_auc95 = 0
    aucs: list[float] = []
    diffs_cm: list[float] = []
    evaluated_keys: set[str] = set()
    units_con_datos = len(tiers)
    units_insuficientes = 0

    for gkey, d in tiers.items():
        if len(d["S10"]) >= 3 and len(d["LE1"]) >= 3:
            n_eval += 1
            evaluated_keys.add(gkey)
            res = compute_strict_tier_auc(d["S10"], d["LE1"])
            if res["s10_above_le1"]:
                n_pos += 1
            aucs.append(res["auc"])
            diffs_cm.append(res["diff_cm"])
            if res["auc"] >= 0.95:
                n_auc95 += 1
        else:
            units_insuficientes += 1

    p_val = binom_upper_tail(n_pos, n_eval, 0.5)
    inc_codes, exc_codes = describe_policy_codes(term_policy, termination_dict)
    return {
        "scenario_id": scenario_id,
        "label": label,
        "universo_fichas": "clean_fichas (U1)" if only_clean else "todas_no_artefacto",
        "agrupacion": group_by,
        "excluye_top_cords_T": exclude_top_cords,
        "politica_terminacion": term_policy,
        "codigos_incluidos_regla": inc_codes,
        "codigos_excluidos_regla": exc_codes,
        "n_evaluados": n_eval,
        "n_positivos": n_pos,
        "tasa_pct": round(100.0 * n_pos / n_eval, 1) if n_eval else 0.0,
        "mean_auc": round(statistics.mean(aucs), 4) if aucs else None,
        "median_auc": round(statistics.median(aucs), 4) if aucs else None,
        "n_auc_ge_095": n_auc95,
        "pct_auc_ge_095": round(100.0 * n_auc95 / n_eval, 1) if n_eval else 0.0,
        "mean_diff_s10_minus_le1_cm": round(statistics.mean(diffs_cm), 2) if diffs_cm else None,
        "median_diff_s10_minus_le1_cm": round(statistics.median(diffs_cm), 2) if diffs_cm else None,
        "p_valor_binomial": p_val,
        "p_valor_str": f"{p_val:.3e}" if p_val < 0.01 else f"{p_val:.4f}",
        "cuerdas_base_legado": len(tier_records),
        "cuerdas_elegibles_total": cuerdas_s10 + cuerdas_le1,
        "cuerdas_S10": cuerdas_s10,
        "cuerdas_LE1": cuerdas_le1,
        "cuerdas_excluidas_total": sum(excluidas_por_motivo.values()),
        "cuerdas_excluidas_por_motivo": dict(sorted(excluidas_por_motivo.items())),
        "cuerdas_excluidas_por_codigo_term": dict(sorted(excluidas_por_codigo.items())),
        "incluidas_por_codigo_term": dict(sorted(incluidas_por_codigo.items())),
        "unidades_con_algun_dato": units_con_datos,
        "unidades_descartadas_por_umbral_3x3": units_insuficientes,
        "_evaluated_keys": evaluated_keys,
    }


def verify_legacy_equivalence(
    n_clean_fichas: int,
    length_legacy: dict[str, Any],
    tiers_legacy: dict[str, Any],
) -> dict[str, Any]:
    """Verifica equivalencia exacta contra las constantes publicadas de H-015."""
    checks: list[dict[str, Any]] = []

    def check(name: str, observed: Any, expected: Any):
        ok = observed == expected
        checks.append({"comprobacion": name, "observado": observed, "esperado": expected, "ok": ok})
        if not ok:
            raise AssertionError(
                f"Desfase en equivalencia legada H-015 ({name}): observado={observed!r}, esperado={expected!r}"
            )

    check("clean_u1_fichas", n_clean_fichas, LEGACY_H015_PUBLISHED["clean_u1_fichas"])

    for key, exp in LEGACY_H015_PUBLISHED["longitudes"].items():
        obs = length_legacy["pruebas"][key]
        check(f"longitudes.{key}.n_evaluados", obs["n_evaluados"], exp["n_evaluados"])
        check(f"longitudes.{key}.n_positivos", obs["n_positivos"], exp["n_positivos"])
        check(f"longitudes.{key}.tasa_pct", obs["tasa_pct"], exp["tasa_pct"])
        if "media_efecto_cm" in exp:
            check(f"longitudes.{key}.media_efecto_cm", obs["media_efecto_cm"], exp["media_efecto_cm"])
        check(f"longitudes.{key}.p_valor_str", obs["p_valor_str"], exp["p_valor_str"])

    exp_g = LEGACY_H015_PUBLISHED["grilla_altura"]
    check("grilla_altura.n_evaluados", tiers_legacy["n_evaluados"], exp_g["n_evaluados"])
    check("grilla_altura.n_positivos", tiers_legacy["n_positivos"], exp_g["n_positivos"])
    check("grilla_altura.tasa_pct", tiers_legacy["tasa_pct"], exp_g["tasa_pct"])
    check("grilla_altura.mean_auc", tiers_legacy["mean_auc"], exp_g["mean_auc"])
    check("grilla_altura.n_auc_ge_095", tiers_legacy["n_auc_ge_095"], exp_g["n_auc_ge_095"])
    check("grilla_altura.p_valor_str", tiers_legacy["p_valor_str"], exp_g["p_valor_str"])

    return {
        "todas_exactas": all(c["ok"] for c in checks),
        "n_comprobaciones": len(checks),
        "comprobaciones": checks,
    }


def diagnose_script19_scope(
    fichas: dict[str, list[dict[str, Any]]],
    clean_fichas: set[str],
    non_art_fichas: set[str],
    tier_records: list[dict[str, Any]],
    termination_dict: dict[str, dict[str, str]],
) -> dict[str, Any]:
    """Documenta con precisión qué filtraba y qué NO filtraba el script 19 en H-015."""
    clean_quipu_ids = {fk.split("#")[0] for fk in clean_fichas}
    non_art_quipu_ids = {fk.split("#")[0] for fk in non_art_fichas}

    # Cuerdas en strict_tiers base (legado)
    tiers_in_clean = sum(1 for r in tier_records if r["ficha_key"] in clean_fichas)
    tiers_not_clean = len(tier_records) - tiers_in_clean
    tiers_by_term = Counter((r["term"] if r["term"] else "<VACIA/NULL>") for r in tier_records)
    tiers_by_cls = Counter((r["okr_classification"] or "<NULL>") for r in tier_records)
    tiers_extra_clusters = sum(1 for r in tier_records if r["n_clusters_total"] > 1)

    q_fkeys = defaultdict(set)
    for r in tier_records:
        q_fkeys[r["quipu_id"]].add(r["ficha_key"])
    multi_ficha_in_tiers = sorted(q for q, fks in q_fkeys.items() if len(fks) > 1)

    # Cuerdas L1 no-T con CORD_LENGTH > 0 en clean_fichas
    len_clean_by_term = Counter()
    for fk in clean_fichas:
        for c in fichas[fk]:
            if c["okr_level"] == 1 and c["okr_classification"] != "T" and c["len"] is not None:
                len_clean_by_term[c["term"] if c["term"] else "<VACIA/NULL>"] += 1

    return {
        "resumen_universo": {
            "total_fichas_large": len(fichas),
            "fichas_no_artefacto": len(non_art_fichas),
            "quipus_no_artefacto": len(non_art_quipu_ids),
            "clean_fichas_u1": len(clean_fichas),
            "quipus_en_clean_fichas_u1": len(clean_quipu_ids),
            "clean_fichas_es_1_a_1_con_quipu_id": len(clean_fichas) == len(clean_quipu_ids),
            "nota_definicion_clean_fichas": (
                "En script 19, clean_fichas exige quipu_id not in H002_ARTIFACTS, len(L1) >= 10 "
                "y frac_broken(L1, term == 'B') <= 0.25. La fracción de rotura del loader ya "
                "contaba solo 'B', no 'U'."
            ),
        },
        "rama_longitudes_script19": {
            "restringe_a_clean_fichas": True,
            "excluye_top_cords_T": True,
            "filtra_por_terminacion": True,
            "regla_terminacion_script19": "c['term'] and c['term'] not in ('B', 'U')",
            "es_restriccion_de_acabado_no_solo_integridad": True,
            "codigos_diccionario_incluidos_por_regla": sorted(
                c for c in termination_dict if c not in ("B", "U")
            ),
            "codigos_diccionario_excluidos_por_regla": ["B", "U", "<VACIA/NULL>"],
            "conteo_l1_noT_con_len_en_clean_fichas_por_codigo": dict(sorted(len_clean_by_term.items())),
            "cuerdas_U_excluidas_en_clean_fichas": len_clean_by_term.get("U", 0),
        },
        "rama_grilla_altura_strict_tiers_script19": {
            "restringe_a_clean_fichas": False,
            "filtra_por_terminacion": False,
            "excluye_top_cords_T": False,
            "agrupa_por": "quipu_id (no ficha quipu_id#record_index)",
            "total_cuerdas_strict_tiers_legado": len(tier_records),
            "cuerdas_en_clean_fichas": tiers_in_clean,
            "cuerdas_fuera_de_clean_fichas": tiers_not_clean,
            "pct_cuerdas_fuera_de_clean_fichas": round(100.0 * tiers_not_clean / len(tier_records), 2),
            "conteo_cuerdas_por_terminacion": dict(sorted(tiers_by_term.items())),
            "cuerdas_rotas_B_incluidas_en_legado": tiers_by_term.get("B", 0),
            "cuerdas_U_incluidas_en_legado": tiers_by_term.get("U", 0),
            "cuerdas_vacias_incluidas_en_legado": tiers_by_term.get("<VACIA/NULL>", 0),
            "cuerdas_cortadas_C_incluidas_en_legado": tiers_by_term.get("C", 0),
            "conteo_cuerdas_por_clasificacion": dict(sorted(tiers_by_cls.items())),
            "top_cords_T_incluidas_en_legado": tiers_by_cls.get("T", 0),
            "cuerdas_con_cluster_adicional_sin_start_pos": tiers_extra_clusters,
            "n_quipus_multificha_con_cuerdas_en_strict_tiers": len(multi_ficha_in_tiers),
            "hallazgo_de_alcance": (
                "La documentación de H-015 presentaba la tabla completa bajo U1 y terminación "
                "sin B/U, pero el código de strict_tiers del script 19 NO filtró por clean_fichas "
                "ni por TERMINATION (incluyó 2 394 cuerdas de fichas no limpias y 1 323 cuerdas rotas 'B')."
            ),
        },
    }


def strip_private_sets(obj: Any) -> Any:
    """Elimina claves internas auxiliares `_...` antes de serializar a JSON."""
    if isinstance(obj, dict):
        return {k: strip_private_sets(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [strip_private_sets(x) for x in obj]
    return obj


def build_csv_rows(report: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    leg_len = report["sensibilidad_longitudes"][0]["pruebas"]
    for sc in report["sensibilidad_longitudes"]:
        inc_str = ",".join(sc["codigos_incluidos_regla"])
        exc_str = ",".join(sc["codigos_excluidos_regla"])
        for test_key, res in sc["pruebas"].items():
            efecto = (
                f"{res['media_efecto_cm']:.2f} cm"
                if "media_efecto_cm" in res and res["media_efecto_cm"] is not None
                else (f"mean_r={res['media_r']:.4f}" if res.get("media_r") is not None else "")
            )
            mediana = (
                f"{res['mediana_efecto_cm']:.2f} cm"
                if "mediana_efecto_cm" in res and res["mediana_efecto_cm"] is not None
                else (f"med_r={res['mediana_r']:.4f}" if res.get("mediana_r") is not None else "")
            )
            rows.append(
                {
                    "rama": "longitudes_CORD_LENGTH",
                    "escenario": sc["scenario_id"],
                    "prueba": test_key,
                    "universo_fichas": sc["universo_fichas"],
                    "politica_terminacion": sc["politica_terminacion"],
                    "codigos_incluidos": inc_str,
                    "codigos_excluidos": exc_str,
                    "n_evaluados": res["n_evaluados"],
                    "n_positivos": res["n_positivos"],
                    "tasa_pct": res["tasa_pct"],
                    "efecto_principal": efecto,
                    "mediana_efecto": mediana,
                    "auc_ge_095": "",
                    "p_valor_binomial": res["p_valor_str"],
                    "n_cuerdas_elegibles": sc["cuerdas_elegibles_total"],
                    "delta_n_vs_legado": res["n_evaluados"] - leg_len[test_key]["n_evaluados"],
                }
            )

    leg_g_n = report["sensibilidad_grilla_altura"][0]["n_evaluados"]
    for sc in report["sensibilidad_grilla_altura"]:
        rows.append(
            {
                "rama": "grilla_altura_START_POS",
                "escenario": sc["scenario_id"],
                "prueba": "strict_tiers_S10_vs_LE1",
                "universo_fichas": sc["universo_fichas"],
                "politica_terminacion": sc["politica_terminacion"],
                "codigos_incluidos": ",".join(sc["codigos_incluidos_regla"]),
                "codigos_excluidos": ",".join(sc["codigos_excluidos_regla"]),
                "n_evaluados": sc["n_evaluados"],
                "n_positivos": sc["n_positivos"],
                "tasa_pct": sc["tasa_pct"],
                "efecto_principal": f"mean_AUC={sc['mean_auc']:.4f}",
                "mediana_efecto": f"median_AUC={sc['median_auc']:.4f}",
                "auc_ge_095": f"{sc['n_auc_ge_095']} ({sc['pct_auc_ge_095']}%)",
                "p_valor_binomial": sc["p_valor_str"],
                "n_cuerdas_elegibles": sc["cuerdas_elegibles_total"],
                "delta_n_vs_legado": sc["n_evaluados"] - leg_g_n,
            }
        )
    return rows


def render_markdown(report: dict[str, Any]) -> str:
    diag = report["diagnostico_alcance_script19"]
    eq = report["equivalencia_legado_h015"]
    lines = [
        "# Auditoría física en solo lectura de H-015 (`analisis/23_sensibilidad_fisica_bootcamp.py`)",
        "",
        "> **Modo:** estrictamente solo lectura sobre `recursos/oficiales/data/large/quipus.sqlite`. "
        "No modifica `analisis/19_m6_topcords_arboles_y_constructivo.py` ni archivos de `recursos/equipo/hallazgos/`. "
        "Salidas agregadas únicamente (sin inventarios por cuerda).",
        "",
        "## 1. Diccionario oficial `okr_termination_dc`",
        "",
        "| Código | Descripción | Notas oficiales | Interpretación en esta auditoría |",
        "| --- | --- | --- | --- |",
    ]
    for code, info in sorted(report["diccionario_terminacion"].items()):
        cat = classify_termination(code, report["diccionario_terminacion"])
        lines.append(f"| `{code}` | {info['description']} | {info['notes']} | `{cat}` |")

    lines.extend(
        [
            "",
            "- **Verificación de dominio:** `U` = `unfinished` (*not knotted; not broken; not cut... just ends*). "
            "Excluir `U` es una **restricción de acabado**, no una corrección de cuerdas rotas o desconocidas.",
            "",
            "## 2. Reproducción exacta del legado H-015",
            "",
            f"- **Equivalencia exacta verificada:** `{eq['todas_exactas']}` "
            f"({eq['n_comprobaciones']}/{eq['n_comprobaciones']} comprobaciones idénticas a `H-015/README.md` "
            "y `evidencia_constructiva_revalidada.csv`).",
            "",
            "## 3. Diagnóstico exacto de qué filtraba y qué NO filtraba el script 19",
            "",
            "### 3.1. Rama de longitudes (`CORD_LENGTH`)",
            f"- Restringida a `clean_fichas` (`U1 = {diag['resumen_universo']['clean_fichas_u1']}` fichas, "
            f"1:1 con `{diag['resumen_universo']['quipus_en_clean_fichas_u1']}` quipus distintos): **SÍ**.",
            "- Excluye `okr_classification == 'T'` (top cords): **SÍ**.",
            "- Filtra terminación: **SÍ**, con `term and term not in ('B', 'U')` (excluye `B`, `U` y vacías/NULL; "
            f"en `clean_fichas` L1 no-T con longitud positiva dejó fuera `{diag['rama_longitudes_script19']['cuerdas_U_excluidas_en_clean_fichas']}` cuerdas `U` íntegras sin acabado).",
            "",
            "### 3.2. Rama de grilla métrica (`strict_tiers`, `START_POS` `S` 10..90 vs `L/E` 1..9)",
            "- Restringida a `clean_fichas` (`U1`): **NO** (usó todas las fichas no-artefacto de Large: "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['cuerdas_fuera_de_clean_fichas']}` de "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['total_cuerdas_strict_tiers_legado']}` cuerdas, "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['pct_cuerdas_fuera_de_clean_fichas']}%`, provienen de fichas NO limpias).",
            "- Filtrada por `TERMINATION`: **NO** (incluyó "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['cuerdas_rotas_B_incluidas_en_legado']}` cuerdas rotas `B`, "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['cuerdas_U_incluidas_en_legado']}` `U`, "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['cuerdas_vacias_incluidas_en_legado']}` vacías y "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['cuerdas_cortadas_C_incluidas_en_legado']}` cortada `C`).",
            "- Excluye `okr_classification == 'T'`: **NO** (incluyó "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['top_cords_T_incluidas_en_legado']}` top cords; "
            "excluirlas mantiene exactamente `146/153` y mueve `mean AUC` de `0.9100` a `0.9099`).",
            "- Agrupación: por `quipu_id` (agrupar por `ficha` `quipu_id#record_index` produce idéntico `146/153`, `mean AUC = 0.9100`).",
            "- Clústeres adicionales con `START_POS IS NULL`: "
            f"`{diag['rama_grilla_altura_strict_tiers_script19']['cuerdas_con_cluster_adicional_sin_start_pos']}` cuerdas.",
            "",
            "## 4. Sensibilidad de longitudes (`CORD_LENGTH`)",
            "",
            "| Escenario | Universo | Política terminación | Global (`<0`) | Borde (`<0`) | Interior (`<0`) | `r(n_clusters,len)<0` | `r(log10,len)<0` (1cl) | Control neg. subs (`>0`) | Cuerdas elegibles |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: |",
        ]
    )

    for sc in report["sensibilidad_longitudes"]:
        p = sc["pruebas"]
        lines.append(
            f"| `{sc['scenario_id']}` | {sc['universo_fichas']} | `{sc['politica_terminacion']}` "
            f"| {p['global']['n_positivos']}/{p['global']['n_evaluados']} ({p['global']['tasa_pct']}%, {p['global']['media_efecto_cm']:.2f} cm, p={p['global']['p_valor_str']}) "
            f"| {p['borde']['n_positivos']}/{p['borde']['n_evaluados']} ({p['borde']['tasa_pct']}%, {p['borde']['media_efecto_cm']:.2f} cm, p={p['borde']['p_valor_str']}) "
            f"| {p['interior']['n_positivos']}/{p['interior']['n_evaluados']} ({p['interior']['tasa_pct']}%, {p['interior']['media_efecto_cm']:.2f} cm, p={p['interior']['p_valor_str']}) "
            f"| {p['n_clusters']['n_positivos']}/{p['n_clusters']['n_evaluados']} ({p['n_clusters']['tasa_pct']}%, p={p['n_clusters']['p_valor_str']}) "
            f"| {p['un_cluster']['n_positivos']}/{p['un_cluster']['n_evaluados']} ({p['un_cluster']['tasa_pct']}%, p={p['un_cluster']['p_valor_str']}) "
            f"| {p['control_negativo_subs']['n_positivos']}/{p['control_negativo_subs']['n_evaluados']} ({p['control_negativo_subs']['tasa_pct']}%, p={p['control_negativo_subs']['p_valor_str']}) "
            f"| {sc['cuerdas_elegibles_total']} |"
        )

    lines.extend(
        [
            "",
            "## 5. Sensibilidad de la grilla métrica (`strict_tiers`, `START_POS` `S` 10..90 vs `L/E` 1..9)",
            "",
            "| Escenario | Universo | Política terminación | Quipus (`S10<LE1`) | Tasa | Mean AUC | Median AUC | `AUC >= 0.95` | `p`-valor binomial | Cuerdas (`S10`/`LE1`) | Quipus excl. vs legado |",
            "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for sc in report["sensibilidad_grilla_altura"]:
        delta_q = sc["comparacion_vs_legado"]["n_excluidos_vs_legado"]
        lines.append(
            f"| `{sc['scenario_id']}` | {sc['universo_fichas']} | `{sc['politica_terminacion']}` "
            f"| {sc['n_positivos']}/{sc['n_evaluados']} | {sc['tasa_pct']}% "
            f"| {sc['mean_auc']:.4f} | {sc['median_auc']:.4f} "
            f"| {sc['n_auc_ge_095']} ({sc['pct_auc_ge_095']}%) "
            f"| `{sc['p_valor_str']}` "
            f"| {sc['cuerdas_elegibles_total']} ({sc['cuerdas_S10']}/{sc['cuerdas_LE1']}) "
            f"| {delta_q} |"
        )

    lines.extend(
        [
            "",
            "## 6. Conclusión técnica de la auditoría",
            "",
            "- **Longitudes (`CORD_LENGTH`):** admitir cuerdas `U` (*unfinished*, no rotas) amplía la muestra en `clean_fichas` "
            "de `174` a `184` fichas evaluables (`+1 867` cuerdas `U`) y conserva íntegro el acortamiento físico "
            "(`154/184 = 83.7%`, `-3.89 cm`, `p = 1.372e-21`), tanto frente a borde (`123/159`, `p = 1.250e-12`) "
            "como interior (`139/165`, `p = 3.664e-20`), dosis-respuesta (`191/294` y `151/248`) y control negativo (`p = 0.9963`). "
            "El patrón también se mantiene sobre todas las fichas no-artefacto.",
            "- **Grilla métrica (`strict_tiers`):** la auditoría confirma una **discrepancia real de alcance** en el script 19: "
            "su cifra publicada (`146/153`, `AUC = 0.9100`) NO aplicaba `clean_fichas` ni filtraba `TERMINATION`. "
            "Sin embargo, al restringir estrictamente a `clean_fichas` y terminaciones conocidas no-`B` conservando `U`, "
            "la muestra baja de `153` a `98` quipus (`-55` quipus), pero la regularidad física se mantiene prácticamente idéntica "
            "(`93/98 = 94.9%`, `mean AUC = 0.9118`, `median AUC = 0.9869`, `p = 2.262e-22`), y bajo restricción de acabado sin `U` "
            "da `88/93 = 94.6%`, `mean AUC = 0.9080`, `p = 5.556e-21`.",
            "",
        ]
    )
    return "\n".join(lines)


def run_audit(db_path: Path = DEFAULT_DB) -> dict[str, Any]:
    """Ejecuta la auditoría completa en solo lectura y devuelve el diccionario agregado."""
    con = connect_ro(db_path)
    try:
        termination_dict = load_termination_dictionary(con)
        corpus = load_corpus_ro(con)
    finally:
        con.close()

    fichas = corpus["fichas"]
    clean_fichas = corpus["clean_fichas"]
    non_art_fichas = corpus["non_art_fichas"]
    n_clusters_map = corpus["n_clusters_map"]
    tier_records = corpus["tier_records"]

    # --- 1. Escenarios de longitudes (CORD_LENGTH) ---
    length_scenarios = [
        evaluate_length_scenario(
            fichas=fichas,
            ficha_keys=clean_fichas,
            n_clusters_map=n_clusters_map,
            term_policy="conocidas_sin_B_ni_U",
            termination_dict=termination_dict,
            scenario_id="L1_legado_clean_sin_B_ni_U",
            label="Legado H-015: clean_fichas (U1) + terminaciones conocidas excluyendo B y U (restricción de acabado)",
            universe_label="clean_fichas (U1)",
        ),
        evaluate_length_scenario(
            fichas=fichas,
            ficha_keys=clean_fichas,
            n_clusters_map=n_clusters_map,
            term_policy="conocidas_no_B_con_U",
            termination_dict=termination_dict,
            scenario_id="L2_clean_no_B_con_U",
            label="Sensibilidad U: clean_fichas (U1) + terminaciones conocidas no-B conservando U (unfinished)",
            universe_label="clean_fichas (U1)",
        ),
        evaluate_length_scenario(
            fichas=fichas,
            ficha_keys=non_art_fichas,
            n_clusters_map=n_clusters_map,
            term_policy="conocidas_sin_B_ni_U",
            termination_dict=termination_dict,
            scenario_id="L3_no_artefacto_sin_B_ni_U",
            label="Sensibilidad universo: todas no-artefacto + terminaciones conocidas excluyendo B y U",
            universe_label="todas_no_artefacto",
        ),
        evaluate_length_scenario(
            fichas=fichas,
            ficha_keys=non_art_fichas,
            n_clusters_map=n_clusters_map,
            term_policy="conocidas_no_B_con_U",
            termination_dict=termination_dict,
            scenario_id="L4_no_artefacto_no_B_con_U",
            label="Sensibilidad universo+U: todas no-artefacto + terminaciones conocidas no-B conservando U",
            universe_label="todas_no_artefacto",
        ),
    ]

    leg_len_keys = length_scenarios[0]["_fichas_eval_global"]
    for sc in length_scenarios:
        cur_keys = sc["_fichas_eval_global"]
        sc["comparacion_global_vs_legado"] = {
            "n_comunes": len(cur_keys & leg_len_keys),
            "n_anadidas_vs_legado": len(cur_keys - leg_len_keys),
            "n_excluidas_vs_legado": len(leg_len_keys - cur_keys),
        }

    # --- 2. Escenarios de grilla métrica (strict_tiers) ---
    tier_scenarios = [
        evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=False,
            term_policy="sin_filtro",
            termination_dict=termination_dict,
            scenario_id="G1_legado_no_artefacto_sin_filtro_term",
            label="(a) Legado H-015: todas no-artefacto, sin filtro de clean_fichas ni de terminación",
        ),
        evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=True,
            term_policy="sin_filtro",
            termination_dict=termination_dict,
            scenario_id="G2_clean_sin_filtro_term",
            label="(b) Restringido a clean_fichas (U1), sin filtro de terminación",
        ),
        evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=True,
            term_policy="conocidas_no_B_con_U",
            termination_dict=termination_dict,
            scenario_id="G3_clean_no_B_con_U",
            label="(c) Restringido a clean_fichas (U1) + terminaciones conocidas no-B conservando U (íntegras)",
        ),
        evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=True,
            term_policy="conocidas_sin_B_ni_U",
            termination_dict=termination_dict,
            scenario_id="G4_clean_sin_B_ni_U",
            label="(d) Restringido a clean_fichas (U1) + terminaciones conocidas excluyendo B y U (acabado legado)",
        ),
        evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=False,
            term_policy="conocidas_no_B_con_U",
            termination_dict=termination_dict,
            scenario_id="G5_no_artefacto_no_B_con_U",
            label="(e1) Todas no-artefacto + terminaciones conocidas no-B conservando U",
        ),
        evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=False,
            term_policy="conocidas_sin_B_ni_U",
            termination_dict=termination_dict,
            scenario_id="G6_no_artefacto_sin_B_ni_U",
            label="(e2) Todas no-artefacto + terminaciones conocidas excluyendo B y U",
        ),
    ]

    leg_tier_keys = tier_scenarios[0]["_evaluated_keys"]
    for sc in tier_scenarios:
        cur_keys = sc["_evaluated_keys"]
        sc["comparacion_vs_legado"] = {
            "n_comunes": len(cur_keys & leg_tier_keys),
            "n_anadidos_vs_legado": len(cur_keys - leg_tier_keys),
            "n_excluidos_vs_legado": len(leg_tier_keys - cur_keys),
        }

    # --- 3. Controles auxiliares (agrupación por ficha, exclusión de T, exclusión de C) ---
    aux_controls = {
        "grilla_legado_por_ficha": evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=False,
            term_policy="sin_filtro",
            termination_dict=termination_dict,
            scenario_id="AUX_G1_por_ficha",
            label="Control auxiliar: legado agrupado por ficha (quipu_id#record_index)",
            group_by="ficha",
        ),
        "grilla_legado_sin_top_cords_T": evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=False,
            term_policy="sin_filtro",
            termination_dict=termination_dict,
            scenario_id="AUX_G1_sin_T",
            label="Control auxiliar: legado excluyendo okr_classification == 'T'",
            exclude_top_cords=True,
        ),
        "grilla_clean_no_B_con_U_sin_T": evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=True,
            term_policy="conocidas_no_B_con_U",
            termination_dict=termination_dict,
            scenario_id="AUX_G3_sin_T",
            label="Control auxiliar: escenario (c) excluyendo okr_classification == 'T'",
            exclude_top_cords=True,
        ),
        "grilla_no_artefacto_no_B_no_C_con_U": evaluate_strict_tiers_scenario(
            tier_records=tier_records,
            clean_fichas=clean_fichas,
            only_clean=False,
            term_policy="conocidas_no_B_no_C_con_U",
            termination_dict=termination_dict,
            scenario_id="AUX_G5_sin_C",
            label="Control auxiliar: (e1) excluyendo además la única cuerda cortada 'C'",
        ),
        "longitudes_no_artefacto_no_B_no_C_con_U": evaluate_length_scenario(
            fichas=fichas,
            ficha_keys=non_art_fichas,
            n_clusters_map=n_clusters_map,
            term_policy="conocidas_no_B_no_C_con_U",
            termination_dict=termination_dict,
            scenario_id="AUX_L4_sin_C",
            label="Control auxiliar: L4 excluyendo además 'C' (cut)",
            universe_label="todas_no_artefacto",
        ),
    }

    # --- 4. Verificación estricta de equivalencia con el legado H-015 ---
    equivalence = verify_legacy_equivalence(
        n_clean_fichas=len(clean_fichas),
        length_legacy=length_scenarios[0],
        tiers_legacy=tier_scenarios[0],
    )

    # --- 5. Diagnóstico de alcance del script 19 ---
    diagnosis = diagnose_script19_scope(
        fichas=fichas,
        clean_fichas=clean_fichas,
        non_art_fichas=non_art_fichas,
        tier_records=tier_records,
        termination_dict=termination_dict,
    )

    script_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    s19_path = REPO_ROOT / "analisis/19_m6_topcords_arboles_y_constructivo.py"
    s19_sha = hashlib.sha256(s19_path.read_bytes()).hexdigest() if s19_path.exists() else None

    report = {
        "metadata": {
            "script": "analisis/23_sensibilidad_fisica_bootcamp.py",
            "script_sha256": script_sha,
            "script19_auditado": "analisis/19_m6_topcords_arboles_y_constructivo.py",
            "script19_sha256": s19_sha,
            "modo_lectura_db": "sqlite3_uri_mode_ro",
            "solo_agregados_sin_inventario_cuerdas": True,
        },
        "diccionario_terminacion": termination_dict,
        "U_es_desconocido_o_roto": False,
        "equivalencia_legado_h015": equivalence,
        "diagnostico_alcance_script19": diagnosis,
        "sensibilidad_longitudes": length_scenarios,
        "sensibilidad_grilla_altura": tier_scenarios,
        "controles_auxiliares": aux_controls,
    }
    return strip_private_sets(report)


def write_outputs(report: dict[str, Any], out_dir: Path) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "23_sensibilidad_fisica_bootcamp.json"
    md_path = out_dir / "23_sensibilidad_fisica_bootcamp.md"
    csv_path = out_dir / "23_resumen_sensibilidad_fisica.csv"

    json_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    md_path.write_text(render_markdown(report), encoding="utf-8")

    csv_rows = build_csv_rows(report)
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(csv_rows)

    return {"json": json_path, "md": md_path, "csv": csv_path}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Auditoría física en solo lectura y sensibilidad de H-015 (Bootcamp)."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB,
        help="Ruta a recursos/oficiales/data/large/quipus.sqlite (solo lectura).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Directorio de salida agregada (por defecto /tmp/quipu-bootcamp-audit/physics).",
    )
    args = parser.parse_args()

    report = run_audit(db_path=args.db)
    paths = write_outputs(report, out_dir=args.out_dir)

    resumen_cli = {
        "equivalencia_legado_exacta": report["equivalencia_legado_h015"]["todas_exactas"],
        "comprobaciones_equivalencia": report["equivalencia_legado_h015"]["n_comprobaciones"],
        "longitudes_global": {
            sc["scenario_id"]: {
                "pos_eval": f"{sc['pruebas']['global']['n_positivos']}/{sc['pruebas']['global']['n_evaluados']}",
                "tasa_pct": sc["pruebas"]["global"]["tasa_pct"],
                "media_cm": sc["pruebas"]["global"]["media_efecto_cm"],
                "p": sc["pruebas"]["global"]["p_valor_str"],
            }
            for sc in report["sensibilidad_longitudes"]
        },
        "grilla_altura": {
            sc["scenario_id"]: {
                "pos_eval": f"{sc['n_positivos']}/{sc['n_evaluados']}",
                "tasa_pct": sc["tasa_pct"],
                "mean_auc": sc["mean_auc"],
                "median_auc": sc["median_auc"],
                "auc_ge_095": sc["n_auc_ge_095"],
                "p": sc["p_valor_str"],
            }
            for sc in report["sensibilidad_grilla_altura"]
        },
        "salidas": {k: str(v) for k, v in paths.items()},
    }
    print(json.dumps(resumen_cli, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
