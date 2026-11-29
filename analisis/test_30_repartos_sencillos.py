"""Propiedades compartidas, denominador conjunto y búsqueda repetida por réplica."""
import runpy
import unittest
import csv
import tempfile
from pathlib import Path

import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('30_repartos_sencillos.py')),run_name='test_simple')


def record(values,groups):
    raw=[dict(recorded_order=i+1,okr_group_id=1) for i in range(len(values))]
    for j,g in enumerate(groups):
        for i in g:raw[i]['okr_group_id']=j+1
    return dict(values=np.array(values,float),groups=groups,valid_groups=groups,raw=raw)


class SimpleSharesTest(unittest.TestCase):
    def test_rates_different_from_model_are_positive(self):
        values=np.array([[160,350,160,330]],float)
        metrics=M['simple_metrics'](values,np.ones(4,bool),1000,100)
        self.assertTrue(metrics['hit'][0]);self.assertEqual(metrics['fraction'][0],1)

    def test_both_blocks_use_the_same_total_reference(self):
        r=record([160,350,160,330]*2,[list(range(4)),list(range(4,8))])
        hits,w,_=M['scan'](r,r['values'][None,:])
        self.assertFalse(hits[0,1,0,0])  # 8,17.5,8,16.5: solo50% enteros
        self.assertTrue(hits[0,1,0,1])   # todas las tasas son medios puntos
        self.assertEqual(w[1,0,1]['budget'],2000)

    def test_uniform_or_two_value_groups_do_not_pass(self):
        for values in ([250]*4,[100,100,400,400]):
            result=M['simple_metrics'](np.array([values],float),np.ones(4,bool),1000,400)
            self.assertFalse(result['hit'][0])

    def test_null_is_not_zero_and_parts_are_not_rounded(self):
        values=np.array([[20,30,np.nan,950],[20,30,41,910]],float)
        original=values.copy()
        result=M['simple_metrics'](values,np.ones(4,bool),1000,100)
        self.assertFalse(result['eligible'][0])
        self.assertEqual(result['fraction'][1],.75)
        np.testing.assert_equal(values,original)

    def test_model_matches_property_without_requiring_exact_total(self):
        values=[400,400,150,150,200,200,120,60,120,60,400,40,240,40,40,40,60,40,40,40,40,500,500]
        result=M['simple_metrics'](np.array([values],float),np.ones(len(values),bool),1000,400)
        self.assertEqual(result['budget'][0],4000)
        self.assertEqual(result['total'][0],3880)
        self.assertTrue(result['hit'][0])

    def test_contextual_definition_recognizes_literal_model_and_its_closure(self):
        values=[400,400,150,150,200,200,120,60,120,60,400,40,240,40,40,40,60,40,40,40,40,500,500]
        r=record(values,[list(range(6)),list(range(6,21)),[21,22]])
        first,_,_=M['scan'](r,r['values'][None,:],'local_5')
        revised,w,_=M['scan'](r,r['values'][None,:],'contextual_10')
        self.assertFalse(first[0,1,0,2]);self.assertTrue(revised[0,1,0,2])
        witness=w[1,0,2]
        self.assertEqual(witness['budget'],4000)
        self.assertEqual(witness['reference_scope'],'L1_completas')
        self.assertEqual((witness['left'],witness['right']),(1500,1380))

    def test_selection_is_repeated_for_each_replica(self):
        rng=np.random.default_rng(42)
        groups=[list(range(i,i+4)) for i in range(0,16,4)]
        r=record([100]*16,groups)
        values=rng.integers(20,800,size=(12,16)).astype(float)
        errors,chosen=M['select_balanced'](r,values)
        for j,row in enumerate(values):
            sums=np.array([[row[g].sum() for g in groups]])
            reference,_=M['BLOCKS']['internal_scores'](sums,[4]*4,(1000,))
            self.assertAlmostEqual(errors[j],reference[0,0])
            a,c,e=chosen[j]
            self.assertAlmostEqual(errors[j],M['BLOCKS']['error'](row[a:c].sum(),row[c:e].sum()))
        self.assertGreater(len(set(map(tuple,chosen))),1)

    def test_missing_group_is_a_barrier(self):
        r=record([250]*4+[np.nan]+[250]*4,[list(range(4)),[4],list(range(5,9))])
        errors,chosen=M['select_balanced'](r,r['values'][None,:])
        self.assertTrue(np.isinf(errors[0]));self.assertTrue((chosen==-1).all())

    def test_local_gap_is_not_a_unique_separator_if_tied(self):
        r=record([250]*12,[list(range(i,i+4)) for i in (0,4,8)])
        clusters={1:dict(START_POSITION=5,END_POSITION=6),2:dict(START_POSITION=6.5,END_POSITION=7),3:dict(START_POSITION=7.5,END_POSITION=8)}
        w=dict(first=1,cut=5,last=12)
        result=M['boundary_metrics'](r,w,clusters)
        self.assertEqual(result['cut_gap_cm'],.5);self.assertEqual(result['cut_unique_largest'],'NO')
        del clusters[3]
        self.assertEqual(M['boundary_metrics'](r,w,clusters)['cut_unique_largest'],'NE')

    def test_public_export_has_no_inventory_or_unexpected_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            profile=dict(q='EXAMPLE',record=0,missing_L1=0,grupos_step1000_grid100_witness=dict(scope='grupo',first=1,last=4,total=1000,budget=1000,fraction=1,distinct=3,values='PRIVATE'))
            M['publish'](dict(comparisons=[],profiles=[profile]),Path(folder))
            path=Path(folder)/'30_candidatos.csv'
            self.assertNotIn('PRIVATE',path.read_text())
            with path.open() as f:self.assertNotIn('values',csv.DictReader(f).fieldnames)


if __name__=='__main__':unittest.main()
