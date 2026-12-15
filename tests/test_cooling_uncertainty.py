import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from cooling_uncertainty import estimate


def inputs():
    return dict(mode='interval', density_kg_m3=1000, cp_kj_kg_k=4, flow_m3h=36,
                delta_t_k=10, u_density_kg_m3=0, u_cp_kj_kg_k=0, u_flow_m3h=3.6,
                u_delta_t_k=0, properties_note='Synthetic constant properties')


class CoolingUncertaintyTests(unittest.TestCase):
    def test_single_input_interval(self):
        r = estimate(**inputs())
        self.assertAlmostEqual(r['heat_kw'], 400)
        self.assertAlmostEqual(r['lower_heat_kw'], 360)
        self.assertAlmostEqual(r['upper_heat_kw'], 440)
        self.assertNotIn('combined_standard_uncertainty_kw', r)

    def test_single_standard_component(self):
        r = estimate(**dict(inputs(), mode='standard', independent=True))
        self.assertAlmostEqual(r['combined_standard_uncertainty_kw'], 40)
        self.assertNotIn('lower_heat_kw', r)

    def test_multiple_components_rss(self):
        r = estimate(**dict(inputs(), mode='standard', independent=True,
                            u_density_kg_m3=10, u_cp_kj_kg_k=0.08, u_delta_t_k=0.3))
        self.assertAlmostEqual(r['combined_standard_uncertainty_kw'],
                               400 * math.sqrt(.01**2 + .02**2 + .1**2 + .03**2))

    def test_interval_corners(self):
        r = estimate(**dict(inputs(), u_density_kg_m3=10, u_cp_kj_kg_k=.08, u_delta_t_k=.3))
        self.assertAlmostEqual(r['lower_heat_kw'], 400*.99*.98*.9*.97)
        self.assertAlmostEqual(r['upper_heat_kw'], 400*1.01*1.02*1.1*1.03)

    def test_zero_uncertainties(self):
        for mode in ('standard', 'interval'):
            r = estimate(**dict(inputs(), mode=mode, independent=mode=='standard', u_flow_m3h=0))
            if mode == 'standard':
                self.assertEqual(r['combined_standard_uncertainty_kw'], 0)
            else:
                self.assertEqual(r['lower_heat_kw'], r['upper_heat_kw'])

    def test_explicit_semantics(self):
        for changes in ({'mode':'standard'}, {'independent':True}, {'mode':'bad'}, {'independent':1}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                estimate(**dict(inputs(), **changes))

    def test_invalid_inputs(self):
        cases = [('flow_m3h',0), ('density_kg_m3',True), ('u_flow_m3h',-1),
                 ('u_flow_m3h',float('nan')), ('u_flow_m3h',36),
                 ('u_delta_t_k',float('inf')), ('properties_note',' '), ('cp_kj_kg_k','4')]
        for key, value in cases:
            with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                estimate(**dict(inputs(), **{key:value}))

    def test_numerical_range(self):
        for changes in ({'cp_kj_kg_k':1e308},
                        {'mode':'standard','independent':True,'u_flow_m3h':1e308}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                estimate(**dict(inputs(), **changes))

    def test_actual_cli(self):
        script = Path(__file__).resolve().parents[1] / 'cooling_uncertainty.py'
        args = []
        for key,value in inputs().items():
            args += ['--'+key.replace('_','-'),str(value)]
        result = subprocess.run([sys.executable,str(script),*args],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertAlmostEqual(json.loads(result.stdout)['upper_heat_kw'],440)
        args[1]='standard'
        result = subprocess.run([sys.executable,str(script),*args],capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('requires independent',result.stderr)
        self.assertEqual(result.stdout,'')


if __name__ == '__main__':
    unittest.main()
