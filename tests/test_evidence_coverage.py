import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from evidence_coverage import evaluate


def fixture():
    return dict(plan=dict(tasks=[dict(id='test1', status='fail', requires=[], evidence=['e1'])]),
                bindings=[dict(id='e1', path='test.txt', sha256='a'*64)],
                manifest=dict(files=[dict(path='test.txt', sha256='a'*64)]))


class Coverage(unittest.TestCase):
    def test_declared_coverage_does_not_approve(self):
        d = fixture(); before = copy.deepcopy(d)
        r = evaluate(d)
        self.assertTrue(r['all_references_bound'])
        self.assertEqual(r['tasks'][0]['references'][0]['state'], 'declared_binding')
        for key in ('byte_consistency_verified', 'evidence_accepted', 'evidence_authenticated',
                    'readiness_evaluated', 'equipment_access'): self.assertFalse(r[key])
        self.assertEqual(d, before)

    def test_missing_binding_path_and_conflicting_digest(self):
        for field, value, state in [('bindings', [], 'missing_binding'),
                                   ('manifest', {'files':[{'path':'other.txt','sha256':'a'*64}]}, 'missing_manifest_path')]:
            d = fixture(); d[field] = value
            self.assertEqual(evaluate(d)['tasks'][0]['references'][0]['state'], state)
        d = fixture(); d['bindings'][0]['sha256'] = 'b'*64
        self.assertEqual(evaluate(d)['tasks'][0]['references'][0]['state'], 'digest_conflict')

    def test_empty_evidence_not_vacuously_covered(self):
        d = fixture(); d['plan']['tasks'][0]['evidence'] = []
        r = evaluate(d)
        self.assertFalse(r['all_references_bound'])
        self.assertEqual(r['tasks'][0]['state'], 'missing_references')
        self.assertEqual(r['unreferenced_bindings'], ['e1'])

    def test_shared_reference_and_sorted_output(self):
        d = fixture(); d['plan']['tasks'].insert(0, dict(id='z',status='unknown',requires=['test1'],evidence=['e1']))
        self.assertEqual([r['id'] for r in evaluate(d)['tasks']], ['test1','z'])
        self.assertTrue(evaluate(d)['all_references_bound'])

    def test_ambiguous_bindings(self):
        for extra in (fixture()['bindings'][0], dict(id='e2',path='test.txt',sha256='a'*64)):
            d = fixture(); d['bindings'].append(extra)
            with self.subTest(extra=extra), self.assertRaises(ValueError): evaluate(d)

    def test_invalid_manifest_and_binding_fields(self):
        for key, value in [('id', []), ('path', '../x'), ('sha256','A'*64)]:
            d = fixture(); d['bindings'][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError): evaluate(d)
        d = fixture(); d['manifest']['files'] *= 2
        with self.assertRaises(ValueError): evaluate(d)

    def test_invalid_schema_plan_and_reference(self):
        for d in (None, {}, dict(fixture(), extra=1), dict(fixture(), bindings=[None]), dict(fixture(), plan={})):
            with self.subTest(d=d), self.assertRaises(ValueError): evaluate(d)
        d = fixture(); d['plan']['tasks'][0]['evidence']=['https://example.invalid/evidence']
        with self.assertRaises(ValueError): evaluate(d)
        d = fixture(); d['plan']['tasks'][0]['requires']=['absent']
        with self.assertRaises(ValueError): evaluate(d)

    def test_actual_cli(self):
        script = Path(__file__).resolve().parents[1]/'evidence_coverage.py'
        missing = fixture(); missing['bindings']=[]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'coverage.json'
            for raw, code in [(json.dumps(fixture()).encode(),0), (json.dumps(missing).encode(),1),
                              (b'{}',2), (b'\xff',2), (b'{"plan":{},"plan":{}}',2)]:
                path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True)
                self.assertEqual(r.returncode,code,r.stderr)
                if code==2:self.assertEqual(r.stdout,b'')
                else:self.assertEqual(json.loads(r.stdout)['all_references_bound'],code==0)
