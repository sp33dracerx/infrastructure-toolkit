import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from cooling import balance
from cooling_flow_uncertainty import estimate

BASE = dict(mode='interval', heat_kw=400, density_kg_m3=1000, cp_kj_kg_k=4,
            delta_t_k=10, u_heat_kw=40, u_density_kg_m3=100,
            u_cp_kj_kg_k=0.4, u_delta_t_k=1, properties_note='Synthetic fluid')


class FlowUncertaintyTests(unittest.TestCase):
    def test_inverse_and_all_interval_corners(self):
        result = estimate(**BASE)
        self.assertAlmostEqual(result['flow_m3h'], 36)
        self.assertAlmostEqual(result['lower_flow_m3h'], 360*3600/(1100*4.4*11))
        self.assertAlmostEqual(result['upper_flow_m3h'], 440*3600/(900*3.6*9))
        for h, r, c, t in itertools.product((360,440),(900,1100),(3.6,4.4),(9,11)):
            flow = balance(heat_kw=h,density_kg_m3=r,cp_kj_kg_k=c,
                           delta_t_k=t,properties_note='Synthetic')['flow_m3h']
            self.assertGreaterEqual(flow, result['lower_flow_m3h'])
            self.assertLessEqual(flow, result['upper_flow_m3h'])
        self.assertEqual(balance(flow_m3h=result['flow_m3h'],density_kg_m3=1000,
                               cp_kj_kg_k=4,delta_t_k=10,properties_note='Synthetic')['heat_kw'],400)

    def test_independent_standard_relative_rule(self):
        result = estimate(**dict(BASE, mode='standard', independent=True))
        self.assertAlmostEqual(result['combined_standard_uncertainty_m3h'], 7.2)
        self.assertNotIn('lower_flow_m3h', result)
        # One denominator component has a negative derivative but positive variance.
        result = estimate(**dict(BASE, mode='standard', independent=True,
                                 u_heat_kw=0,u_density_kg_m3=0,u_cp_kj_kg_k=0))
        self.assertAlmostEqual(result['combined_standard_uncertainty_m3h'],3.6)

    def test_zero_uncertainties_identity_and_immutability(self):
        data = dict(BASE, **{key:0 for key in BASE if key.startswith('u_')})
        before = data.copy()
        result = estimate(**data)
        self.assertEqual(result['lower_flow_m3h'], result['flow_m3h'])
        self.assertEqual(result['upper_flow_m3h'], result['flow_m3h'])
        self.assertEqual(data,before)
        result = estimate(**dict(data,mode='standard',independent=True))
        self.assertEqual(result['combined_standard_uncertainty_m3h'],0)

    def test_positive_domain_and_bad_numbers(self):
        for key in ('heat_kw','density_kg_m3','cp_kj_kg_k','delta_t_k'):
            for value in (0,-1,True,'1',float('nan'),float('inf')):
                with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                    estimate(**dict(BASE, **{key:value}))
            for width in (BASE[key],BASE[key]*2,-1,True,float('inf')):
                with self.subTest(key=key,width=width), self.assertRaises(ValueError):
                    estimate(**dict(BASE, **{'u_'+key:width}))

    def test_semantics_and_property_note_validation(self):
        for patch in ({'mode':'standard'}, {'independent':True}, {'independent':1},
                      {'mode':'unknown'}, {'properties_note':''}, {'properties_note':None}):
            with self.subTest(patch=patch), self.assertRaises(ValueError): estimate(**dict(BASE,**patch))

    def test_range_failure_is_explicit(self):
        for patch in ({'cp_kj_kg_k':1e308}, {'heat_kw':1e308,'density_kg_m3':1e-308},
                      {'mode':'standard','independent':True,'heat_kw':1e-300,'u_heat_kw':1e308},
                      {'mode':'standard','independent':True,'heat_kw':1e200,'u_heat_kw':5e-324,
                       'u_density_kg_m3':0,'u_cp_kj_kg_k':0,'u_delta_t_k':0}):
            with self.subTest(patch=patch), self.assertRaises(ValueError): estimate(**dict(BASE,**patch))

    def test_actual_cli_modes_and_failure(self):
        script = Path(__file__).resolve().parents[1]/'cooling_flow_uncertainty.py'
        cmd = [sys.executable,str(script)]
        for key,value in BASE.items(): cmd += ['--'+key.replace('_','-'),str(value)]
        for mode in ('interval','standard'):
            args=cmd.copy();args[args.index('interval')]=mode
            if mode=='standard': args+=['--independent']
            run=subprocess.run(args,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertAlmostEqual(json.loads(run.stdout)['flow_m3h'],36)
        run=subprocess.run(cmd+['--u-delta-t-k','10'],capture_output=True,text=True)
        self.assertEqual(run.returncode,2)
        self.assertEqual(run.stdout,'')
        self.assertNotIn('Traceback',run.stderr)


if __name__ == '__main__': unittest.main()
