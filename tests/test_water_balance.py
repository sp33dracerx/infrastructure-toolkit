import copy
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from water_balance import simulate


def fixture():
    return dict(capacity_l=100, initial_l=20, pump_l_s=2,
                intervals=[dict(seconds=10,inflow_l=100,demand_l=50),
                           dict(seconds=60,inflow_l=0,demand_l=100)])


class WaterBalance(unittest.TestCase):
    def test_worked_balance(self):
        r=simulate(fixture())
        self.assertEqual(r['totals'],dict(inflow_l=100,demand_l=150,served_l=100,unmet_l=50,overflow_l=20))
        self.assertEqual(r['final_l'],0)
        self.assertEqual(r['intervals'][0]['served_l'],20)
        self.assertEqual(r['intervals'][1]['served_l'],80)
        self.assertFalse(r['all_demand_served'])
        self.assertFalse(r['actuation'])

    def test_spill_precedes_withdrawal(self):
        d=dict(capacity_l=10,initial_l=10,pump_l_s=100,
               intervals=[dict(seconds=1,inflow_l=10,demand_l=20)])
        r=simulate(d)
        self.assertEqual(r['totals']['overflow_l'],10)
        self.assertEqual(r['totals']['served_l'],10)
        self.assertEqual(r['totals']['unmet_l'],10)

    def test_zero_capacity_and_pump(self):
        for d in (dict(fixture(),capacity_l=0,initial_l=0),dict(fixture(),pump_l_s=0)):
            r=simulate(d);self.assertEqual(r['totals']['served_l'],0)
            self.assertEqual(r['totals']['unmet_l'],150)

    def test_exact_capacity_no_demand_and_immutability(self):
        d=dict(capacity_l=100,initial_l=0,pump_l_s=1,intervals=[dict(seconds=1,inflow_l=100,demand_l=0)])
        before=copy.deepcopy(d);r=simulate(d)
        self.assertEqual(r['final_l'],100);self.assertEqual(r['totals']['overflow_l'],0)
        self.assertTrue(r['all_demand_served']);self.assertEqual(d,before)

    def test_deterministic_generated_conservation(self):
        rng=random.Random(19)
        d=dict(capacity_l=123,initial_l=87,pump_l_s=3,intervals=[dict(seconds=rng.randrange(1,100),
               inflow_l=rng.randrange(200),demand_l=rng.randrange(200)) for _ in range(200)])
        r=simulate(d)
        for row in r['intervals']:
            self.assertEqual(row['initial_l']+row['inflow_l'],row['final_l']+row['served_l']+row['overflow_l'])
            self.assertEqual(row['demand_l'],row['served_l']+row['unmet_l'])
            self.assertLessEqual(row['served_l'],row['pump_limit_l'])
            self.assertTrue(0<=row['final_l']<=123)
        self.assertEqual(r,simulate(d))

    def test_invalid_numbers(self):
        for key,value in [('capacity_l',True),('capacity_l',10**12+1),('initial_l',101),
                          ('initial_l',-1),('pump_l_s',1.5),('pump_l_s','2')]:
            with self.subTest(key=key),self.assertRaises(ValueError):simulate(dict(fixture(),**{key:value}))
        for key,value in [('seconds',0),('seconds',86401),('inflow_l',-1),('demand_l',False)]:
            d=fixture();d['intervals'][0][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):simulate(d)

    def test_invalid_schema(self):
        for d in (None,{},dict(fixture(),unit='gallons'),dict(fixture(),intervals=[]),
                  dict(fixture(),intervals=[None]),dict(fixture(),intervals=[{}])):
            with self.subTest(d=d),self.assertRaises(ValueError):simulate(d)

    def test_actual_cli(self):
        script=Path(__file__).resolve().parents[1]/'water_balance.py'
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'water.json'
            for raw,code in [(json.dumps(fixture()).encode(),0),(b'{}',2),(b'\xff',2),
                             (b'{"initial_l":0,"initial_l":1}',2)]:
                path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True)
                self.assertEqual(r.returncode,code,r.stderr)
                if code:self.assertEqual(r.stdout,b'')
                else:self.assertEqual(json.loads(r.stdout)['totals']['unmet_l'],50)
