#!/usr/bin/env python3
"""Pruebas unitarias para la corrección de multiplicidad conjunta (script 24)."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).with_name("24_multiplicidad_conjunta_bootcamp.py")
SPEC = importlib.util.spec_from_file_location("mod24", SCRIPT_PATH)
assert SPEC and SPEC.loader
MOD24 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD24)


class TestMultiplicidadConjunta(unittest.TestCase):
    def test_holm_monotonic_and_exact(self) -> None:
        raw = [0.001, 0.04, 0.01, 0.5]
        adj = MOD24.holm_adjust(raw)
        # Ordenado: 0.001*4=0.004, 0.01*3=0.03, 0.04*2=0.08, 0.5*1=0.5
        self.assertAlmostEqual(adj[0], 0.004)
        self.assertAlmostEqual(adj[2], 0.03)
        self.assertAlmostEqual(adj[1], 0.08)
        self.assertAlmostEqual(adj[3], 0.5)

    def test_holm_enforces_running_max(self) -> None:
        raw = [0.02, 0.025, 0.026]
        adj = MOD24.holm_adjust(raw)
        # 0.02*3=0.06, 0.025*2=0.05 -> max(0.06, 0.05)=0.06, 0.026*1=0.026 -> 0.06
        self.assertEqual([round(x, 6) for x in adj], [0.06, 0.06, 0.06])

    def test_monte_carlo_floor_bottleneck_reproduced(self) -> None:
        # 17 contrastes con p<=0.0004 (B=4999) + 1 contraste con piso 0.0005 (B=1999) + 136 con p=1.0
        local = [
            {
                "module": "20_local",
                "cohort": "c",
                "family": f"f{i}",
                "null": "n",
                "metric": "m",
                "n_eligible": 100,
                "observed": 10.0,
                "expected": 2.0,
                "p_raw": 0.0002 if i < 13 else (0.0004 if i < 17 else 1.0),
                "p_holm_module": 0.022 if i < 17 else 1.0,
                "b_permutations": 4999,
                "p_floor": 1 / 5000,
                "at_p_floor": i < 13,
                "invariant_files": 0,
                "matched_invariant_files": 0,
            }
            for i in range(110)
        ]
        state_b1999 = [
            {
                "module": "21_estatal",
                "cohort": "c",
                "family": f"s{i}",
                "null": "n",
                "metric": "m",
                "n_eligible": 100,
                "observed": 10.0,
                "expected": 2.0,
                "p_raw": 0.0005 if i == 0 else 1.0,
                "p_holm_module": 0.022 if i == 0 else 1.0,
                "b_permutations": 1999,
                "p_floor": 1 / 2000,
                "at_p_floor": i == 0,
                "invariant_files": 0,
                "matched_invariant_files": None,
            }
            for i in range(44)
        ]
        res = MOD24.compute_joint_holm(local, state_b1999)
        self.assertEqual(res["n_total_tests"], 154)
        # 0.0005 * (154 - 17) = 0.0685 > 0.05
        self.assertEqual(res["by_module"]["21_estatal"]["survives_joint_154"], 0)
        self.assertAlmostEqual(res["rows"][110]["p_holm_joint_154"], 0.0685)


if __name__ == "__main__":
    unittest.main()
