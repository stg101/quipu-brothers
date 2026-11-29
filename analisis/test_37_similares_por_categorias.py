"""Analogías por categoría sin etiquetas semánticas ni pérdida de partes intactas."""
from pathlib import Path
import runpy
import unittest
import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('37_similares_por_categorias.py')),run_name='test_categories')


def evaluate(values,children=None):
    raw=[dict(recorded_order=i+1) for i in range(len(values))]
    record=dict(values=np.array(values,float),raw=raw,valid_groups=[list(range(len(values)))])
    return {r['pattern']:r for r in M['analyze'](record,children or [])}


class CategoryTest(unittest.TestCase):
    def test_same_relation_with_other_absolute_quantities(self):
        a=evaluate([120,60,120,60])['extractores_2_1_repetido']
        b=evaluate([840,420,840,420])['extractores_2_1_repetido']
        self.assertEqual(a['error'],0);self.assertEqual(b['error'],0)

    def test_approximation_is_reported_without_requiring_duplicate(self):
        r=evaluate([120,61,119,60])['extractores_2_1_repetido']
        self.assertFalse(r['match_exact']);self.assertTrue(r['match10'])

    def test_intact_trio_inside_incomplete_group(self):
        r=evaluate([40,40,40,np.nan])['artesanos_tres_iguales']
        self.assertTrue(r['match_exact']);self.assertEqual(r['observed'],1);self.assertEqual(r['possible'],2)

    def test_both_ends_does_not_claim_unknown_end_as_observed(self):
        r=evaluate([500,500,30,np.nan])['pareja_extremo']
        self.assertEqual(r['end'],'inicio');self.assertEqual(r['error'],0)

    def test_known_bad_order_is_not_missing_data(self):
        r=evaluate([150,150,400,400,200,200])
        self.assertTrue(r['estatal_tres_pares']['match_exact'])
        self.assertEqual(r['estatal_tres_pares_ordenados']['status'],'sin_configuracion')
        self.assertEqual(r['estatal_tres_pares_ordenados']['eligible'],1)

    def test_pastoral_proxy_requires_a_linked_child(self):
        a=evaluate([240,40]);b=evaluate([240,40],[(0,1,40)])
        self.assertIsNone(a['hija_sobre_padre_1_6']['error'])
        self.assertTrue(b['hija_sobre_padre_1_6']['match_exact'])

    def test_singleton_does_not_identify_hunters(self):
        r=evaluate([40])['singleton_sin_firma']
        self.assertEqual(r['status'],'no_identificable');self.assertFalse(r['match_exact'])

    def test_known_small_endpoint_is_not_labeled_unknown(self):
        r=evaluate([1,1])['pareja_extremo']
        self.assertEqual(r['status'],'fuera_rango');self.assertGreater(r['observed'],0)


if __name__=='__main__':unittest.main()
