import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from work_orders import evaluate


def order(key='WO_1', states=('open', 'assigned', 'in_progress', 'resolved', 'closed')):
    return {'id': key, 'events': [dict(state=s, at=f'2026-01-01T{i // 60:02d}:{i % 60:02d}:00Z',
                                     evidence='synthetic:closure' if s == 'closed' else None)
                                  for i, s in enumerate(states)]}


def document(*orders):
    return {'orders': list(orders) if orders else [order()]}


class WorkOrderTests(unittest.TestCase):
    def test_closed_and_open_histories_sort_and_preserve_input(self):
        d = document(order('z'), order('a', ('open',)))
        before = copy.deepcopy(d)
        r = evaluate(d)
        self.assertEqual(d, before)
        self.assertEqual([o['id'] for o in r['orders']], ['a', 'z'])
        self.assertEqual(r['counts'], dict(open=1, assigned=0, in_progress=0, resolved=0, closed=1))
        self.assertFalse(r['all_closed'])
        self.assertEqual(r['orders'][0]['event_count'], 1)
        self.assertIsNone(r['orders'][0]['closure_evidence_ref'])
        self.assertEqual(r['orders'][1]['closure_evidence_ref'], 'synthetic:closure')
        self.assertTrue(evaluate(document())['all_closed'])
        self.assertFalse(r['evidence_contents_verified'])
        self.assertFalse(r['repair_verified'])
        self.assertFalse(r['equipment_access'])

    def test_rework_and_all_transitions(self):
        states = ('open', 'assigned', 'in_progress', 'resolved', 'in_progress', 'resolved', 'closed')
        r = evaluate(document(order(states=states)))
        self.assertEqual(r['orders'][0]['event_count'], 7)
        self.assertEqual(r['orders'][0]['last_at'], '2026-01-01T00:06:00Z')
        for start in ('assigned', 'in_progress', 'resolved', 'closed'):
            with self.assertRaises(ValueError):
                evaluate(document(order(states=(start,))))
        allowed = {('open', 'assigned'), ('assigned', 'in_progress'),
                   ('in_progress', 'resolved'), ('resolved', 'in_progress'), ('resolved', 'closed')}
        base = ('open', 'assigned', 'in_progress', 'resolved', 'closed')
        for i, previous in enumerate(base):
            for following in base:
                if (previous, following) in allowed:
                    continue
                with self.subTest(previous=previous, following=following), self.assertRaises(ValueError):
                    evaluate(document(order(states=base[:i + 1] + (following,))))

    def test_closure_requires_own_valid_reference(self):
        for evidence in (None, '', ' ', ' x', 'x ', 'a\nb', chr(127), 1, [], True, 'x' * 2049):
            d = document()
            d['orders'][0]['events'][-1]['evidence'] = evidence
            with self.subTest(evidence=repr(evidence)[:25]), self.assertRaises(ValueError):
                evaluate(d)
        d = document(order(states=('open', 'assigned', 'in_progress', 'resolved')))
        d['orders'][0]['events'][-1]['evidence'] = 'unopened:prior-evidence'
        self.assertFalse(evaluate(d)['all_closed'])
        d['orders'][0]['events'].append(dict(state='closed', at='2026-01-01T00:04:00Z', evidence=None))
        with self.assertRaises(ValueError):
            evaluate(d)
        d['orders'][0]['events'][-1]['evidence'] = 'x' * 2048
        self.assertTrue(evaluate(d)['all_closed'])

    def test_strict_utc_calendar_and_increasing_time(self):
        for stamp in (None, True, 1, '', '2026-01-01', '2026-01-01T00:00:00+00:00',
                      '2026-01-01T00:00:00.1Z', '2026-01-01t00:00:00z',
                      '2026-02-29T00:00:00Z', '0000-01-01T00:00:00Z',
                      '2026-01-01T24:00:00Z', '2026-01-01T00:00:60Z',
                      '２０２６-01-01T00:00:00Z', '2026-01-01T00:00:00Z\n'):
            d = document(order(states=('open',)))
            d['orders'][0]['events'][0]['at'] = stamp
            with self.subTest(stamp=stamp), self.assertRaises(ValueError):
                evaluate(d)
        for stamp in ('2026-01-01T00:00:00Z', '2025-12-31T23:59:59Z'):
            d = document(order(states=('open', 'assigned')))
            d['orders'][0]['events'][1]['at'] = stamp
            with self.assertRaises(ValueError):
                evaluate(d)
        d = document(order(states=('open', 'assigned')))
        d['orders'][0]['events'][0]['at'] = '2024-02-29T23:59:59Z'
        self.assertEqual(evaluate(d)['orders'][0]['state'], 'assigned')

    def test_schema_ids_types_and_event_limits(self):
        for d in (None, [], {}, {'orders': []}, {'orders': {}}, dict(document(), extra=1),
                  document(order(), order()), document(dict(order(), extra=1)),
                  document({'id': 'a', 'events': []}), document({'id': 'a', 'events': {}})):
            with self.subTest(d=str(d)[:70]), self.assertRaises(ValueError):
                evaluate(d)
        for key in ('', 'a b', 'é', 1, True, 'x' * 65):
            with self.assertRaises(ValueError):
                evaluate(document(order(key)))
        for event in (None, {}, {'state': 'open', 'at': '2026-01-01T00:00:00Z'},
                      dict(order()['events'][0], extra=1),
                      dict(order()['events'][0], state=[]), dict(order()['events'][0], state='unknown'),
                      dict(order()['events'][0], evidence=' bad')):
            with self.assertRaises(ValueError):
                evaluate(document({'id': 'a', 'events': [event]}))
        many = [order(str(i), ('open',)) for i in range(1000)]
        self.assertEqual(len(evaluate({'orders': many})['orders']), 1000)
        with self.assertRaises(ValueError):
            evaluate({'orders': many + [order('overflow')]})
        states = ('open', 'assigned') + ('in_progress', 'resolved') * 49
        self.assertEqual(evaluate(document(order(states=states)))['orders'][0]['event_count'], 100)
        with self.assertRaises(ValueError):
            evaluate(document(order(states=states + ('in_progress',))))
        # Exactly 10000 events accepts; another order crosses the aggregate cap.
        many = [order(str(i), states) for i in range(100)]
        self.assertEqual(len(evaluate({'orders': many})['orders']), 100)
        with self.assertRaises(ValueError):
            evaluate({'orders': many + [order('overflow', ('open',))]})

    def test_actual_cli_success_and_fixed_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'private-input.json'
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1] / 'work_orders.py'), str(path)]
            for d, closed in ((document(), True), (document(order(states=('open',))), False)):
                path.write_text(json.dumps(d), encoding='utf-8')
                p = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(json.loads(p.stdout)['all_closed'], closed)
            bad = document(order(states=('open', 'closed')))
            for raw in (json.dumps(bad).encode(), b'{"orders":[],"orders":[]}', b'\xff',
                        b' ' * (4 * 1024 * 1024 + 1), b'{"private-secret": NaN}'):
                path.write_bytes(raw)
                p = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(p.returncode, 2)
                self.assertEqual(p.stdout, '')
                self.assertEqual(p.stderr, 'error: invalid or unreadable work-order history\n')
            path.unlink()
            p = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(p.returncode, 2)
            self.assertNotIn(str(path), p.stderr)


if __name__ == '__main__':
    unittest.main()
