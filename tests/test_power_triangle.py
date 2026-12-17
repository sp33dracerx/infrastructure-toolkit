import copy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from power_triangle import calculate


def sample(**changes):
    return dict(dict(real_kw=80,displacement_pf=0.8,reactive_direction='lagging',sinusoidal=True),**changes)


class PowerTriangleTests(unittest.TestCase):
    def test_analytic_triangle_and_immutability(self):
        d=sample();before=copy.deepcopy(d);r=calculate(d)
        self.assertAlmostEqual(r['apparent_kva'],100);self.assertAlmostEqual(r['reactive_kvar'],60)
        self.assertAlmostEqual(math.hypot(r['real_kw'],r['reactive_kvar']),r['apparent_kva'])
        self.assertAlmostEqual(r['phase_angle_deg_assumed'],math.degrees(math.acos(0.8)))
        self.assertEqual(d,before);self.assertFalse(r['measurement_verified']);self.assertFalse(r['equipment_access'])

    def test_leading_sign_and_unity(self):
        r=calculate(sample(reactive_direction='leading'))
        self.assertAlmostEqual(r['reactive_kvar'],-60);self.assertLess(r['phase_angle_deg_assumed'],0)
        for direction in ('leading','lagging'):
            r=calculate(sample(displacement_pf=1,reactive_direction=direction))
            self.assertEqual((r['reactive_kvar'],r['phase_angle_deg_assumed']),(0,0))
            self.assertEqual(r['apparent_kva'],80)

    def test_zero_load_does_not_identify_power_factor(self):
        r=calculate(sample(real_kw=0))
        self.assertEqual((r['apparent_kva'],r['reactive_kvar']),(0,0))
        self.assertTrue(r['zero_load']);self.assertFalse(r['power_factor_inferred'])
        self.assertEqual(r['phase_angle_deg_assumed'],None)

    def test_scaling_near_unity_and_extreme_finite(self):
        a=calculate(sample());b=calculate(sample(real_kw=160))
        self.assertAlmostEqual(b['reactive_kvar'],2*a['reactive_kvar'])
        r=calculate(sample(displacement_pf=math.nextafter(1,0)))
        self.assertGreater(r['reactive_kvar'],0);self.assertTrue(math.isfinite(r['reactive_kvar']))
        r=calculate(sample(real_kw=1e300,displacement_pf=0.5))
        self.assertTrue(math.isfinite(r['apparent_kva']))
        for d in (sample(real_kw=1e308,displacement_pf=0.1),sample(real_kw=5e-324,displacement_pf=math.nextafter(1,0))):
            with self.assertRaises(ValueError):calculate(d)

    def test_schema_domain_and_assumption_rejections(self):
        for bad in (None,[],{},dict(sample(),extra=True)):
            with self.assertRaises(ValueError):calculate(bad)
        for key,values in {'real_kw':[-1,True,None,'80',float('nan'),float('inf'),10**1000],
                           'displacement_pf':[0,-1,1.01,True,None,'0.8',float('nan'),float('inf')],
                           'sinusoidal':[False,1,None,'true'],
                           'reactive_direction':['inductive',[],None,True]}.items():
            for v in values:
                with self.subTest(key=key,v=v),self.assertRaises(ValueError):calculate(sample(**{key:v}))

    def test_actual_cli_and_private_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'power.json';cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'power_triangle.py'),str(p)]
            raw=json.dumps(sample()).encode();p.write_bytes(raw)
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertAlmostEqual(json.loads(r.stdout)['reactive_kvar'],60)
            self.assertEqual(raw,p.read_bytes())
            for raw in (b'private-invalid',b'\xff',b'{"secret":1,"secret":2}',b' '*4194305,json.dumps(sample(sinusoidal=False)).encode()):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
                self.assertEqual(r.stderr,'error: invalid or unreadable power triangle\n')
