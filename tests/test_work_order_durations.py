import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from work_orders import evaluate
from test_work_orders import document, order


class DurationTests(unittest.TestCase):
    def test_legacy_output_unchanged_and_explicit_zero(self):
        d = document(order(states=('open',)))
        legacy = evaluate(d)
        self.assertNotIn('as_of', legacy)
        self.assertNotIn('state_seconds', legacy['orders'][0])
        before = copy.deepcopy(d)
        d['as_of'] = '2026-01-01T00:00:00Z'
        result = evaluate(d)
        self.assertEqual(result['orders'][0]['state_seconds'], dict.fromkeys(legacy['counts'], 0))
        self.assertEqual(result['as_of'], d['as_of'])
        self.assertEqual(d['orders'], before['orders'])
        self.assertEqual({k: v for k, v in result['orders'][0].items() if k != 'state_seconds'}, legacy['orders'][0])

    def test_rework_accumulates_and_partitions_elapsed_time(self):
        d = document(order(states=('open', 'assigned', 'in_progress', 'resolved', 'in_progress', 'resolved')))
        d['as_of'] = '2026-01-01T00:07:00Z'
        row = evaluate(d)['orders'][0]
        self.assertEqual(row['state_seconds'], dict(open=60, assigned=60, in_progress=120, resolved=180, closed=0))
        self.assertEqual(sum(row['state_seconds'].values()), 420)
        self.assertEqual(row['state'], 'resolved')

    def test_closed_residency_and_multiple_order_horizons(self):
        d = document(order('z'), order('a', ('open',)))
        d['orders'][1]['events'][0]['at'] = '2026-01-01T00:05:00Z'
        d['as_of'] = '2026-01-01T00:10:00Z'
        rows = evaluate(d)['orders']
        self.assertEqual([r['id'] for r in rows], ['a', 'z'])
        self.assertEqual(rows[0]['state_seconds']['open'], 300)
        self.assertEqual(rows[1]['state_seconds']['closed'], 360)
        d['as_of'] = '2026-01-01T00:04:59Z'
        with self.assertRaises(ValueError):
            evaluate(d)

    def test_calendar_and_large_exact_integer_seconds(self):
        d = document(order(states=('open',)))
        d['orders'][0]['events'][0]['at'] = '2024-02-28T23:59:59Z'
        d['as_of'] = '2024-03-01T00:00:00Z'
        self.assertEqual(evaluate(d)['orders'][0]['state_seconds']['open'], 86401)
        d['orders'][0]['events'][0]['at'] = '0001-01-01T00:00:00Z'
        d['as_of'] = '9999-12-31T23:59:59Z'
        seconds = evaluate(d)['orders'][0]['state_seconds']['open']
        self.assertIs(type(seconds), int)
        self.assertEqual(seconds, 315537897599)

    def test_invalid_horizons_and_existing_validation_preserved(self):
        for value in (None, True, 0, [], {}, '', '2026-02-29T00:00:00Z',
                      '2026-01-01T00:00:00+00:00', '2026-01-01T00:00:00.1Z',
                      '2026-01-01T00:00:60Z', '2026-01-01T00:00:00z',
                      '2026-01-01T00:00:00Z\n', '2025-12-31T23:59:59Z'):
            d = dict(document(order(states=('open',))), as_of=value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                evaluate(d)
        for states in (('open', 'closed'), ('open', 'open')):
            with self.assertRaises(ValueError):
                evaluate(dict(document(order(states=states)), as_of='2026-01-02T00:00:00Z'))
        with self.assertRaises(ValueError):
            evaluate(dict(document(), as_of='2026-01-02T00:00:00Z', extra=1))

    def test_actual_cli_duration_success_and_private_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'private.json'
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1] / 'work_orders.py'), str(path)]
            d = dict(document(order(states=('open',))), as_of='2026-01-02T00:00:01Z')
            path.write_text(json.dumps(d))
            p = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(p.stdout)['orders'][0]['state_seconds']['open'], 86401)
            for raw in (json.dumps(dict(d, as_of='private-invalid')), json.dumps(dict(d, as_of=None)),
                        '{"orders":[],"as_of":null,"as_of":null}'):
                path.write_text(raw)
                p = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(p.returncode, 2)
                self.assertEqual(p.stdout, '')
                self.assertEqual(p.stderr, 'error: invalid or unreadable work-order history\n')


if __name__ == '__main__':
    unittest.main()
