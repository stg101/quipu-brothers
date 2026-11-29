"""Distancias con cobertura,pesos por familia y grupos pequeños explícitos."""
from pathlib import Path
import runpy
import unittest
import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('36_clusters_y_vecinos.py')),run_name='test_clusters')


class ClusterTest(unittest.TestCase):
    def test_unknown_is_omitted_and_minimum_coverage_is_enforced(self):
        x=np.array([[1.,np.nan]]);y=np.array([[1.,0.]])
        d,shared,_=M['distances'](x,y,['a','b'],dict(a='one',b='two'))
        self.assertEqual(d[0,0],0);self.assertEqual(shared[0,0],1)
        d,_,_=M['distances'](x,y,['a','b'],dict(a='one',b='two'),2)
        self.assertTrue(np.isnan(d[0,0]))

    def test_redundant_features_do_not_triple_family_weight(self):
        d,_,_=M['distances'](np.zeros((1,4)),np.array([[1,1,1,0.]]),list('abcd'),dict(a='one',b='one',c='one',d='two'))
        self.assertEqual(d[0,0],.5)

    def test_family_permutation_keeps_masks_and_internal_relationships(self):
        x=np.array([[.1,.2,1],[.2,.4,0],[np.nan,.6,1],[np.nan,.8,0]])
        names=['a','b','c'];family=dict(a='one',b='one',c='two')
        y=M['permute_families'](x,names,family,np.random.default_rng(4))
        np.testing.assert_equal(np.isnan(x),np.isnan(y))
        self.assertEqual(sorted(map(tuple,x[:2,:2])),sorted(map(tuple,y[:2,:2])))

    def test_small_cluster_is_retained_as_exploratory(self):
        d=np.ones((23,23));d[:17,:17]=0;d[17:,17:]=0
        grid,best,_=M['partition'](d)
        self.assertIsNone(best);self.assertTrue(grid)
        _,exploratory,y=M['partition'](d,min_size=1)
        self.assertEqual(exploratory['K'],2);self.assertEqual(exploratory['min_size'],6)

    def test_dense_cohort_contains_no_uncomparable_pairs(self):
        names=list('abcdefghijk');families={v:str(i//2) for i,v in enumerate(names)}
        x=np.ones((6,11));x[-1,:6]=np.nan
        ix=M['dense_cohort'](x,names,families)
        self.assertNotIn(5,ix)
        d,_,_=M['distances'](x[ix],x[ix],names,families,6,3)
        self.assertTrue(np.isfinite(d).all())

    def test_transforms_keep_unknown_and_bound_ratios(self):
        self.assertTrue(np.isnan(M['transform'](None,'mult10_fraction')))
        self.assertEqual(M['transform'](0,'subsidiaries_per_L1_recorded'),0)
        self.assertLess(M['transform'](100,'observed_gap_max_over_median'),1)


if __name__=='__main__':unittest.main()
