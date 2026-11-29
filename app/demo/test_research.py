"""Contrasta la demo con la evidencia publicada, sin exportar el corpus."""
import unittest
from server import DATA, cosine, make_group, research, journey, finding_path, network_examples, similarity_story, STORY_DOCUMENTS, PROJECT_DOCUMENTS


class ResearchTest(unittest.TestCase):
    def test_journey_matches_published_tables(self):
        evidence = journey()
        self.assertEqual(sum(int(row['fichas_n']) for row in evidence['taxonomy']), 587)
        self.assertEqual(len(evidence['artifacts']), 9)
        candidates = {row['quipu_id']: row for row in evidence['candidates']}
        self.assertTrue({'QU0552', 'QU0184', 'QU0242', 'QU0051', 'QU0032'} <= candidates.keys())
        self.assertLess(float(candidates['QU0552']['FWER_U2']), .05)
        self.assertGreater(float(candidates['QU0552']['FWER_sin_SZ']), .05)

    def test_original_findings_are_available_and_paths_are_bounded(self):
        for index in range(1, 18):
            self.assertTrue(finding_path(f'H-{index:03}').is_file())
        self.assertTrue(finding_path('BOOTCAMP').is_file())
        for name in [*STORY_DOCUMENTS, *PROJECT_DOCUMENTS]:
            self.assertTrue(finding_path(name).is_file())
        for identifier in ['../../BASES', 'H-001/../../README', 'H-018', 'SIMILARES/../BASES', 'BOOTCAMP/../BASES', 'README.md', '.env', 'terraform.tfstate', 'AGENTS.md', 'METODOLOGIA/../../.env']:
            with self.assertRaises(FileNotFoundError):
                finding_path(identifier)

    def test_question_one_preserves_conditional_evidence_and_partial_cases(self):
        evidence = similarity_story()
        self.assertEqual((evidence['execution']['n_vectors'], evidence['execution']['n_representatives'],
                          evidence['execution']['n_cluster']), (576, 571, 292))
        blocks = {r['q']: r for r in evidence['blocks']}
        self.assertEqual((blocks['QU0168']['left'], blocks['QU0168']['right']), ('1000', '1000'))
        self.assertLess(float(blocks['QU0168']['p_holm_candidates_cords']), .05)
        self.assertGreater(float(blocks['QU0168']['p_holm_candidates_groups']), .05)
        self.assertEqual((blocks['QU0120']['left'], blocks['QU0120']['right']), ('1892', '2032'))
        self.assertGreater(float(blocks['QU0120']['p_holm_candidates_cords']), .05)
        self.assertEqual(evidence['sensitivity'][0]['q'], 'QU0184')
        self.assertEqual(evidence['sensitivity'][0]['balance_tolerance'], '0.2')
        cats = {r['pattern']: r for r in evidence['categories']}
        self.assertEqual((cats['tejedores_10_1']['exact'], cats['tejedores_10_1']['within10']), ('11', '80'))
        self.assertEqual(cats['artesanos_tres_iguales']['exact'], '41')
        self.assertEqual(cats['singleton_sin_firma']['evaluable_q'], '0')
        for view, expected in [('con_construccion', [22,270]), ('estructura_exploratoria', [6,286])]:
            from collections import Counter
            counts = Counter(r['cluster'] for r in evidence['members'] if r['view'] == view)
            self.assertEqual(sorted(counts.values()), expected)
        # La nueva ruta publica derivados: no inventarios de cuerdas ni valores de cada cuerda.
        self.assertTrue(all(set(r) == {'q','view','cluster'} for r in evidence['members']))
        self.assertNotIn('cords', evidence)

    def test_atlas_reproduces_published_membership_and_preserves_unknown(self):
        evidence = similarity_story()
        import math
        from collections import Counter
        for view, expected in [('con_construccion', [22,270]), ('estructura_exploratoria', [6,286])]:
            atlas = evidence['atlas']['views'][view]
            points = atlas['points']
            self.assertEqual(len({p['q'] for p in points}), 292)
            self.assertEqual(sorted(Counter(p['cluster'] for p in points).values()), expected)
            membership = {r['q']: int(r['cluster']) for r in evidence['members'] if r['view'] == view}
            self.assertEqual({p['q']: p['cluster'] for p in points}, membership)
            self.assertTrue(all(math.isfinite(p['x']) and math.isfinite(p['y']) for p in points))
            self.assertTrue(any(v is None for p in points for v in p['features'].values()))
            for p in points:
                self.assertEqual(len(p['nearest']), 3)
                self.assertNotIn(p['q'], {r['q'] for r in p['nearest']})
                self.assertTrue(all(r['shared'] >= 6 and r['families'] >= 3 for r in p['nearest']))
            diagnostic = evidence['execution']['projection_construction' if view == 'con_construccion' else 'projection_structure']
            self.assertAlmostEqual(atlas['projection']['two_axis_positive_fraction'], diagnostic['two_axis_positive_fraction'])
            self.assertEqual({r['q'] for r in atlas['references']}, {'MODELO_base23', 'MODELO_csv26'})
            for reference in atlas['references']:
                self.assertTrue(math.isfinite(reference['x']) and math.isfinite(reference['y']))
                self.assertEqual(reference['n_comparable'], 258)
                self.assertEqual(sum(v is not None for v in reference['features'].values()), 9)
                self.assertNotIn('cluster', reference)
                self.assertTrue(all(r['shared'] >= 6 and r['families'] >= 3 for r in reference['nearest']))
        con_nulls = [r for r in evidence['distributions'] if r['view'] == 'con_construccion' and r['metric'] == 'null_silhouette']
        self.assertEqual(len(con_nulls), 499)
        self.assertEqual(len(evidence['grid']), 28)

    def test_supplementary_projection_recovers_known_coordinates_without_filling_missing(self):
        import numpy as np
        from build_similarity_atlas import supplementary_position
        rng = np.random.default_rng(42)
        original = rng.normal(size=(24,4))
        distances = np.linalg.norm(original[:,None,:]-original[None,:,:],axis=2)
        center = np.eye(24)-np.ones((24,24))/24
        values, vectors = np.linalg.eigh(-.5*center@(distances**2)@center)
        coordinates = vectors[:,-2:]*np.sqrt(values[-2:])
        for i in [0,7,18]:
            actual, _ = supplementary_position(distances[i], distances, coordinates)
            np.testing.assert_allclose(actual, coordinates[i], atol=1e-12)
        # En un caso exactamente 2D, las anclas parciales recuperan el punto conocido.
        plane = rng.normal(size=(24,2));plane -= plane.mean(axis=0)
        planar_distances = np.linalg.norm(plane[:,None,:]-plane[None,:,:],axis=2)
        partial = planar_distances[3].copy();partial[::3] = np.nan
        actual, residual = supplementary_position(partial, planar_distances, plane)
        np.testing.assert_allclose(actual, plane[3], atol=1e-12)
        self.assertLess(residual, 1e-12)
        self.assertEqual(np.isnan(partial).sum(), 8)

    def test_bootcamp_joint_evidence_and_physics_are_current(self):
        evidence = journey()
        rows = evidence['bootcamp']
        self.assertEqual(len(rows), 154)
        self.assertEqual(sum(float(r['p_holm_joint154_refined']) <= .05 for r in rows), 21)
        color = evidence['color_checks']
        self.assertTrue(color)
        self.assertTrue(all(r['seccion'] == '1_color_dual' for r in color))
        pairs = [r for r in color if r['cohorte'] == 'todas_limpias' and r['contraste'].startswith('pares_adyacentes_tol0__')]
        self.assertEqual(len(pairs), 3)  # Bicolor, moteado y ambos reunidos.
        self.assertTrue(all(float(r['p_holm']) > .05 for r in pairs))
        terminal = next(r for r in rows if r['module'] == '21_estatal' and
                        r['cohort'] == 'todas_limpias' and r['null'] == 'valores_ficha' and
                        r['family'] == 'reserva_pareada_terminal' and r['metric'] == '0.05')
        self.assertGreater(float(terminal['p_holm_joint154_refined']), .05)
        physics = {r['escenario']: r for r in evidence['physics_audit'] if r['prueba'] in ('global', 'S10_vs_LE1')}
        lengths = physics['L2_clean_no_B_con_U']
        self.assertEqual((lengths['n_positivos'], lengths['n_evaluados']), ('154', '184'))

    def test_missing_is_not_zero(self):
        group = make_group([dict(value=None), dict(value=0), dict(value=12)], 1)
        self.assertEqual((group['total'], group['known'], group['missing']), (12, 2, 1))

    def test_control_ranges_are_complete_and_match_audited_examples(self):
        rows = journey()['bootcamp']
        for row in rows:
            lower, upper = float(row['lower_95']), float(row['upper_95'])
            self.assertLessEqual(0, lower)
            self.assertLessEqual(lower, upper)
            self.assertLessEqual(upper, int(row['n_eligible']))
        triple = next(r for r in rows if r['family'] == 'artesanos_tres_iguales' and
                      r['cohort'] == 'integras_conservadoras' and r['null'] == 'agrupacion' and r['metric'] == '0')
        self.assertEqual((float(triple['lower_95']), float(triple['upper_95'])), (8, 18))
        pairs = next(r for r in rows if r['family'] == 'tres_pares_estatales' and
                     r['cohort'] == 'todas_limpias' and r['null'] == 'valores_ficha' and r['metric'] == '0.2')
        self.assertEqual((float(pairs['lower_95']), float(pairs['upper_95'])), (2, 10))
        # El archivo público contiene solo claves del contraste e intervalos agregados.
        import csv
        with (finding_path('H-016').parent / 'datos/intervalos_controles_154.csv').open() as handle:
            exported = csv.DictReader(handle)
            self.assertEqual(set(exported.fieldnames), {
                'module', 'cohort', 'family', 'null', 'metric', 'lower_95', 'upper_95', 'permutations'})
            self.assertEqual(len(list(exported)), 154)

    def test_comparison_is_invariant_to_scale(self):
        self.assertAlmostEqual(cosine([1, 2, 3], [10, 20, 30]), 1)
        self.assertLess(cosine([3, 2, 1], [1, 2, 3]), .95)

    @unittest.skipUnless((DATA / 'medium/quipus.sqlite').exists(), 'Requiere corpus oficial local')
    def test_network_examples_reproduce_selected_h012_connections(self):
        examples = network_examples()
        self.assertEqual(len(examples), 4)
        for target in ('QU0487', 'QU0499'):
            exact, approximate = [r for r in examples if r['target'] == target]
            self.assertEqual((exact['group'], exact['total'], exact['value']), (6,2089,2089))
            self.assertEqual((approximate['group'], approximate['total'], approximate['value']), (9,3243,3249))
        for row in examples:
            self.assertEqual(len(row['values']), 9)
            self.assertNotIn(None, row['values'])
            self.assertEqual(sum(row['values']), row['total'])

    @unittest.skipUnless((DATA / 'medium/quipus.sqlite').exists() and
                         (DATA / 'modelo-huanuco/cords.csv').exists(), 'Requiere corpus oficial local')
    def test_replicates_published_h001_and_preserves_evidence(self):
        result = research()
        reference = [g['total'] for g in result['reference']]
        self.assertEqual(reference, [360, 440, 240, 180, 40, 120])
        self.assertEqual(result['reference_cords'], 26)
        self.assertEqual(result['count'], 52)
        self.assertEqual(len({(q['quipu_id'], q['record']) for q in result['matches']}), 52)
        for q in result['matches']:
            self.assertEqual(len(q['groups']), 6)
            self.assertGreaterEqual(q['coverage'], .8)
            self.assertGreaterEqual(q['score'], .95)
            self.assertAlmostEqual(q['score'], cosine([g['total'] for g in q['groups']], reference))
            for g in q['groups']:
                self.assertEqual(g['total'], sum(c['value'] for c in g['cords'] if c['value'] is not None))


if __name__ == '__main__':
    unittest.main()
