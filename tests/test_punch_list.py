import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import punch_list


def attempt(revision=1, status='pass', accepted=True, refs=None):
    return {'revision': revision, 'status': status, 'accepted': accepted,
            'evidence': ['synthetic-record'], 'prerequisite_revisions': refs or {}}


def document():
    return {'history': {'tasks': [{'id': 'test', 'requires': [], 'attempts': [attempt()]}]},
            'deficiencies': [{'id': 'item', 'status': 'closed',
                              'closure': {'task': 'test', 'revision': 1, 'evidence': 'synthetic-record'}}]}


class PunchTests(unittest.TestCase):
    def test_supported_current_closure_and_input_immutable(self):
        doc = document()
        doc['history']['tasks'][0]['attempts'] = [attempt(status='fail'), attempt(2)]
        doc['deficiencies'][0]['closure']['revision'] = 2
        before = copy.deepcopy(doc)
        result = punch_list.evaluate(doc)
        self.assertTrue(result['all_deficiencies_closed'])
        self.assertEqual(result['counts'], {'open': 0, 'closed_supported': 1, 'closure_rejected': 0})
        self.assertFalse(result['evidence_contents_verified'])
        self.assertEqual(result['equipment_authorization'], 'none')
        result['deficiencies'][0]['closure']['revision'] = 1
        self.assertEqual(doc, before)

    def test_open_stays_open_despite_passing_retest(self):
        doc = document(); doc['deficiencies'][0].update(status='open', closure=None)
        result = punch_list.evaluate(doc)
        self.assertEqual(result['deficiencies'][0]['state'], 'open')
        self.assertFalse(result['all_deficiencies_closed'])

    def test_missing_and_mismatched_references_preserve_claim(self):
        cases = [(None, 'missing_closure'), ({'task': 'absent', 'revision': 1, 'evidence': 'x'}, 'missing_task'),
                 ({'task': 'test', 'revision': 2, 'evidence': 'x'}, 'unknown_revision'),
                 ({'task': 'test', 'revision': 1, 'evidence': 'absent'}, 'missing_evidence')]
        for closure, reason in cases:
            with self.subTest(reason=reason):
                doc = document(); doc['deficiencies'][0]['closure'] = closure
                row = punch_list.evaluate(doc)['deficiencies'][0]
                self.assertEqual(row['reported_status'], 'closed')
                self.assertEqual(row['state'], 'closure_rejected')
                self.assertEqual(row['reasons'], [reason])

    def test_old_pass_never_supports_current_failed_or_unaccepted_retest(self):
        for status, accepted in [('fail', True), ('unknown', True), ('pass', False)]:
            doc = document(); doc['history']['tasks'][0]['attempts'].append(attempt(2, status, accepted))
            row = punch_list.evaluate(doc)['deficiencies'][0]
            self.assertEqual(row['reasons'], ['stale_revision'])
            self.assertEqual(row['current_revision'], 2)
            doc['deficiencies'][0]['closure']['revision'] = 2
            self.assertEqual(punch_list.evaluate(doc)['deficiencies'][0]['reasons'], ['retest_not_passed'])

    def test_current_revision_with_stale_prerequisite_or_missing_evidence(self):
        doc = document()
        doc['history']['tasks'].append({'id': 'pre', 'requires': [], 'attempts': [attempt(), attempt(2)]})
        task = doc['history']['tasks'][0]; task['requires'] = ['pre']
        task['attempts'][0]['prerequisite_revisions'] = {'pre': 1}
        self.assertEqual(punch_list.evaluate(doc)['deficiencies'][0]['reasons'], ['retest_not_passed'])
        task['attempts'][0]['prerequisite_revisions']['pre'] = 2
        self.assertTrue(punch_list.evaluate(doc)['all_deficiencies_closed'])
        task['attempts'][0]['evidence'] = []
        self.assertEqual(punch_list.evaluate(doc)['deficiencies'][0]['reasons'], ['retest_not_passed', 'missing_evidence'])

    def test_reject_schema_duplicates_bounds_and_invalid_history(self):
        mutations = [lambda d: d.update(extra=1), lambda d: d.update(deficiencies=[]),
                     lambda d: d.update(deficiencies=d['deficiencies'] * 2),
                     lambda d: d['deficiencies'][0].update(status='open'),
                     lambda d: d['deficiencies'][0].update(status=[]),
                     lambda d: d['deficiencies'][0]['closure'].update(revision=True),
                     lambda d: d['deficiencies'][0]['closure'].update(evidence=' x'),
                     lambda d: d['deficiencies'][0]['closure'].update(evidence='x\n'),
                     lambda d: d['deficiencies'][0]['closure'].update(revision=101),
                     lambda d: d['history']['tasks'][0]['attempts'][0].update(revision=2)]
        for mutate in mutations:
            doc = document(); mutate(doc)
            with self.assertRaises(ValueError): punch_list.evaluate(doc)

    def test_deterministic_order_and_unrelated_open_items(self):
        doc = document(); doc['deficiencies'].append({'id': 'a', 'status': 'open', 'closure': None})
        before = punch_list.evaluate(doc)
        doc['deficiencies'].reverse()
        self.assertEqual(punch_list.evaluate(doc), before)
        self.assertEqual([r['id'] for r in before['deficiencies']], ['a', 'item'])

    def test_actual_cli_exit_and_fixed_private_error_contract(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'input.json'
            doc = document(); pending = copy.deepcopy(doc)
            pending['deficiencies'][0]['closure'] = None
            cases = [(json.dumps(doc).encode(), 0), (json.dumps(pending).encode(), 1),
                     (b'{"private-key":1,"private-key":2}', 2), (b'\xff', 2),
                     (b' ' * (4 * 1024 * 1024 + 1), 2), (b'{}', 2)]
            for raw, code in cases:
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, punch_list.__file__, str(path)], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code == 2:
                    self.assertEqual(result.stdout, b'')
                    self.assertEqual(result.stderr, b'error: invalid or unreadable punch-list document\n')
                else:
                    self.assertEqual(json.loads(result.stdout)['all_deficiencies_closed'], code == 0)
            path.unlink()
            result = subprocess.run([sys.executable, punch_list.__file__, str(path)], capture_output=True)
            self.assertEqual(result.returncode, 2)


if __name__ == '__main__':
    unittest.main()
