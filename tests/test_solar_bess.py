import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from solar_bess import simulate


def plan(**changes):
    p = dict(capacity_wh=1000, initial_wh=0, charge_w=1000, discharge_w=1000,
             charge_efficiency_bp=8000, discharge_efficiency_bp=5000,
             intervals=[dict(seconds=3600, solar_w=1000, critical_w=0, mining_w=0),
                        dict(seconds=3600, solar_w=0, critical_w=300, mining_w=300)])
    p.update(changes)
    return p


class SolarTests(unittest.TestCase):
    def test_losses_priority_and_state_carry(self):
        p = plan()
        saved = copy.deepcopy(p)
        result = simulate(p)
        a, b = result['intervals']
        self.assertEqual(a['final_stored_wh'], 800)
        self.assertEqual(b['served_critical_wh'], 300)
        self.assertEqual(b['served_mining_wh'], 100)
        self.assertEqual(b['unserved_mining_wh'], 200)
        self.assertEqual(result['final_stored_wh'], 0)
        self.assertEqual(a['conversion_loss_wh'] + b['conversion_loss_wh'], 600)
        self.assertEqual(p, saved)

    def test_power_capacity_and_zero_storage(self):
        for changes, expected in ((dict(charge_w=100), 80), (dict(capacity_wh=200), 200),
                                  (dict(capacity_wh=0), 0)):
            r = simulate(plan(**changes))['intervals'][0]
            self.assertEqual(r['final_stored_wh'], expected)
        r = simulate(plan(initial_wh=1000, discharge_w=100))['intervals'][1]
        self.assertEqual(r['served_critical_wh'], 100)
        self.assertEqual(r['unserved_critical_wh'], 200)
        self.assertEqual(r['served_mining_wh'], 0)

    def test_surplus_and_subhour_conservation(self):
        p = plan(initial_wh=900, intervals=[dict(seconds=900, solar_w=2000, critical_w=200, mining_w=400)])
        r = simulate(p)['intervals'][0]
        self.assertEqual(r['charge_ac_wh'], 125)
        self.assertEqual(r['curtailed_solar_wh'], 225)
        self.assertEqual(r['discharge_ac_wh'], 0)
        self.assertEqual(r['initial_stored_wh'] + r['solar_wh'], r['final_stored_wh'] + r['served_critical_wh'] + r['served_mining_wh'] + r['curtailed_solar_wh'] + r['conversion_loss_wh'])

    def test_solar_only_and_unity_efficiency(self):
        r = simulate(plan(capacity_wh=0, intervals=[dict(seconds=3600, solar_w=150, critical_w=200, mining_w=200)]))['intervals'][0]
        self.assertEqual((r['served_critical_wh'], r['unserved_critical_wh'], r['served_mining_wh']), (150, 50, 0))
        r = simulate(plan(charge_efficiency_bp=10000, discharge_efficiency_bp=10000))
        self.assertEqual(r['final_stored_wh'], 400)

    def test_validation(self):
        for key, value in [('initial_wh',1001), ('capacity_wh',-1), ('charge_w',True),
                           ('discharge_w',1.5), ('charge_efficiency_bp',0), ('discharge_efficiency_bp',10001),
                           ('intervals',[]), ('intervals',[{}]), ('extra',1)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                simulate(plan(**{key:value}))
        for key, value in [('seconds',0), ('seconds',86401), ('solar_w',-1), ('mining_w',10**9+1), ('critical_w','1')]:
            row = dict(seconds=3600, solar_w=1, critical_w=1, mining_w=1)
            row[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                simulate(plan(intervals=[row]))

    def test_actual_cli_and_immutable_input(self):
        script = Path(__file__).resolve().parents[1] / 'solar_bess.py'
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'plan.json'
            for raw, code in [(json.dumps(plan()).encode(),0), (b'{"capacity_wh":1,"capacity_wh":2}',2), (b'{}',2), (b'\xff',2)]:
                path.write_bytes(raw)
                r = subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True)
                self.assertEqual(r.returncode,code,r.stderr)
                self.assertEqual(path.read_bytes(),raw)
                if code: self.assertEqual(r.stdout,'')
                else: self.assertEqual(json.loads(r.stdout)['final_stored_wh'],0)


if __name__ == '__main__':
    unittest.main()
