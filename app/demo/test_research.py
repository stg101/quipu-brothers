"""Contrasta la demo con la evidencia publicada, sin exportar el corpus."""
import unittest
from server import DATA, cosine, make_group, research, journey, finding_path, network_examples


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
        for index in range(1, 17):
            self.assertTrue(finding_path(f'H-{index:03}').is_file())
        self.assertTrue(finding_path('BOOTCAMP').is_file())
        for identifier in ['../../BASES', 'H-001/../../README', 'H-017', 'BOOTCAMP/../BASES', 'README.md']:
            with self.assertRaises(FileNotFoundError):
                finding_path(identifier)

    def test_bootcamp_joint_evidence_and_physics_are_current(self):
        evidence = journey()
        rows = evidence['bootcamp']
        self.assertEqual(len(rows), 154)
        self.assertEqual(sum(float(r['p_holm_joint154_refined']) <= .05 for r in rows), 21)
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
