"""Evita fabricar mitades, completar ausentes o redondear partes para cerrar."""
import runpy
import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
BALANCE=runpy.run_path(str(HERE/'26_totales_y_mitades.py'),run_name='test_balance')
BUDGET=runpy.run_path(str(HERE/'27_millares_y_porcentajes.py'),run_name='test_budget')


class TotalsAndBudgetsTest(unittest.TestCase):
    def test_balance_respects_contiguous_group_boundaries(self):
        error,cut=BALANCE['best_balance']([[100,100,100,100],[200,10,10,180]],[[2]*4,[2]*4])
        np.testing.assert_allclose(error,[0,.1])
        np.testing.assert_array_equal(cut,[2,2])

    def test_insufficient_sides_do_not_create_balance(self):
        for values,sizes in [([100,100,100],[2,2,2]),([100,100,100,100],[1]*4),([1000,1,1,1],[2]*4)]:
            error,cut=BALANCE['best_balance']([values],[sizes])
            self.assertTrue(np.isinf(error[0]));self.assertEqual(cut[0],-1)

    def test_missing_values_are_not_counted_as_zero(self):
        with self.assertRaises(ValueError):BALANCE['best_balance']([[100,np.nan,100,100]],[[2]*4])
        with self.assertRaises(ValueError):BUDGET['budget_metrics']([100,100,np.nan,100])

    def test_huanuco_grid_equivalence_without_adjusting_total(self):
        values=np.array([400,400,150,150,200,200,120,60,120,60,400,40,240,40,40,40,60,40,40,40,40,500,500])
        original=values.copy()
        total,budget,gap,distinct,fractions=BUDGET['budget_metrics'](values)
        self.assertEqual((total,budget),(3880,4000));self.assertAlmostEqual(gap,.03)
        self.assertAlmostEqual(fractions[100],16/23);self.assertEqual(fractions[400],1)
        np.testing.assert_array_equal(values,original)

    def test_rounding_handles_halfway_and_small_totals(self):
        _,budget,gap,_,_=BUDGET['budget_metrics']([250,250,250,750])
        self.assertEqual(budget,2000);self.assertEqual(gap,.25)
        _,budget,gap,_,_=BUDGET['budget_metrics']([1,1,1,1])
        self.assertEqual(budget,0);self.assertTrue(np.isfinite(gap))

    def test_partitions_do_not_reorder_or_round_parts(self):
        partitions=BUDGET['equal_partitions']([100]*4,[2]*4)
        self.assertEqual(next(p for p in partitions if p['k']==2)['each'],200)
        self.assertFalse(BUDGET['equal_partitions']([60,20,40,80],[2]*4))
        self.assertFalse(BUDGET['equal_partitions']([1200,800,1200,788],[2]*4))

    def test_public_summary_never_exports_private_units(self):
        comparisons=[dict(p_raw=.5,observed=1,expected=1,B=4999) for _ in range(12)]
        balances=dict(comparisons=comparisons,frequencies=[dict(scope='L1_completas',total=1000,count=1)],targets=[],private_details=[dict(q='QU_SECRET',values=[123,456])])
        rounded=dict(comparisons=comparisons,descriptive=[],private_units=[dict(q='QU_SECRET',values=[123,456])])
        with tempfile.TemporaryDirectory() as folder:
            BUDGET['publish_aggregates'](balances,rounded,Path(folder))
            for path in Path(folder).glob('*.csv'):
                self.assertNotIn('QU_SECRET',path.read_text())
                with path.open() as stream:
                    columns=csv.DictReader(stream).fieldnames
                    self.assertFalse({'q','values','private_units','private_details'}&set(columns))


if __name__=='__main__':unittest.main()
