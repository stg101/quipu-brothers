"""Catálogo: testigo fijo, coordenadas, cobertura y diagramas derivados."""
from pathlib import Path
import runpy
import tempfile
import unittest

import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('33_catalogo_compatibilidad.py')),run_name='test_catalog')


def record(values,groups):
    raw=[dict(recorded_order=i+1,okr_group_id=None,cord_id=f'synthetic:{i}',color_status='complete',color_pattern='B') for i in range(len(values))]
    for j,g in enumerate(groups):
        for i in g:raw[i]['okr_group_id']=j+1
    return dict(q='SYNTHETIC',record=1,values=np.array(values,float),raw=raw,groups=groups,valid_groups=groups)


class CatalogTest(unittest.TestCase):
    def test_canonical_does_not_choose_better_anatomy(self):
        a=dict(family='reparto',coverage=.9,distance=.01,variant=0,start_index=0,cut_index=4,end_index=8,motifs=[])
        b=dict(a,coverage=.8,motifs=['H6'])
        self.assertEqual(M['canonical']([a,b],'reparto'),a)

    def test_motif_coordinates_and_crossing_are_explicit(self):
        values=[400,400,150,150,200,200,120,60,120,60,400,40,240,40,40,40,60,40,40,40,40,500,500]
        r=record(values,[list(range(6)),list(range(6,21)),[21,22]])
        _,_,_,w=M['M']['scan'](r,r['values'][None,:],collect=True)
        witness=M['canonical'](list(w.values()),'reparto')
        motifs=M['locate_motifs'](r,witness)
        self.assertTrue(motifs)
        self.assertTrue(all(witness['first']<=v['first']<=v['last']<=witness['last'] for v in motifs))

    def test_unknown_attachment_is_reported_as_missing_coverage(self):
        r=record([160,350,160,330,140,360,140,360],[list(range(4)),list(range(4,8))])
        _,_,_,w=M['M']['scan'](r,r['values'][None,:],collect=True);w=M['canonical'](list(w.values()),'reparto')
        cache=dict(ocord={c['cord_id']:dict(ATTACHMENT_TYPE='U',TWIST='U') for c in r['raw']},clusters={})
        colors,physical=M['construction'](r,w,cache,dict(l2=[]))
        self.assertEqual(colors[0]['known_RV'],0);self.assertEqual(colors[0]['unknown_RV'],4)
        self.assertEqual(colors[0]['known_SZ'],0);self.assertEqual(physical['parents_L2_evaluable'],0)

    def test_diagram_uses_derived_summary_without_cord_inventory(self):
        r=record([160,350,160,330,140,360,140,360],[list(range(4)),list(range(4,8))])
        _,_,_,w=M['M']['scan'](r,r['values'][None,:],collect=True);w=M['canonical'](list(w.values()),'reparto')
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'summary.svg';M['figure']('SYNTHETIC',w,path)
            text=path.read_text();self.assertIn('Referencia tentativa',text);self.assertIn('no reproduce',text)
            self.assertNotIn('synthetic:',text)


if __name__=='__main__':unittest.main()
