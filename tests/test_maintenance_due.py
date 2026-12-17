import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from maintenance_due import evaluate


def fixture():
    return dict(as_of='2024-03-01', tasks=[dict(id='filter', asset='pump', interval_days=1,
                                             last_completed='2024-02-29', evidence='record1')])


class Maintenance(unittest.TestCase):
    def test_boundaries_and_leap_day(self):
        for as_of, state, days in [('2024-02-29', 'scheduled', 1), ('2024-03-01', 'due', 0),
                                   ('2024-03-02', 'overdue', -1)]:
            d = fixture(); d['as_of'] = as_of
            r = evaluate(d)['tasks'][0]
            self.assertEqual((r['due_date'], r['state'], r['days_until_due']), ('2024-03-01', state, days))

    def test_unknown_evidence_and_completion(self):
        for field in ('evidence', 'last_completed'):
            d = fixture(); d['tasks'][0][field] = None
            r = evaluate(d)
            self.assertEqual(r['tasks'][0]['state'], 'unknown')
            self.assertIsNone(r['tasks'][0]['due_date'])
            self.assertIsNone(r['tasks'][0]['days_until_due'])
            self.assertFalse(r['evidence_authenticated'])

    def test_sorted_immutable_and_no_catchup(self):
        d = fixture(); d['tasks'].append(dict(d['tasks'][0], id='a', asset='a'))
        before = copy.deepcopy(d)
        r = evaluate(d)
        self.assertEqual([x['id'] for x in r['tasks']], ['a', 'filter'])
        self.assertEqual(d, before)
        d['as_of'] = '2025-01-01'
        self.assertEqual(evaluate(d)['tasks'][0]['due_date'], '2024-03-01')

    def test_invalid_dates_and_future(self):
        for value in ('2023-02-29', '20240301', '2024-W09-5', '2024-3-01', '2024-03-01Z', 123, True):
            d = fixture(); d['as_of'] = value
            with self.subTest(value=value), self.assertRaises(ValueError): evaluate(d)
        d = fixture(); d['tasks'][0]['last_completed'] = '2024-03-02'
        with self.assertRaises(ValueError): evaluate(d)
        d = fixture(); d['as_of'] = d['tasks'][0]['last_completed'] = '9999-12-31'
        with self.assertRaises(ValueError): evaluate(d)

    def test_invalid_tasks_and_interval(self):
        for key, value in [('interval_days', True), ('interval_days', 0), ('interval_days', 36501),
                           ('interval_days', 1.0), ('evidence', ''), ('evidence', []), ('asset', 'bad space')]:
            d = fixture(); d['tasks'][0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError): evaluate(d)
        d = fixture(); d['tasks'] *= 2
        with self.assertRaises(ValueError): evaluate(d)

    def test_invalid_schema(self):
        for d in (None, {}, dict(fixture(), extra=1), dict(fixture(), tasks=[]),
                  dict(fixture(), tasks=[None]), dict(fixture(), tasks=[{}])):
            with self.subTest(d=d), self.assertRaises(ValueError): evaluate(d)

    def test_actual_cli(self):
        script = Path(__file__).resolve().parents[1] / 'maintenance_due.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.json'
            for content, code in [(json.dumps(fixture()).encode(), 0), (b'{}', 2),
                                  (b'\xff', 2), (b'{"as_of":1,"as_of":2,"tasks":[]}', 2)]:
                path.write_bytes(content)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True)
                self.assertEqual(r.returncode, code, r.stderr)
                if code: self.assertEqual(r.stdout, b'')
                else: self.assertEqual(json.loads(r.stdout)['tasks'][0]['state'], 'due')
