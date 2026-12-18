from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from npsh_available import calculate


def sample(**changes):
    s=dict(surface_pressure_pa_abs=101000,vapor_pressure_pa_abs=1000,density_kg_m3=1000,gravity_m_s2=10,surface_elevation_m=2,suction_loss_m=1)
    s.update(changes);return s


class NpshTests(unittest.TestCase):
    def test_analytical_head_and_audit(self):
        s=sample();before=deepcopy(s);r=calculate(s)
        self.assertEqual(r['pressure_head_margin_m'],10)
        self.assertEqual(r['npsha_m'],11)
        self.assertEqual(s,before)
        self.assertFalse(r['npsh_required_known']);self.assertFalse(r['pump_suitability_verified'])

    def test_elevation_loss_and_pressure_effects(self):
        self.assertEqual(calculate(sample(surface_elevation_m=-2))['npsha_m'],7)
        self.assertEqual(calculate(sample(suction_loss_m=3))['npsha_m'],9)
        self.assertEqual(calculate(sample(surface_pressure_pa_abs=111000))['npsha_m'],12)
        self.assertEqual(calculate(sample(vapor_pressure_pa_abs=11000))['npsha_m'],10)
        self.assertEqual(calculate(sample(density_kg_m3=2000))['npsha_m'],6)
        self.assertEqual(calculate(sample(gravity_m_s2=20))['npsha_m'],6)

    def test_zero_and_negative_preserved(self):
        self.assertEqual(calculate(sample(surface_elevation_m=-9))['npsha_m'],0)
        r=calculate(sample(surface_elevation_m=-20))
        self.assertEqual(r['npsha_m'],-11);self.assertNotIn('safe',r)
        self.assertEqual(calculate(sample(vapor_pressure_pa_abs=111000))['npsha_m'],0)
        self.assertEqual(calculate(sample(vapor_pressure_pa_abs=121000))['npsha_m'],-1)

    def test_exact_schema_absolute_units_and_validation(self):
        for key in sample():
            for value in (True,None,'1',float('nan'),float('inf'),10**400):
                with self.subTest(key=key,value=value),self.assertRaises(ValueError):calculate(sample(**{key:value}))
        for key in ('surface_pressure_pa_abs','density_kg_m3','gravity_m_s2'):
            for value in (0,-1):
                with self.assertRaises(ValueError):calculate(sample(**{key:value}))
        for key in ('vapor_pressure_pa_abs','suction_loss_m'):
            with self.assertRaises(ValueError):calculate(sample(**{key:-1}))
        for s in (None,[],{},sample(surface_pressure_pa_gauge=100000)):
            with self.assertRaises(ValueError):calculate(s)
        s=sample();s['surface_pressure_pa_gauge']=s.pop('surface_pressure_pa_abs')
        with self.assertRaises(ValueError):calculate(s)

    def test_zero_vapor_loss_and_numerical_range(self):
        self.assertEqual(calculate(sample(vapor_pressure_pa_abs=0,suction_loss_m=0))['npsha_m'],12.1)
        for s in (sample(density_kg_m3=1e-308,gravity_m_s2=1e-308),sample(surface_elevation_m=-1e308,suction_loss_m=1e308),sample(density_kg_m3=1e308,gravity_m_s2=1e308)):
            with self.assertRaises(ValueError):calculate(s)

    def test_actual_cli_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'npsh.json';raw=json.dumps(sample());p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'npsh_available.py'),str(p)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),calculate(sample()));self.assertEqual(p.read_text(),raw)
            for raw in (b'\xff',b'{"private":1,"private":2}',b'{}',b'['*1500+b']'*1500,b' '*(4194305)):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable NPSH document\n'))
            p.unlink();r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable NPSH document\n'))


if __name__=='__main__':unittest.main()
