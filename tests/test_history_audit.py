"""Synthetic transitive revision audit and CLI diagnostic privacy regressions."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from readiness_history import evaluate


def attempt(revision=1, status='pass', accepted=True, refs=None):
    return dict(revision=revision, status=status, accepted=accepted,
                evidence=['synthetic-evidence'], prerequisite_revisions=refs or {})


def plan():
    return dict(tasks=[dict(id='a', requires=[], attempts=[attempt()]),
                       dict(id='b', requires=['a'], attempts=[attempt(refs={'a': 1})]),
                       dict(id='c', requires=['b'], attempts=[attempt(refs={'b': 1})])])


def statuses(result):
    return [x['effective_status'] for x in result['tasks']]


class HistoryAuditTests(unittest.TestCase):
    def test_transitive_retest_requires_each_current_pin(self):
        data = plan()
        data['tasks'][0]['attempts'].append(attempt(2, 'unknown'))
        before = deepcopy(data)
        self.assertEqual(statuses(evaluate(data)), ['unknown', 'blocked', 'blocked'])
        self.assertEqual(data, before)
        data['tasks'][0]['attempts'][-1]['status'] = 'pass'
        self.assertEqual(statuses(evaluate(data)), ['pass', 'unknown', 'blocked'])
        data['tasks'][1]['attempts'].append(attempt(2, refs={'a': 2}))
        self.assertEqual(statuses(evaluate(data)), ['pass', 'pass', 'unknown'])
        data['tasks'][2]['attempts'].append(attempt(2, refs={'b': 2}))
        result = evaluate(data)
        self.assertTrue(result['all_declared_tasks_pass'])
        self.assertEqual([r['superseded_revisions'] for r in result['revisions']], [[1], [1], [1]])
        data['tasks'].reverse()
        self.assertEqual(evaluate(data), result)
        self.assertFalse(result['acceptance_verified'])

    def test_root_current_status_acceptance_truth_table(self):
        for status, accepted, expected in [('pass', True, 'pass'), ('pass', False, 'unknown'),
                                         ('fail', True, 'fail'), ('fail', False, 'fail'),
                                         ('unknown', True, 'unknown'), ('unknown', False, 'unknown')]:
            with self.subTest(status=status, accepted=accepted):
                data = plan()
                data['tasks'][0]['attempts'].append(attempt(2, status, accepted))
                data['tasks'][1]['attempts'][0]['prerequisite_revisions']['a'] = 2
                result = evaluate(data)
                downstream = 'pass' if expected == 'pass' else 'blocked'
                self.assertEqual(statuses(result), [expected, downstream, downstream])
                self.assertEqual(result['all_declared_tasks_pass'], expected == 'pass')

    def test_missing_input_does_not_disclose_path(self):
        script = Path(__file__).resolve().parents[1] / 'readiness_history.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'synthetic-private-path.json'
            result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertEqual(result.stderr, 'error: invalid or unreadable readiness history\n')

    def test_actual_cli_exit_states_and_private_rejections(self):
        script = Path(__file__).resolve().parents[1] / 'readiness_history.py'
        failed = plan()
        failed['tasks'][0]['attempts'][0]['status'] = 'fail'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'history.json'
            for raw, code in [(json.dumps(plan()).encode(), 0), (json.dumps(failed).encode(), 1),
                              (b'{"synthetic-private-field":1,"synthetic-private-field":2}', 2),
                              (b'\xff', 2), (b'{}', 2)]:
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, code)
                self.assertEqual(path.read_bytes(), raw)
                if code == 2:
                    self.assertEqual(result.stdout, '')
                    self.assertEqual(result.stderr, 'error: invalid or unreadable readiness history\n')
                else:
                    self.assertEqual(json.loads(result.stdout)['all_declared_tasks_pass'], code == 0)
                    self.assertEqual(result.stderr, '')


if __name__ == '__main__':
    unittest.main()
