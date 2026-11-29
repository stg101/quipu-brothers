#!/usr/bin/env python3
"""Auditoría complementaria del Bootcamp (color dual, contraste Sierra/Costa y convergencia).

Cierra las 3 hipótesis remanentes de `recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md`:
  1. Complementariedad dual cromática (Diapositiva 6): hilos bicolores/moteados (`:` / `-`)
     en pares adyacentes iguales/aproximados y parejas terminales iguales/aproximadas,
     con permutación estricta de etiquetas de color dentro de cada quipu.
  2. Contraste regional Sierra vs. Costa y foco Lima/Ica (§5): tasas en los patrones del
     Bootcamp (reserva terminal, 3 pares estatales, H6 canónico, artesanos, productores),
     con Fisher exacto bilateral y permutación estratificada por cuartiles de `n_l1`.
  3. Convergencia / co-ocurrencia de los 5 motivos compatibles del Bootcamp (sobre 331
     fichas limpias y 149 protocolos multibloque), con control nulo estratificado por
     tamaño y elegibilidad, más perfil explícito del Top 5 de H-003.

Solo lectura sobre Medium/Large y los JSON de auditoría previa (`14`, `20`, `21`).
Las salidas completas se escriben únicamente en `/tmp/quipu-bootcamp-audit/cross/` por defecto.
"""
from __future__ import annotations

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse
import csv
import hashlib
import itertools
import json
import math
import runpy
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = Path("/tmp/quipu-bootcamp-audit/cross")
DEFAULT_JSON_14 = Path("/tmp/quipu-bootcamp-audit/r6-corregida/14_patrones_modelo_huanuco_nulos.json")
DEFAULT_JSON_20 = Path("/tmp/quipu-bootcamp-audit/local/20_categorias_locales_bootcamp.json")
DEFAULT_JSON_21 = Path("/tmp/quipu-bootcamp-audit/state-b4999/21_arquitectura_estatal_bootcamp.json")

SEED = 2026112825
DEFAULT_B = 4999

EXCLUDE_H002 = {
    "QU0568", "QU0420", "QU0377", "QU0136", "QU0386",
    "QU0376", "QU0112", "QU0113", "QU0434",
}
KNOWN_TERMINATIONS = {"B", "C", "R", "K", "D", "U", "TT"}
TOP5_H003 = ["QU0552", "QU0184", "QU0242", "QU0051", "QU0032"]


# =============================================================================
# UTILIDADES BÁSICAS Y ESTADÍSTICAS
# =============================================================================

def usable_termination(code: str | None) -> bool:
    """Terminación física íntegra conservadora: conserva U (unfinished), excluye B y vacíos/desconocidos."""
    return code in KNOWN_TERMINATIONS and code != "B"


def symmetric_error(a: float, b: float) -> float:
    """Error relativo simétrico 2*|a-b|/(|a|+|b|), idéntico al protocolo del script 21."""
    denom = abs(a) + abs(b)
    if denom <= 0.0 or not (math.isfinite(a) and math.isfinite(b)):
        return math.inf
    return float(2.0 * abs(a - b) / denom)


def color_flags(pattern: str | None) -> tuple[bool, bool, bool, bool]:
    """Devuelve (has_color, has_colon, has_dash, has_colon_or_dash) con reglas congeladas."""
    if pattern is None:
        return (False, False, False, False)
    s = pattern.strip()
    if not s:
        return (False, False, False, False)
    has_colon = ":" in s
    has_dash = "-" in s
    return (True, has_colon, has_dash, has_colon or has_dash)


def holm_adjust(pvalues: list[float] | np.ndarray) -> np.ndarray:
    """Ajuste escalonado de Holm-Bonferroni (conserva NaN si hubiera entradas no finitas)."""
    p = np.asarray(pvalues, dtype=float)
    out = np.full(len(p), np.nan, dtype=float)
    valid = np.flatnonzero(np.isfinite(p))
    m = len(valid)
    if m == 0:
        return out
    pv = p[valid]
    order = np.argsort(pv, kind="mergesort")
    prev = 0.0
    adj = np.empty(m, dtype=float)
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pv[idx])
        prev = max(prev, val)
        adj[idx] = prev
    out[valid] = adj
    return out


def assign_size_quartiles(n_values: list[int] | np.ndarray) -> tuple[np.ndarray, list[float]]:
    """Asigna cuartiles de tamaño n_l1 (0..3) usando los cuantiles [0.25, 0.50, 0.75]."""
    arr = np.asarray(n_values, dtype=float)
    cuts = np.quantile(arr, [0.25, 0.50, 0.75])
    strata = np.searchsorted(cuts, arr, side="right").astype(int)
    return strata, [float(c) for c in cuts]


def clean_json(obj):
    if isinstance(obj, np.ndarray):
        return clean_json(obj.tolist())
    if isinstance(obj, np.generic):
        return clean_json(obj.item())
    if isinstance(obj, Path):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): clean_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean_json(v) for v in obj]
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    return obj


def fmt_p(p: float | None) -> str:
    if p is None or not math.isfinite(p):
        return "NA"
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


# =============================================================================
# CARGA DE CORPUS (SOLO LECTURA) Y PROVENANCE GEOGRAFÍA (COHERENTE CON SCRIPT 16)
# =============================================================================

def load_clean_records_and_geo():
    """Carga las 331 fichas limpias conservadoras con colores, grupos, integridad y geografía."""
    ns03 = runpy.run_path(str(ROOT / "analisis/03_taxonomia_y_auditoria_large.py"), run_name="cross25_loader03")
    ns16 = runpy.run_path(str(ROOT / "analisis/16_planificacion_benford_sierra_costa_nudos.py"), run_name="cross25_geo16")
    classify_geography = ns16["classify_geography"]

    med = ns03["connect_ro"](ns03["MED_DB"])
    large = ns03["connect_ro"](ns03["LRG_DB"])
    med.execute("PRAGMA query_only=ON")
    large.execute("PRAGMA query_only=ON")

    # Verificar dominio oficial de terminaciones (U = unfinished)
    domain = large.execute("SELECT TERM_CD, TERMINATION_DESCR FROM okr_termination_dc").fetchall()
    assert any(row["TERM_CD"] == "U" and row["TERMINATION_DESCR"] == "unfinished" for row in domain), (
        "El diccionario oficial okr_termination_dc ya no define U como unfinished"
    )

    # Metadatos geográficos (misma consulta que script 16, indexada por (quipu_id, record_index))
    geo_by_key: dict[tuple[str, int], tuple[str | None, str | None, str | None]] = {}
    for row in large.execute(
        """
        SELECT q.quipu_id, sr.record_index, q.provenance,
               COALESCE(km.PROVENANCE, am.PROVENANCE) AS raw_prov,
               COALESCE(km.REGION, am.REGION) AS raw_reg
        FROM quipu q
        LEFT JOIN source_record sr ON q.quipu_id = sr.quipu_id
        LEFT JOIN okr_khipu_main km ON sr.source = 'okr' AND sr.okr_quipu_id = km.KHIPU_ID
        LEFT JOIN as1_as9_khipu_main am ON sr.source = 'as1_as9' AND sr.okr_quipu_id = am.KHIPU_ID
        """
    ):
        geo_by_key[(row["quipu_id"], row["record_index"])] = (
            row["provenance"],
            row["raw_prov"],
            row["raw_reg"],
        )

    cache = ns03["preload_large_cache"](large)
    raw_records = ns03["load_medium_records"](med)

    exclusions = Counter()
    records = []
    for rec in raw_records:
        rec["l1"].sort(key=lambda cord: (cord["recorded_order"], cord["cord_id"]))
        n = len(rec["l1"])
        physical = [cache["ocord"].get(c["cord_id"]) for c in rec["l1"]]
        missing = sum(p is None for p in physical)
        bad = sum(p is not None and not usable_termination(p["TERMINATION"]) for p in physical)
        st = ns03["analyze_record_full"](rec, cache)
        reason = (
            "short"
            if n < 12
            else "artifact"
            if rec["quipu_id"] in EXCLUDE_H002 or st["coding_artifact_flag"]
            else "unlinked"
            if missing
            else "integrity_B_unknown"
            if bad / n > 0.25
            else None
        )
        if reason is not None:
            exclusions[reason] += 1
            continue

        arch = ns03["classify_record"](
            ns03["detect_summation"](rec),
            ns03["detect_color_periodicity"](rec),
            st,
        )

        # Valores numéricos (NULL != 0; solo terminaciones íntegras)
        intact_mask = np.array(
            [p is not None and usable_termination(p["TERMINATION"]) for p in physical],
            dtype=bool,
        )
        values = np.array(
            [
                float(c["total_value"])
                if (c["total_value"] is not None and ok)
                else np.nan
                for c, ok in zip(rec["l1"], intact_mask)
            ],
            dtype=float,
        )

        # Banderas cromáticas congeladas
        c_has = np.zeros(n, dtype=bool)
        c_colon = np.zeros(n, dtype=bool)
        c_dash = np.zeros(n, dtype=bool)
        c_any = np.zeros(n, dtype=bool)
        for i, cord in enumerate(rec["l1"]):
            hc, col, dsh, any_bm = color_flags(cord["color_pattern"])
            c_has[i] = hc
            c_colon[i] = col
            c_dash[i] = dsh
            c_any[i] = any_bm

        cord_index = {c["cord_id"]: i for i, c in enumerate(rec["l1"])}
        rawgroups = [list(g) for _, g in itertools.groupby(rec["l1"], lambda c: c["okr_group_id"])]
        groups = [[cord_index[c["cord_id"]] for c in g] for g in rawgroups]
        valid_groups = [
            g for g, raw in zip(groups, rawgroups)
            if raw[0]["okr_group_id"] is not None and raw[0]["okr_group_id"] > 0
        ]

        qprov, rprov, rreg = geo_by_key.get(
            (rec["quipu_id"], rec["record_index"]),
            geo_by_key.get((rec["quipu_id"], 1), (rec["provenance"], None, None)),
        )
        macro_region, site_group, is_lima_ica = classify_geography(rprov, rreg)

        records.append(
            dict(
                q=rec["quipu_id"],
                rec=rec["record_index"],
                alias=rec["alias"] or "",
                archetype=arch,
                n_l1=n,
                bad_terminations=bad,
                intact_mask=intact_mask,
                values=values,
                has_color=c_has,
                has_colon=c_colon,
                has_dash=c_dash,
                has_bicolor_or_moteado=c_any,
                groups=groups,
                valid_groups=valid_groups,
                macro_region=macro_region,
                site_group=site_group,
                is_lima_ica=bool(is_lima_ica),
                raw_prov=rprov or "",
                raw_reg=rreg or "",
                raw_l1=rec["l1"],
            )
        )

    huanuco = ns03["load_huanuco"]()
    med.close()
    large.close()
    return records, dict(exclusions), huanuco, ns03


