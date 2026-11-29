"""Comprueba todos los cortes frente a fuerza bruta y barreras por datos ausentes."""
import runpy
import unittest
from pathlib import Path

import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('28_bloques_contiguos_y_cierre.py')),run_name='test_blocks')


def record(values,groups=None):
    groups=groups or [[i] for i in range(len(values))]
    return dict(values=np.array(values,float),groups=groups,valid_groups=groups,
                raw=[dict(okr_group_id=next(j+1 for j,g in enumerate(groups) if i in g),recorded_order=i+1) for i in range(len(values))])


class ContiguousBlocksTest(unittest.TestCase):
    def test_internal_scanner_matches_exhaustive_search(self):
        rng=np.random.default_rng(19)
        for _ in range(12):
            sums=rng.integers(0,800,(4,9));sizes=rng.integers(1,5,9)
            scores,_=M['internal_scores'](sums,sizes)
            expected=np.full(scores.shape,np.inf)
            for s in range(8):
                for c in range(s+1,9):
                    for e in range(c+1,10):
                        if sizes[s:c].sum()<4 or sizes[c:e].sum()<4:continue
                        a,b=sums[:,s:c].sum(axis=1),sums[:,c:e].sum(axis=1)
                        for mi,minimum in enumerate(M['MINIMUMS']):
                            value=np.where((a>=minimum)&(b>=minimum),M['error'](a,b),np.inf)
                            expected[:,mi]=np.minimum(expected[:,mi],value)
            np.testing.assert_allclose(scores,expected)

    def test_internal_fragment_does_not_require_complete_object(self):
        r=record([np.nan,800,600,400,200,500,700,300,480,np.nan])
        layout=M['prepare'](r);scores,witness=M['scan'](r,layout,r['values'][None,:])
        self.assertAlmostEqual(scores[0,0,0],40/3980)
        self.assertEqual(witness[0][0]['left_orders'],[2,5])
        self.assertTrue(np.isinf(scores[0,1:,:]).all())

    def test_missing_group_is_a_barrier(self):
        r=record([500,500,500,500,np.nan,500,500,500,500])
        self.assertFalse(M['prepare'](r)['runs'])

    def test_terminal_joint_structure_and_scale(self):
        r=record([250,250,500,500,200,300,400,600,500,500])
        scores,witness=M['scan'](r,M['prepare'](r),r['values'][None,:])
        self.assertEqual(scores[0,1,0],0);self.assertEqual(scores[0,2,0],0)
        self.assertEqual(witness[2][0]['right_orders'],[5,8])
        changed=record([250,250,500,500,200,300,400,600,500,600])
        scores,_=M['scan'](changed,M['prepare'](changed),changed['values'][None,:])
        self.assertGreater(scores[0,1,0],.10)

    def test_terminal_boundary_can_cut_its_registered_group(self):
        r=record([250,250,500,500,200,300,400,600,500,500],groups=[[0,1,2,3],[4,5,6,7,8,9]])
        scores,_=M['scan'](r,M['prepare'](r),r['values'][None,:])
        self.assertEqual(scores[0,2,0],0)

    def test_coexistence_does_not_reuse_the_final_pair(self):
        r=record([500,500,500,500,500,500,200,200,300,300])
        scores,_=M['scan'](r,M['prepare'](r),r['values'][None,:])
        self.assertEqual(scores[0,0,0],0)  # La igualdad general puede incluir el cierre.
        self.assertGreater(scores[0,3,0],.10)  # La conjunción exige cuerdas distintas.

    def test_coexistence_is_distinct_from_adjacency(self):
        r=record([250,250,500,500,200,300,400,600,np.nan,500,500])
        scores,_=M['scan'](r,M['prepare'](r),r['values'][None,:])
        self.assertEqual(scores[0,3,0],0)
        self.assertTrue(np.isinf(scores[0,1,0]))

    def test_literal_huanuco_is_not_completed_to_ideal(self):
        values=[400,400,150,150,200,200,120,60,120,60,400,40,240,40,40,40,60,40,40,40,40,500,500]
        groups=[list(range(0,2)),list(range(2,6)),list(range(6,12)),list(range(12,21)),[21],[22]]
        r=record(values,groups)
        scores,_=M['scan'](r,M['prepare'](r),r['values'][None,:])
        self.assertAlmostEqual(scores[0,2,1],240/2880)
        self.assertGreater(scores[0,2,1],.05);self.assertLess(scores[0,2,1],.10)

    def test_zero_terminal_values_do_not_form_a_pair(self):
        r=record([500]*8+[0,0])
        scores,witnesses=M['scan'](r,M['prepare'](r),r['values'][None,:])
        self.assertTrue(np.isinf(scores[0,3,:]).all())
        self.assertTrue(all(w is None for w in witnesses[3]))

    def test_nulls_preserve_mask_and_inventory(self):
        r=record([np.nan,400,500,600,0,1000,500,400])
        for null in ['valores_cuerdas','grupos_compatibles']:
            perm=M['permute'](r,null,20,np.random.default_rng(4))
            np.testing.assert_array_equal(np.isfinite(perm),np.broadcast_to(np.isfinite(r['values']),perm.shape))
            target=sorted(r['values'][np.isfinite(r['values'])])
            for row in perm:self.assertEqual(sorted(row[np.isfinite(row)]),target)


if __name__=='__main__':unittest.main()
