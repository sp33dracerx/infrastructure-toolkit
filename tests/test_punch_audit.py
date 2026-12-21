import copy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from punch_list import evaluate


def attempt(revision, status='pass', accepted=True, evidence=None, refs=None):
    return dict(revision=revision,status=status,accepted=accepted,
                evidence=['new'] if evidence is None else evidence,prerequisite_revisions=refs or {})


def doc():
    return dict(history=dict(tasks=[dict(id='test',requires=[],attempts=[attempt(1)])]),
                deficiencies=[dict(id='item',status='closed',closure=dict(task='test',revision=1,evidence='new'))])


class PunchAudit(unittest.TestCase):
    def test_independent_closure_truth_table(self):
        cases=itertools.product(('pass','fail','unknown'),(False,True),(False,True),
                                ('pass','fail','unknown'),(False,True),(False,True),(1,2),(1,2),('new','old'))
        count=0
        for ps,pa,pe,ts,ta,te,pin,revision,evidence in cases:
            p=doc()
            root=dict(id='pre',requires=[],attempts=[attempt(1,evidence=['old']),attempt(2,ps,pa,['pre'] if pe else [])])
            child=dict(id='test',requires=['pre'],attempts=[attempt(1,evidence=['old'],refs={'pre':1}),
                         attempt(2,ts,ta,['new'] if te else [],{'pre':pin})])
            p['history']['tasks']=[child,root]
            p['deficiencies'][0]['closure'].update(revision=revision,evidence=evidence)
            expected=(ps=='pass' and pa and pe and ts=='pass' and ta and te and pin==2 and revision==2 and evidence=='new')
            r=evaluate(p)
            self.assertEqual(r['all_deficiencies_closed'],expected,(ps,pa,pe,ts,ta,te,pin,revision,evidence))
            self.assertEqual(r['counts']['closed_supported'],int(expected))
            self.assertEqual(r['deficiencies'][0]['reported_status'],'closed')
            self.assertEqual(r['deficiencies'][0]['closure'],p['deficiencies'][0]['closure'])
            count+=1
        self.assertEqual(count,1152)

    def test_transitive_retest_reopens_until_each_pin_and_closure_refreshes(self):
        p=doc()
        a=dict(id='a',requires=[],attempts=[attempt(1),attempt(2)])
        b=dict(id='b',requires=['a'],attempts=[attempt(1,refs={'a':1})])
        c=dict(id='test',requires=['b'],attempts=[attempt(1,refs={'b':1})])
        p['history']['tasks']=[c,b,a]
        self.assertFalse(evaluate(p)['all_deficiencies_closed'])
        b['attempts'].append(attempt(2,refs={'a':2}))
        self.assertFalse(evaluate(p)['all_deficiencies_closed'])
        c['attempts'].append(attempt(2,evidence=['current'],refs={'b':2}))
        self.assertEqual(evaluate(p)['deficiencies'][0]['reasons'],['stale_revision'])
        p['deficiencies'][0]['closure']['revision']=2
        self.assertEqual(evaluate(p)['deficiencies'][0]['reasons'],['missing_evidence'])
        p['deficiencies'][0]['closure']['evidence']='current'
        saved=copy.deepcopy(p);r=evaluate(p)
        self.assertTrue(r['all_deficiencies_closed']);self.assertEqual(p,saved)
        p['history']['tasks'].reverse();self.assertEqual(evaluate(p),r)
        r['deficiencies'][0]['closure']['evidence']='changed'
        self.assertEqual(p['deficiencies'][0]['closure']['evidence'],'current')

    def test_invalid_chronology_and_open_items_remain_explicit(self):
        p=doc();p['history']['tasks'][0]['attempts'][0]['performed_at']='2024-01-02T00:00:00Z'
        p['history']['tasks'][0]['attempts'].append(dict(attempt(2),performed_at='2024-01-01T00:00:00Z'))
        with self.assertRaises(ValueError):evaluate(p)
        p=doc();p['deficiencies'].append(dict(id='open',status='open',closure=None))
        r=evaluate(p)
        self.assertFalse(r['all_deficiencies_closed']);self.assertEqual(r['counts'],dict(open=1,closed_supported=1,closure_rejected=0))
        self.assertFalse(r['evidence_contents_verified']);self.assertFalse(r['acceptance_verified'])
        self.assertEqual(r['equipment_authorization'],'none')

    def test_actual_cli_states_private_rejection_and_immutable_files(self):
        script=Path(__file__).resolve().parents[1]/'punch_list.py'
        good=doc();stale=copy.deepcopy(good);stale['history']['tasks'][0]['attempts'].append(attempt(2))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'input.json'
            for raw,code in ((json.dumps(good).encode(),0),(json.dumps(stale).encode(),1),
                             (b'{"PRIVATE_FIELD_MARKER":0,"PRIVATE_FIELD_MARKER":1}',2),(b'{}',2)):
                path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True,timeout=5)
                self.assertEqual(r.returncode,code,r.stderr);self.assertEqual(path.read_bytes(),raw)
                if code==2:
                    self.assertEqual(r.stdout,'');self.assertEqual(r.stderr,'error: invalid or unreadable punch-list document\n')
                else:self.assertEqual(json.loads(r.stdout),evaluate(json.loads(raw)))
            missing=Path(d)/'PRIVATE_PATH_MARKER.json'
            r=subprocess.run([sys.executable,str(script),str(missing)],capture_output=True,text=True,timeout=5)
            self.assertEqual(r.returncode,2);self.assertNotIn('PRIVATE_PATH_MARKER',r.stderr)