# =============================================================================
# 1. COMPLEMENTARIEDAD DUAL CROMÁTICA (DIAPOSITIVA 6)
# =============================================================================

PAIR_DEFS = [
    ("pares_adyacentes_tol0", "adjacent_within_group", 0.0),
    ("pares_adyacentes_tol10", "adjacent_within_group", 0.10),
    ("parejas_terminales_tol10", "terminal_pairs", 0.10),
]

COLOR_FEATURES = [
    ("colon_barber_pole", "has_colon"),
    ("dash_moteado", "has_dash"),
    ("bicolor_o_moteado", "has_bicolor_or_moteado"),
]


def find_dual_pair_cord_indices(
    values: np.ndarray,
    valid_groups: list[list[int]],
    mode: str,
    tol: float = 0.10,
    min_val: float = 10.0,
) -> tuple[list[int], list[tuple[int, int]]]:
    """Identifica pares numéricos iguales/aproximados y sus índices de cuerda únicos."""
    n = len(values)
    pairs: list[tuple[int, int]] = []
    if mode == "adjacent_within_group":
        for g in valid_groups:
            for j in range(len(g) - 1):
                i0, i1 = g[j], g[j + 1]
                v0, v1 = float(values[i0]), float(values[i1])
                if math.isfinite(v0) and math.isfinite(v1) and v0 >= min_val and v1 >= min_val:
                    if symmetric_error(v0, v1) <= tol + 1e-12:
                        pairs.append((i0, i1))
    elif mode == "terminal_pairs":
        if n >= 2:
            candidates = [(0, 1)]
            if n > 2:
                candidates.append((n - 2, n - 1))
            for i0, i1 in candidates:
                v0, v1 = float(values[i0]), float(values[i1])
                if math.isfinite(v0) and math.isfinite(v1) and v0 >= min_val and v1 >= min_val:
                    if symmetric_error(v0, v1) <= tol + 1e-12:
                        pairs.append((i0, i1))
    else:
        raise ValueError(f"Modo de pares desconocido: {mode}")

    indices = sorted({idx for pair in pairs for idx in pair})
    return indices, pairs


def evaluate_color_complementarity(
    records: list[dict],
    b: int = DEFAULT_B,
    seed: int = SEED,
    cohort_label: str = "todas_limpias",
) -> dict:
    """Evalúa enriquecimiento de `:` / `-` / `(: o -)` en pares duales vs resto intacto del mismo quipu.

    Control nulo estricto: permuta conjuntamente las etiquetas de color dentro de cada quipu
    entre todas las posiciones con terminación íntegra y color registrado, manteniendo fijos
    los valores numéricos, grupos OKR y posiciones de pares.
    """
    rng = np.random.default_rng(seed)

    # Precalcular pool válido y conjuntos T_q / R_q por quipu y definición de par
    contrast_keys = [(pname, fname) for pname, _, _ in PAIR_DEFS for fname, _ in COLOR_FEATURES]
    # Acumuladores por contraste: suma de diffs por quipu y conteos agrupados por cuerda
    acc = {
        key: dict(
            n_quipus=0,
            n_informative_quipus=0,
            n_pairs_total=0,
            n_cords_target=0,
            n_cords_rest=0,
            sum_target_frac_obs=0.0,
            sum_rest_frac_obs=0.0,
            n_quipus_pos=0,
            n_quipus_neg=0,
            n_quipus_tie=0,
            sum_diff_vec=np.zeros(b + 1, dtype=float),
            sum_target_hits_vec=np.zeros(b + 1, dtype=float),
            sum_total_hits_pool=0,
            # Para CMH diagnóstico
            cmh_tables=[],
        )
        for key in contrast_keys
    }

    for rec in records:
        pool_idx = np.flatnonzero(rec["intact_mask"] & rec["has_color"])
        m = len(pool_idx)
        if m < 2:
            continue
        pos_in_pool = {int(orig_i): pos for pos, orig_i in enumerate(pool_idx)}

        # Determinar para qué definiciones de par es evaluable este quipu
        eval_targets = {}
        for pname, mode, tol in PAIR_DEFS:
            pair_cords, pairs = find_dual_pair_cord_indices(
                rec["values"], rec["valid_groups"], mode=mode, tol=tol, min_val=10.0
            )
            t_pos = [pos_in_pool[i] for i in pair_cords if i in pos_in_pool]
            n_t = len(t_pos)
            n_r = m - n_t
            if n_t > 0 and n_r > 0:
                eval_targets[pname] = (np.array(t_pos, dtype=int), n_t, n_r, len(pairs))

        if not eval_targets:
            continue

        # Vectores de indicadores cromáticos en el pool de este quipu
        feat_vecs = {
            fname: rec[col_key][pool_idx].astype(np.int8)
            for fname, col_key in COLOR_FEATURES
        }

        # Generar permutaciones conjuntas de las etiquetas de color dentro de este quipu
        # (usamos una permutación completa de índices 0..m-1 por réplica; idéntico a permutar
        # las etiquetas brutas de color y evaluar simultáneamente `:`, `-`, y `(: o -)`).
        max_nt = max(info[1] for info in eval_targets.values())
        # Nota: permutamos las posiciones del pool una sola vez por réplica para este quipu.
        # Si m es grande, procesamos por lotes para mantener memoria acotada.
        batch_size = 500
        # Almacenar las sumas de 1s en cada target por característica y réplica
        target_hits = {
            (pname, fname): np.empty(b + 1, dtype=np.int32)
            for pname in eval_targets
            for fname, _ in COLOR_FEATURES
        }
        # Fila 0 = observado
        for pname, (t_pos, n_t, n_r, n_pairs) in eval_targets.items():
            for fname, _ in COLOR_FEATURES:
                fv = feat_vecs[fname]
                target_hits[(pname, fname)][0] = int(fv[t_pos].sum())

        # Réplicas 1..b en lotes
        for start in range(1, b + 1, batch_size):
            cnt = min(batch_size, b + 1 - start)
            perms = np.argsort(rng.random((cnt, m)), axis=1)
            for pname, (t_pos, n_t, n_r, n_pairs) in eval_targets.items():
                sel = perms[:, t_pos]  # shape (cnt, n_t)
                for fname, _ in COLOR_FEATURES:
                    fv = feat_vecs[fname]
                    target_hits[(pname, fname)][start : start + cnt] = fv[sel].sum(axis=1)

        # Acumular estadísticas exactas
        for pname, (t_pos, n_t, n_r, n_pairs) in eval_targets.items():
            for fname, _ in COLOR_FEATURES:
                fv = feat_vecs[fname]
                k_tot = int(fv.sum())
                k_t = target_hits[(pname, fname)]  # shape (b+1,)
                k_r = k_tot - k_t
                frac_t = k_t / n_t
                frac_r = k_r / n_r
                diff = frac_t - frac_r

                entry = acc[(pname, fname)]
                entry["n_quipus"] += 1
                entry["n_pairs_total"] += n_pairs
                entry["n_cords_target"] += n_t
                entry["n_cords_rest"] += n_r
                entry["sum_total_hits_pool"] += k_tot
                entry["sum_target_frac_obs"] += float(frac_t[0])
                entry["sum_rest_frac_obs"] += float(frac_r[0])
                entry["sum_diff_vec"] += diff
                entry["sum_target_hits_vec"] += k_t
                if 0 < k_tot < m:
                    entry["n_informative_quipus"] += 1
                if diff[0] > 1e-12:
                    entry["n_quipus_pos"] += 1
                elif diff[0] < -1e-12:
                    entry["n_quipus_neg"] += 1
                else:
                    entry["n_quipus_tie"] += 1
                # Tabla 2x2 intra-quipu: (a=target&color, b=target&no_color, c=rest&color, d=rest&no_color)
                a = int(k_t[0])
                b_cell = int(n_t - a)
                c_cell = int(k_r[0])
                d_cell = int(n_r - c_cell)
                entry["cmh_tables"].append((a, b_cell, c_cell, d_cell))

    rows = []
    for pname, fname in contrast_keys:
        entry = acc[(pname, fname)]
        nq = entry["n_quipus"]
        nt_tot = entry["n_cords_target"]
        nr_tot = entry["n_cords_rest"]
        if nq == 0:
            rows.append(
                dict(
                    cohort=cohort_label,
                    pair_type=pname,
                    color_feature=fname,
                    n_quipus=0,
                    n_informative_quipus=0,
                    n_pairs_total=0,
                    n_cords_target=0,
                    n_cords_rest=0,
                    obs_mean_target=None,
                    obs_mean_rest=None,
                    obs_diff_quipu=None,
                    exp_diff_quipu=None,
                    null_ci95_diff_quipu=None,
                    p_greater_quipu=math.nan,
                    p_two_sided_quipu=math.nan,
                    obs_pooled_target=None,
                    obs_pooled_rest=None,
                    obs_diff_pooled=None,
                    exp_diff_pooled=None,
                    p_greater_pooled=math.nan,
                    cmh_or=None,
                    cmh_p=None,
                    n_quipus_pos=0,
                    n_quipus_neg=0,
                    n_quipus_tie=0,
                )
            )
            continue

        # 1) Estadístico primario: diferencia media intra-quipu (peso igual por quipu)
        diff_vec = entry["sum_diff_vec"] / nq
        obs_diff = float(diff_vec[0])
        null_diff = diff_vec[1:]
        exp_diff = float(null_diff.mean())
        p_greater = float((1 + int(np.sum(null_diff >= obs_diff - 1e-12))) / (b + 1))
        # Esperanza analítica exacta de diff_quipu bajo permutación intra-quipu es 0.0
        p_two_sided = float((1 + int(np.sum(np.abs(null_diff) >= abs(obs_diff) - 1e-12))) / (b + 1))

        # 2) Estadístico compañero agrupado por cuerda (bajo el mismo nulo intra-quipu)
        kt_vec = entry["sum_target_hits_vec"]
        kr_vec = entry["sum_total_hits_pool"] - kt_vec
        pt_vec = kt_vec / nt_tot
        pr_vec = kr_vec / nr_tot
        dp_vec = pt_vec - pr_vec
        obs_dp = float(dp_vec[0])
        exp_dp = float(dp_vec[1:].mean())
        p_greater_pooled = float((1 + int(np.sum(dp_vec[1:] >= obs_dp - 1e-12))) / (b + 1))

        # 3) CMH intra-quipu diagnóstico
        cmh = compute_cmh(entry["cmh_tables"])

        rows.append(
            dict(
                cohort=cohort_label,
                pair_type=pname,
                color_feature=fname,
                n_quipus=nq,
                n_informative_quipus=entry["n_informative_quipus"],
                n_pairs_total=entry["n_pairs_total"],
                n_cords_target=nt_tot,
                n_cords_rest=nr_tot,
                obs_mean_target=float(entry["sum_target_frac_obs"] / nq),
                obs_mean_rest=float(entry["sum_rest_frac_obs"] / nq),
                obs_diff_quipu=obs_diff,
                exp_diff_quipu=exp_diff,
                null_ci95_diff_quipu=[float(x) for x in np.quantile(null_diff, [0.025, 0.975])],
                p_greater_quipu=p_greater,
                p_two_sided_quipu=p_two_sided,
                obs_pooled_target=float(pt_vec[0]),
                obs_pooled_rest=float(pr_vec[0]),
                obs_diff_pooled=obs_dp,
                exp_diff_pooled=exp_dp,
                p_greater_pooled=p_greater_pooled,
                cmh_or=cmh["or_val"],
                cmh_p=cmh["p"],
                n_quipus_pos=entry["n_quipus_pos"],
                n_quipus_neg=entry["n_quipus_neg"],
                n_quipus_tie=entry["n_quipus_tie"],
            )
        )

    # Ajuste Holm sobre los 9 contrastes de la familia
    holm_g = holm_adjust([r["p_greater_quipu"] for r in rows])
    holm_2 = holm_adjust([r["p_two_sided_quipu"] for r in rows])
    holm_p = holm_adjust([r["p_greater_pooled"] for r in rows])
    for r, hg, h2, hp in zip(rows, holm_g, holm_2, holm_p):
        r["p_holm_greater_quipu"] = float(hg) if math.isfinite(hg) else None
        r["p_holm_two_sided_quipu"] = float(h2) if math.isfinite(h2) else None
        r["p_holm_greater_pooled"] = float(hp) if math.isfinite(hp) else None

    return dict(
        cohort=cohort_label,
        B=b,
        seed=seed,
        n_contrasts=len(rows),
        results=rows,
    )


