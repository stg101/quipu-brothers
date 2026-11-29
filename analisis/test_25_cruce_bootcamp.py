#!/usr/bin/env python3
"""Pruebas unitarias para analisis/25_cruce_bootcamp_color_region_convergencia.py."""
from __future__ import annotations

import importlib.util
import math
import unittest
from pathlib import Path

import numpy as np


def load_module():
    path = Path(__file__).with_name("25_cruce_bootcamp_color_region_convergencia.py")
    spec = importlib.util.spec_from_file_location("mod25", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


MOD = load_module()


class TestPrimitives(unittest.TestCase):
    def test_usable_termination_preserves_unfinished_u(self):
        for code in ("C", "R", "K", "D", "U", "TT"):
            self.assertTrue(MOD.usable_termination(code), msg=f"{code} debe ser usable")
        for bad in ("B", "", None, "X", "unknown"):
            self.assertFalse(MOD.usable_termination(bad), msg=f"{bad!r} no debe ser usable")

    def test_symmetric_error(self):
        self.assertEqual(MOD.symmetric_error(400.0, 400.0), 0.0)
        self.assertAlmostEqual(MOD.symmetric_error(95.0, 105.0), 0.10, places=12)
        self.assertTrue(math.isinf(MOD.symmetric_error(0.0, 0.0)))
        self.assertTrue(math.isinf(MOD.symmetric_error(math.nan, 100.0)))

    def test_color_flags(self):
        self.assertEqual(MOD.color_flags("W"), (True, False, False, False))
        self.assertEqual(MOD.color_flags("W:KB"), (True, True, False, True))
        self.assertEqual(MOD.color_flags("W-KB"), (True, False, True, True))
        self.assertEqual(MOD.color_flags("W:KB-AB"), (True, True, True, True))
        self.assertEqual(MOD.color_flags("W|KB"), (True, False, False, False))
        self.assertEqual(MOD.color_flags(None), (False, False, False, False))
        self.assertEqual(MOD.color_flags("   "), (False, False, False, False))

    def test_holm_adjust(self):
        adj = MOD.holm_adjust([0.01, 0.04, 0.03, 0.20])
        np.testing.assert_allclose(adj, [0.04, 0.09, 0.09, 0.20], atol=1e-12)
        adj_nan = MOD.holm_adjust([0.01, math.nan, 0.04])
        self.assertAlmostEqual(adj_nan[0], 0.02)
        self.assertTrue(math.isnan(adj_nan[1]))
        self.assertAlmostEqual(adj_nan[2], 0.04)


class TestDualPairsAndColorComplementarity(unittest.TestCase):
    def test_adjacent_pairs_respect_group_boundary_and_min_val_and_null(self):
        # Grupo 1: [0,1,2] -> 400,400 (match), 5 (skip)
        # Grupo 2: [3,4,5] -> 5, 100, 105 (100/105 -> sym err = 10/205 = 0.0488 <= 0.10)
        # Frontera 2-3 tiene [5,5] (y además <10); frontera [400,400] entre grupos tampoco debe contar
        vals = np.array([400.0, 400.0, 50.0, 50.0, 100.0, 105.0, np.nan, 100.0, 9.0, 9.0])
        valid_groups = [[0, 1, 2], [3, 4, 5, 6, 7, 8, 9]]

        idx0, pairs0 = MOD.find_dual_pair_cord_indices(vals, valid_groups, "adjacent_within_group", tol=0.0)
        self.assertEqual(pairs0, [(0, 1)])
        self.assertEqual(idx0, [0, 1])

        idx10, pairs10 = MOD.find_dual_pair_cord_indices(vals, valid_groups, "adjacent_within_group", tol=0.10)
        # (2,3) cruza frontera de grupo -> excluido; (8,9) son < 10 -> excluido; (5,6)/(6,7) tienen NaN
        self.assertEqual(pairs10, [(0, 1), (4, 5)])
        self.assertEqual(idx10, [0, 1, 4, 5])

    def test_terminal_pairs(self):
        vals = np.array([400.0, 420.0, 100.0, 100.0, 500.0, 500.0])
        idx, pairs = MOD.find_dual_pair_cord_indices(vals, [[0, 1, 2, 3, 4, 5]], "terminal_pairs", tol=0.10)
        self.assertEqual(pairs, [(0, 1), (4, 5)])
        self.assertEqual(idx, [0, 1, 4, 5])

        # Si el inicio tiene NaN o < 10, solo cuenta el final
        vals2 = np.array([np.nan, 400.0, 100.0, 100.0, 500.0, 500.0])
        idx2, pairs2 = MOD.find_dual_pair_cord_indices(vals2, [[0, 1, 2, 3, 4, 5]], "terminal_pairs", tol=0.10)
        self.assertEqual(pairs2, [(4, 5)])
        self.assertEqual(idx2, [4, 5])

    def test_color_complementarity_detects_strong_signal_and_respects_broken_cords(self):
        # Construir 12 quipus sintéticos donde el par 400+400 es siempre W:KB y el resto W
        records = []
        for qi in range(12):
            n = 12
            vals = np.array([400.0, 400.0, 11.0, 23.0, 37.0, 51.0, 67.0, 83.0, 99.0, 117.0, 500.0, 500.0])
            intact = np.ones(n, dtype=bool)
            intact[5] = False  # cuerda rota: no debe entrar al pool
            has_color = np.ones(n, dtype=bool)
            has_color[6] = False  # sin color: no debe entrar al pool
            has_colon = np.zeros(n, dtype=bool)
            has_colon[[0, 1, 10, 11]] = True
            has_dash = np.zeros(n, dtype=bool)
            records.append(
                dict(
                    q=f"SYN{qi:02d}",
                    rec=1,
                    intact_mask=intact,
                    values=vals,
                    has_color=has_color,
                    has_colon=has_colon,
                    has_dash=has_dash,
                    has_bicolor_or_moteado=has_colon | has_dash,
                    valid_groups=[list(range(n))],
                )
            )
        res = MOD.evaluate_color_complementarity(records, b=499, seed=12345)
        r_col = next(
            r for r in res["results"]
            if r["pair_type"] == "pares_adyacentes_tol0" and r["color_feature"] == "colon_barber_pole"
        )
        self.assertEqual(r_col["n_quipus"], 12)
        self.assertEqual(r_col["n_cords_target"], 12 * 4)
        # Resto intacto y con color: 12 - 4 target - 1 rota - 1 sin color = 6 por quipu
        self.assertEqual(r_col["n_cords_rest"], 12 * 6)
        self.assertAlmostEqual(r_col["obs_diff_quipu"], 1.0, places=12)
        self.assertAlmostEqual(r_col["exp_diff_quipu"], 0.0, places=1)
        self.assertLess(r_col["p_greater_quipu"], 0.01)

        # Para dash (todo 0), n_informative_quipus debe ser 0 y diff == 0
        r_dash = next(
            r for r in res["results"]
            if r["pair_type"] == "pares_adyacentes_tol0" and r["color_feature"] == "dash_moteado"
        )
        self.assertEqual(r_dash["n_informative_quipus"], 0)
        self.assertEqual(r_dash["obs_diff_quipu"], 0.0)
        self.assertEqual(r_dash["p_greater_quipu"], 1.0)


class TestStratifiedRegionalTest(unittest.TestCase):
    def test_eliminates_pure_size_confounding(self):
        # Trampa clásica de confusión por tamaño:
        # Estrato 0 (pequeños): 90 Costa, 10 Sierra; tasa = 10% en ambos (sin efecto regional)
        # Estrato 3 (grandes):  10 Costa, 90 Sierra; tasa = 60% en ambos (sin efecto regional)
        # Fisher crudo dará p << 0.001, pero la permutación estratificada debe dar diff_ajust == 0 y p ~ 1.0!
        is_sierra = np.array([False] * 90 + [True] * 10 + [False] * 10 + [True] * 90)
        strata = np.array([0] * 100 + [3] * 100)
        y = np.zeros(200, dtype=bool)
        y[:9] = True          # 9/90 = 10% Costa en Q1
        y[90:91] = True       # 1/10 = 10% Sierra en Q1
        y[100:106] = True     # 6/10 = 60% Costa en Q4
        y[110:164] = True     # 54/90 = 60% Sierra en Q4

        res = MOD.stratified_regional_test(is_sierra, y, strata, b=999, rng=np.random.default_rng(7))
        self.assertAlmostEqual(res["rate_a"], 0.55, places=12)
        self.assertAlmostEqual(res["rate_b"], 0.15, places=12)
        self.assertLess(res["p_fisher_two_sided"], 1e-6)  # Fisher crudo engañado por tamaño
        self.assertAlmostEqual(res["exp_diff_size_null"], 0.40, places=12)
        self.assertAlmostEqual(res["size_adjusted_diff"], 0.0, places=12)
        self.assertGreater(res["p_perm_strat_two_sided"], 0.80)

    def test_detects_true_within_stratum_effect(self):
        is_sierra = np.array([True] * 15 + [False] * 35 + [True] * 15 + [False] * 35)
        strata = np.array([0] * 50 + [1] * 50)
        y = np.zeros(100, dtype=bool)
        # En ambos estratos: Sierra 12/15 (80%) vs Costa 3/35 (8.6%)
        y[:12] = True
        y[15:18] = True
        y[50:62] = True
        y[65:68] = True

        res = MOD.stratified_regional_test(is_sierra, y, strata, b=999, rng=np.random.default_rng(11))
        self.assertGreater(res["size_adjusted_diff"], 0.65)
        self.assertLess(res["p_perm_strat_two_sided"], 0.005)
        self.assertLess(res["p_perm_strat_greater"], 0.005)


class TestCooccurrenceNull(unittest.TestCase):
    def test_joint_holm_includes_both_cohorts_and_variants_without_changing_raw_p(self):
        # Auditoría: >=4 parecía significativo en un bloque (.041), pero no en
        # la familia publicada completa de 12 colas. También falla la sensibilidad.
        p_blocks = [
            [0.0002, 0.001, 0.041],
            [0.0004, 0.4548, 0.0968],
            [0.0002, 0.0002, 0.0118],
            [0.0008, 0.0014, 0.2074],
        ]
        blocks = {}
        for index, p_values in enumerate(p_blocks):
            block_adj = MOD.holm_adjust(p_values)
            blocks[str(index)] = dict(metrics=[
                dict(metric=f"fichas_ge_{k}", p_greater=p, p_holm_tails3=float(adj))
                for k, p, adj in zip((2, 3, 4), p_values, block_adj)
            ] + [dict(metric="media_motivos_por_ficha", p_greater=1.0)])
        MOD.adjust_convergence_tails_joint(blocks)
        self.assertAlmostEqual(blocks['0']['metrics'][2]['p_holm_tails_joint12'], 0.164)
        self.assertAlmostEqual(blocks['2']['metrics'][2]['p_holm_tails_joint12'], 0.059)
        self.assertAlmostEqual(blocks['0']['metrics'][0]['p_holm_tails_joint12'], 0.0024)
        self.assertAlmostEqual(blocks['0']['metrics'][1]['p_holm_tails_joint12'], 0.007)
        self.assertEqual(blocks['0']['metrics'][2]['p_greater'], 0.041)
        self.assertEqual(blocks['0']['metrics'][2]['p_holm_tails3'], 0.041)
        self.assertIsNone(blocks['0']['metrics'][3]['p_holm_tails_joint12'])

    def test_disjoint_eligibility_never_creates_false_cooccurrence(self):
        # 40 fichas, 2 motivos con elegibilidades totalmente disjuntas
        n = 40
        elig = np.zeros((n, 2), dtype=bool)
        elig[:20, 0] = True
        elig[20:, 1] = True
        hits = np.zeros((n, 2), dtype=bool)
        hits[:10, 0] = True
        hits[20:30, 1] = True
        strata = np.zeros(n, dtype=int)

        res = MOD.run_cooccurrence_null(hits, elig, strata, b=299, rng=np.random.default_rng(42))
        ge2 = next(m for m in res["metrics"] if m["metric"] == "fichas_ge_2")
        mean_m = next(m for m in res["metrics"] if m["metric"] == "media_motivos_por_ficha")
        self.assertEqual(ge2["observed"], 0.0)
        self.assertEqual(ge2["expected"], 0.0)
        self.assertEqual(mean_m["observed"], mean_m["expected"])
        self.assertTrue(mean_m["invariant_by_construction"])

    def test_detects_strong_cooccurrence_and_is_deterministic(self):
        n = 60
        elig = np.ones((n, 5), dtype=bool)
        strata = np.array([0] * 30 + [1] * 30)
        hits = np.zeros((n, 5), dtype=bool)
        # 6 fichas (3 en cada estrato) concentran los 5 motivos a la vez
        hits[[0, 1, 2, 30, 31, 32], :] = True

        res1 = MOD.run_cooccurrence_null(hits, elig, strata, b=499, rng=np.random.default_rng(99))
        res2 = MOD.run_cooccurrence_null(hits, elig, strata, b=499, rng=np.random.default_rng(99))

        ge3 = next(m for m in res1["metrics"] if m["metric"] == "fichas_ge_3")
        ge4 = next(m for m in res1["metrics"] if m["metric"] == "fichas_ge_4")
        var_m = next(m for m in res1["metrics"] if m["metric"] == "varianza_motivos_por_ficha")
        mean_m = next(m for m in res1["metrics"] if m["metric"] == "media_motivos_por_ficha")

        self.assertEqual(ge3["observed"], 6.0)
        self.assertLess(ge3["p_greater"], 0.01)
        self.assertLess(ge4["p_greater"], 0.01)
        self.assertLess(var_m["p_greater"], 0.01)
        # Media estrictamente invariante
        self.assertAlmostEqual(mean_m["observed"], mean_m["expected"], places=12)
        self.assertEqual(res1["metrics"], res2["metrics"])


if __name__ == "__main__":
    unittest.main()
