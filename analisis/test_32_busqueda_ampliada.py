"""Búsqueda ampliada, localización, selección por réplica y rejillas aproximadas."""
from pathlib import Path
import runpy
import tempfile
import unittest

import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('32_busqueda_ampliada.py')),run_name='test_expanded')


def record(values,groups):
    raw=[dict(recorded_order=i+1,okr_group_id=None) for i in range(len(values))]
    for j,g in enumerate(groups):
        for i in g:raw[i]['okr_group_id']=j+1
    return dict(q='SYNTHETIC',record=1,values=np.asarray(values,float),groups=groups,valid_groups=groups,raw=raw)


class ExpandedSearchTest(unittest.TestCase):
    def test_parallel_order_and_chunk_do_not_change_calibration(self):
        r=record([160,350,160,330,140,360,140,360],[list(range(4)),list(range(4,8))])
        sequential=[M['evaluate_record'](i,r,19,3) for i in [0,1]]
        with M['ThreadPoolExecutor'](max_workers=2) as pool:
            futures=[pool.submit(M['evaluate_record'],i,r,19,7) for i in [1,0]]
            parallel=[f.result() for f in futures][::-1]
        for a,b in zip(sequential,parallel):
            self.assertEqual(a[0],b[0]);self.assertEqual(a[1],b[1])
            for null in a[2]:np.testing.assert_equal(a[2][null],b[2][null])

    def test_numeric_search_matches_independent_exhaustive_oracle(self):
        rng=np.random.default_rng(75)
        groups=[list(range(i,i+4)) for i in [0,4,8,12]]
        for _ in range(8):
            values=rng.integers(10,80,size=16)*10
            r=record(values,groups);cov,dist,_,_=M['scan'](r,r['values'][None,:])
            best=(-1.,1.)
            for a in [0,4,8]:
                for c in range(a+4,16,4):
                    for e in range(c+4,17,4):
                        left=values[a:c];right=values[c:e]
                        if min(sum(left),sum(right))<1000 or 2*abs(sum(left)-sum(right))/(sum(left)+sum(right))>.1:continue
                        if len(set(values[a:e]))<3:continue
                        for ref,step,grid in M['VARIANTS']:
                            totals=[sum(left),sum(right)] if ref=='por_bloque' else [sum(values[a:e]) if ref=='suma_bloques' else sum(values)]*2
                            budgets=[((total+step//2)//step)*step for total in totals]
                            if any(d<1000 or abs(t-d)/d>.05+1e-12 for t,d in zip(totals,budgets)):continue
                            fractions=[];distances=[]
                            for parts,budget in zip([left,right],budgets):
                                coord=parts*grid/budget;delta=abs(coord-np.rint(coord))
                                fractions.append(np.mean(delta<=.10+1e-10));distances.append(np.mean(delta))
                            candidate=(round(min(fractions),12),round(sum(distances)/2,12))
                            if candidate[0]>best[0] or candidate[0]==best[0] and candidate[1]<best[1]:best=candidate
            self.assertAlmostEqual(cov[0,0],best[0],places=10)
            self.assertAlmostEqual(dist[0,0],best[1],places=10)

    def test_secondary_pair_can_be_better_than_most_balanced(self):
        values=[113,217,319,351]*2+[320,700,320,660,280,720,280,740]
        r=record(values,[list(range(i,i+4)) for i in range(0,16,4)])
        _,chosen=M['M']['select_balanced'](r,r['values'][None,:])
        self.assertEqual(tuple(chosen[0]),(0,4,8))
        coverage,_,_,w=M['scan'](r,r['values'][None,:],collect=True)
        self.assertEqual(coverage[0,0],1)
        self.assertTrue(any(v['first']==9 and v['last']==16 for v in w.values()))

    def test_literal_model_with_closure_is_recognized(self):
        values=[400,400,150,150,200,200,120,60,120,60,400,40,240,40,40,40,60,40,40,40,40,500,500]
        r=record(values,[list(range(6)),list(range(6,21)),[21,22]])
        coverage,_,_,w=M['scan'](r,r['values'][None,:],collect=True)
        self.assertEqual(coverage[0,0],1);self.assertEqual(coverage[0,1],1)
        self.assertTrue(any(v['reference']=='L1_completas' and v['budget_left']==4000 for v in w.values()))

    def test_small_perturbations_keep_a_near_match(self):
        r=record([321,701,321,661,281,721,281,721],[list(range(4)),list(range(4,8))])
        coverage,_,_,w=M['scan'](r,r['values'][None,:],collect=True)
        self.assertEqual(coverage[0,0],1)
        self.assertTrue(any(v['coverage']==1 and v['exact_left']==0 for v in w.values()))

    def test_outside_motif_is_not_localized_inside_the_pair(self):
        r=record([320,700,320,660,280,720,280,720,10,10,10,0],[list(range(i,i+4)) for i in [0,4,8]])
        features=M['motif_prefixes'](r,r['values'][None,:],r['groups'])
        inside=M['query_motifs'](features,0,8,0,2)
        self.assertFalse(any(v[0] for v in inside.values()))
        self.assertTrue(M['query_motifs'](features,8,12,2,3)['trio'][0])

    def test_unknown_values_are_a_barrier_and_never_a_zero(self):
        r=record([500]*4+[np.nan]+[500]*4,[list(range(4)),[4],list(range(5,9))])
        coverage,_,hits,_=M['scan'](r,r['values'][None,:])
        self.assertTrue((coverage==-1).all());self.assertFalse(hits.any())

    def test_per_replica_search_matches_individual_evaluation(self):
        rng=np.random.default_rng(32)
        r=record([500]*12,[list(range(i,i+4)) for i in [0,4,8]])
        values=rng.integers(100,1000,size=(7,12)).astype(float)
        together=M['scan'](r,values)
        for i in range(len(values)):
            single=M['scan'](r,values[i:i+1])
            for j in range(3):np.testing.assert_equal(together[j][i],single[j][0])

    def test_chunk_size_does_not_change_the_statistic(self):
        r=record([160,350,160,330,140,360,140,360],[list(range(4)),list(range(4,8))])
        matrix=M['M']['BLOCKS']['permute'](r,'valores_cuerdas',19,np.random.default_rng(8))
        all_cov,all_dist,all_hits,_=M['scan'](r,matrix)
        chunks=[M['scan'](r,matrix[i:i+3]) for i in range(0,len(matrix),3)]
        for j,expected in enumerate([all_cov,all_dist,all_hits]):np.testing.assert_equal(np.concatenate([x[j] for x in chunks]),expected)

    def test_reference_does_not_adjust_the_values(self):
        values=np.array([[45,75,90,1290]],float);original=values.copy()
        half=M['grid_prefixes'](values,values.sum(axis=1),500,200)
        whole=M['grid_prefixes'](values,values.sum(axis=1),1000,200)
        self.assertEqual(half['budget'][0],1500);self.assertTrue(half['eligible'][0]);self.assertFalse(whole['eligible'][0])
        np.testing.assert_equal(values,original)


if __name__=='__main__':unittest.main()
