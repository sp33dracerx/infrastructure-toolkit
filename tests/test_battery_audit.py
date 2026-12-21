import copy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from battery_runtime import runtime


def scenario(**changes):
    return dict(dict(usable_dc_kwh=8, discharge_efficiency=.5, inverter_ac_kw=4,
                     critical_ac_kw=2, parasitic_ac_kw=1, target_hours=2), **changes)


class BatteryAudit(unittest.TestCase):
    def test_independent_consumed_dc_ledger(self):
        count = 0
        for energy, eta, rating, critical, parasitic, target in itertools.product(
                (0, 2, 8, 32), (.5, 1), (1, 4, 8), (1, 2), (0, 2), (.5, 2)):
            d = scenario(usable_dc_kwh=energy, discharge_efficiency=eta, inverter_ac_kw=rating,
                         critical_ac_kw=critical, parasitic_ac_kw=parasitic, target_hours=target)
            before = copy.deepcopy(d); r = runtime(d)
            load = critical + parasitic; feasible = load <= rating
            used = min(energy, load*target/eta) if feasible else 0
            hours = used*eta/load
            self.assertEqual(r['within_inverter_limit'], feasible)
            for key, value in dict(used_dc_kwh=used, remaining_dc_kwh=energy-used,
                    served_hours=hours, unserved_hours=target-hours,
                    served_critical_kwh=critical*hours, served_parasitic_kwh=parasitic*hours,
                    available_ac_kwh=energy*eta, required_dc_kwh_for_target=load*target/eta).items():
                self.assertAlmostEqual(r[key], value)
            expected = 'inverter_limit' if not feasible else 'target_met' if used == load*target/eta else 'energy_exhausted'
            self.assertEqual(r['status'], expected); self.assertEqual(d, before); count += 1
        self.assertEqual(count, 192)

    def test_split_horizon_and_one_way_conversion(self):
        for energy in (0, 3, 12, 48):
            whole = runtime(scenario(usable_dc_kwh=energy, target_hours=8))
            a = runtime(scenario(usable_dc_kwh=energy, target_hours=2))
            b = runtime(scenario(usable_dc_kwh=a['remaining_dc_kwh'], target_hours=6))
            for key in ('used_dc_kwh', 'served_hours', 'unserved_hours', 'served_critical_kwh', 'served_parasitic_kwh'):
                self.assertEqual(whole[key], a[key]+b[key])
            self.assertEqual(whole['remaining_dc_kwh'], b['remaining_dc_kwh'])
            self.assertEqual(whole['used_dc_kwh']*.5, whole['served_critical_kwh']+whole['served_parasitic_kwh'])
            for key in ('ratings_verified', 'equipment_access', 'transfer_modeled'):
                self.assertFalse(whole[key])

    def test_actual_cli_states_and_private_rejection(self):
        script = Path(__file__).resolve().parents[1]/'battery_runtime.py'
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/'PRIVATE_PATH_MARKER.json'
            docs = [scenario(), scenario(target_hours=.5), scenario(inverter_ac_kw=2)]
            cases = [(json.dumps(d).encode(), 0) for d in docs]
            cases += [(b'{"PRIVATE_FIELD_MARKER":0,"PRIVATE_FIELD_MARKER":1}', 2), (b'"PRIVATE_DOCUMENT_MARKER"x', 2)]
            for raw, code in cases:
                p.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(p)], capture_output=True, timeout=5)
                self.assertEqual(r.returncode, code); self.assertEqual(p.read_bytes(), raw)
                if code:
                    self.assertEqual(r.stdout, b'')
                    self.assertEqual(r.stderr, b'error: invalid or unreadable battery scenario\n')
                else: self.assertEqual(json.loads(r.stdout), runtime(json.loads(raw)))
            p.unlink()
            r = subprocess.run([sys.executable, str(script), str(p)], capture_output=True, timeout=5)
            self.assertEqual(r.returncode, 2); self.assertEqual(r.stdout, b'')
            self.assertEqual(r.stderr, b'error: invalid or unreadable battery scenario\n')
