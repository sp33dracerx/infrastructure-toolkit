"""Synthetic per-litre reference and sequence acceptance; no actuation."""
import copy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from water_balance import simulate


def litre_reference(capacity, initial, pump, row):
    stored, spilled, served = initial, 0, 0
    for _ in range(row['inflow_l']):
        if stored < capacity:
            stored += 1
        else:
            spilled += 1
    if row.get('pump_available', True):
        for _ in range(row['seconds']):
            for _ in range(pump):
                if stored and served < row['demand_l']:
                    stored -= 1
                    served += 1
    return stored, spilled, served, row['demand_l']-served


class WaterAuditTests(unittest.TestCase):
    def test_independent_per_litre_grid(self):
        for capacity, full, pump, seconds, inflow, demand, running in product(
                (0, 3, 7), (False, True), (0, 1, 4), (1, 3),
                (0, 2, 10), (0, 3, 12), (False, True)):
            initial = capacity if full else 0
            row = dict(seconds=seconds, inflow_l=inflow, demand_l=demand,
                       pump_available=running)
            d = dict(capacity_l=capacity, initial_l=initial, pump_l_s=pump, intervals=[row])
            with self.subTest(d=d):
                expected = litre_reference(capacity, initial, pump, row)
                before = copy.deepcopy(d)
                r = simulate(d); out = r['intervals'][0]
                self.assertEqual((r['final_l'], out['overflow_l'], out['served_l'], out['unmet_l']), expected)
                self.assertEqual(out['pump_limit_l'], pump*seconds if running else 0)
                self.assertEqual(r['totals'], dict(inflow_l=inflow, demand_l=demand,
                                                  served_l=expected[2], unmet_l=expected[3], overflow_l=expected[1]))
                self.assertEqual(r['all_demand_served'], expected[3] == 0)
                self.assertEqual(r['policy'], 'fill_spill_then_withdraw')
                self.assertEqual(d, before)
                for flag in ('equipment_access', 'actuation', 'physical_validation'):
                    self.assertFalse(r[flag])

    def test_sequence_recovery_and_interval_boundary_continuation(self):
        rows = [dict(seconds=2, inflow_l=12, demand_l=4, pump_available=False),
                dict(seconds=1, inflow_l=0, demand_l=10),
                dict(seconds=3, inflow_l=8, demand_l=12),
                dict(seconds=2, inflow_l=0, demand_l=3)]
        d = dict(capacity_l=7, initial_l=5, pump_l_s=2, intervals=rows)
        r = simulate(d); stored = 5
        for i, row in enumerate(rows):
            final, spill, served, unmet = litre_reference(7, stored, 2, row)
            out = r['intervals'][i]
            self.assertEqual((out['initial_l'], out['final_l'], out['overflow_l'], out['served_l'], out['unmet_l']),
                             (stored, final, spill, served, unmet))
            stored = final
        self.assertEqual(r['final_l'], 0)
        for split in (1, 2, 3):
            left = simulate(dict(d, intervals=rows[:split]))
            right = simulate(dict(d, initial_l=left['final_l'], intervals=rows[split:]))
            self.assertEqual(right['final_l'], r['final_l'])
            for key in r['totals']:
                self.assertEqual(left['totals'][key]+right['totals'][key], r['totals'][key])

    def test_cli_shortfall_success_and_private_error_boundaries(self):
        d = dict(capacity_l=3, initial_l=3, pump_l_s=2,
                 intervals=[dict(seconds=1, inflow_l=3, demand_l=6)])
        script = Path(__file__).resolve().parents[1]/'water_balance.py'
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'synthetic.json'
            for raw, code in ((json.dumps(d).encode(), 0), (b'{}', 2),
                              (b'{"private-marker":0,"private-marker":1}', 2)):
                p.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(p)], capture_output=True, text=True)
                self.assertEqual(r.returncode, code)
                self.assertEqual(p.read_bytes(), raw)
                if code == 0:
                    out = json.loads(r.stdout)
                    self.assertFalse(out['all_demand_served'])
                    self.assertEqual(out['totals']['unmet_l'], 4)
                    self.assertEqual(out['totals']['overflow_l'], 3)
                    self.assertEqual(r.stderr, '')
                else:
                    self.assertEqual(r.stdout, '')
                    self.assertEqual(r.stderr, 'error: invalid or unreadable water balance document\n')
            r = subprocess.run([sys.executable, str(script), str(p.parent/'private-missing.json')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, '')
            self.assertEqual(r.stderr, 'error: invalid or unreadable water balance document\n')


if __name__ == '__main__':
    unittest.main()
