"""Porcentajes del modelo, referencias explícitas y localización de evidencias."""
import csv
from fractions import Fraction
from pathlib import Path
import runpy
import tempfile
import unittest
import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('29_perfiles_modelo_y_porcentajes.py')),run_name='test_profile')


class ModelProfileTest(unittest.TestCase):
    def test_model_is_recognized_without_completing_its_total(self):
        values=[400,400,150,150,200,200,120,60,120,60,400,40,240,40,40,40,60,40,40,40,40,500,500]
        original=list(values);fit=M['percentage_fit'](values)
        self.assertEqual((fit['total'],fit['budget']),(3880,4000))
        self.assertTrue(fit['hit']);self.assertEqual(fit['fraction'],1)
        self.assertEqual(values,original)

    def test_integer_percentages_are_not_automatically_model_rates(self):
        fit=M['percentage_fit']([160,350,160,330])
        self.assertEqual(fit['budget'],1000);self.assertEqual(fit['fraction'],0)
        self.assertFalse(fit['hit'])

    def test_half_thousand_is_a_separate_reference_hypothesis(self):
        values=[45,75,90,1290]
        self.assertIsNone(M['percentage_fit'](values,step=1000))
        fit=M['percentage_fit'](values,step=500)
        self.assertEqual(fit['budget'],1500);self.assertEqual(fit['rates'],[3,5,6])
        self.assertTrue(fit['hit'])

    def test_two_point_five_is_marked_as_proposed(self):
        values=[20,50,60,1870]
        self.assertNotIn(Fraction(5,2),M['MODEL_RATES'])
        self.assertFalse(M['percentage_fit'](values)['hit'])
        self.assertTrue(M['percentage_fit'](values,rates=M['PROPOSED_RATES'])['hit'])

    def test_evidence_elsewhere_is_not_same_segment(self):
        record=dict(raw=[dict(recorded_order=i+1) for i in range(10)],groups=[[0,1,2,3],[4,5,6,7],[8,9]])
        witness=dict(left_orders=[1,4],right_orders=[5,8])
        self.assertTrue(M['inside_blocks'](dict(scope='grupos_completos',group=1),witness,record))
        self.assertFalse(M['inside_blocks'](dict(scope='grupos_completos',group=3),witness,record))
        self.assertFalse(M['inside_blocks'](dict(scope='L1_completas'),witness,record))

    def test_public_profile_excludes_unexpected_private_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            M['publish'](dict(candidates=[dict(q='EXAMPLE',blocks5='SI',values=['PRIVATE_VECTOR'])]),Path(folder))
            path=Path(folder)/'29_perfiles_candidatos.csv'
            self.assertNotIn('PRIVATE_VECTOR',path.read_text())
            with path.open() as stream:self.assertNotIn('values',csv.DictReader(stream).fieldnames)

    def test_blocks_use_all_observed_parts_and_reject_missing_values(self):
        record=dict(raw=[dict(recorded_order=i+1) for i in range(9)],values=np.array([30,50,60,860,40,60,100,800,999],dtype=float))
        witness=dict(left_orders=[1,4],right_orders=[5,8],error=0)
        units=M['block_units'](record,witness)
        self.assertEqual(len(units),2)
        self.assertEqual(units[0]['values'],[30,50,60,860])
        self.assertTrue(M['inside_blocks'](units[0],witness,record))
        record['values'][0]=np.nan
        with self.assertRaises(ValueError):M['block_units'](record,witness)


if __name__=='__main__':unittest.main()
