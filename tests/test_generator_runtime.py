import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from generator_runtime import runtime


def example(**changes):
    return dict(dict(usable_fuel_l=60, fuel_l_per_hour=10, available_ac_kw=20,
                     critical_ac_kw=15, parasitic_ac_kw=5, target_hours=8), **changes)


class GeneratorTests(unittest.TestCase):
    def test_fuel_exhaustion_and_balances(self):
        d = example()
        before = copy.deepcopy(d)
        r = runtime(d)
        self.assertEqual(r['status'], 'fuel_exhausted')
        self.assertEqual(r['served_hours'], 6)
        self.assertEqual(r['unserved_hours'], 2)
        self.assertEqual(r['used_fuel_l'], 60)
        self.assertEqual(r['remaining_fuel_l'], 0)
        self.assertEqual(r['required_fuel_l_for_target'], 80)
        self.assertEqual(r['served_critical_kwh'], 90)
        self.assertEqual(r['served_parasitic_kwh'], 30)
        self.assertEqual(d, before)

    def test_target_boundary_and_leftover(self):
        for target, leftover in ((4, 20), (6, 0)):
            r = runtime(example(target_hours=target))
            self.assertEqual(r['status'], 'target_met')
            self.assertEqual(r['served_hours'], target)
            self.assertEqual(r['remaining_fuel_l'], leftover)
        r = runtime(example(parasitic_ac_kw=0, available_ac_kw=15))
        self.assertTrue(r['within_power_limit'])
        self.assertEqual(r['fuel_only_hours'], 6)

    def test_power_infeasibility_preserves_fuel(self):
        for fuel in (0, 60, 1000):
            r = runtime(example(usable_fuel_l=fuel, available_ac_kw=19))
            self.assertEqual(r['status'], 'power_limit')
            self.assertEqual(r['served_hours'], 0)
            self.assertEqual(r['used_fuel_l'], 0)
            self.assertEqual(r['remaining_fuel_l'], fuel)
            self.assertEqual(r['served_critical_kwh'], 0)

    def test_no_fuel_and_rate_scaling(self):
        r = runtime(example(usable_fuel_l=0))
        self.assertEqual(r['status'], 'fuel_exhausted')
        self.assertEqual(r['served_hours'], 0)
        self.assertEqual(runtime(example(fuel_l_per_hour=20))['served_hours'], 3)
        self.assertFalse(r['fuel_rate_verified'])
        self.assertFalse(r['equipment_access'])

    def test_invalid_schema_types_ranges_and_numerics(self):
        for bad in (None, [], {}, dict(example(), extra=1)):
            with self.assertRaises(ValueError):
                runtime(bad)
        for key in example():
            for value in (True, '1', None, -1, float('nan'), float('inf')):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    runtime(example(**{key: value}))
        for key in ('fuel_l_per_hour', 'critical_ac_kw', 'available_ac_kw', 'target_hours'):
            with self.assertRaises(ValueError):
                runtime(example(**{key: 0}))
        for d in (example(critical_ac_kw=1e308, parasitic_ac_kw=1e308),
                  example(usable_fuel_l=1e308, fuel_l_per_hour=1e-308),
                  example(fuel_l_per_hour=1e308, target_hours=1e308),
                  example(fuel_l_per_hour=1e-308, target_hours=1e-308)):
            with self.assertRaises(ValueError):
                runtime(d)

    def test_actual_cli_and_private_error_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'scenario.json'
            command = [sys.executable, str(Path(__file__).resolve().parents[1]/'generator_runtime.py'), str(p)]
            for d, status in ((example(), 'fuel_exhausted'),
                              (example(available_ac_kw=19), 'power_limit'),
                              (example(target_hours=4), 'target_met')):
                p.write_text(json.dumps(d))
                before = p.read_bytes()
                r = subprocess.run(command, capture_output=True, text=True, timeout=10)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(json.loads(r.stdout)['status'], status)
                self.assertEqual(before, p.read_bytes())
            for raw in (b'private-invalid', b'\xff', b'{"secret":1,"secret":2}', b' '*4194305):
                p.write_bytes(raw)
                r = subprocess.run(command, capture_output=True, text=True, timeout=10)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, '')
                self.assertEqual(r.stderr, 'error: invalid or unreadable generator scenario'+chr(10))
