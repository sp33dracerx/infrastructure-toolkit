import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import mining_efficiency as m


def fleet():
    return dict(matched_interval=True, disjoint_power=True, power_boundary='miner_ac',
                members=[dict(id='a', hashrate_th_s=100, power_w=3000),
                         dict(id='b', hashrate_th_s=300, power_w=6000)])


class FleetTests(unittest.TestCase):
    def test_ratio_of_sums_not_mean(self):
        p = fleet(); saved = copy.deepcopy(p)
        r = m.calculate_fleet(p)
        self.assertEqual((r['hashrate_th_s'], r['power_w'], r['joules_per_th']), (400,9000,22.5))
        self.assertNotEqual(r['joules_per_th'],25)
        self.assertEqual(r['status'],'complete'); self.assertEqual(p,saved)
        p['members'].reverse()
        self.assertEqual(m.calculate_fleet(p),r)

    def test_partial_pairs_not_independent_sums(self):
        p = fleet(); p['members'][1]['power_w'] = None
        r = m.calculate_fleet(p)
        self.assertEqual((r['status'],r['included_count'],r['excluded_ids']),('partial',1,['b']))
        self.assertIsNone(r['joules_per_th']); self.assertEqual(r['observed_joules_per_th'],30)
        self.assertEqual(r['hashrate_th_s'],100)
        p['members'][0]['hashrate_th_s'] = None
        r = m.calculate_fleet(p)
        self.assertEqual(r['status'],'unavailable'); self.assertIsNone(r['power_w'])

    def test_assertions_and_zero_readings(self):
        for key,status in [('matched_interval','unmatched_interval'),('disjoint_power','power_overlap_unknown')]:
            p=fleet();p[key]=False;r=m.calculate_fleet(p)
            self.assertEqual(r['status'],status);self.assertIsNone(r['observed_joules_per_th'])
        p=fleet();p['members'][0].update(hashrate_th_s=0,power_w=1000)
        self.assertAlmostEqual(m.calculate_fleet(p)['joules_per_th'],7000/300)
        for h,power,status in [(0,0,'zero_both'),(0,1,'zero_hashrate'),(1,0,'zero_power')]:
            p=fleet();p['members']=[dict(id='a',hashrate_th_s=h,power_w=power)]
            r=m.calculate_fleet(p);self.assertEqual(r['status'],status);self.assertIsNone(r['joules_per_th'])

    def test_strict_validation_and_duplicates(self):
        for key,value in [('members',[]),('members',[{}]),('matched_interval',1),('disjoint_power',None),('power_boundary','dc'),('extra',0)]:
            p=fleet();p[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):m.calculate_fleet(p)
        for key,value in [('id',''),('id','a'),('power_w',True),('hashrate_th_s',float('nan')),('power_w',-1)]:
            p=fleet();p['members'][1][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):m.calculate_fleet(p)

    def test_numeric_range_and_scaling(self):
        for scale in (1e-100,1e100):
            p=fleet()
            for row in p['members']:
                row['power_w']*=scale;row['hashrate_th_s']*=scale
            self.assertAlmostEqual(m.calculate_fleet(p)['joules_per_th'],22.5)
        p=fleet()
        for row in p['members']:row['power_w']=1e308
        with self.assertRaises(ValueError):m.calculate_fleet(p)
        p=fleet();p['members']=[dict(id='a',power_w=1e308,hashrate_th_s=5e-324)]
        with self.assertRaises(ValueError):m.calculate_fleet(p)

    def test_actual_cli_default_fleet_and_rejection(self):
        script=Path(__file__).resolve().parents[1]/'mining_efficiency.py'
        single=dict(hashrate_th_s=100,power_w=3000,matched_interval=True,power_boundary='miner_ac')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'input.json'
            for p,flags,code in [(single,[],0),(fleet(),['--fleet'],0),({},['--fleet'],2)]:
                raw=json.dumps(p).encode();path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path),*flags],capture_output=True,text=True,timeout=5)
                self.assertEqual(r.returncode,code,r.stderr);self.assertEqual(path.read_bytes(),raw)
                if code:
                    self.assertEqual(r.stdout,'');self.assertEqual(r.stderr,'error: invalid or unreadable efficiency snapshot\n')
                else:self.assertEqual(json.loads(r.stdout),m.calculate_fleet(p) if flags else m.calculate(p))
