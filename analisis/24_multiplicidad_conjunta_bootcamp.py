#!/usr/bin/env python3
"""Corrección de multiplicidad conjunta (Holm sobre 154 contrastes: módulos 20 + 21).

Combina únicamente estadísticas agregadas de:
  - Módulo 20 (`20_categorias_locales_bootcamp.json`, 110 contrastes, B=4999).
  - Módulo 21 (`21_arquitectura_estatal_bootcamp.json`, 44 contrastes, B=1999 original y B=4999 homogéneo).

No altera protocolos, tolerancias ni semillas. No copia ejemplos privados ni inventarios por cuerda.
Escribe salidas agregadas en `/tmp/quipu-bootcamp-audit/joint/` por defecto.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOCAL = Path("/tmp/quipu-bootcamp-audit/local/20_categorias_locales_bootcamp.json")
DEFAULT_STATE_ORIGINAL = Path("/tmp/quipu-bootcamp-audit/state/21_arquitectura_estatal_bootcamp.json")
DEFAULT_STATE_REFINED = Path("/tmp/quipu-bootcamp-audit/state-b4999/21_arquitectura_estatal_bootcamp.json")
DEFAULT_OUT_DIR = Path("/tmp/quipu-bootcamp-audit/joint")


def holm_adjust(p_values: list[float]) -> list[float]:
    """Ajuste paso a paso de Holm-Bonferroni (FWER), preservando el orden original."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda pair: (pair[1], pair[0]))
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        cand = min(1.0, float(p) * (m - rank))
        running_max = max(running_max, cand)
        adjusted[orig_idx] = running_max
    return adjusted


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize_module20(data: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    b = int(data["permutations"])
    for r in data["results"]:
        tol = r.get("tolerance")
        metric = "sin_tolerancia" if tol is None else str(tol)
        rows.append(
            {
                "module": "20_local",
                "cohort": str(r["cohort"]),
                "family": str(r["pattern"]),
                "null": str(r["null"]),
                "metric": metric,
                "n_eligible": int(r["n_eligible"]),
                "observed": float(r["observed"]),
                "expected": float(r["expected"]),
                "p_raw": float(r["p_raw"]),
                "p_holm_module": float(r["p_holm_all"]),
                "b_permutations": b,
                "p_floor": 1.0 / (b + 1),
                "at_p_floor": abs(float(r["p_raw"]) - (1.0 / (b + 1))) <= 1e-12,
                "invariant_files": int(r.get("invariant_files", 0)),
                "matched_invariant_files": int(r.get("matched_invariant_files", 0)),
            }
        )
    meta = {
        "module": "20_local",
        "permutations": b,
        "p_floor": 1.0 / (b + 1),
        "seed": data.get("seed"),
        "protocol_sha256": data.get("protocol_sha256"),
        "n_tests": len(rows),
    }
    return rows, meta


def normalize_module21(data: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    b = int(data["B"])
    for r in data["tests"]:
        rows.append(
            {
                "module": "21_estatal",
                "cohort": str(r["cohort"]),
                "family": str(r["family"]),
                "null": str(r["null"]),
                "metric": str(r["metric"]),
                "n_eligible": int(r["N"]),
                "observed": float(r["observed"]),
                "expected": float(r["expected"]),
                "p_raw": float(r["p"]),
                "p_holm_module": float(r["p_holm_all_tests"]),
                "b_permutations": b,
                "p_floor": 1.0 / (b + 1),
                "at_p_floor": abs(float(r["p"]) - (1.0 / (b + 1))) <= 1e-12,
                "invariant_files": int(r.get("invariant_files", 0)),
                "matched_invariant_files": None,
            }
        )
    meta = {
        "module": "21_estatal",
        "permutations": b,
        "protocol_permutations": int(data.get("protocol_B", b)),
        "monte_carlo_refinement": bool(data.get("monte_carlo_refinement", False)),
        "p_floor": 1.0 / (b + 1),
        "seed": data.get("seed"),
        "protocol_sha256": data.get("protocol_sha256"),
        "n_tests": len(rows),
    }
    return rows, meta


def compute_joint_holm(
    local_rows: list[dict[str, Any]],
    state_rows: list[dict[str, Any]],
    alpha: float = 0.05,
) -> dict[str, Any]:
    combined = [dict(r) for r in local_rows] + [dict(r) for r in state_rows]
    p_holm_joint = holm_adjust([r["p_raw"] for r in combined])
    for row, adj in zip(combined, p_holm_joint):
        row["p_holm_joint_154"] = float(adj)
        row["survives_module"] = row["p_holm_module"] <= alpha
        row["survives_joint_154"] = row["p_holm_joint_154"] <= alpha

    by_module: dict[str, dict[str, int]] = {}
    for mod in ("20_local", "21_estatal"):
        subset = [r for r in combined if r["module"] == mod]
        by_module[mod] = {
            "n_tests": len(subset),
            "survives_module": sum(1 for r in subset if r["survives_module"]),
            "survives_joint_154": sum(1 for r in subset if r["survives_joint_154"]),
            "at_p_floor": sum(1 for r in subset if r["at_p_floor"]),
        }

    return {
        "n_total_tests": len(combined),
        "alpha": alpha,
        "by_module": by_module,
        "n_survives_module_total": sum(v["survives_module"] for v in by_module.values()),
        "n_survives_joint_154_total": sum(v["survives_joint_154"] for v in by_module.values()),
        "rows": combined,
    }


def _row_key(row: dict[str, Any]) -> tuple[str, str, str, str, str]:
    return (row["module"], row["cohort"], row["family"], row["null"], row["metric"])


def build_comparison_rows(
    original_joint: dict[str, Any],
    refined_joint: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    orig_by_key = {_row_key(r): r for r in original_joint["rows"]}
    ref_by_key = {_row_key(r): r for r in refined_joint["rows"]} if refined_joint else {}
    out: list[dict[str, Any]] = []
    for row in original_joint["rows"]:
        key = _row_key(row)
        ref = ref_by_key.get(key)
        entry = {
            "module": row["module"],
            "cohort": row["cohort"],
            "family": row["family"],
            "null": row["null"],
            "metric": row["metric"],
            "n_eligible": row["n_eligible"],
            "observed": row["observed"],
            "expected_original": row["expected"],
            "p_raw_original": row["p_raw"],
            "p_holm_module_original": row["p_holm_module"],
            "p_holm_joint154_original": row["p_holm_joint_154"],
            "survives_module_original": row["survives_module"],
            "survives_joint154_original": row["survives_joint_154"],
            "at_floor_original": row["at_p_floor"],
        }
        if ref is not None:
            entry.update(
                {
                    "b_refined": ref["b_permutations"],
                    "expected_refined": ref["expected"],
                    "p_raw_refined": ref["p_raw"],
                    "p_holm_module_refined": ref["p_holm_module"],
                    "p_holm_joint154_refined": ref["p_holm_joint_154"],
                    "survives_module_refined": ref["survives_module"],
                    "survives_joint154_refined": ref["survives_joint_154"],
                    "at_floor_refined": ref["at_p_floor"],
                }
            )
        out.append(entry)
    return out


def render_markdown(payload: dict[str, Any]) -> str:
    orig = payload["joint_original_20b4999_21b1999"]
    ref = payload.get("joint_homogeneo_20b4999_21b4999")
    lines = [
        "# Corrección de multiplicidad conjunta — módulos 20 + 21 (154 contrastes)",
        "",
        "Este reporte evalúa el ajuste paso a paso de **Holm-Bonferroni** sobre los **154 contrastes agregados** de la auditoría exploratoria del Bootcamp (`110` del módulo 20 local + `44` del módulo 21 estatal/espacial), **sin alterar protocolos, tolerancias ni semillas**.",
        "",
        "## Resumen comparativo",
        "",
        "| Escenario | Resolución 20 | Resolución 21 | Sobreviven Holm módulo (20 / 21) | Sobreviven Holm-154 (20 / 21 / Total) |",
        "| --- | ---: | ---: | --- | --- |",
        (
            f"| Original (`20:B=4999`, `21:B=1999`) | `1/5000 = 0.0002` | `1/2000 = 0.0005` | "
            f"{orig['by_module']['20_local']['survives_module']} / {orig['by_module']['21_estatal']['survives_module']} | "
            f"{orig['by_module']['20_local']['survives_joint_154']} / {orig['by_module']['21_estatal']['survives_joint_154']} / **{orig['n_survives_joint_154_total']}** |"
        ),
    ]
    if ref is not None:
        lines.append(
            f"| Refinamiento Monte Carlo homogéneo (`20:B=4999`, `21:B=4999`) | `1/5000 = 0.0002` | `1/5000 = 0.0002` | "
            f"{ref['by_module']['20_local']['survives_module']} / {ref['by_module']['21_estatal']['survives_module']} | "
            f"{ref['by_module']['20_local']['survives_joint_154']} / {ref['by_module']['21_estatal']['survives_joint_154']} / **{ref['n_survives_joint_154_total']}** |"
        )

    lines.extend(
        [
            "",
            "> **Nota metodológica sobre el piso Monte Carlo:** con `B=1999` en el módulo 21, el menor `p` posible es `0.0005`, que al combinarse con 154 contrastes tras los `p=0.0002` y `0.0004` del módulo 20 queda acotado inferiormente en torno a `0.0005 × 137 = 0.0685 > 0.05`, impidiendo mecánicamente que cualquier contraste del módulo 21 sobreviva Holm-154 aunque no haya una sola permutación nula que alcance el observado. Igualar `B=4999` en el módulo 21 (conservando protocolo, tolerancias y semilla `2026112821`) elimina esa asimetría de resolución sin modificar hipótesis ni criterios.",
            "",
            "## Contrastes que sobreviven Holm por módulo o Holm-154",
            "",
            "| Módulo | Cohorte | Familia / Patrón | Nulo | Métrica/Tol. | N | Obs. | Esp. | p cruda (orig/ref) | Holm módulo (orig/ref) | Holm-154 (orig) | Holm-154 (B=4999) |",
            "| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: |",
        ]
    )

    for row in payload["comparison_rows"]:
        interesting = (
            row["survives_module_original"]
            or row["survives_joint154_original"]
            or row.get("survives_module_refined", False)
            or row.get("survives_joint154_refined", False)
        )
        if not interesting:
            continue
        p_ref = f"{row['p_raw_refined']:.5f}" if "p_raw_refined" in row else "—"
        hm_ref = f"{row['p_holm_module_refined']:.5f}" if "p_holm_module_refined" in row else "—"
        hj_ref = f"{row['p_holm_joint154_refined']:.5f}" if "p_holm_joint154_refined" in row else "—"
        lines.append(
            f"| {row['module']} | {row['cohort']} | {row['family']} | {row['null']} | {row['metric']} | "
            f"{row['n_eligible']} | {row['observed']:.1f} | {row['expected_original']:.3f} | "
            f"{row['p_raw_original']:.5f} / {p_ref} | {row['p_holm_module_original']:.5f} / {hm_ref} | "
            f"{row['p_holm_joint154_original']:.5f} | {hj_ref} |"
        )

    lines.extend(
        [
            "",
            "## Límites de interpretación",
            "",
            "- Toda la auditoría `20 + 21` es **exploratoria** y motivada por la revisión de `Algoritmo Detalle.md` y resultados previos; sobrevivir Holm-154 controla el error familiar dentro de este bloque de 154 contrastes, pero no convierte los resultados en confirmación independiente fuera de muestra ni en validación semántica.",
            "- Los contrastes que sobreviven están correlacionados entre cohortes (`todas` vs `protocolo_multibloque`) y tolerancias (`0/5/10/20%`): no representan descubrimientos independientes.",
            "- No se mezclan aquí los 12 contrastes de la ronda histórica del script 14 con estos 154 contrastes como si pertenecieran a un mismo diseño confirmatorio.",
        ]
    )
    return "\n".join(lines) + "\n"


def run(
    local_path: Path = DEFAULT_LOCAL,
    state_original_path: Path = DEFAULT_STATE_ORIGINAL,
    state_refined_path: Path | None = DEFAULT_STATE_REFINED,
    out_dir: Path = DEFAULT_OUT_DIR,
) -> dict[str, Any]:
    local_data = json.loads(local_path.read_text(encoding="utf-8"))
    state_orig_data = json.loads(state_original_path.read_text(encoding="utf-8"))
    local_rows, local_meta = normalize_module20(local_data)
    state_orig_rows, state_orig_meta = normalize_module21(state_orig_data)

    if len(local_rows) != 110 or len(state_orig_rows) != 44:
        raise ValueError(f"Conteo inesperado de contrastes: local={len(local_rows)}, estatal={len(state_orig_rows)}")

    joint_original = compute_joint_holm(local_rows, state_orig_rows)

    joint_refined = None
    state_ref_meta = None
    if state_refined_path is not None and state_refined_path.exists():
        state_ref_data = json.loads(state_refined_path.read_text(encoding="utf-8"))
        state_ref_rows, state_ref_meta = normalize_module21(state_ref_data)
        if len(state_ref_rows) != 44:
            raise ValueError(f"Conteo inesperado en refinamiento estatal: {len(state_ref_rows)}")
        if state_ref_meta["protocol_sha256"] != state_orig_meta["protocol_sha256"]:
            raise ValueError("El refinamiento Monte Carlo cambió el hash del protocolo congelado.")
        if state_ref_meta["seed"] != state_orig_meta["seed"]:
            raise ValueError("El refinamiento Monte Carlo cambió la semilla.")
        joint_refined = compute_joint_holm(local_rows, state_ref_rows)

    comparison_rows = build_comparison_rows(joint_original, joint_refined)

    payload: dict[str, Any] = {
        "sources": {
            "local": {"path": str(local_path), "sha256": _sha256(local_path), "meta": local_meta},
            "state_original": {
                "path": str(state_original_path),
                "sha256": _sha256(state_original_path),
                "meta": state_orig_meta,
            },
            "state_refined": (
                {
                    "path": str(state_refined_path),
                    "sha256": _sha256(state_refined_path),
                    "meta": state_ref_meta,
                }
                if state_refined_path is not None and state_refined_path.exists()
                else None
            ),
        },
        "joint_original_20b4999_21b1999": {
            k: v for k, v in joint_original.items() if k != "rows"
        },
        "joint_homogeneo_20b4999_21b4999": (
            {k: v for k, v in joint_refined.items() if k != "rows"}
            if joint_refined is not None
            else None
        ),
        "comparison_rows": comparison_rows,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "24_multiplicidad_conjunta_154.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "24_multiplicidad_conjunta_154.md").write_text(
        render_markdown(payload), encoding="utf-8"
    )
    csv_fields = list(comparison_rows[0].keys()) if comparison_rows else []
    with (out_dir / "24_multiplicidad_conjunta_154.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=csv_fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(comparison_rows)

    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-json", type=Path, default=DEFAULT_LOCAL)
    parser.add_argument("--state-original-json", type=Path, default=DEFAULT_STATE_ORIGINAL)
    parser.add_argument("--state-refined-json", type=Path, default=DEFAULT_STATE_REFINED)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    payload = run(
        local_path=args.local_json,
        state_original_path=args.state_original_json,
        state_refined_path=args.state_refined_json,
        out_dir=args.out_dir,
    )
    summary = {
        "original": payload["joint_original_20b4999_21b1999"],
        "homogeneo": payload["joint_homogeneo_20b4999_21b4999"],
        "out_dir": str(args.out_dir),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
