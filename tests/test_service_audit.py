"""Synthetic history invariants and maintenance CLI runtime privacy."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import maintenance_due
import work_orders


class ServiceAuditTests(unittest.TestCase):
    def test_rework_duration_accounting_and_horizon(self):
        states = ['open', 'assigned', 'in_progress', 'resolved', 'in_progress', 'resolved', 'closed']
        events = [dict(state=s, at='2026-01-01T00:00:'+str(i*10).zfill(2)+'Z',
                       evidence='record' if s == 'closed' else None) for i, s in enumerate(states)]
        events[-1]['at'] = '2026-01-01T00:01:00Z'
        plan = dict(as_of='2026-01-01T00:01:40Z', orders=[dict(id='synthetic', events=events)])
        before = copy.deepcopy(plan)
        result = work_orders.evaluate(plan)
        self.assertEqual(result['orders'][0]['state_seconds'],
                         dict(open=10, assigned=10, in_progress=20, resolved=20, closed=40))
        self.assertEqual(sum(result['counts'].values()), 1)
        self.assertTrue(result['all_closed'])
        self.assertEqual(plan, before)
        for horizon in ['2026-01-01T00:00:59Z', '2026-01-01T00:00:00Z']:
            with self.assertRaises(ValueError):
                work_orders.evaluate(dict(plan, as_of=horizon))

    def test_maintenance_missing_evidence_does_not_invent_completion(self):
        for completed in [None, '2024-02-29']:
            for evidence in [None, 'record']:
                plan = dict(as_of='2024-03-01', tasks=[dict(id='filter', asset='pump',
                            interval_days=1, last_completed=completed, evidence=evidence)])
                before = copy.deepcopy(plan)
                row = maintenance_due.evaluate(plan)['tasks'][0]
                self.assertEqual(row['state'], 'due' if completed and evidence else 'unknown')
                self.assertEqual(row['due_date'], '2024-03-01' if completed and evidence else None)
                self.assertEqual(plan, before)
                plan['tasks'][0]['last_completed'] = '2024-03-02'
                with self.assertRaises(ValueError):
                    maintenance_due.evaluate(plan)

    @staticmethod
    def cli(path):
        script = Path(__file__).resolve().parents[1] / 'maintenance_due.py'
        return subprocess.run([sys.executable, str(script), str(path)],
                              capture_output=True, text=True, timeout=10)

    def test_cli_missing_and_decode_errors_are_fixed(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'private-marker.json'
            for raw in [None, b'private-marker\xff']:
                if raw is not None:
                    path.write_bytes(raw)
                result = self.cli(path)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
                self.assertEqual(result.stderr, 'error: invalid or unreadable maintenance plan\n')
                if raw is not None:
                    self.assertEqual(path.read_bytes(), raw)

    def test_actual_cli_success_strict_rejection_and_immutability(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'plan.json'
            plan = dict(as_of='2024-03-01', tasks=[dict(id='filter', asset='pump',
                        interval_days=1, last_completed='2024-02-29', evidence=None)])
            raw = json.dumps(plan).encode()
            path.write_bytes(raw)
            result = self.cli(path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, '')
            self.assertEqual(json.loads(result.stdout), maintenance_due.evaluate(plan))
            self.assertEqual(path.read_bytes(), raw)
            for raw in [b'{"as_of":1,"as_of":2,"tasks":[]}', b'{}', b'['*1100,
                        b' '*(4*1024*1024+1), b'{"tasks":NaN}']:
                path.write_bytes(raw)
                result = self.cli(path)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
                self.assertEqual(result.stderr, 'error: invalid or unreadable maintenance plan\n')
                self.assertEqual(path.read_bytes(), raw)


if __name__ == '__main__':
    unittest.main()
