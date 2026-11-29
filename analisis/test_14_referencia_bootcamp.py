"""Controles de la referencia y del barrido de rangos, sin ejecutar todo el pipeline."""
import ast
import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.stats import rankdata


ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'analisis/14_patrones_modelo_huanuco_nulos.py'
RANGES = [(7, 10), (11, 12), (13, 13), (14, 17), (18, 18), (19, 21)]
TARGET = [360, 440, 240, 180, 40, 120]


def isolated_functions():
    # El script histórico tiene ejecución a nivel de módulo; aislamos las funciones
    # reales para evitar iniciar 1 999 permutaciones al importar los controles.
    tree = ast.parse(SCRIPT.read_text())
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                and node.name in {'local_profile_from_csv', 'rank_windows'}]
    namespace = dict(csv=csv, Path=Path, np=np, rankdata=rankdata,
                     LOCAL_RANGES=RANGES, REFS={'local_declarado': TARGET})
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(SCRIPT), 'exec'), namespace)
    return namespace


class BootcampReferenceTest(unittest.TestCase):
    def setUp(self):
        self.functions = isolated_functions()

    def test_ranges_follow_the_six_source_categories(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'model.csv'
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=['okr_level', 'recorded_order', 'total_value'])
                writer.writeheader()
                writer.writerows(dict(okr_level=1, recorded_order=n, total_value=3*n)
                                 for n in range(1, 27))
            result = self.functions['local_profile_from_csv'](path)
            self.assertEqual(result, [102, 69, 39, 186, 54, 180])

    def test_missing_value_is_not_imputed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'model.csv'
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=['okr_level', 'recorded_order', 'total_value'])
                writer.writeheader()
                writer.writerows(dict(okr_level=1, recorded_order=n,
                                      total_value='' if n == 17 else 3*n)
                                 for n in range(1, 27))
            with self.assertRaises(ValueError):
                self.functions['local_profile_from_csv'](path)

    def test_numeric_order_allows_scale_and_reverse(self):
        values = np.array([TARGET, TARGET[::-1], [n*17 for n in TARGET], [1]*6], float)
        result, _ = self.functions['rank_windows'](values)
        np.testing.assert_allclose(result[:3, 0], [1, 1, 1])
        self.assertTrue(np.isnan(result[3, 0]))

    def test_duplicate_order_does_not_hide_a_missing_cord(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'model.csv'
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=['okr_level', 'recorded_order', 'total_value'])
                writer.writeheader()
                writer.writerows(dict(okr_level=1, recorded_order=17 if n == 16 else n,
                                      total_value=3*n) for n in range(1, 27))
            with self.assertRaises(ValueError):
                self.functions['local_profile_from_csv'](path)

    def test_scan_does_not_bridge_missing_groups(self):
        values = np.array([[360, 440, 240, np.nan, 180, 40, 120]], float)
        result, detail = self.functions['rank_windows'](values)
        self.assertTrue(np.isnan(result[0, 0]))
        self.assertEqual(detail, {})

    @unittest.skipUnless((ROOT / 'recursos/oficiales/data/modelo-huanuco/cords.csv').exists(),
                         'Requiere CSV oficial local')
    def test_official_csv_matches_canonical_reference(self):
        self.assertEqual(self.functions['local_profile_from_csv'](
            ROOT / 'recursos/oficiales/data/modelo-huanuco/cords.csv'), TARGET)


if __name__ == '__main__':
    unittest.main()
