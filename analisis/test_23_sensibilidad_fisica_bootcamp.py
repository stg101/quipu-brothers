"""Pruebas unitarias y de equivalencia para `analisis/23_sensibilidad_fisica_bootcamp.py`."""

from __future__ import annotations

import importlib.util
import sqlite3
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load_module(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m23 = _load_module("sensibilidad_fisica_bootcamp", "23_sensibilidad_fisica_bootcamp.py")

SYNTH_TERM_DICT = {
    "B": {"description": "broken", "notes": "cord has been broken"},
    "C": {"description": "cut", "notes": "cord has been cut (sharper end than broken)"},
    "D": {"description": "doubled", "notes": "end of cord is doubled over"},
    "K": {"description": "knotted", "notes": "cord ends with a knot near the bottom"},
    "R": {"description": "ravelled", "notes": "plies are coming apart"},
    "TT": {"description": "canutito", "notes": "end of cord is wrapped with colored thread"},
    "U": {
        "description": "unfinished",
        "notes": "not knotted; not broken; not cut... just ends",
    },
}


class TerminationDomainTests(unittest.TestCase):
    def test_u_is_classified_as_unfinished_not_broken_or_unknown(self):
        self.assertEqual(m23.classify_termination("U", SYNTH_TERM_DICT), "inacabada_no_rota")
        self.assertEqual(m23.classify_termination("B", SYNTH_TERM_DICT), "rota")
        self.assertEqual(m23.classify_termination("C", SYNTH_TERM_DICT), "cortada")
        self.assertEqual(m23.classify_termination("K", SYNTH_TERM_DICT), "acabada_conocida")
        self.assertEqual(m23.classify_termination("", SYNTH_TERM_DICT), "vacia_o_nula")
        self.assertEqual(m23.classify_termination(None, SYNTH_TERM_DICT), "vacia_o_nula")
        self.assertEqual(m23.classify_termination("ZZ", SYNTH_TERM_DICT), "desconocida")

    def test_termination_policies_handle_u_b_and_missing_distinctly(self):
        # Política que conserva U (cuerdas íntegras según diccionario)
        self.assertEqual(
            m23.termination_allowed("U", "conocidas_no_B_con_U", SYNTH_TERM_DICT), (True, "")
        )
        self.assertEqual(
            m23.termination_allowed("K", "conocidas_no_B_con_U", SYNTH_TERM_DICT), (True, "")
        )
        self.assertEqual(
            m23.termination_allowed("B", "conocidas_no_B_con_U", SYNTH_TERM_DICT),
            (False, "term_B_rota"),
        )
        self.assertEqual(
            m23.termination_allowed("", "conocidas_no_B_con_U", SYNTH_TERM_DICT),
            (False, "term_vacia_o_nula"),
        )
        self.assertEqual(
            m23.termination_allowed(None, "conocidas_no_B_con_U", SYNTH_TERM_DICT),
            (False, "term_vacia_o_nula"),
        )
        self.assertEqual(
            m23.termination_allowed("ZZ", "conocidas_no_B_con_U", SYNTH_TERM_DICT),
            (False, "term_desconocida"),
        )

        # Política legada de acabado (excluye B y U)
        self.assertEqual(
            m23.termination_allowed("U", "conocidas_sin_B_ni_U", SYNTH_TERM_DICT),
            (False, "term_U_inacabada"),
        )
        self.assertEqual(
            m23.termination_allowed("B", "conocidas_sin_B_ni_U", SYNTH_TERM_DICT),
            (False, "term_B_rota"),
        )
        self.assertEqual(
            m23.termination_allowed("K", "conocidas_sin_B_ni_U", SYNTH_TERM_DICT), (True, "")
        )

        # Sin filtro (reproduce legado strict_tiers)
        for code in ("B", "U", "K", "", None, "ZZ"):
            self.assertEqual(m23.termination_allowed(code, "sin_filtro", SYNTH_TERM_DICT), (True, ""))

    def test_load_termination_dictionary_rejects_misdefined_u(self):
        con = sqlite3.connect(":memory:")
        con.row_factory = sqlite3.Row
        con.execute("CREATE TABLE okr_termination_dc (TERM_CD TEXT, TERMINATION_DESCR TEXT, NOTES TEXT)")
        con.execute("INSERT INTO okr_termination_dc VALUES ('U', 'unknown', 'uncertain end')")
        with self.assertRaises(ValueError):
            m23.load_termination_dictionary(con)
        con.close()


class SyntheticMetricsTests(unittest.TestCase):
    def test_strict_tier_auc_properties_and_affine_invariance(self):
        s10 = [5.0, 6.0, 7.0]
        le1 = [12.0, 14.0, 16.0]
        perfect = m23.compute_strict_tier_auc(s10, le1)
        self.assertEqual(perfect["auc"], 1.0)
        self.assertTrue(perfect["s10_above_le1"])

        # Invariancia ante escala positiva y traslación en START_POS
        transformed = m23.compute_strict_tier_auc(
            [2.5 * x + 3.0 for x in s10], [2.5 * y + 3.0 for y in le1]
        )
        self.assertEqual(transformed["auc"], perfect["auc"])
        self.assertEqual(transformed["s10_above_le1"], perfect["s10_above_le1"])

        # Inversión exacta
        inverted = m23.compute_strict_tier_auc(le1, s10)
        self.assertEqual(inverted["auc"], 0.0)
        self.assertFalse(inverted["s10_above_le1"])

        # Empate exacto
        tied = m23.compute_strict_tier_auc([10.0, 10.0, 10.0], [10.0, 10.0, 10.0])
        self.assertEqual(tied["auc"], 0.5)
        self.assertFalse(tied["s10_above_le1"])

    def test_synthetic_lengths_u_inclusion_vs_exclusion(self):
        # Ficha sintética con 8 cuerdas K (5 anudadas cortas + 3 no_knots largas),
        # más 3 cuerdas U (2 no_knots largas + 1 anudada corta), 2 rotas B y 1 top cord T.
        # Con sin_B_ni_U solo hay 8 intactas (<10) -> ficha no entra; al admitir U hay 11 (>=10) -> entra y da positivo.
        cords = []
        cid = 1
        # Grupo 1: borde(no_knots K), 5 anudadas K, interior(no_knots K), borde(no_knots K) -> 8 K
        specs = [
            ("K", 40.0, None, "no_knots", 1, None),
            ("K", 30.0, 20, "valid", 1, None),
            ("K", 29.0, 30, "valid", 1, None),
            ("K", 28.0, 40, "valid", 1, None),
            ("K", 27.0, 50, "valid", 1, None),
            ("K", 26.0, 60, "valid", 1, None),
            ("K", 41.0, None, "no_knots", 1, None),
            ("K", 42.0, None, "no_knots", 1, None),
            # 3 cuerdas U (2 no_knots, 1 anudada)
            ("U", 43.0, None, "no_knots", 2, None),
            ("U", 31.0, 10, "valid", 2, None),
            ("U", 44.0, None, "no_knots", 2, None),
            # 2 rotas B (deben excluirse siempre) y 1 top cord T (debe excluirse siempre)
            ("B", 5.0, None, "no_knots", 2, None),
            ("B", 6.0, 10, "valid", 2, None),
            ("K", 99.0, 100, "valid", 2, "T"),
        ]
        n_cl = Counter()
        for term, length, val, vstat, gid, cls in specs:
            cord_id = f"okr:cord:{cid}"
            cords.append(
                {
                    "cord_id": cord_id,
                    "quipu_id": "QSYN1",
                    "record_index": 1,
                    "okr_level": 1,
                    "okr_classification": cls,
                    "okr_group_id": gid,
                    "term": term,
                    "len": length,
                    "total_value": val,
                    "value_status": vstat,
                    "children": [],
                }
            )
            if val is not None:
                n_cl[cord_id] = 1
            cid += 1

        fichas = {"QSYN1#1": cords}
        res_no_u = m23.evaluate_length_scenario(
            fichas=fichas,
            ficha_keys={"QSYN1#1"},
            n_clusters_map=n_cl,
            term_policy="conocidas_sin_B_ni_U",
            termination_dict=SYNTH_TERM_DICT,
            scenario_id="syn_no_u",
            label="sin U",
            universe_label="sintetico",
        )
        res_with_u = m23.evaluate_length_scenario(
            fichas=fichas,
            ficha_keys={"QSYN1#1"},
            n_clusters_map=n_cl,
            term_policy="conocidas_no_B_con_U",
            termination_dict=SYNTH_TERM_DICT,
            scenario_id="syn_with_u",
            label="con U",
            universe_label="sintetico",
        )
        self.assertEqual(res_no_u["n_fichas_con_min10_elegibles"], 0)
        self.assertEqual(res_no_u["pruebas"]["global"]["n_evaluados"], 0)
        self.assertEqual(res_no_u["excluidas_por_motivo"]["term_U_inacabada"], 3)

        self.assertEqual(res_with_u["n_fichas_con_min10_elegibles"], 1)
        self.assertEqual(res_with_u["pruebas"]["global"]["n_evaluados"], 1)
        self.assertEqual(res_with_u["pruebas"]["global"]["n_positivos"], 1)
        self.assertLess(res_with_u["pruebas"]["global"]["media_efecto_cm"], 0.0)
        self.assertEqual(res_with_u["excluidas_por_motivo"]["term_B_rota"], 2)
        self.assertEqual(res_with_u["incluidas_por_codigo"]["U"], 3)

    def test_synthetic_strict_tiers_filtering_separates_clean_and_termination(self):
        # Q1#1 (limpia): 3 S10 (K, K, U) y 3 LE1 (K, K, B) + 1 LE1 (K) -> con B excluida quedan 3 LE1 (K,K,K);
        # si además se excluye U quedan solo 2 S10 (<3), por lo que Q1 cae en sin_B_ni_U.
        # Q2#1 (no limpia): 3 S10 (K) y 3 LE1 (K) -> entra solo cuando only_clean=False.
        records = [
            {"quipu_id": "Q1", "record_index": 1, "ficha_key": "Q1#1", "cord_id": "c1", "tier": "S10", "start_pos": 5.0, "total_value": 10, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q1", "record_index": 1, "ficha_key": "Q1#1", "cord_id": "c2", "tier": "S10", "start_pos": 6.0, "total_value": 20, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q1", "record_index": 1, "ficha_key": "Q1#1", "cord_id": "c3", "tier": "S10", "start_pos": 7.0, "total_value": 30, "term": "U", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q1", "record_index": 1, "ficha_key": "Q1#1", "cord_id": "c4", "tier": "LE1", "start_pos": 15.0, "total_value": 2, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q1", "record_index": 1, "ficha_key": "Q1#1", "cord_id": "c5", "tier": "LE1", "start_pos": 16.0, "total_value": 3, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q1", "record_index": 1, "ficha_key": "Q1#1", "cord_id": "c6", "tier": "LE1", "start_pos": 17.0, "total_value": 4, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q1", "record_index": 1, "ficha_key": "Q1#1", "cord_id": "c7", "tier": "LE1", "start_pos": 4.0, "total_value": 5, "term": "B", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q2", "record_index": 1, "ficha_key": "Q2#1", "cord_id": "c8", "tier": "S10", "start_pos": 4.0, "total_value": 10, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q2", "record_index": 1, "ficha_key": "Q2#1", "cord_id": "c9", "tier": "S10", "start_pos": 5.0, "total_value": 20, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q2", "record_index": 1, "ficha_key": "Q2#1", "cord_id": "c10", "tier": "S10", "start_pos": 6.0, "total_value": 30, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q2", "record_index": 1, "ficha_key": "Q2#1", "cord_id": "c11", "tier": "LE1", "start_pos": 12.0, "total_value": 1, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q2", "record_index": 1, "ficha_key": "Q2#1", "cord_id": "c12", "tier": "LE1", "start_pos": 13.0, "total_value": 2, "term": "K", "okr_classification": None, "n_clusters_total": 1},
            {"quipu_id": "Q2", "record_index": 1, "ficha_key": "Q2#1", "cord_id": "c13", "tier": "LE1", "start_pos": 14.0, "total_value": 3, "term": "K", "okr_classification": None, "n_clusters_total": 1},
        ]
        clean = {"Q1#1"}
        r_leg = m23.evaluate_strict_tiers_scenario(
            records, clean, False, "sin_filtro", SYNTH_TERM_DICT, "g1", "leg"
        )
        r_clean_no_b = m23.evaluate_strict_tiers_scenario(
            records, clean, True, "conocidas_no_B_con_U", SYNTH_TERM_DICT, "g3", "clean_no_b"
        )
        r_clean_no_bu = m23.evaluate_strict_tiers_scenario(
            records, clean, True, "conocidas_sin_B_ni_U", SYNTH_TERM_DICT, "g4", "clean_no_bu"
        )
        self.assertEqual(r_leg["n_evaluados"], 2)
        self.assertEqual(r_clean_no_b["n_evaluados"], 1)
        self.assertEqual(r_clean_no_b["mean_auc"], 1.0)
        self.assertEqual(r_clean_no_b["cuerdas_excluidas_por_motivo"]["ficha_no_limpia"], 6)
        self.assertEqual(r_clean_no_b["cuerdas_excluidas_por_motivo"]["term_B_rota"], 1)
        self.assertEqual(r_clean_no_bu["n_evaluados"], 0)
        self.assertEqual(r_clean_no_bu["cuerdas_excluidas_por_motivo"]["term_U_inacabada"], 1)


class CorpusAuditEquivalenceTests(unittest.TestCase):
    @unittest.skipUnless(m23.DEFAULT_DB.exists(), "Requiere base Large local")
    def test_audit_matches_published_h015_and_script19_pure_function(self):
        report = m23.run_audit(m23.DEFAULT_DB)

        # 1. Diccionario oficial
        self.assertEqual(report["diccionario_terminacion"]["U"]["description"], "unfinished")
        self.assertFalse(report["U_es_desconocido_o_roto"])

        # 2. Equivalencia exacta contra constantes publicadas H-015
        self.assertTrue(report["equivalencia_legado_h015"]["todas_exactas"])

        # 3. Diagnóstico de alcance del script 19
        diag = report["diagnostico_alcance_script19"]
        self.assertTrue(diag["rama_longitudes_script19"]["restringe_a_clean_fichas"])
        self.assertTrue(diag["rama_longitudes_script19"]["filtra_por_terminacion"])
        self.assertFalse(diag["rama_grilla_altura_strict_tiers_script19"]["restringe_a_clean_fichas"])
        self.assertFalse(diag["rama_grilla_altura_strict_tiers_script19"]["filtra_por_terminacion"])
        self.assertGreater(
            diag["rama_grilla_altura_strict_tiers_script19"]["cuerdas_fuera_de_clean_fichas"], 0
        )
        self.assertGreater(
            diag["rama_grilla_altura_strict_tiers_script19"]["cuerdas_rotas_B_incluidas_en_legado"], 0
        )

        # 4. Monotonicidad de muestras entre filtros anidados
        by_g = {sc["scenario_id"]: sc for sc in report["sensibilidad_grilla_altura"]}
        self.assertGreater(
            by_g["G1_legado_no_artefacto_sin_filtro_term"]["n_evaluados"],
            by_g["G2_clean_sin_filtro_term"]["n_evaluados"],
        )
        self.assertGreaterEqual(
            by_g["G2_clean_sin_filtro_term"]["n_evaluados"],
            by_g["G3_clean_no_B_con_U"]["n_evaluados"],
        )
        self.assertGreaterEqual(
            by_g["G3_clean_no_B_con_U"]["n_evaluados"],
            by_g["G4_clean_sin_B_ni_U"]["n_evaluados"],
        )

        by_l = {sc["scenario_id"]: sc for sc in report["sensibilidad_longitudes"]}
        self.assertGreater(
            by_l["L2_clean_no_B_con_U"]["cuerdas_elegibles_total"],
            by_l["L1_legado_clean_sin_B_ni_U"]["cuerdas_elegibles_total"],
        )

        # 5. Contraste en solo lectura contra la función pura de script 19 (SIN ejecutar main())
        s19 = _load_module("script19_ro", "19_m6_topcords_arboles_y_constructivo.py")
        con = s19.connect_ro(m23.DEFAULT_DB)
        try:
            _, fichas19, _, clean19, _ = s19.load_corpus(con)
            rows19 = s19.run_h015_constructive_physics(con, fichas19, clean19)
        finally:
            con.close()

        l1_pruebas = by_l["L1_legado_clean_sin_B_ni_U"]["pruebas"]
        g1 = by_g["G1_legado_no_artefacto_sin_filtro_term"]
        self.assertEqual(rows19[0]["quipus_evaluados"], l1_pruebas["global"]["n_evaluados"])
        self.assertEqual(rows19[0]["quipus_positivos"], l1_pruebas["global"]["n_positivos"])
        self.assertEqual(rows19[0]["magnitud_efecto"], f"{l1_pruebas['global']['media_efecto_cm']:.2f} cm")
        self.assertEqual(rows19[0]["p_valor_binomial"], l1_pruebas["global"]["p_valor_str"])
        self.assertEqual(rows19[6]["quipus_evaluados"], g1["n_evaluados"])
        self.assertEqual(rows19[6]["quipus_positivos"], g1["n_positivos"])
        self.assertEqual(
            rows19[6]["magnitud_efecto"],
            f"mean AUC = {g1['mean_auc']:.4f} ({g1['n_auc_ge_095']} con AUC>=0.95)",
        )
        self.assertEqual(rows19[6]["p_valor_binomial"], g1["p_valor_str"])


if __name__ == "__main__":
    unittest.main()