def compute_cmh(tables: list[tuple[int, int, int, int]]) -> dict:
    """Cochran-Mantel-Haenszel 2x2 estratificado por quipu (diagnóstico complementario)."""
    num_or = den_or = obs_a = exp_a = var_a = 0.0
    n_inf = 0
    for a, b_cell, c_cell, d_cell in tables:
        n = a + b_cell + c_cell + d_cell
        if n <= 1:
            continue
        r1, r0, c1, c0 = a + b_cell, c_cell + d_cell, a + c_cell, b_cell + d_cell
        if r1 == 0 or r0 == 0 or c1 == 0 or c0 == 0:
            continue
        n_inf += 1
        num_or += (a * d_cell) / n
        den_or += (b_cell * c_cell) / n
        obs_a += a
        exp_a += (r1 * c1) / n
        var_a += (r1 * r0 * c1 * c0) / (n * n * (n - 1))
    if n_inf == 0 or var_a <= 0:
        return dict(or_val=None, p=None, n_inf=n_inf)
    z = (obs_a - exp_a) / math.sqrt(var_a)
    p = float(2.0 * stats.norm.sf(abs(z)))
    if den_or > 0 and num_or > 0:
        or_val = float(num_or / den_or)
    elif den_or == 0 and num_or > 0:
        or_val = None
    else:
        or_val = 0.0
    return dict(or_val=or_val, p=p, n_inf=n_inf)


def check_huanuco_color_reference(huanuco: dict) -> dict:
    """Verifica el patrón bicolor (`:`) en el CSV de referencia del Modelo Huánuco."""
    l1 = huanuco["l1"]
    vals = np.array([float(c["total_value"]) if c["total_value"] is not None else np.nan for c in l1], dtype=float)
    cord_idx = {c["cord_id"]: i for i, c in enumerate(l1)}
    rawgroups = [list(g) for _, g in itertools.groupby(l1, lambda c: c["okr_group_id"])]
    vgroups = [
        [cord_idx[c["cord_id"]] for c in g]
        for g in rawgroups
        if g[0]["okr_group_id"] is not None and g[0]["okr_group_id"] > 0
    ]
    out = {}
    for pname, mode, tol in PAIR_DEFS:
        t_idx, pairs = find_dual_pair_cord_indices(vals, vgroups, mode=mode, tol=tol, min_val=10.0)
        t_set = set(t_idx)
        t_col = [color_flags(l1[i]["color_pattern"])[1] for i in t_idx]
        r_col = [color_flags(l1[i]["color_pattern"])[1] for i in range(len(l1)) if i not in t_set]
        out[pname] = dict(
            n_pairs=len(pairs),
            n_cords_target=len(t_idx),
            n_cords_rest=len(r_col),
            colon_in_target=int(sum(t_col)),
            colon_frac_target=float(np.mean(t_col)) if t_col else None,
            colon_in_rest=int(sum(r_col)),
            colon_frac_rest=float(np.mean(r_col)) if r_col else None,
        )
    return dict(
        n_l1=len(l1),
        total_colon_cords=sum(1 for c in l1 if color_flags(c["color_pattern"])[1]),
        total_dash_cords=sum(1 for c in l1 if color_flags(c["color_pattern"])[2]),
        colon_orders=[c["recorded_order"] for c in l1 if color_flags(c["color_pattern"])[1]],
        by_pair_type=out,
    )


# =============================================================================
# INTEGRACIÓN DE INDICADORES YA CALCULADOS EN SCRIPTS 14, 20, 21
# =============================================================================

