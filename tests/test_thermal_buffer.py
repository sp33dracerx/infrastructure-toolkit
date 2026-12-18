import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from thermal_buffer import calculate


def fixture(**changes):
    return dict(dict(volume_m3=1,density_kg_m3=1000,cp_kj_kg_k=4,delta_t_k=10,
                     usable_fraction=.9,thermal_duty_kw=10,properties_note='Synthetic constant properties'),**changes)


class ThermalBufferTests(unittest.TestCase):
    def test_analytic_units_and_immutable(self):
        d=fixture();before=copy.deepcopy(d);r=calculate(d)
        self.assertEqual(r['mass_kg'],1000);self.assertEqual(r['gross_energy_kj'],40000)
        self.assertEqual(r['usable_energy_kwh'],10);self.assertEqual(r['runtime_seconds'],3600)
        self.assertEqual(d,before);self.assertFalse(r['properties_verified']);self.assertFalse(r['equipment_access'])

    def test_scaling_and_duty(self):
        a=calculate(fixture());b=calculate(fixture(volume_m3=2));c=calculate(fixture(thermal_duty_kw=20))
        self.assertEqual(b['runtime_seconds'],2*a['runtime_seconds'])
        self.assertEqual(c['runtime_seconds'],a['runtime_seconds']/2)
        self.assertEqual(c['usable_energy_kwh'],a['usable_energy_kwh'])

    def test_zero_storage_and_fraction_bounds(self):
        for kwargs in ({'volume_m3':0},{'usable_fraction':0}):
            r=calculate(fixture(**kwargs));self.assertEqual(r['usable_energy_kwh'],0);self.assertEqual(r['runtime_seconds'],0)
        self.assertAlmostEqual(calculate(fixture(usable_fraction=1))['runtime_seconds'],4000)
        with self.assertRaises(ValueError):calculate(fixture(usable_fraction=1.01))

    def test_bad_schema_and_numbers(self):
        for d in (None,[],{},dict(fixture(),extra=1)):
            with self.assertRaises(ValueError):calculate(d)
        for field in ('volume_m3','density_kg_m3','cp_kj_kg_k','delta_t_k','usable_fraction','thermal_duty_kw'):
            for value in (True,'1',None,-1,float('nan'),float('inf')):
                with self.subTest(field=field,value=value),self.assertRaises(ValueError):calculate(fixture(**{field:value}))
        for field in ('density_kg_m3','cp_kj_kg_k','delta_t_k','thermal_duty_kw'):
            with self.assertRaises(ValueError):calculate(fixture(**{field:0}))
        for note in ('',' '*3,None,'x'*2001):
            with self.assertRaises(ValueError):calculate(fixture(properties_note=note))

    def test_numerical_range(self):
        for changes in ({'volume_m3':1e308},{'volume_m3':1e-320,'density_kg_m3':1e-320},
                        {'thermal_duty_kw':5e-324},{'usable_fraction':5e-324,'volume_m3':1e-10}):
            with self.assertRaises(ValueError):calculate(fixture(**changes))

    def test_actual_cli_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'input.json';cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'thermal_buffer.py'),str(p)]
            raw=json.dumps(fixture()).encode();p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['runtime_seconds'],3600)
            self.assertEqual(p.read_bytes(),raw)
            for raw in (b'private-invalid',b'\xff',b'{"x":1,"x":2}',b' '*4194305,b'{}'):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
                self.assertEqual(r.stderr,'error: invalid or unreadable thermal buffer\n')


if __name__=='__main__':
    unittest.main()
