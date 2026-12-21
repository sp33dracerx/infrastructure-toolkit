import copy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from generator_runtime import runtime


def scenario(**changes):
    return dict(dict(usable_fuel_l=4, fuel_l_per_hour=2, available_ac_kw=4,
                     critical_ac_kw=2, parasitic_ac_kw=1, target_hours=4), **changes)


class GeneratorAudit(unittest.TestCase):
    def test_independent_binary_exact_fuel_and_power_grid(self):
        count = 0
        for fuel, rate, rating, critical, parasitic, target in itertools.product(
                (0, 1, 4, 16), (.5, 2), (1, 4, 8), (1, 4), (0, 2), (.5, 2)):
            d = scenario(usable_fuel_l=fuel, fuel_l_per_hour=rate, available_ac_kw=rating,
                         critical_ac_kw=critical, parasitic_ac_kw=parasitic, target_hours=target)
            before = copy.deepcopy(d)
            r = runtime(d)
            feasible = critical + parasitic <= rating
            used = min(fuel, rate * target) if feasible else 0
            hours = used / rate
            self.assertEqual(r['within_power_limit'], feasible)
            self.assertEqual(r['used_fuel_l'], used)
            self.assertEqual(r['remaining_fuel_l'], fuel - used)
            self.assertEqual(r['served_hours'], hours)
            self.assertEqual(r['unserved_hours'], target - hours)
            self.assertEqual(r['served_critical_kwh'], critical * hours)
            self.assertEqual(r['served_parasitic_kwh'], parasitic * hours)
            self.assertEqual(r['fuel_only_hours'], fuel / rate)
            self.assertEqual(r['required_fuel_l_for_target'], rate * target)
            expected = 'power_limit' if not feasible else 'target_met' if used == rate*target else 'fuel_exhausted'
            self.assertEqual(r['status'], expected)
            self.assertEqual(d, before)
            count += 1
        self.assertEqual(count, 192)

    def test_split_horizon_conserves_fuel_and_served_energy(self):
        for fuel in (0, 2, 8, 32):
            whole = runtime(scenario(usable_fuel_l=fuel, target_hours=8))
            first = runtime(scenario(usable_fuel_l=fuel, target_hours=2))
            second = runtime(scenario(usable_fuel_l=first['remaining_fuel_l'], target_hours=6))
            for key in ('used_fuel_l', 'served_hours', 'unserved_hours', 'served_critical_kwh', 'served_parasitic_kwh'):
                self.assertEqual(whole[key], first[key] + second[key])
            self.assertEqual(whole['remaining_fuel_l'], second['remaining_fuel_l'])
            for key in ('fuel_rate_verified', 'ratings_verified', 'transfer_modeled', 'equipment_access'):
                self.assertFalse(whole[key])

    def test_fuel_and_electrical_scaling_are_independent(self):
        d = scenario(); base = runtime(d)
        fuel_scaled = runtime(scenario(usable_fuel_l=32, fuel_l_per_hour=16))
        for key in ('served_hours', 'unserved_hours', 'status', 'served_critical_kwh'):
            self.assertEqual(base[key], fuel_scaled[key])
        power_scaled = runtime(scenario(available_ac_kw=32, critical_ac_kw=16, parasitic_ac_kw=8))
        self.assertEqual(power_scaled['used_fuel_l'], base['used_fuel_l'])
        self.assertEqual(power_scaled['served_hours'], base['served_hours'])
        self.assertEqual(power_scaled['served_critical_kwh'], 8*base['served_critical_kwh'])

    def test_actual_cli_all_states_private_missing_path_and_immutable_input(self):
        script = Path(__file__).resolve().parents[1] / 'generator_runtime.py'
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'PRIVATE_PATH_MARKER.json'
            for d in (scenario(), scenario(target_hours=1), scenario(available_ac_kw=2)):
                raw = json.dumps(d).encode(); p.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(p)], capture_output=True, timeout=5)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(json.loads(r.stdout), runtime(d))
                self.assertEqual(p.read_bytes(), raw)
            p.unlink()
            r = subprocess.run([sys.executable, str(script), str(p)], capture_output=True, timeout=5)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, b'')
            self.assertEqual(r.stderr, b'error: invalid or unreadable generator scenario\n')
