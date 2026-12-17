import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from mining_efficiency import calculate


def sample(h=100, p=3000, matched=True, boundary='miner_ac'):
    return dict(hashrate_th_s=h, power_w=p, matched_interval=matched, power_boundary=boundary)


class EfficiencyTests(unittest.TestCase):
    def test_formula_boundaries_and_immutability(self):
        for boundary in ('miner_ac', 'site_ac'):
            d = sample(boundary=boundary)
            before = copy.deepcopy(d)
            r = calculate(d)
            self.assertEqual(r['status'], 'calculated')
            self.assertEqual(r['joules_per_th'], 30)
            self.assertEqual(r['power_boundary'], boundary)
            for flag in ('measurements_verified', 'interval_match_verified', 'device_access'):
                self.assertFalse(r[flag])
            self.assertEqual(d, before)
        self.assertEqual(calculate(sample(200, 4000))['joules_per_th'], 20)

    def test_scaling_and_non_percentage_ratio(self):
        for scale in (0.001, 1, 1000000):
            self.assertAlmostEqual(calculate(sample(100*scale, 3000*scale))['joules_per_th'], 30)
        self.assertEqual(calculate(sample(100, 6000))['joules_per_th'], 60)
        self.assertEqual(calculate(sample(200, 3000))['joules_per_th'], 15)

    def test_missing_unmatched_and_zero_state_precedence(self):
        cases = [(None,None,True,'missing_both'), (None,0,True,'missing_hashrate'),
                 (0,None,True,'missing_power'), (100,3000,False,'unmatched_interval'),
                 (0,0,False,'unmatched_interval'), (0,0,True,'zero_both'),
                 (0,3000,True,'zero_hashrate'), (100,0,True,'zero_power'),
                 (None,3000,False,'missing_hashrate')]
        for h,p,m,state in cases:
            with self.subTest(state=state):
                r = calculate(sample(h,p,m))
                self.assertEqual(r['status'], state)
                self.assertIsNone(r['joules_per_th'])
                self.assertEqual(r['hashrate_th_s'], h)
                self.assertEqual(r['power_w'], p)

    def test_schema_types_and_finite_nonnegative_values(self):
        d = sample()
        for key in ('hashrate_th_s', 'power_w'):
            for value in (-1, True, '1', [], {}, float('nan'), float('inf'), 10**1000):
                with self.subTest(key=key,value=str(value)[:20]), self.assertRaises(ValueError):
                    calculate(dict(d, **{key:value}))
        for key,values in [('matched_interval',[None,1,0,'true',[]]),
                           ('power_boundary',[None,True,[],{},'dc','miner_ac '])]:
            for value in values:
                with self.assertRaises(ValueError):
                    calculate(dict(d, **{key:value}))
        for bad in (None, [], {}, dict(d, extra=1), {k:v for k,v in d.items() if k!='power_w'}):
            with self.assertRaises(ValueError):
                calculate(bad)

    def test_unrepresentable_ratios_reject_without_invented_zero(self):
        for d in (sample(5e-324, 1e308), sample(1e308, 5e-324)):
            with self.assertRaises(ValueError):
                calculate(d)
        self.assertEqual(calculate(sample(5e-324,5e-324))['joules_per_th'], 1)

    def test_actual_cli_calculated_unknown_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'snapshot.json'
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1]/'mining_efficiency.py'),str(p)]
            for d,state in ((sample(),'calculated'), (sample(p=None),'missing_power'),
                            (sample(matched=False),'unmatched_interval'), (sample(h=0),'zero_hashrate')):
                raw=json.dumps(d).encode();p.write_bytes(raw)
                r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,0,r.stderr)
                self.assertEqual(json.loads(r.stdout)['status'],state)
                self.assertEqual(p.read_bytes(),raw)
            for raw in (b'private-invalid',b'\xff',b'{"secret":1,"secret":2}',b' '*4194305,
                        json.dumps(sample(p=-1)).encode()):
                p.write_bytes(raw)
                r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,2)
                self.assertEqual(r.stdout,'')
                self.assertEqual(r.stderr,'error: invalid or unreadable efficiency snapshot\n')


if __name__ == '__main__':
    unittest.main()
