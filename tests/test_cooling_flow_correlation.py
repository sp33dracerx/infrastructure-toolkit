from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from cooling_flow_uncertainty import estimate


def inputs(**changes):
    s=dict(mode='standard',heat_kw=400,density_kg_m3=1000,cp_kj_kg_k=4,delta_t_k=10,
           u_heat_kw=40,u_density_kg_m3=0,u_cp_kj_kg_k=0,u_delta_t_k=1,
           properties_note='Synthetic constants',heat_delta_t_correlation=0,properties_independent=True)
    s.update(changes);return s


class FlowCorrelationTests(unittest.TestCase):
    def test_quotient_cross_term_sign_and_immutable(self):
        for r in (0,.5,-.5):
            s=inputs(heat_delta_t_correlation=r);before=deepcopy(s);out=estimate(**s)
            self.assertEqual(s,before)
            self.assertAlmostEqual(out['combined_standard_uncertainty_m3h'],36*math.sqrt(.02-.02*r))
            self.assertEqual(out['heat_delta_t_correlation'],r)
            self.assertNotIn('lower_flow_m3h',out)

    def test_perfect_correlation_and_property_component(self):
        self.assertAlmostEqual(estimate(**inputs(heat_delta_t_correlation=-1))['combined_standard_uncertainty_m3h'],7.2)
        self.assertEqual(estimate(**inputs(heat_delta_t_correlation=1))['combined_standard_uncertainty_m3h'],0)
        self.assertAlmostEqual(estimate(**inputs(heat_delta_t_correlation=1,u_density_kg_m3=50))['combined_standard_uncertainty_m3h'],1.8)
        self.assertAlmostEqual(estimate(**inputs(heat_delta_t_correlation=1,u_delta_t_k=.5))['combined_standard_uncertainty_m3h'],1.8)

    def test_near_cancellation_and_subnormal_underflow(self):
        r=math.nextafter(1,0)
        got=estimate(**inputs(heat_delta_t_correlation=r))['combined_standard_uncertainty_m3h']
        self.assertGreater(got,0);self.assertAlmostEqual(got,3.6*math.sqrt(2*(1-r)))
        self.assertAlmostEqual(estimate(**inputs(heat_delta_t_correlation=1,u_delta_t_k=0))['combined_standard_uncertainty_m3h'],3.6)
        with self.assertRaises(ValueError):estimate(**inputs(heat_delta_t_correlation=r,u_heat_kw=4e-318,u_delta_t_k=1e-319))

    def test_semantics_and_invalid_coefficients(self):
        for v in (True,None,'0',float('nan'),float('inf'),-1.000001,1.000001,10**400):
            with self.subTest(v=v),self.assertRaises(ValueError):estimate(**inputs(heat_delta_t_correlation=v))
        for changes in (dict(independent=True),dict(properties_independent=False),dict(properties_independent=1),dict(mode='interval'),dict(heat_delta_t_correlation=None,independent=True)):
            with self.subTest(changes=changes),self.assertRaises(ValueError):estimate(**inputs(**changes))

    def test_legacy_independent_equivalence(self):
        s=inputs();s.pop('heat_delta_t_correlation');s.pop('properties_independent');s['independent']=True
        old=estimate(**s);corr=estimate(**inputs())
        self.assertEqual(old['combined_standard_uncertainty_m3h'],corr['combined_standard_uncertainty_m3h'])
        self.assertNotIn('heat_delta_t_correlation',old)
        self.assertIn('independent-input',old['interpretation'])

    def test_invalid_range_cannot_cancel(self):
        for changes in (dict(u_heat_kw=1e308,u_delta_t_k=1e308),dict(u_heat_kw=5e-324,heat_kw=1e300)):
            with self.assertRaises(ValueError):estimate(**inputs(heat_delta_t_correlation=1,**changes))

    def test_actual_cli_success_and_conflicts(self):
        cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'cooling_flow_uncertainty.py')]
        for k,v in inputs().items():
            cmd.append('--'+k.replace('_','-'))
            if v is not True:cmd.append(str(v))
        r=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),estimate(**inputs()))
        for more in (['--independent'],['--heat-delta-t-correlation','1.1'],['--mode','interval']):
            r=subprocess.run(cmd+more,capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')


if __name__=='__main__':unittest.main()