def merge_prior_audits(
    records: list[dict],
    path_14: Path,
    path_20: Path,
    path_21: Path,
) -> list[dict]:
    """Cruza las 331 fichas limpias con los resultados exactos de scripts 14, 20 y 21."""
    d14 = json.loads(path_14.read_text(encoding="utf-8"))
    d20 = json.loads(path_20.read_text(encoding="utf-8"))
    d21 = json.loads(path_21.read_text(encoding="utf-8"))

    i14 = {(x["q"], x["rec"]): x for x in d14["inventory"]}
    i20 = {(x["q"], x["rec"]): x for x in d20["inventory"]}
    i21 = {(x["q"], x["record"]): x for x in d21["examples"]}

    rec_keys = {(r["q"], r["rec"]) for r in records}
    assert len(records) == 331, f"Se esperaban 331 fichas limpias, se cargaron {len(records)}"
    assert rec_keys == set(i14) == set(i20) == set(i21), (
        "Desajuste de claves (quipu_id, record_index) entre el loader actual y los JSON 14/20/21"
    )

    merged = []
    for r in records:
        key = (r["q"], r["rec"])
        x14 = i14[key]
        x20 = i20[key]
        x21 = i21[key]

        vals = r["values"]
        vgroups = r["valid_groups"]

        # Elegibilidades verificadas exactamente contra las definiciones de 14, 20 y 21
        elig_h6 = bool(x14["n_complete"] >= 6)  # 122 estructurales en script 14
        elig_art = any(
            np.isfinite(vals[g[j : j + 3]]).all()
            for g in vgroups
            for j in range(len(g) - 2)
        )  # 296 elegibles en script 20
        elig_prod = any(
            np.isfinite(vals[g[j : j + 4]]).all()
            for g in vgroups
            for j in range(len(g) - 3)
        )  # 273 elegibles en script 20
        elig_state = any(
            np.isfinite(vals[i : i + 6]).all()
            for i in range(len(vals) - 5)
        )  # 284 elegibles en script 21
        elig_res = any(
            np.isfinite(pair).all()
            for pair in (vals[:2], vals[-2:])
        )  # 235 elegibles en script 21

        # Indicadores de acierto tomados directamente de los JSON auditados
        rank_dict = x14.get("rank")
        h6_rho = (
            float(rank_dict["local_declarado"]["rho"])
            if isinstance(rank_dict, dict) and "local_declarado" in rank_dict
            else None
        )
        hit_h6 = bool(h6_rho is not None and h6_rho >= 0.85 - 1e-12)
        hit_art0 = bool(x20["motifs"]["artesanos_tres_iguales@0"])
        hit_art10 = bool(x20["motifs"]["artesanos_tres_iguales@0.1"])
        hit_prod10 = bool(x20["motifs"]["productores_tres_iguales_uno_mayor@0.1"])
        hit_state20 = bool(x21["state_matches"]["0.2"])
        hit_res10 = bool(x21["reserve_matches"]["0.1"])
        hit_res05 = bool(x21["reserve_matches"]["0.05"])

        # Invariante: ningún acierto puede caer fuera de su universo elegible
        assert (not hit_h6) or elig_h6
        assert (not hit_art0) or elig_art
        assert (not hit_art10) or elig_art
        assert (not hit_prod10) or elig_prod
        assert (not hit_state20) or elig_state
        assert (not hit_res10) or elig_res
        assert (not hit_res05) or elig_res

        merged.append(
            dict(
                q=r["q"],
                rec=r["rec"],
                alias=r["alias"],
                archetype=r["archetype"],
                n_l1=r["n_l1"],
                macro_region=r["macro_region"],
                site_group=r["site_group"],
                is_lima_ica=r["is_lima_ica"],
                h6_rho=h6_rho,
                elig=dict(
                    reserva_terminal_tol10=elig_res,
                    reserva_terminal_tol05=elig_res,
                    tres_pares_estatales_tol20=elig_state,
                    H6_canonico=elig_h6,
                    artesanos_tres_iguales_tol0=elig_art,
                    artesanos_tres_iguales_tol10=elig_art,
                    productores_tres_iguales_uno_mayor_tol10=elig_prod,
                ),
                hits=dict(
                    reserva_terminal_tol10=hit_res10,
                    reserva_terminal_tol05=hit_res05,
                    tres_pares_estatales_tol20=hit_state20,
                    H6_canonico=hit_h6,
                    artesanos_tres_iguales_tol0=hit_art0,
                    artesanos_tres_iguales_tol10=hit_art10,
                    productores_tres_iguales_uno_mayor_tol10=hit_prod10,
                ),
            )
        )

    # Comprobar sumas exactas de elegibles frente a los conteos publicados en 14, 20 y 21
    assert sum(m["elig"]["H6_canonico"] for m in merged) == 122
    assert sum(m["elig"]["artesanos_tres_iguales_tol0"] for m in merged) == 296
    assert sum(m["elig"]["productores_tres_iguales_uno_mayor_tol10"] for m in merged) == 273
    assert sum(m["elig"]["tres_pares_estatales_tol20"] for m in merged) == 284
    assert sum(m["elig"]["reserva_terminal_tol10"] for m in merged) == 235
    return merged


# =============================================================================
# 2. CONTRASTE REGIONAL SIERRA VS. COSTA (Y FOCO LIMA/ICA)
# =============================================================================

REGIONAL_PATTERNS = [
    ("reserva_terminal_tol10", "Reserva pareada terminal (tol 10%)"),
    ("reserva_terminal_tol05", "Reserva pareada terminal (tol 5%)"),
    ("tres_pares_estatales_tol20", "Tres pares estatales (tol 20%)"),
    ("H6_canonico", "H6 orden canónico local (rho >= 0.85, N=122 est.)"),
    ("artesanos_tres_iguales_tol0", "Artesanos tres iguales (exacto 0%)"),
    ("artesanos_tres_iguales_tol10", "Artesanos tres iguales (tol 10%)"),
    ("productores_tres_iguales_uno_mayor_tol10", "Productores tres iguales + uno mayor (tol 10%)"),
]


def stratified_regional_test(
    is_group_a: np.ndarray,
    outcome: np.ndarray,
    strata: np.ndarray,
    b: int,
    rng: np.random.Generator,
) -> dict:
    """Contraste binario Grupo A (Sierra) vs Grupo B (Costa / Lima-Ica).

    Reporta tasas crudas, Fisher exacto bilateral y prueba permutacional estratificada
    por cuartiles de tamaño `n_l1`.

    Nota matemática clave: bajo permutación intra-estrato de la etiqueta regional, la diferencia
    de tasas crudas `rate_A - rate_B` tiene una esperanza nula analítica EXACTA distinta de 0
    si el tamaño promedio difiere entre regiones (`exp_diff_size_null`). Centrar la estadística
    alrededor de `exp_diff_size_null` equivale algebraicamente al estadístico exacto de
    Cochran-Mantel-Haenszel estratificado, eliminando por completo el sesgo de tamaño.
    """
    a_mask = np.asarray(is_group_a, dtype=bool)
    y = np.asarray(outcome, dtype=bool)
    st = np.asarray(strata, dtype=int)

    n_a = int(a_mask.sum())
    n_b = int((~a_mask).sum())
    k_a = int((a_mask & y).sum())
    k_b = int(((~a_mask) & y).sum())
    m_tot = k_a + k_b

    if n_a == 0 or n_b == 0:
        return dict(
            n_a=n_a, k_a=k_a, rate_a=None,
            n_b=n_b, k_b=k_b, rate_b=None,
            raw_diff=None, exp_diff_size_null=None, size_adjusted_diff=None,
            fisher_or=None, p_fisher_two_sided=math.nan, p_fisher_greater=math.nan,
            p_perm_strat_two_sided=math.nan, p_perm_strat_greater=math.nan,
            p_perm_strat_less=math.nan,
            n_exchangeable_strata=0, stratum_summary=[],
        )

    rate_a = k_a / n_a
    rate_b = k_b / n_b
    raw_diff = rate_a - rate_b

    table = np.array([[k_a, n_a - k_a], [k_b, n_b - k_b]], dtype=int)
    or_val, p_fisher_2 = stats.fisher_exact(table, alternative="two-sided")
    _, p_fisher_g = stats.fisher_exact(table, alternative="greater")

    # Esperanza analítica exacta de k_a bajo permutación intra-estrato
    exp_k_a = 0.0
    n_exch = 0
    stratum_summary = []
    stratum_indices = []
    for s in sorted(set(st.tolist())):
        idx = np.flatnonzero(st == s)
        ns = len(idx)
        nsa = int(a_mask[idx].sum())
        nsb = ns - nsa
        ms = int(y[idx].sum())
        ksa = int((a_mask[idx] & y[idx]).sum())
        ksb = ms - ksa
        exp_k_a += (nsa * ms) / ns
        if nsa > 0 and nsb > 0:
            n_exch += 1
            stratum_indices.append((idx, nsa, y[idx].astype(np.int8)))
        stratum_summary.append(
            dict(
                quartile=f"Q{s + 1}",
                n_sierra=nsa,
                k_sierra=ksa,
                n_other=nsb,
                k_other=ksb,
            )
        )

    exp_diff_exact = (exp_k_a / n_a) - ((m_tot - exp_k_a) / n_b)
    size_adj_diff = raw_diff - exp_diff_exact

    # Permutación estratificada vectorizada (B réplicas)
    # Contamos k_a_perm = sum_s k_{s,a}^{(b)}; los estratos con nsa=0 o nsb=0 contribuyen constante.
    const_k_a = 0
    for s in sorted(set(st.tolist())):
        idx = np.flatnonzero(st == s)
        nsa = int(a_mask[idx].sum())
        if nsa == len(idx):
            const_k_a += int(y[idx].sum())

    k_a_perm = np.full(b, const_k_a, dtype=float)
    for idx, nsa, y_sub in stratum_indices:
        ns = len(idx)
        # Muestreo sin reemplazo exacto de nsa posiciones dentro del estrato de tamaño ns
        orders = np.argsort(rng.random((b, ns)), axis=1)[:, :nsa]
        k_a_perm += y_sub[orders].sum(axis=1)

    perm_diff = (k_a_perm / n_a) - ((m_tot - k_a_perm) / n_b)
    p_perm_2 = float(
        (1 + int(np.sum(np.abs(perm_diff - exp_diff_exact) >= abs(size_adj_diff) - 1e-12)))
        / (b + 1)
    )
    p_perm_g = float((1 + int(np.sum(perm_diff >= raw_diff - 1e-12))) / (b + 1))
    p_perm_l = float((1 + int(np.sum(perm_diff <= raw_diff + 1e-12))) / (b + 1))

    return dict(
        n_a=n_a,
        k_a=k_a,
        rate_a=float(rate_a),
        n_b=n_b,
        k_b=k_b,
        rate_b=float(rate_b),
        raw_diff=float(raw_diff),
        exp_diff_size_null=float(exp_diff_exact),
        mc_exp_diff_size_null=float(perm_diff.mean()),
        size_adjusted_diff=float(size_adj_diff),
        fisher_or=float(or_val) if math.isfinite(or_val) else None,
        p_fisher_two_sided=float(p_fisher_2),
        p_fisher_greater=float(p_fisher_g),
        p_perm_strat_two_sided=p_perm_2,
        p_perm_strat_greater=p_perm_g,
        p_perm_strat_less=p_perm_l,
        n_exchangeable_strata=n_exch,
        stratum_summary=stratum_summary,
    )


