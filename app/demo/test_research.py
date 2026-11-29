"""Contrasta la demo con la evidencia publicada, sin exportar el corpus."""
import unittest
from server import DATA, cosine, make_group, research, journey, finding_path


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
        for index in range(1, 16):
            self.assertTrue(finding_path(f'H-{index:03}').is_file())
        for identifier in ['../../BASES', 'H-001/../../README', 'H-016', 'README.md']:
            with self.assertRaises(FileNotFoundError):
                finding_path(identifier)

    def test_missing_is_not_zero(self):
        group = make_group([dict(value=None), dict(value=0), dict(value=12)], 1)
        self.assertEqual((group['total'], group['known'], group['missing']), (12, 2, 1))

    def test_comparison_is_invariant_to_scale(self):
        self.assertAlmostEqual(cosine([1, 2, 3], [10, 20, 30]), 1)
        self.assertLess(cosine([3, 2, 1], [1, 2, 3]), .95)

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
