import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from battery_runtime import runtime


def example():
    return dict(usable_dc_kwh=20, discharge_efficiency=.9, inverter_ac_kw=5,
                critical_ac_kw=4, parasitic_ac_kw=1, target_hours=4)


class BatteryTests(unittest.TestCase):
    def test_analytical_energy_exhaustion(self):
        r = runtime(example())
        self.assertEqual(r['status'], 'energy_exhausted')
        self.assertAlmostEqual(r['served_hours'], 3.6)
        self.assertAlmostEqual(r['served_critical_kwh'], 14.4)
        self.assertAlmostEqual(r['served_parasitic_kwh'], 3.6)
        self.assertEqual(r['used_dc_kwh'], 20)
        self.assertEqual(r['remaining_dc_kwh'], 0)
        self.assertAlmostEqual(r['required_dc_kwh_for_target'], 20/.9)
        self.assertAlmostEqual((r['served_critical_kwh']+r['served_parasitic_kwh'])/.9, r['used_dc_kwh'])

    def test_target_boundary_and_leftover(self):
        for hours, remaining in ((2, 8.88888888888889), (3.6, 0)):
            r = runtime({**example(), 'target_hours':hours})
            self.assertEqual(r['status'], 'target_met')
            self.assertAlmostEqual(r['remaining_dc_kwh'], remaining)
            self.assertEqual(r['unserved_hours'], 0)

    def test_power_limit_never_claims_partial_service(self):
        r = runtime({**example(), 'usable_dc_kwh':1000, 'inverter_ac_kw':4.99})
        self.assertEqual(r['status'], 'inverter_limit')
        self.assertFalse(r['within_inverter_limit'])
        self.assertEqual(r['served_hours'], 0)
        self.assertEqual(r['served_critical_kwh'], 0)
        self.assertEqual(r['served_parasitic_kwh'], 0)
        self.assertEqual(r['remaining_dc_kwh'], 1000)
        self.assertEqual(r['unserved_hours'], 4)
        self.assertGreater(r['energy_only_hours'], 4)

    def test_efficiency_parasitics_and_empty_energy(self):
        base = {**example(), 'discharge_efficiency':1, 'parasitic_ac_kw':0, 'target_hours':10}
        self.assertEqual(runtime(base)['served_hours'], 5)
        self.assertEqual(runtime({**base,'discharge_efficiency':.5})['served_hours'], 2.5)
        r = runtime({**base,'usable_dc_kwh':0})
        self.assertEqual(r['status'], 'energy_exhausted')
        self.assertEqual(r['served_hours'], 0)

    def test_input_immutability_and_claims(self):
        value = example()
        old = copy.deepcopy(value)
        r = runtime(value)
        self.assertEqual(value, old)
        for key in ('ratings_verified','equipment_access','transfer_modeled'):
            self.assertFalse(r[key])

    def test_invalid_schema_and_numbers(self):
        for bad in (None, [], {}, {**example(),'unknown':1}):
            with self.assertRaises(ValueError): runtime(bad)
        for key in example():
            for val in (True, '1', None, -1, float('nan'), float('inf'), 10**400):
                with self.subTest(key=key,val=val), self.assertRaises(ValueError): runtime({**example(),key:val})
        for key in ('discharge_efficiency','inverter_ac_kw','critical_ac_kw','target_hours'):
            with self.assertRaises(ValueError): runtime({**example(),key:0})
        with self.assertRaises(ValueError): runtime({**example(),'discharge_efficiency':1.01})

    def test_numerical_range(self):
        for patch in ({'critical_ac_kw':1e308,'parasitic_ac_kw':1e308}, {'target_hours':1e308}, {'discharge_efficiency':5e-324}, {'usable_dc_kwh':5e-324,'discharge_efficiency':.1}):
            with self.subTest(patch=patch), self.assertRaises(ValueError): runtime({**example(),**patch})

    def test_actual_cli(self):
        script = Path(__file__).resolve().parents[1]/'battery_runtime.py'
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'input.json'
            for content,code in ((json.dumps(example()),0), ('{"x":1,"x":2}',2), ('[]',2), ('{',2), ('x'*(4*1024*1024+1),2)):
                path.write_text(content)
                r = subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True)
                self.assertEqual(r.returncode,code,r.stderr)
                if code == 0: self.assertEqual(json.loads(r.stdout)['status'],'energy_exhausted')
                else: self.assertEqual(r.stdout,'')