def evaluate_regional_contrasts(
    merged: list[dict],
    strata_all: np.ndarray,
    quartile_cuts: list[float],
    b: int = DEFAULT_B,
    seed: int = SEED,
) -> dict:
    """Evalúa Sierra vs Costa y Sierra vs Lima/Ica en los 7 patrones del Bootcamp."""
    rng = np.random.default_rng(seed + 100)

    # Resumen descriptivo de tamaños y regiones
    reg_summary = {}
    for label, pred in [
        ("SIERRA", lambda m: m["macro_region"] == "SIERRA"),
        ("COSTA", lambda m: m["macro_region"] == "COSTA"),
        ("LIMA_ICA", lambda m: m["macro_region"] == "COSTA" and m["is_lima_ica"]),
        ("COSTA_OTROS", lambda m: m["macro_region"] == "COSTA" and not m["is_lima_ica"]),
        ("DESCONOCIDO", lambda m: m["macro_region"] == "DESCONOCIDO"),
    ]:
        sub_idx = [i for i, m in enumerate(merged) if pred(m)]
        ns = [merged[i]["n_l1"] for i in sub_idx]
        sites = Counter(merged[i]["site_group"] for i in sub_idx)
        qdist = Counter(f"Q{int(strata_all[i]) + 1}" for i in sub_idx)
        reg_summary[label] = dict(
            n=len(sub_idx),
            median_n_l1=float(np.median(ns)) if ns else None,
            mean_n_l1=float(np.mean(ns)) if ns else None,
            quartiles=dict(sorted(qdist.items())),
            sites=dict(sites.most_common()),
        )

    rows = []
    for comp_name, other_pred in [
        ("SIERRA_vs_COSTA", lambda m: m["macro_region"] == "COSTA"),
        ("SIERRA_vs_LIMA_ICA", lambda m: m["macro_region"] == "COSTA" and m["is_lima_ica"]),
    ]:
        for pat_key, pat_label in REGIONAL_PATTERNS:
            idx_sub = [
                i for i, m in enumerate(merged)
                if m["elig"][pat_key] and (m["macro_region"] == "SIERRA" or other_pred(m))
            ]
            is_sierra = np.array([merged[i]["macro_region"] == "SIERRA" for i in idx_sub], dtype=bool)
            outcome = np.array([merged[i]["hits"][pat_key] for i in idx_sub], dtype=bool)
            st_sub = strata_all[idx_sub]

            res = stratified_regional_test(is_sierra, outcome, st_sub, b=b, rng=rng)

            # Tasa descriptiva en DESCONOCIDO para transparencia completa
            unk_elig = [m for m in merged if m["elig"][pat_key] and m["macro_region"] == "DESCONOCIDO"]
            unk_k = sum(1 for m in unk_elig if m["hits"][pat_key])

            rows.append(
                dict(
                    comparison=comp_name,
                    pattern=pat_key,
                    label=pat_label,
                    n_desconocido_elig=len(unk_elig),
                    k_desconocido=unk_k,
                    rate_desconocido=(unk_k / len(unk_elig)) if unk_elig else None,
                    **res,
                )
            )

    # Holm dentro de cada familia de 7 contrastes y también conjunto sobre los 14 contrastes
    for comp_name in ("SIERRA_vs_COSTA", "SIERRA_vs_LIMA_ICA"):
        idxs = [i for i, r in enumerate(rows) if r["comparison"] == comp_name]
        h_f = holm_adjust([rows[i]["p_fisher_two_sided"] for i in idxs])
        h_p2 = holm_adjust([rows[i]["p_perm_strat_two_sided"] for i in idxs])
        h_pg = holm_adjust([rows[i]["p_perm_strat_greater"] for i in idxs])
        for pos, i in enumerate(idxs):
            rows[i]["p_holm_7_fisher"] = float(h_f[pos]) if math.isfinite(h_f[pos]) else None
            rows[i]["p_holm_7_perm_two_sided"] = float(h_p2[pos]) if math.isfinite(h_p2[pos]) else None
            rows[i]["p_holm_7_perm_greater"] = float(h_pg[pos]) if math.isfinite(h_pg[pos]) else None

    h14_f = holm_adjust([r["p_fisher_two_sided"] for r in rows])
    h14_p2 = holm_adjust([r["p_perm_strat_two_sided"] for r in rows])
    h14_pg = holm_adjust([r["p_perm_strat_greater"] for r in rows])
    for r, hf, hp2, hpg in zip(rows, h14_f, h14_p2, h14_pg):
        r["p_holm_14_fisher"] = float(hf) if math.isfinite(hf) else None
        r["p_holm_14_perm_two_sided"] = float(hp2) if math.isfinite(hp2) else None
        r["p_holm_14_perm_greater"] = float(hpg) if math.isfinite(hpg) else None

    return dict(
        B=b,
        seed=seed + 100,
        n_l1_quartile_cuts=quartile_cuts,
        regional_summary=reg_summary,
        results=rows,
    )


# =============================================================================
# 3. CONVERGENCIA / CO-OCURRENCIA DE MOTIVOS Y PERFIL TOP 5 (H-003)
# =============================================================================

CONVERGENCE_VARIANTS = {
    "primario_art_tol0": [
        ("H6_orden_local", "H6_canonico"),
        ("artesanos_triple", "artesanos_tres_iguales_tol0"),
        ("productores_trio_mayor", "productores_tres_iguales_uno_mayor_tol10"),
        ("estatal_tres_pares", "tres_pares_estatales_tol20"),
        ("reserva_terminal", "reserva_terminal_tol10"),
    ],
    "sensibilidad_art_tol10": [
        ("H6_orden_local", "H6_canonico"),
        ("artesanos_triple_tol10", "artesanos_tres_iguales_tol10"),
        ("productores_trio_mayor", "productores_tres_iguales_uno_mayor_tol10"),
        ("estatal_tres_pares", "tres_pares_estatales_tol20"),
        ("reserva_terminal", "reserva_terminal_tol10"),
    ],
}


def run_cooccurrence_null(
    hits_mat: np.ndarray,
    elig_mat: np.ndarray,
    strata: np.ndarray,
    b: int,
    rng: np.random.Generator,
) -> dict:
    """Control nulo de co-ocurrencia permutando cada motivo independientemente dentro de
    (estrato de tamaño n_l1, elegible para ese motivo).
    """
    n_files, n_motifs = hits_mat.shape
    obs_scores = hits_mat.sum(axis=1)  # shape (n_files,)

    # Acumular scores en las B réplicas: shape (b, n_files)
    null_scores = np.zeros((b, n_files), dtype=np.int16)
    # También guardar matrices por motivo si necesitamos pares 5x5: para B=4999, N<=331, M=5 -> ~8MB bool!
    null_mats = np.zeros((b, n_files, n_motifs), dtype=np.int8)

    unique_strata = sorted(set(strata.tolist()))
    for m in range(n_motifs):
        for s in unique_strata:
            idx = np.flatnonzero((strata == s) & elig_mat[:, m])
            k_slots = len(idx)
            if k_slots == 0:
                continue
            y_sub = hits_mat[idx, m].astype(np.int8)
            k_ones = int(y_sub.sum())
            if k_ones == 0:
                continue
            if k_ones == k_slots:
                null_scores[:, idx] += 1
                null_mats[:, idx, m] = 1
                continue
            orders = np.argsort(rng.random((b, k_slots)), axis=1)
            perm_y = y_sub[orders]  # shape (b, k_slots)
            null_scores[:, idx] += perm_y
            null_mats[:, idx, m] = perm_y

    def metric_row(name: str, obs_val: float, null_vec: np.ndarray, invariant: bool = False) -> dict:
        exp_val = float(null_vec.mean())
        ci = [float(x) for x in np.quantile(null_vec, [0.025, 0.975])]
        p_g = float((1 + int(np.sum(null_vec >= obs_val - 1e-12))) / (b + 1))
        return dict(
            metric=name,
            observed=float(obs_val),
            expected=exp_val,
            diff=float(obs_val - exp_val),
            null_ci95=ci,
            p_greater=p_g,
            invariant_by_construction=invariant,
        )

    metrics = [
        metric_row("fichas_ge_2", int(np.sum(obs_scores >= 2)), np.sum(null_scores >= 2, axis=1)),
        metric_row("fichas_ge_3", int(np.sum(obs_scores >= 3)), np.sum(null_scores >= 3, axis=1)),
        metric_row("fichas_ge_4", int(np.sum(obs_scores >= 4)), np.sum(null_scores >= 4, axis=1)),
        metric_row(
            "media_motivos_por_ficha",
            float(obs_scores.mean()),
            null_scores.mean(axis=1),
            invariant=True,
        ),
        metric_row(
            "varianza_motivos_por_ficha",
            float(obs_scores.var(ddof=0)),
            null_scores.var(axis=1, ddof=0),
            invariant=False,
        ),
    ]

    # Holm sobre los 3 conteos de cola (>=2, >=3, >=4) y también sobre los 4 solicitados
    h3 = holm_adjust([metrics[0]["p_greater"], metrics[1]["p_greater"], metrics[2]["p_greater"]])
    h4 = holm_adjust([metrics[i]["p_greater"] for i in range(4)])
    for i in range(3):
        metrics[i]["p_holm_tails3"] = float(h3[i])
    metrics[3]["p_holm_tails3"] = None
    metrics[4]["p_holm_tails3"] = None
    for i in range(4):
        metrics[i]["p_holm_4"] = float(h4[i])
    metrics[4]["p_holm_4"] = None

    # Histograma exacto 0..5 observado vs esperado
    histogram = []
    for k in range(n_motifs + 1):
        obs_c = int(np.sum(obs_scores == k))
        exp_c = float(np.mean(np.sum(null_scores == k, axis=1)))
        histogram.append(dict(n_motifs=k, observed=obs_c, expected=exp_c))

    # Matriz de co-ocurrencia por pares (diagnóstico de qué pares impulsan la convergencia)
    pairwise = []
    for i in range(n_motifs):
        for j in range(i + 1, n_motifs):
            obs_ij = int(np.sum(hits_mat[:, i] & hits_mat[:, j]))
            null_ij = np.sum(null_mats[:, :, i] & null_mats[:, :, j], axis=1)
            n_both_elig = int(np.sum(elig_mat[:, i] & elig_mat[:, j]))
            pairwise.append(
                dict(
                    motif_i=i,
                    motif_j=j,
                    n_both_eligible=n_both_elig,
                    observed=obs_ij,
                    expected=float(null_ij.mean()),
                    p_greater=float((1 + int(np.sum(null_ij >= obs_ij - 1e-12))) / (b + 1)),
                )
            )
    hpw = holm_adjust([pw["p_greater"] for pw in pairwise])
    for pw, hp in zip(pairwise, hpw):
        pw["p_holm_pairs"] = float(hp)

    return dict(
        n_files=n_files,
        metrics=metrics,
        histogram=histogram,
        pairwise=pairwise,
        obs_scores=obs_scores.tolist(),
    )


