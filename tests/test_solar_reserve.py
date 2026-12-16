import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from solar_bess import simulate
from test_solar_bess import plan


def row(**changes):
    r = dict(seconds=3600, solar_w=0, critical_w=300, mining_w=300, reserve_wh=400)
    r.update(changes)
    return r


class ReserveTests(unittest.TestCase):
    def test_floor_losses_and_critical_priority(self):
        p = plan(initial_wh=1000, intervals=[row()]); saved = copy.deepcopy(p)
        r = simulate(p)['intervals'][0]
        self.assertEqual((r['served_critical_wh'],r['served_mining_wh'],r['final_stored_wh']), (300,0,400))
        self.assertEqual(r['conversion_loss_wh'],300)
        self.assertEqual(r['reserve_shortfall_wh'],0)
        self.assertEqual(p,saved)

    def test_reserve_can_leave_critical_unserved(self):
        r = simulate(plan(initial_wh=1000, intervals=[row(reserve_wh=800)]))['intervals'][0]
        self.assertEqual((r['served_critical_wh'],r['unserved_critical_wh'],r['served_mining_wh']), (100,200,0))
        self.assertEqual(r['final_stored_wh'],800)

    def test_below_floor_charging_and_no_fabricated_energy(self):
        r = simulate(plan(initial_wh=100, intervals=[row(),row(solar_w=1000)]))['intervals']
        self.assertEqual((r[0]['discharge_ac_wh'],r[0]['reserve_shortfall_wh']), (0,300))
        self.assertEqual((r[1]['final_stored_wh'],r[1]['reserve_shortfall_wh']), (420,0))
        for x in r:
            self.assertAlmostEqual(x['initial_stored_wh']+x['solar_wh'],x['final_stored_wh']+x['served_critical_wh']+x['served_mining_wh']+x['curtailed_solar_wh']+x['conversion_loss_wh'])

    def test_reserve_changes_and_omission_does_not_carry(self):
        a=row(reserve_wh=1000); b=row(); del b['reserve_wh']
        r=simulate(plan(initial_wh=1000, intervals=[a,b]))['intervals']
        self.assertEqual(r[0]['final_stored_wh'],1000)
        self.assertEqual(r[1]['final_stored_wh'],0)
        self.assertNotIn('reserve_wh',r[1])
        legacy=plan(); zero=copy.deepcopy(legacy)
        for x in zero['intervals']: x['reserve_wh']=0
        z=simulate(zero)
        for x in z['intervals']:
            del x['reserve_wh']; del x['reserve_shortfall_wh']
        self.assertEqual(z,simulate(legacy))

    def test_invalid_reserves_and_zero_capacity(self):
        for value in (-1,1001,True,1.5,'1',None):
            with self.subTest(value=value),self.assertRaises(ValueError):
                simulate(plan(intervals=[row(reserve_wh=value)]))
        self.assertEqual(simulate(plan(capacity_wh=0,intervals=[row(reserve_wh=0)]))['final_stored_wh'],0)

    def test_actual_cli_success_failure_and_input_immutable(self):
        script=Path(__file__).resolve().parents[1]/'solar_bess.py'
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'plan.json'
            for reserve,code in ((400,0),(1001,2)):
                raw=json.dumps(plan(initial_wh=1000,intervals=[row(reserve_wh=reserve)])).encode()
                path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True,timeout=5)
                self.assertEqual(r.returncode,code,r.stderr); self.assertEqual(path.read_bytes(),raw)
                if code: self.assertEqual(r.stdout,'')
                else: self.assertEqual(json.loads(r.stdout)['final_stored_wh'],400)
