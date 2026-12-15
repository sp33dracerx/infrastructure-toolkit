import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import readiness_history as history


def attempt(n=1, status='pass', accepted=True, refs=None):
    return dict(revision=n, status=status, accepted=accepted, evidence=['synthetic-record'], prerequisite_revisions=refs or {})


def plan():
    return {'tasks': [dict(id='a', requires=[], attempts=[attempt()]),
                      dict(id='b', requires=['a'], attempts=[attempt(refs={'a': 1})])]}


class HistoryTests(unittest.TestCase):
    def test_current_pass_and_immutable(self):
        p = plan(); before = copy.deepcopy(p)
        self.assertTrue(history.evaluate(p)['all_declared_tasks_pass'])
        self.assertEqual(p, before)

    def test_new_unknown_never_falls_back(self):
        p = plan(); p['tasks'][0]['attempts'].append(attempt(2, 'unknown'))
        r = history.evaluate(p)
        self.assertEqual([x['effective_status'] for x in r['tasks']], ['unknown', 'blocked'])
        self.assertEqual(r['revisions'][0]['superseded_revisions'], [1])

    def test_stale_prerequisite_requires_retest(self):
        p = plan(); p['tasks'][0]['attempts'].append(attempt(2))
        self.assertFalse(history.evaluate(p)['all_declared_tasks_pass'])
        p['tasks'][1]['attempts'].append(attempt(2, refs={'a': 2}))
        self.assertTrue(history.evaluate(p)['all_declared_tasks_pass'])

    def test_unaccepted_and_failure_preserved(self):
        for status, expected in [('pass', 'unknown'), ('fail', 'fail')]:
            p = plan(); p['tasks'][0]['attempts'] = [attempt(status=status, accepted=False)]
            self.assertEqual(history.evaluate(p)['tasks'][0]['effective_status'], expected)

    def test_missing_current_evidence(self):
        p = plan(); p['tasks'][0]['attempts'][0]['evidence'] = []
        self.assertFalse(history.evaluate(p)['all_declared_tasks_pass'])

    def test_reject_invalid_history_and_refs(self):
        for field, value in [('revision', True), ('revision', 2), ('accepted', 'yes'), ('status', 'invalid'), ('evidence', ['']), ('prerequisite_revisions', {'bad': 1})]:
            p = plan(); p['tasks'][0]['attempts'][0][field] = value
            with self.assertRaises(ValueError): history.evaluate(p)
        p = plan(); p['tasks'][1]['attempts'][0]['prerequisite_revisions']['a'] = 2
        with self.assertRaises(ValueError): history.evaluate(p)

    def test_cycle_rejected(self):
        p = plan(); p['tasks'][0]['requires'] = ['b']; p['tasks'][0]['attempts'][0]['prerequisite_revisions'] = {'b': 1}
        with self.assertRaises(ValueError): history.evaluate(p)

    def test_order_independent(self):
        p = plan(); expected = history.evaluate(p); p['tasks'].reverse()
        self.assertEqual(history.evaluate(p), expected)

    def test_cli_exit_contract(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'plan.json'
            for p, code in [(plan(), 0), ({'tasks': [dict(id='a', requires=[], attempts=[attempt(status='fail')])]}, 1), ({'tasks': []}, 2)]:
                path.write_text(json.dumps(p))
                r = subprocess.run([sys.executable, str(Path(history.__file__)), str(path)], capture_output=True)
                self.assertEqual(r.returncode, code, r.stderr)