def adjust_convergence_tails_joint(blocks: dict[str, dict]) -> None:
    """Holm conjunto de las 3 colas en todas las cohortes y variantes publicadas.

    Conserva los p crudos y Holm por bloque. Media (invariante), varianza y pares
    son diagnósticos separados: no se presentan como pruebas de cola corregidas.
    Este ajuste no corrige la dependencia lógica entre motivos solapados.
    """
    tails = []
    for block in blocks.values():
        for metric in block["metrics"]:
            metric["p_holm_tails_joint12"] = None
            if metric["metric"] in {"fichas_ge_2", "fichas_ge_3", "fichas_ge_4"}:
                tails.append(metric)
    for metric, adjusted in zip(tails, holm_adjust([m["p_greater"] for m in tails])):
        metric["p_holm_tails_joint12"] = float(adjusted)


def evaluate_convergence(
    merged: list[dict],
    strata_all: np.ndarray,
    quartile_cuts: list[float],
    b: int = DEFAULT_B,
    seed: int = SEED,
) -> dict:
    """Evalúa co-ocurrencia de los 5 motivos en 331 limpias y 149 protocolos + perfil Top 5."""
    rng = np.random.default_rng(seed + 200)

    cohorts = [
        ("todas_limpias", list(range(len(merged)))),
        (
            "protocolo_multibloque",
            [i for i, m in enumerate(merged) if m["archetype"] == "protocolo_multibloque"],
        ),
    ]

    blocks = {}
    high_convergence_lists = {}

    for variant_name, motif_spec in CONVERGENCE_VARIANTS.items():
        motif_labels = [lbl for lbl, _ in motif_spec]
        motif_keys = [k for _, k in motif_spec]

        for cohort_name, idxs in cohorts:
            sub = [merged[i] for i in idxs]
            st_sub = strata_all[idxs]
            hits_mat = np.array(
                [[m["hits"][k] for k in motif_keys] for m in sub],
                dtype=bool,
            )
            elig_mat = np.array(
                [[m["elig"][k] for k in motif_keys] for m in sub],
                dtype=bool,
            )

            res = run_cooccurrence_null(hits_mat, elig_mat, st_sub, b=b, rng=rng)
            for pw in res["pairwise"]:
                pw["motif_a"] = motif_labels[pw["motif_i"]]
                pw["motif_b"] = motif_labels[pw["motif_j"]]

            # Tasas marginales dentro de esta cohorte
            marginals = []
            for j, (lbl, k) in enumerate(motif_spec):
                ne = int(elig_mat[:, j].sum())
                nh = int(hits_mat[:, j].sum())
                marginals.append(
                    dict(
                        motif=lbl,
                        source_key=k,
                        n_eligible=ne,
                        n_hits=nh,
                        rate_among_eligible=(nh / ne) if ne else None,
                    )
                )

            blocks[f"{cohort_name}__{variant_name}"] = dict(
                cohort=cohort_name,
                variant=variant_name,
                motifs=motif_labels,
                marginals=marginals,
                n_files=res["n_files"],
                metrics=res["metrics"],
                histogram=res["histogram"],
                pairwise=res["pairwise"],
            )

            if cohort_name == "todas_limpias":
                # Listar fichas con >= 3 motivos
                ge3 = []
                for pos, m in enumerate(sub):
                    sc = int(res["obs_scores"][pos])
                    if sc >= 3:
                        n_elig = int(elig_mat[pos].sum())
                        status = {
                            lbl: (
                                "HIT"
                                if hits_mat[pos, j]
                                else ("NO" if elig_mat[pos, j] else "NE")
                            )
                            for j, lbl in enumerate(motif_labels)
                        }
                        ge3.append(
                            dict(
                                q=m["q"],
                                rec=m["rec"],
                                alias=m["alias"],
                                archetype=m["archetype"],
                                macro_region=m["macro_region"],
                                site_group=m["site_group"],
                                n_l1=m["n_l1"],
                                n_hits=sc,
                                n_eligible_motifs=n_elig,
                                h6_rho=m["h6_rho"],
                                in_top5_h003=(m["q"] in TOP5_H003),
                                motif_status=status,
                            )
                        )
                ge3.sort(key=lambda x: (-x["n_hits"], -x["n_eligible_motifs"], x["q"]))
                high_convergence_lists[variant_name] = ge3

    # La afirmación conjunta abarca 2 cohortes x 2 variantes x 3 colas = 12 pruebas.
    adjust_convergence_tails_joint(blocks)

    # Perfil explícito del Top 5 de H-003
    by_q = defaultdict(list)
    for m in merged:
        by_q[m["q"]].append(m)

    top5_profiles = []
    for qid in TOP5_H003:
        matches = by_q.get(qid, [])
        if not matches:
            top5_profiles.append(dict(q=qid, present_in_clean_331=False))
            continue
        for m in matches:
            prim_spec = CONVERGENCE_VARIANTS["primario_art_tol0"]
            sens_spec = CONVERGENCE_VARIANTS["sensibilidad_art_tol10"]
            prim_hits = sum(1 for _, k in prim_spec if m["hits"][k])
            prim_elig = sum(1 for _, k in prim_spec if m["elig"][k])
            sens_hits = sum(1 for _, k in sens_spec if m["hits"][k])
            status_all = {}
            for key_name in [
                "H6_canonico",
                "artesanos_tres_iguales_tol0",
                "artesanos_tres_iguales_tol10",
                "productores_tres_iguales_uno_mayor_tol10",
                "tres_pares_estatales_tol20",
                "reserva_terminal_tol10",
                "reserva_terminal_tol05",
            ]:
                status_all[key_name] = (
                    "HIT"
                    if m["hits"][key_name]
                    else ("NO" if m["elig"][key_name] else "NE")
                )
            top5_profiles.append(
                dict(
                    q=m["q"],
                    rec=m["rec"],
                    alias=m["alias"],
                    present_in_clean_331=True,
                    archetype=m["archetype"],
                    macro_region=m["macro_region"],
                    site_group=m["site_group"],
                    n_l1=m["n_l1"],
                    h6_rho=m["h6_rho"],
                    n_hits_primario=prim_hits,
                    n_eligible_primario=prim_elig,
                    n_hits_sensibilidad_art10=sens_hits,
                    status=status_all,
                )
            )

    return dict(
        B=b,
        seed=seed + 200,
        n_l1_quartile_cuts=quartile_cuts,
        blocks=blocks,
        multiplicity=dict(
            tails_per_block=3,
            n_blocks=len(blocks),
            n_joint_tail_tests=3 * len(blocks),
            primary_adjustment="p_holm_tails_joint12",
            previous_adjustment_preserved="p_holm_tails3",
        ),
        fichas_ge_3_motivos=high_convergence_lists,
        top5_h003_profiles=top5_profiles,
        note=(
            "La convergencia por pieza es estrictamente descriptiva (priorización de candidatos "
            "para inspección física y documental), nunca validación semántica de ocupaciones o "
            "categorías tributarias. La media de motivos por ficha es algebraicamente invariante "
            "bajo permutaciones que preservan los marginales por motivo. El nulo independiente "
            "rompe también la dependencia lógica entre triple y trío+mayor: una co-ocurrencia "
            "significativa no demuestra una arquitectura conjunta del modelo. Holm conjunto "
            "abarca las 12 colas de ambas cohortes y ambas variantes; se conserva Holm por bloque "
            "para trazabilidad."
        ),
    )


# =============================================================================
# EXPORTACIÓN: JSON, MARKDOWN Y CSV RESUMEN
# =============================================================================

