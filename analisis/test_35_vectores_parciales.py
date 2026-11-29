"""Cobertura por rasgo, ventanas locales intactas y grupos incompletos preservados."""
from pathlib import Path
import runpy
import unittest
import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('35_vectores_parciales.py')),run_name='test_partial_vectors')


def record(values,groups):
    raw=[dict(cord_id=f'cord{i}',recorded_order=i+1,okr_group_id=None,color_status='complete',color_pattern='A') for i in range(len(values))]
    for j,g in enumerate(groups):
        for i in g:raw[i]['okr_group_id']=j+1
    return dict(values=np.array(values,float),raw=raw,groups=groups,valid_groups=groups)


class PartialVectorsTest(unittest.TestCase):
    def test_intact_trio_survives_damage_elsewhere_in_same_group(self):
        r=record([40,40,40,np.nan],[list(range(4))]);v,a,s=M['evaluate'](r)
        self.assertEqual(v['trio_fraction'],1);self.assertEqual(a['trio_fraction'],'observado')
        self.assertEqual(s['trio_fraction']['observed'],1);self.assertEqual(s['trio_fraction']['possible'],2)

    def test_missing_is_not_observed_negative(self):
        unknown=M['evaluate'](record([np.nan]*3,[list(range(3))]))
        negative=M['evaluate'](record([10,20,30],[list(range(3))]))
        self.assertIsNone(unknown[0]['trio_fraction']);self.assertEqual(unknown[1]['trio_fraction'],'no_evaluable')
        self.assertEqual(negative[0]['trio_fraction'],0);self.assertEqual(negative[1]['trio_fraction'],'observado')

    def test_short_piece_can_have_a_known_endpoint_pair(self):
        v,a,_=M['evaluate'](record([500,500],[[0],[1]]))
        self.assertEqual(v['final_pair_error'],0);self.assertEqual(a['state_pairs_fraction'],'no_aplica')

    def test_broken_final_endpoint_does_not_select_an_internal_pair(self):
        v,_,_=M['evaluate'](record([500,500,20,np.nan],[list(range(4))]))
        self.assertEqual(v['start_pair_error'],0);self.assertIsNone(v['final_pair_error'])

    def test_partial_group_sum_is_not_treated_as_complete(self):
        totals=[360,440,240,180,40,120];values=[]
        for value in totals:values.extend([value/2,value/2])
        values[0]=np.nan;r=record(values,[list(range(i,i+2)) for i in range(0,12,2)])
        v,_,s=M['evaluate'](r)
        self.assertIsNone(v['H6_full_rho']);self.assertAlmostEqual(v['H6_partial_rho'],1)
        self.assertEqual(s['H6_partial_rho']['known_positions'],'2/3/4/5/6')
        self.assertEqual(s['H6_partial_rho']['known_groups'],5)

    def test_state_pair_order_is_a_distinct_descriptive_feature(self):
        good=M['evaluate'](record([400,400,150,150,200,200],[list(range(6))]))[0]
        other=M['evaluate'](record([150,150,400,400,200,200],[list(range(6))]))[0]
        self.assertEqual(good['state_pairs_fraction'],1);self.assertEqual(other['state_pairs_fraction'],1)
        self.assertEqual(good['state_order_fraction'],1);self.assertEqual(other['state_order_fraction'],0)

    def test_color_can_be_observed_when_numbers_are_unknown(self):
        r=record([np.nan]*4,[list(range(4))])
        for i,c in enumerate(r['raw']):c['color_pattern']='A' if i%2==0 else 'B'
        v,a,_=M['extra_features'](dict(quipu_id='SYNTHETIC',l2=[]),r,dict(ocord={},clusters={}))
        self.assertEqual(v['color_ABAB4_fraction'],1);self.assertEqual(a['color_ABAB4_fraction'],'observado')
        self.assertIsNone(v['attachment_R_fraction'])

    def test_incomplete_children_are_not_a_negative_sum_match(self):
        r=record([100],[[0]])
        children=[dict(cord_id='child1',parent_cord_id='cord0',total_value=40),dict(cord_id='child2',parent_cord_id='cord0',total_value=None)]
        cache=dict(ocord={c['cord_id']:dict(TERMINATION='C') for c in children},clusters={})
        v,a,_=M['extra_features'](dict(quipu_id='SYNTHETIC',l2=children),r,cache)
        self.assertIsNone(v['parent_L2_equal_fraction']);self.assertEqual(a['parent_L2_equal_fraction'],'no_evaluable')


if __name__=='__main__':unittest.main()
