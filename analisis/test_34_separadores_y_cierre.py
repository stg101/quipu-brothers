"""Separación física, cierre, desconocidos y adyacencia son condiciones distintas."""
from pathlib import Path
import runpy
import unittest
import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('34_separadores_y_cierre.py')),run_name='test_separators')


class SeparatorsTest(unittest.TestCase):
    def case(self):
        return dict(values=np.array([250]*8+[500,500],float)),dict(start_index=0,cut_index=4,end_index=8,coverage=1),{2:1.,4:5.,6:1.,8:10.,9:1.}

    def test_ideal_hierarchy_with_equal_closure(self):
        r,w,g=self.case();result=M['evaluate'](r,w,g)
        self.assertEqual(result['combined'],'SI')
        self.assertEqual(result['tail_to_cut_ratio'],2)

    def test_missing_measured_gap_is_not_zero_or_negative_result(self):
        r,w,g=self.case();del g[8]
        self.assertEqual(M['evaluate'](r,w,g)['hierarchy'],'NE')
        self.assertEqual(M['evaluate'](r,w,g)['combined'],'NE')

    def test_other_large_gap_need_not_make_the_cut_unique(self):
        r,w,g=self.case();g[3]=5
        self.assertEqual(M['evaluate'](r,w,g)['hierarchy'],'SI')

    def test_coexistence_is_not_adjacency(self):
        r,w,g=self.case();r['values']=np.r_[r['values'][:8],[100,100],r['values'][-2:]];g[10]=10.
        result=M['evaluate'](r,w,g)
        self.assertEqual(result['final_pair_similar10'],'SI')
        self.assertEqual(result['blocks_end_at_final_pair'],'NO');self.assertEqual(result['combined'],'NO')

    def test_unknown_endpoint_is_not_replaced_by_an_internal_pair(self):
        r,w,g=self.case();r['values'][-1]=np.nan
        self.assertEqual(M['evaluate'](r,w,g)['final_pair_similar10'],'NE')

    def test_internal_cluster_boundary_is_not_fabricated_from_spacing(self):
        r=dict(raw=[dict(okr_group_id=1)]*4+[dict(okr_group_id=2)]*4,groups=[list(range(4)),list(range(4,8))])
        gaps=M['boundary_gaps'](r,{1:dict(START_POSITION=1,END_POSITION=2),2:dict(START_POSITION=5,END_POSITION=6)})
        self.assertEqual(gaps[4],3);self.assertNotIn(6,gaps)


if __name__=='__main__':unittest.main()