def write_outputs(out_dir: Path, payload: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1) JSON completo
    json_path = out_dir / "25_cruce_bootcamp.json"
    json_path.write_text(
        json.dumps(clean_json(payload), ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )

    # 2) CSV resumen unificado de todas las pruebas (sin inventarios privados por cuerda)
    csv_path = out_dir / "25_resumen_cruce.csv"
    csv_rows = []
    for r in payload["section1_color_complementarity"]["primary_331"]["results"]:
        csv_rows.append(
            dict(
                seccion="1_color_dual",
                cohorte=r["cohort"],
                contraste=f"{r['pair_type']}__{r['color_feature']}",
                n_evaluables=r["n_quipus"],
                estadistico_obs=r["obs_diff_quipu"],
                estadistico_esp=r["exp_diff_quipu"],
                p_cruda=r["p_greater_quipu"],
                p_holm=r["p_holm_greater_quipu"],
                nota=f"p_2sided={fmt_p(r['p_two_sided_quipu'])}; pooled_diff={r['obs_diff_pooled'] if r['obs_diff_pooled'] is not None else 'NA'}",
            )
        )
    for r in payload["section2_regional_sierra_costa"]["results"]:
        csv_rows.append(
            dict(
                seccion="2_sierra_vs_costa",
                cohorte=r["comparison"],
                contraste=r["pattern"],
                n_evaluables=r["n_a"] + r["n_b"],
                estadistico_obs=r["raw_diff"],
                estadistico_esp=r["exp_diff_size_null"],
                p_cruda=r["p_perm_strat_two_sided"],
                p_holm=r["p_holm_7_perm_two_sided"],
                nota=(
                    f"Sierra={r['k_a']}/{r['n_a']}; Otro={r['k_b']}/{r['n_b']}; "
                    f"p_Fisher={fmt_p(r['p_fisher_two_sided'])}; "
                    f"p_perm_greater={fmt_p(r['p_perm_strat_greater'])}; "
                    f"p_holm14={fmt_p(r['p_holm_14_perm_two_sided'])}"
                ),
            )
        )
    for bkey, blk in payload["section3_convergence"]["blocks"].items():
        for m in blk["metrics"]:
            csv_rows.append(
                dict(
                    seccion="3_convergencia",
                    cohorte=bkey,
                    contraste=m["metric"],
                    n_evaluables=blk["n_files"],
                    estadistico_obs=m["observed"],
                    estadistico_esp=m["expected"],
                    p_cruda=m["p_greater"],
                    p_holm=m["p_holm_tails_joint12"],
                    nota=(
                        f"Holm_conjunto_12; Holm_bloque_3={fmt_p(m['p_holm_tails3'])}"
                        if m["p_holm_tails_joint12"] is not None
                        else "invariante_por_construccion" if m["invariant_by_construction"]
                        else "diagnostico_sin_correccion_conjunta"
                    ),
                )
            )

    fieldnames = [
        "seccion", "cohorte", "contraste", "n_evaluables",
        "estadistico_obs", "estadistico_esp", "p_cruda", "p_holm", "nota",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in csv_rows:
            writer.writerow(row)

    # 3) Reporte Markdown
    md_lines = [
        "# Auditoría complementaria del Bootcamp: color dual, contraste Sierra/Costa y convergencia",
        "",
        f"- **Universo limpio conservador:** {payload['clean_records']} fichas (`149` protocolos multibloque), conservando `U` (*unfinished*), `NULL != 0`.",
        f"- **Permutaciones:** `B = {payload['B']}`, **Semilla:** `{payload['seed']}`, **Tiempo:** `{payload['elapsed_seconds']:.1f}s`.",
        f"- **Cuartiles globales de `n_l1`:** cortes en `{payload['n_l1_quartile_cuts']}`.",
        "",
        "---",
        "",
        "## 1. Complementariedad dual cromática (Diapositiva 6)",
        "",
        "Hipótesis auditada: las cuerdas que forman pares numéricos iguales/aproximados (`>= 10`) presentan mayor proporción de hilos bicolores (`:`), moteados (`-`) o ambos (`:` o `-`) que el resto de cuerdas intactas del mismo quipu. Control nulo: permutación conjunta de las etiquetas de color dentro de cada quipu entre posiciones con terminación válida y color registrado.",
        "",
        f"**Referencia Modelo Huánuco (`modelo-huanuco/cords.csv`):** {payload['section1_color_complementarity']['huanuco_reference']['total_colon_cords']}/{payload['section1_color_complementarity']['huanuco_reference']['n_l1']} cuerdas con `:` (órdenes `{payload['section1_color_complementarity']['huanuco_reference']['colon_orders']}`, pertenecientes a `400+400` y `500+500`); {payload['section1_color_complementarity']['huanuco_reference']['total_dash_cords']} con `-`.",
        "",
        "### Resultados en las 331 fichas limpias (9 contrastes congelados)",
        "",
        "| Tipo de par | Color | N quipus (inf.) | Pares | Frac. pares | Frac. resto | Diff obs (quipu) | Diff esp | p (> cola) | Holm (9) | p (bilat.) | Diff pooled (obs vs esp) | p pooled |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in payload["section1_color_complementarity"]["primary_331"]["results"]:
        md_lines.append(
            f"| {r['pair_type']} | {r['color_feature']} | {r['n_quipus']} ({r['n_informative_quipus']}) | "
            f"{r['n_pairs_total']} | {r['obs_mean_target']:.4f} | {r['obs_mean_rest']:.4f} | "
            f"{r['obs_diff_quipu']:+.4f} | {r['exp_diff_quipu']:+.4f} | "
            f"{fmt_p(r['p_greater_quipu'])} | {fmt_p(r['p_holm_greater_quipu'])} | "
            f"{fmt_p(r['p_two_sided_quipu'])} | "
            f"{r['obs_diff_pooled']:+.4f} vs {r['exp_diff_pooled']:+.4f} | {fmt_p(r['p_greater_pooled'])} |"
        )

    md_lines.extend([
        "",
        "### Sensibilidad en protocolos multibloque (`N = 149`)",
        "",
        "| Tipo de par | Color | N quipus (inf.) | Diff obs (quipu) | Diff esp | p (> cola) | Holm (9) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    for r in payload["section1_color_complementarity"]["sensitivity_protocols_149"]["results"]:
        md_lines.append(
            f"| {r['pair_type']} | {r['color_feature']} | {r['n_quipus']} ({r['n_informative_quipus']}) | "
            f"{r['obs_diff_quipu']:+.4f} | {r['exp_diff_quipu']:+.4f} | "
            f"{fmt_p(r['p_greater_quipu'])} | {fmt_p(r['p_holm_greater_quipu'])} |"
        )

    md_lines.extend([
        "",
        "---",
        "",
        "## 2. Contraste regional Sierra vs. Costa (y foco Lima/Ica) (§5)",
        "",
        "Clasificación geográfica idéntica a `16_planificacion_benford_sierra_costa_nudos.py` (usando exclusivamente `PROVENANCE` y `REGION`).",
        "",
    ])
    rs = payload["section2_regional_sierra_costa"]["regional_summary"]
    for k in ("SIERRA", "COSTA", "LIMA_ICA", "DESCONOCIDO"):
        info = rs[k]
        md_lines.append(
            f"- **{k}:** `N = {info['n']}`, mediana `n_l1 = {info['median_n_l1']:.1f}` (media `{info['mean_n_l1']:.1f}`), cuartiles `{info['quartiles']}`."
        )
    md_lines.extend([
        "",
        "> **Advertencia de muestreo:** en el universo limpio de 331 fichas, las 19 fichas de **Sierra** proceden todas de **Leymebamba (Chachapoyas)** y tienen un tamaño mediano 2.6x mayor que Costa (`95.0` vs `36.5` cuerdas L1). Por eso el control permutacional estratificado por cuartiles de `n_l1` es indispensable.",
        "",
        "| Comparación | Patrón | Sierra | Otro | Diff cruda | Diff esp (sesgo tamaño) | Diff ajust. | p Fisher (2c) | p perm estrat. (2c) | Holm (7) | Holm (14) | p perm (Sierra>Otro) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for r in payload["section2_regional_sierra_costa"]["results"]:
        s_str = f"{r['k_a']}/{r['n_a']} ({100*r['rate_a']:.1f}%)"
        o_str = f"{r['k_b']}/{r['n_b']} ({100*r['rate_b']:.1f}%)"
        md_lines.append(
            f"| {r['comparison']} | {r['pattern']} | {s_str} | {o_str} | "
            f"{100*r['raw_diff']:+.1f} pp | {100*r['exp_diff_size_null']:+.1f} pp | "
            f"{100*r['size_adjusted_diff']:+.1f} pp | {fmt_p(r['p_fisher_two_sided'])} | "
            f"{fmt_p(r['p_perm_strat_two_sided'])} | {fmt_p(r['p_holm_7_perm_two_sided'])} | "
            f"{fmt_p(r['p_holm_14_perm_two_sided'])} | {fmt_p(r['p_perm_strat_greater'])} |"
        )

    md_lines.extend([
        "",
        "---",
        "",
        "## 3. Convergencia / co-ocurrencia de los 5 motivos del Bootcamp y Top 5 (`H-003`)",
        "",
        "Motivos: `H6_orden_local` (`rho >= 0.85`), `artesanos_triple` (`tol = 0` primario; `tol = 10%` sensibilidad), `productores_trio_mayor` (`tol = 10%`), `estatal_tres_pares` (`tol = 20%`), `reserva_terminal` (`tol = 10%`).",
        "",
        "Control nulo: permutación independiente de cada motivo dentro de `(cuartil n_l1, fichas elegibles para ese motivo)`. Nota: `media_motivos_por_ficha` es algebraicamente invariante bajo permutaciones que preservan los marginales por motivo; el exceso de co-ocurrencia se mide en las colas (`>=2`, `>=3`, `>=4`) y en la `varianza_motivos_por_ficha`.",
        "La inferencia publicada de colas usa **Holm conjunto sobre 12 pruebas**: 3 colas × 2 cohortes × 2 variantes. Se conserva Holm de 3 por bloque para auditar el cambio. Varianza y pares son diagnósticos separados. El nulo independiente no preserva el solapamiento lógico de triple y trío+mayor; estos resultados no validan una arquitectura conjunta ni un género histórico.",
        "",
    ])
    for bkey in [
        "todas_limpias__primario_art_tol0",
        "protocolo_multibloque__primario_art_tol0",
        "todas_limpias__sensibilidad_art_tol10",
        "protocolo_multibloque__sensibilidad_art_tol10",
    ]:
        blk = payload["section3_convergence"]["blocks"][bkey]
        md_lines.extend([
            f"### `{bkey}` (`N = {blk['n_files']}`)",
            "",
            "| Métrica | Observado | Esperado | IC 95% nulo | p (> cola) | Holm por bloque (3) | Holm conjunto (12) | Nota |",
            "|---|---:|---:|---|---:|---:|---:|---|",
        ])
        for m in blk["metrics"]:
            ci_str = f"[{m['null_ci95'][0]:.2f}, {m['null_ci95'][1]:.2f}]"
            note = "invariante por construcción" if m["invariant_by_construction"] else ""
            md_lines.append(
                f"| {m['metric']} | {m['observed']:.4f} | {m['expected']:.4f} | {ci_str} | "
                f"{fmt_p(m['p_greater'])} | {fmt_p(m['p_holm_tails3'])} | {fmt_p(m['p_holm_tails_joint12'])} | {note} |"
            )
        md_lines.append("")
        md_lines.append("**Co-ocurrencia por pares (diagnóstico de qué pares impulsan la señal):**")
        md_lines.append("")
        md_lines.append("| Motivo A | Motivo B | N ambos eleg. | Obs | Esp | p (> cola) | Holm (10 pares) |")
        md_lines.append("|---|---|---:|---:|---:|---:|---:|")
        for pw in blk["pairwise"]:
            md_lines.append(
                f"| {pw['motif_a']} | {pw['motif_b']} | {pw['n_both_eligible']} | "
                f"{pw['observed']} | {pw['expected']:.2f} | {fmt_p(pw['p_greater'])} | {fmt_p(pw['p_holm_pairs'])} |"
            )
        md_lines.append("")

    md_lines.extend([
        "### Fichas con mayor convergencia (`>= 3` motivos en el esquema primario `artesanos tol=0`)",
        "",
        "| Quipu | Alias | Arquetipo | Región / Sitio | n_l1 | Hits / Eleg. | H6 | Art0 | Prod10 | Est20 | Res10 | Top 5 H-003 |",
        "|---|---|---|---|---:|---:|---|---|---|---|---|---|",
    ])
    for row in payload["section3_convergence"]["fichas_ge_3_motivos"]["primario_art_tol0"]:
        ms = row["motif_status"]
        md_lines.append(
            f"| {row['q']} | {row['alias']} | {row['archetype']} | {row['macro_region']} / {row['site_group']} | "
            f"{row['n_l1']} | {row['n_hits']}/{row['n_eligible_motifs']} | "
            f"{ms['H6_orden_local']} | {ms['artesanos_triple']} | {ms['productores_trio_mayor']} | "
            f"{ms['estatal_tres_pares']} | {ms['reserva_terminal']} | {'SÍ' if row['in_top5_h003'] else 'no'} |"
        )

    md_lines.extend([
        "",
        "### Fichas con `>= 3` motivos en sensibilidad (`artesanos tol=10%`)",
        "",
        "| Quipu | Alias | Arquetipo | Región / Sitio | n_l1 | Hits / Eleg. | H6 | Art10 | Prod10 | Est20 | Res10 | Top 5 H-003 |",
        "|---|---|---|---|---:|---:|---|---|---|---|---|---|",
    ])
    for row in payload["section3_convergence"]["fichas_ge_3_motivos"]["sensibilidad_art_tol10"]:
        ms = row["motif_status"]
        md_lines.append(
            f"| {row['q']} | {row['alias']} | {row['archetype']} | {row['macro_region']} / {row['site_group']} | "
            f"{row['n_l1']} | {row['n_hits']}/{row['n_eligible_motifs']} | "
            f"{ms['H6_orden_local']} | {ms['artesanos_triple_tol10']} | {ms['productores_trio_mayor']} | "
            f"{ms['estatal_tres_pares']} | {ms['reserva_terminal']} | {'SÍ' if row['in_top5_h003'] else 'no'} |"
        )

    md_lines.extend([
        "",
        "### Perfil explícito del Top 5 de `H-003` (`QU0552`, `QU0184`, `QU0242`, `QU0051`, `QU0032`)",
        "",
        "> **Alcance:** la presencia o ausencia de motivos por pieza individual sirve únicamente como diagnóstico descriptivo de candidatos, no como prueba estadística individual ni validación semántica.",
        "",
        "| Quipu | Alias | Arquetipo | Región / Sitio | n_l1 | Primario (Art0) | Sensib. (Art10) | H6 (`rho`) | Art0 | Art10 | Prod10 | Est20 | Res10 | Res05 |",
        "|---|---|---|---|---:|---:|---:|---|---|---|---|---|---|---|",
    ])
    for p in payload["section3_convergence"]["top5_h003_profiles"]:
        if not p["present_in_clean_331"]:
            md_lines.append(f"| {p['q']} | — | fuera de 331 limpias | — | — | — | — | — | — | — | — | — | — | — |")
            continue
        st = p["status"]
        rho_s = f"{st['H6_canonico']} ({p['h6_rho']:.3f})" if p["h6_rho"] is not None else st["H6_canonico"]
        md_lines.append(
            f"| {p['q']} | {p['alias']} | {p['archetype']} | {p['macro_region']} / {p['site_group']} | "
            f"{p['n_l1']} | {p['n_hits_primario']}/{p['n_eligible_primario']} | {p['n_hits_sensibilidad_art10']}/{p['n_eligible_primario']} | "
            f"{rho_s} | {st['artesanos_tres_iguales_tol0']} | {st['artesanos_tres_iguales_tol10']} | "
            f"{st['productores_tres_iguales_uno_mayor_tol10']} | {st['tres_pares_estatales_tol20']} | "
            f"{st['reserva_terminal_tol10']} | {st['reserva_terminal_tol05']} |"
        )

    md_path = out_dir / "25_cruce_bootcamp.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")


# =============================================================================
# MAIN
# =============================================================================

def run(
    b: int = DEFAULT_B,
    seed: int = SEED,
    output_dir: Path = DEFAULT_OUT_DIR,
    path_14: Path = DEFAULT_JSON_14,
    path_20: Path = DEFAULT_JSON_20,
    path_21: Path = DEFAULT_JSON_21,
) -> dict:
    t0 = time.monotonic()
    records, exclusions, huanuco, ns03 = load_clean_records_and_geo()
    merged = merge_prior_audits(records, path_14=path_14, path_20=path_20, path_21=path_21)

    strata_all, quartile_cuts = assign_size_quartiles([m["n_l1"] for m in merged])

    # Sección 1: Complementariedad dual cromática
    sec1_331 = evaluate_color_complementarity(records, b=b, seed=seed, cohort_label="todas_limpias")
    protocols = [r for r in records if r["archetype"] == "protocolo_multibloque"]
    sec1_149 = evaluate_color_complementarity(
        protocols, b=b, seed=seed + 10, cohort_label="protocolo_multibloque"
    )
    huanuco_ref = check_huanuco_color_reference(huanuco)

    # Sección 2: Contraste regional Sierra vs Costa / Lima-Ica
    sec2 = evaluate_regional_contrasts(merged, strata_all, quartile_cuts, b=b, seed=seed)

    # Sección 3: Convergencia / co-ocurrencia y Top 5 H-003
    sec3 = evaluate_convergence(merged, strata_all, quartile_cuts, b=b, seed=seed)

    hash_paths = [
        ns03["MED_DB"],
        ns03["LRG_DB"],
        ns03["HUANUCO_CORDS"],
        Path(__file__).resolve(),
        ROOT / "analisis/03_taxonomia_y_auditoria_large.py",
        ROOT / "analisis/16_planificacion_benford_sierra_costa_nudos.py",
        ROOT / "recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md",
    ]
    hashes = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in hash_paths
    }
    for label, p in [("audit_14_json", path_14), ("audit_20_json", path_20), ("audit_21_json", path_21)]:
        hashes[label] = hashlib.sha256(p.read_bytes()).hexdigest()

    payload = dict(
        B=b,
        seed=seed,
        elapsed_seconds=time.monotonic() - t0,
        clean_records=len(records),
        n_protocols=len(protocols),
        exclusions=exclusions,
        n_l1_quartile_cuts=quartile_cuts,
        section1_color_complementarity=dict(
            huanuco_reference=huanuco_ref,
            primary_331=sec1_331,
            sensitivity_protocols_149=sec1_149,
        ),
        section2_regional_sierra_costa=sec2,
        section3_convergence=sec3,
        hashes=hashes,
    )

    write_outputs(output_dir, payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--permutations", type=int, default=DEFAULT_B)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--json-14", type=Path, default=DEFAULT_JSON_14)
    parser.add_argument("--json-20", type=Path, default=DEFAULT_JSON_20)
    parser.add_argument("--json-21", type=Path, default=DEFAULT_JSON_21)
    args = parser.parse_args()

    payload = run(
        b=args.permutations,
        seed=args.seed,
        output_dir=args.output,
        path_14=args.json_14,
        path_20=args.json_20,
        path_21=args.json_21,
    )
    print(
        f"Auditoría 25 completada en {payload['elapsed_seconds']:.1f}s "
        f"(B={payload['B']}, N={payload['clean_records']}, salidas en {args.output})",
        flush=True,
    )


if __name__ == "__main__":
    main()
