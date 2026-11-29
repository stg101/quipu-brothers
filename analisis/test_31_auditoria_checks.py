"""No confundir error MonteCarlo, filtros de datos y fragilidad de coincidencia."""
import csv
from pathlib import Path
import runpy
import tempfile
import unittest

import numpy as np

M=runpy.run_path(str(Path(__file__).with_name('31_auditoria_checks.py')),run_name='test_checks')


class ChecksAuditTest(unittest.TestCase):
    def test_mc_interval_reconstructs_corrected_exceedance_count(self):
        result=M['mc_interval'](.0406,4999)
        self.assertEqual(result['mc_exceedances'],202)
        self.assertLess(result['mc_tail_low'],202/4999)
        self.assertGreater(result['mc_tail_high'],202/4999)
        with self.assertRaises(ValueError):M['mc_interval'](0,4999)

    def test_zero_exceedances_do_not_mean_zero_probability(self):
        result=M['mc_interval'](.0002,4999)
        self.assertEqual(result['mc_exceedances'],0)
        self.assertEqual(result['mc_tail_low'],0)
        self.assertGreater(result['mc_tail_high'],0)

    def test_continuous_evidence_keeps_a_near_match_after_exact_flag_fails(self):
        r=M['toy_record']();base=M['continuous_pair'](dict(r,q='SYNTHETIC',record=1))
        changed=dict(r,values=r['values'].copy(),q='SYNTHETIC',record=1)
        changed['values'][:8]+=1
        profile=M['continuous_pair'](changed)
        self.assertEqual(base['fraction_left'],1)
        self.assertEqual(profile['fraction_left'],0)
        self.assertEqual(profile['near_fraction_left'],1)
        self.assertLess(profile['mean_grid_distance_pp'],.05)
        self.assertEqual(profile['balance_error'],0)

    def test_local_unknown_outside_the_pair_does_not_invalidate_known_parts(self):
        r=M['toy_record']();r.update(q='SYNTHETIC',record=1)
        r['values'][8:]=np.nan
        profile=M['continuous_pair'](r)
        self.assertEqual(profile['reference_scope'],'suma_bloques')
        self.assertEqual(profile['missing_L1'],4)
        self.assertEqual(profile['fraction_right'],1)

    def test_fdr_comparison_preserves_identifiers_and_p_values(self):
        rows=[dict(id='a',p_raw=.001),dict(id='b',p_raw=.04),dict(id='c',p_raw=.2)]
        result=M['adjusted'](rows)
        self.assertEqual([r['id'] for r in result],['a','b','c'])
        self.assertEqual([r['p_raw'] for r in result],[.001,.04,.2])
        for row in result:
            self.assertGreaterEqual(row['p_by'],row['p_bh'])
            self.assertGreaterEqual(row['p_bh'],row['p_raw'])

    def test_export_only_writes_explicitly_allowed_derived_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'summary.csv'
            M['write_table'](path,[dict(q='SYNTHETIC',values='PRIVATE',balance_error=.01)],['q','balance_error'])
            self.assertNotIn('PRIVATE',path.read_text())
            with path.open() as f:self.assertEqual(csv.DictReader(f).fieldnames,['q','balance_error'])


if __name__=='__main__':unittest.main()
