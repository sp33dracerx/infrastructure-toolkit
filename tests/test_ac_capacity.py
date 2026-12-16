import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from ac_capacity import budget


def example():
    return dict(phases=1, voltage_reference="across_load", voltage_v=240,
                real_power_kw=24, power_factor=.8, usable_current_a=150)


class CapacityTests(unittest.TestCase):
    def test_single_phase_analytical(self):
        r = budget(example())
        self.assertAlmostEqual(r['line_current_a'], 125)
        self.assertAlmostEqual(r['apparent_power_kva'], 30)
        self.assertAlmostEqual(r['usable_real_power_kw_at_input_pf'], 28.8)
        self.assertAlmostEqual(r['current_headroom_a'], 25)
        self.assertAlmostEqual(r['utilization_fraction'], 5/6)
        self.assertTrue(r['within_supplied_rating'])

    def test_balanced_three_phase_analytical(self):
        r = budget({**example(), 'phases': 3, 'voltage_reference': 'line_to_line', 'voltage_v': 480, 'real_power_kw': 66.51075101064488, 'usable_current_a': 100})
        self.assertAlmostEqual(r['line_current_a'], 100)
        self.assertAlmostEqual(r['usable_real_power_kw_at_input_pf'], 66.51075101064488)

    def test_power_factor_and_explicit_rating(self):
        unity = budget({**example(), 'power_factor': 1})
        low = budget({**example(), 'power_factor': .5})
        self.assertEqual(low['line_current_a'], 2*unity['line_current_a'])
        self.assertFalse(low['within_supplied_rating'])
        self.assertLess(low['current_headroom_a'], 0)
        edge = budget({**example(), 'power_factor': 1, 'usable_current_a': 100})
        self.assertTrue(edge['within_supplied_rating'])
        self.assertEqual(edge['current_headroom_a'], 0)

    def test_zero_and_immutable_and_claims(self):
        value = {**example(), 'real_power_kw': 0}
        old = copy.deepcopy(value)
        r = budget(value)
        self.assertEqual(value, old)
        self.assertEqual(r['line_current_a'], 0)
        for key in ('rating_verified', 'code_compliance_verified', 'equipment_access'):
            self.assertFalse(r[key])

    def test_schema_and_voltage_reference(self):
        for bad in (None, [], {}, {**example(), 'extra': 1}, {**example(), 'phases': True}, {**example(), 'phases': 3.0}, {**example(), 'phases': 2}, {**example(), 'voltage_reference': 'line_to_neutral'}, {**example(), 'phases': 3}):
            with self.subTest(bad=bad), self.assertRaises(ValueError): budget(bad)

    def test_invalid_numeric_values(self):
        for key in ('voltage_v', 'real_power_kw', 'power_factor', 'usable_current_a'):
            for value in (True, '1', None, -1, float('nan'), float('inf'), 10**400):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError): budget({**example(), key:value})
        for key in ('voltage_v', 'power_factor', 'usable_current_a'):
            with self.assertRaises(ValueError): budget({**example(), key:0})
        with self.assertRaises(ValueError): budget({**example(), 'power_factor':1.01})

    def test_numerical_range(self):
        for patch in ({'real_power_kw':1e308,'power_factor':1e-308}, {'voltage_v':1e308,'usable_current_a':1e308}, {'real_power_kw':5e-324,'voltage_v':1e308}, {'voltage_v':5e-324}):
            with self.subTest(patch=patch), self.assertRaises(ValueError): budget({**example(), **patch})

    def test_actual_cli(self):
        script = Path(__file__).resolve().parents[1] / 'ac_capacity.py'
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'input.json'
            for content, code in ((json.dumps(example()), 0), ('{"phases":1,"phases":3}', 2), ('[]', 2), ('{', 2), ('x'*(4*1024*1024+1), 2)):
                path.write_text(content)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, code, r.stderr)
                if code == 0: self.assertEqual(json.loads(r.stdout)['line_current_a'], 125)
                else: self.assertEqual(r.stdout, '')
