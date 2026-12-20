import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from maintenance_due import evaluate


def task(key, interval, **changes):
    row=dict(id=key,asset='pump',interval_days=interval,last_completed='2024-02-28',evidence='record')
    row.update(changes)
    return row


def plan():
    return dict(as_of='2024-03-01',tasks=[task('overdue',1),task('today',2),
                                       task('tomorrow',3),task('edge',9),task('outside',10)])


class DueSoonTests(unittest.TestCase):
    def test_inclusive_horizon_preserves_due_and_overdue(self):
        p=plan();p['due_soon_days']=7;saved=copy.deepcopy(p)
        result=evaluate(p)
        states={r['id']:r['state'] for r in result['tasks']}
        self.assertEqual(states,dict(overdue='overdue',today='due',tomorrow='due_soon',edge='due_soon',outside='scheduled'))
        self.assertEqual(result['due_soon_days'],7);self.assertEqual(p,saved)

    def test_zero_window_and_legacy_output_parity(self):
        p=plan();legacy=evaluate(p)
        self.assertNotIn('due_soon_days',legacy)
        p['due_soon_days']=0;result=evaluate(p)
        self.assertEqual(result.pop('due_soon_days'),0)
        self.assertEqual(result,legacy)
        self.assertEqual([r['state'] for r in result['tasks']].count('due_soon'),0)

    def test_missing_completion_or_evidence_remains_unknown(self):
        p=dict(as_of='2024-03-01',due_soon_days=36500,tasks=[task('a',3,evidence=None),
                  task('b',3,last_completed=None),task('c',3,last_completed=None,evidence=None)])
        for row in evaluate(p)['tasks']:
            self.assertEqual(row['state'],'unknown');self.assertIsNone(row['due_date']);self.assertIsNone(row['days_until_due'])

    def test_year_and_calendar_bounds_without_horizon_overflow(self):
        p=dict(as_of='2024-12-31',due_soon_days=1,tasks=[task('a',2,last_completed='2024-12-30')])
        row=evaluate(p)['tasks'][0]
        self.assertEqual((row['due_date'],row['days_until_due'],row['state']),('2025-01-01',1,'due_soon'))
        p.update(as_of='9999-12-30',due_soon_days=36500,tasks=[task('a',1,last_completed='9999-12-30')])
        self.assertEqual(evaluate(p)['tasks'][0]['state'],'due_soon')
        p['tasks'][0]['interval_days']=2
        with self.assertRaises(ValueError):evaluate(p)

    def test_strict_window_validation_and_existing_validation(self):
        for value in (-1,36501,True,1.5,'7',None,[],{}):
            p=plan();p['due_soon_days']=value
            with self.subTest(value=value),self.assertRaises(ValueError):evaluate(p)
        p=plan();p['due_soon_days']=7;p['extra']=1
        with self.assertRaises(ValueError):evaluate(p)
        p=plan();p['due_soon_days']=7;p['tasks'][0]['last_completed']='2024-03-02'
        with self.assertRaises(ValueError):evaluate(p)

    def test_actual_cli_optional_default_rejection_and_input_immutable(self):
        script=Path(__file__).resolve().parents[1]/'maintenance_due.py'
        soon=plan();soon['due_soon_days']=7;bad=plan();bad['due_soon_days']=True
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'plan.json'
            for p,code in ((plan(),0),(soon,0),(bad,2)):
                raw=json.dumps(p).encode();path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True,timeout=5)
                self.assertEqual(r.returncode,code,r.stderr);self.assertEqual(path.read_bytes(),raw)
                if code:
                    self.assertEqual(r.stdout,'');self.assertEqual(r.stderr,'error: invalid or unreadable maintenance plan\n')
                else:self.assertEqual(r.stdout,json.dumps(evaluate(p),indent=2,allow_nan=False)+'\n')
