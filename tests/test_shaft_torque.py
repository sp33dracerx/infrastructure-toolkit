from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from shaft_torque import calculate


class ShaftTorqueTests(unittest.TestCase):
    def test_analytical_si_balance(self):
        r=calculate(dict(shaft_kw=5*math.pi,rpm=1500))
        self.assertAlmostEqual(r['torque_nm'],100)
        self.assertAlmostEqual(r['angular_speed_rad_s'],50*math.pi)
        self.assertAlmostEqual(r['torque_nm']*r['angular_speed_rad_s']/1000,r['shaft_kw'])
        self.assertFalse(r['electrical_input_inferred']);self.assertFalse(r['starting_torque_calculated'])

    def test_power_and_inverse_speed_scaling(self):
        base=calculate(dict(shaft_kw=15,rpm=1500))['torque_nm']
        self.assertAlmostEqual(base,95.4929658551372)
        self.assertAlmostEqual(calculate(dict(shaft_kw=30,rpm=1500))['torque_nm'],2*base)
        self.assertAlmostEqual(calculate(dict(shaft_kw=15,rpm=3000))['torque_nm'],base/2)

    def test_zero_power_and_input_immutable(self):
        s=dict(shaft_kw=0,rpm=1500);old=deepcopy(s);r=calculate(s)
        self.assertEqual(s,old);self.assertEqual(r['torque_nm'],0)
        self.assertNotIn('efficiency',r);self.assertFalse(r['measurement_verified'])

    def test_strict_schema_and_inputs(self):
        for key in ('shaft_kw','rpm'):
            for value in (-1,True,None,'15',float('nan'),float('inf'),10**400):
                s=dict(shaft_kw=15,rpm=1500);s[key]=value
                with self.subTest(key=key,value=value),self.assertRaises(ValueError):calculate(s)
        for s in (None,[],{},dict(shaft_kw=15,rpm=0),dict(electrical_kw=15,rpm=1500),dict(shaft_kw=15,rpm=1500,efficiency=.9)):
            with self.assertRaises(ValueError):calculate(s)

    def test_numerical_range(self):
        self.assertAlmostEqual(calculate(dict(shaft_kw=1e308,rpm=1e308))['torque_nm'],60000/math.tau)
        for s in (dict(shaft_kw=1e308,rpm=1e-308),dict(shaft_kw=1e-308,rpm=1e308),dict(shaft_kw=0,rpm=5e-324)):
            with self.assertRaises(ValueError):calculate(s)

    def test_actual_cli_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'torque.json';s=dict(shaft_kw=15,rpm=1500);raw=json.dumps(s);p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'shaft_torque.py'),str(p)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),calculate(s));self.assertEqual(p.read_text(),raw)
            for raw in (b'\xff',b'{"private":1,"private":2}',b'{}',b'['*1500+b']'*1500,b' '*(4194305)):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable shaft torque document\n'))
            p.unlink();r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable shaft torque document\n'))


if __name__=='__main__':unittest.main()
