"""Synthetic sampled-state ledger and CLI privacy acceptance."""
import copy
from itertools import permutations, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from curtailment import simulate


def plan(caps, critical=0, step=1, delay=0, margin=0):
    return dict(step_seconds=step, restart_seconds=delay, margin_w=margin,
                loads=[dict(id='a', power_w=2, priority=0)],
                profile=[dict(cap_w=x, critical_w=critical) for x in caps])


class CurtailmentAuditTests(unittest.TestCase):
    def test_elapsed_off_ledger_and_energy(self):
        for cap, critical, step, delay, margin in product(
                range(7), (0, 2, 6), (1, 2), range(4), range(3)):
            p = plan((cap, 0, cap, cap, cap), critical, step, delay, margin)
            before = copy.deepcopy(p); r = simulate(p)
            running, elapsed, watt_seconds = False, delay, 0
            for i, sample in enumerate(p['profile']):
                spare = sample['cap_w']-critical
                previous = running
                if running:
                    running = spare >= 2
                else:
                    running = elapsed >= delay and spare >= 2+margin
                if previous and not running:
                    elapsed = 0
                if not running:
                    elapsed += step
                expected = ['a'] if running else []
                row = r['steps'][i]
                with self.subTest(cap=cap, critical=critical, step=step, delay=delay, margin=margin, i=i):
                    self.assertEqual(row['on'], expected)
                    self.assertEqual(row['started'], ['a'] if running and not previous else [])
                    self.assertEqual(row['shed'], ['a'] if previous and not running else [])
                    self.assertEqual(row['critical_deficit_w'], max(0, critical-sample['cap_w']))
                    self.assertEqual(row['modeled_demand_w'], critical+(2 if running else 0))
                    self.assertEqual(row['time_seconds'], i*step)
                watt_seconds += 2*step if running else 0
            self.assertEqual(r['flexible_energy_wh'], watt_seconds/3600)
            self.assertEqual(r['critical_feasible'], all(x['cap_w'] >= critical for x in p['profile']))
            self.assertFalse(r['equipment_writes'])
            self.assertEqual(p, before)

    def test_priority_ties_do_not_follow_input_order(self):
        loads = [dict(id='z', power_w=2, priority=0), dict(id='a', power_w=2, priority=0),
                 dict(id='b', power_w=2, priority=1)]
        for order in permutations(loads):
            p = plan((4, 2, 4)); p['loads'] = list(order)
            self.assertEqual([x['on'] for x in simulate(p)['steps']], [['a', 'z'], ['a'], ['a', 'z']])

    def test_actual_cli_states_and_private_error_boundaries(self):
        script = Path(__file__).resolve().parents[1]/'curtailment.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'synthetic.json'
            for p, code in ((plan((4, 0, 4)), 0), (plan((1,), critical=2), 1)):
                raw = json.dumps(p).encode(); path.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(json.loads(r.stdout)['critical_feasible'], code == 0)
                self.assertEqual(r.stderr, '')
                self.assertEqual(path.read_bytes(), raw)
            for raw in (b'{"private-marker":0,"private-marker":1}', b'{}', b'\xff'):
                path.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, '')
                self.assertEqual(r.stderr, 'error: invalid or unreadable curtailment plan\n')
                self.assertEqual(path.read_bytes(), raw)
            r = subprocess.run([sys.executable, str(script), str(path.parent/'private-missing.json')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, '')
            self.assertEqual(r.stderr, 'error: invalid or unreadable curtailment plan\n')


if __name__ == '__main__':
    unittest.main()
