from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from cooling_uncertainty import estimate


def inputs(**changes):
    s=dict(mode='standard',density_kg_m3=1000,cp_kj_kg_k=4,flow_m3h=36,delta_t_k=10,
           u_density_kg_m3=0,u_cp_kj_kg_k=0,u_flow_m3h=3.6,u_delta_t_k=1,
           properties_note='Synthetic constants',flow_delta_t_correlation=0,properties_independent=True)
    s.update(changes);return s


class CorrelationTests(unittest.TestCase):
    def test_analytical_positive_negative_and_zero(self):
        for r in (0,.5,-.5):
            s=inputs(flow_delta_t_correlation=r);before=deepcopy(s);out=estimate(**s)
            self.assertEqual(s,before)
            self.assertAlmostEqual(out['combined_standard_uncertainty_kw'],400*math.sqrt(.02+.02*r))
            self.assertEqual(out['flow_delta_t_correlation'],r)
            self.assertNotIn('lower_heat_kw',out)

    def test_perfect_correlation_and_property_component(self):
        self.assertAlmostEqual(estimate(**inputs(flow_delta_t_correlation=1))['combined_standard_uncertainty_kw'],80)
        self.assertEqual(estimate(**inputs(flow_delta_t_correlation=-1,flow_m3h=40,u_flow_m3h=4))['combined_standard_uncertainty_kw'],0)
        self.assertAlmostEqual(estimate(**inputs(flow_delta_t_correlation=-1,u_density_kg_m3=50))['combined_standard_uncertainty_kw'],20)
        self.assertAlmostEqual(estimate(**inputs(flow_delta_t_correlation=-1,u_delta_t_k=.5))['combined_standard_uncertainty_kw'],20)

    def test_near_anticorrelation_and_zero_component(self):
        r=math.nextafter(-1,0)
        got=estimate(**inputs(flow_delta_t_correlation=r))['combined_standard_uncertainty_kw']
        self.assertGreater(got,0);self.assertAlmostEqual(got,40*math.sqrt(2*(1+r)))
        self.assertAlmostEqual(estimate(**inputs(flow_delta_t_correlation=-1,u_delta_t_k=0))['combined_standard_uncertainty_kw'],40)
        with self.assertRaises(ValueError):
            estimate(**inputs(flow_delta_t_correlation=r,u_flow_m3h=3.6e-319,u_delta_t_k=1e-319))

    def test_semantics_conflicts_and_invalid_correlation(self):
        for v in (True,None,'0',float('nan'),float('inf'),-1.000001,1.000001,10**400):
            with self.subTest(v=v),self.assertRaises(ValueError):estimate(**inputs(flow_delta_t_correlation=v))
        for changes in (dict(independent=True),dict(properties_independent=False),dict(properties_independent=1),dict(mode='interval'),dict(flow_delta_t_correlation=None,independent=True)):
            with self.subTest(changes=changes),self.assertRaises(ValueError):estimate(**inputs(**changes))

    def test_legacy_independent_unchanged(self):
        s=inputs();s.pop('flow_delta_t_correlation');s.pop('properties_independent');s['independent']=True
        legacy=estimate(**s);corr=estimate(**inputs())
        self.assertEqual(legacy['combined_standard_uncertainty_kw'],corr['combined_standard_uncertainty_kw'])
        self.assertNotIn('flow_delta_t_correlation',legacy)
        self.assertIn('asserted independent inputs',legacy['interpretation'])

    def test_range_failure_not_masked_by_cancellation(self):
        for changes in (dict(u_flow_m3h=1e308,u_delta_t_k=1e308),dict(u_flow_m3h=5e-324,flow_m3h=1e300)):
            with self.assertRaises(ValueError):estimate(**inputs(flow_delta_t_correlation=-1,**changes))

    def test_actual_cli_success_and_conflicts(self):
        cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'cooling_uncertainty.py')]
        for k,v in inputs().items():
            flag='--'+k.replace('_','-');cmd.append(flag)
            if v is not True:cmd.append(str(v))
        r=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),estimate(**inputs()))
        for more in (['--independent'],['--flow-delta-t-correlation','1.1'],['--mode','interval']):
            r=subprocess.run(cmd+more,capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')


if __name__=='__main__':unittest.main()
