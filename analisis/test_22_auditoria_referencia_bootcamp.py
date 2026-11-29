import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('bootcamp_reference', HERE/'22_auditoria_referencia_bootcamp.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ReferenceAuditTests(unittest.TestCase):
    def test_missing_category_value_is_not_zero(self):
        with self.assertRaises(ValueError):
            module.profile([dict(okr_level='1', recorded_order='1', total_value='')], [(1,1)])

    def test_explicit_zero_is_a_known_value(self):
        self.assertEqual(module.profile([dict(okr_level='1', recorded_order='1', total_value='0')], [(1,1)]), [0])

    @unittest.skipUnless((module.OFFICIAL/'data/modelo-huanuco/cords.csv').exists(), 'Requiere modelo oficial local')
    def test_references_are_reconciled_without_imputation(self):
        result = module.audit()
        self.assertEqual(result['canonical_local_profile'], [360,440,240,180,40,120])
        self.assertEqual(result['legacy_script14_profile'], [360,440,240,120,60,160])
        self.assertEqual(result['canonical_self_rank_correlation'], 1)
        self.assertLess(result['legacy_vs_canonical_rank_correlation'], .95)
        self.assertEqual(result['literal_23_service_base_total'], 3880)
        self.assertEqual(result['ideal_minus_literal_base'], 120)
        self.assertEqual(result['sum_L1_csv'], 4028)
        self.assertTrue(result['closure_check_csv_equals_literal_base_plus_added_L1'])
        self.assertEqual(result['physically_measured_model_spacing_groups'], 0)
        self.assertEqual(result['termination_dictionary']['U']['description'], 'unfinished')
        self.assertFalse(result['U_is_unknown_or_broken'])
        self.assertEqual(result['categories'][2]['n_subsidiaries_in_csv'], 0)


if __name__ == '__main__':
    unittest.main()
