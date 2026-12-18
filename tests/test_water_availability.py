from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from water_balance import simulate


def fixture():
    return dict(capacity_l=100, initial_l=50, pump_l_s=1, intervals=[dict(seconds=10,inflow_l=60,demand_l=30),dict(seconds=20,inflow_l=0,demand_l=30)])


class AvailabilityTests(unittest.TestCase):
    def test_unavailable_then_recovery(self):
        s=fixture();s['intervals'][0]['pump_available']=False;before=deepcopy(s);r=simulate(s)
        self.assertEqual(s,before)
        self.assertEqual(r['intervals'][0]['served_l'],0)
        self.assertEqual(r['intervals'][0]['pump_limit_l'],0)
        self.assertIs(r['intervals'][0]['pump_available'],False)
        self.assertEqual(r['totals'],dict(inflow_l=60,demand_l=60,served_l=20,unmet_l=40,overflow_l=10))
        self.assertEqual(r['final_l'],80)

    def test_omitted_and_true_compatibility(self):
        a=simulate(fixture());s=fixture()
        for row in s['intervals']:row['pump_available']=True
        b=simulate(s)
        for row in b['intervals']:self.assertIs(row.pop('pump_available'),True)
        self.assertEqual(a,b)
        self.assertNotIn('pump_available',a['intervals'][0])

    def test_all_unavailable_and_conservation(self):
        for capacity in (0,1,100):
            s=fixture();s['capacity_l']=capacity;s['initial_l']=min(capacity,50)
            for row in s['intervals']:row['pump_available']=False
            r=simulate(s)
            self.assertEqual(r['totals']['served_l'],0)
            self.assertEqual(r['totals']['unmet_l'],60)
            self.assertEqual(s['initial_l']+60,r['final_l']+r['totals']['overflow_l'])
            for row in r['intervals']:
                self.assertEqual(row['initial_l']+row['inflow_l'],row['final_l']+row['served_l']+row['overflow_l'])

    def test_strict_boolean_and_schema(self):
        for value in (0,1,None,'false',[],{}):
            s=fixture();s['intervals'][0]['pump_available']=value
            with self.subTest(value=value),self.assertRaises(ValueError):simulate(s)
        for key in ('available','pump_available_extra'):
            s=fixture();s['intervals'][0][key]=False
            with self.assertRaises(ValueError):simulate(s)
        s=fixture();s['pump_available']=False
        with self.assertRaises(ValueError):simulate(s)

    def test_zero_rate_and_demand(self):
        s=fixture();s['pump_l_s']=0;s['intervals'][0]['pump_available']=True
        r=simulate(s);self.assertEqual(r['totals']['served_l'],0)
        s=fixture()
        for row in s['intervals']:row.update(demand_l=0,pump_available=False)
        self.assertTrue(simulate(s)['all_demand_served'])

    def test_actual_cli_and_fixed_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'water.json';s=fixture();s['intervals'][0]['pump_available']=False
            raw=json.dumps(s);p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'water_balance.py'),str(p)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),simulate(s));self.assertEqual(p.read_text(),raw)
            s['intervals'][0]['pump_available']=0;p.write_text(json.dumps(s));r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable water balance document\n'))


if __name__=='__main__':unittest.main()
