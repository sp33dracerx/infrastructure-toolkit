import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import readiness_history as history


def plan():
    def attempt(time, refs):
        return dict(revision=1, status='pass', accepted=True, evidence=['synthetic'],
                    prerequisite_revisions=refs, performed_at=time)
    return {'tasks': [dict(id='a', requires=[], attempts=[attempt('2026-01-01T00:00:00Z', {})]),
                      dict(id='b', requires=['a'], attempts=[attempt('2026-01-01T00:00:01+00:00', {'a': 1})])]}


class ChronologyTests(unittest.TestCase):
    def test_legacy_unknown(self):
        p = plan()
        for task in p['tasks']: del task['attempts'][0]['performed_at']
        result = history.evaluate(p)
        self.assertTrue(result['all_declared_tasks_pass'])
        self.assertEqual(result['chronology']['status'], 'unknown')

    def test_valid_order_immutable_and_equal_dependency_time(self):
        p = plan(); p['tasks'][1]['attempts'][0]['performed_at'] = '2026-01-01T00:00:00.000000+00:00'
        before = copy.deepcopy(p)
        result = history.evaluate(p)
        self.assertEqual(result['chronology']['status'], 'asserted_consistent')
        self.assertFalse(result['chronology']['timestamps_verified'])
        p['tasks'].reverse(); self.assertEqual(result, history.evaluate(p))
        p['tasks'].reverse(); self.assertEqual(p, before)

    def test_invalid_timestamp_values(self):
        for value in (None, 123, True, [], '', '2026-01-01', '2026-01-01T00:00:00',
                      '2026-01-01T00:00:00-00:00', '2026-01-01T01:00:00+01:00',
                      '2026-01-01 00:00:00Z', '2026-02-30T00:00:00Z',
                      '2026-01-01T00:00:60Z', '2026-01-01T00:00:00.1234567Z'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                p = plan(); p['tasks'][0]['attempts'][0]['performed_at'] = value; history.evaluate(p)

    def test_mixed_presence_rejected(self):
        p = plan(); del p['tasks'][1]['attempts'][0]['performed_at']
        with self.assertRaises(ValueError): history.evaluate(p)

    def test_revisions_must_increase_strictly(self):
        for stamp in ('2026-01-01T00:00:00+00:00', '2025-12-31T23:59:59Z'):
            p = plan(); second = dict(p['tasks'][0]['attempts'][0], revision=2, performed_at=stamp)
            p['tasks'][0]['attempts'].append(second)
            with self.subTest(stamp=stamp), self.assertRaises(ValueError): history.evaluate(p)
        p['tasks'][0]['attempts'][1]['performed_at'] = '2026-01-01T00:00:00.000001Z'
        self.assertEqual(history.evaluate(p)['chronology']['status'], 'asserted_consistent')
        self.assertFalse(history.evaluate(p)['all_declared_tasks_pass'])  # stale pin remains blocked

    def test_prerequisite_revision_cannot_be_later(self):
        p = plan(); p['tasks'][0]['attempts'][0]['performed_at'] = '2026-01-01T00:00:02Z'
        with self.assertRaises(ValueError): history.evaluate(p)
        # Historical dependency revisions are checked too, not only latest attempts.
        p['tasks'][1]['attempts'].append(dict(p['tasks'][1]['attempts'][0], revision=2,
                                            performed_at='2026-01-01T00:00:03Z'))
        with self.assertRaises(ValueError): history.evaluate(p)

    def test_actual_cli_timestamp_success_and_error(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'history.json'
            for valid in (True, False):
                p = plan()
                if not valid: del p['tasks'][0]['attempts'][0]['performed_at']
                path.write_text(json.dumps(p))
                r = subprocess.run([sys.executable, history.__file__, str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0 if valid else 2, r.stderr)
                if valid: self.assertEqual(json.loads(r.stdout)['chronology']['status'], 'asserted_consistent')
                else: self.assertEqual(r.stdout, ''); self.assertIn('error:', r.stderr)
