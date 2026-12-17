import copy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from heat_exchanger import calculate


def sample(**changes):
    return dict(dict(arrangement='counterflow', hot_in_c=80, hot_out_c=50,
                     cold_in_c=20, cold_out_c=40, heat_kw=100), **changes)


class ExchangerTests(unittest.TestCase):
    def test_counter_and_parallel_pairing_and_ua(self):
        d=sample();before=copy.deepcopy(d)
        r=calculate(d)
        self.assertEqual(r['terminal_differences_k'],[40,30])
        self.assertAlmostEqual(r['lmtd_k'],10/math.log(4/3))
        self.assertAlmostEqual(r['ua_kw_per_k']*r['lmtd_k'],100)
        p=calculate(sample(arrangement='parallel'))
        self.assertEqual(p['terminal_differences_k'],[60,10])
        self.assertAlmostEqual(p['lmtd_k'],50/math.log(6))
        self.assertGreater(r['lmtd_k'],p['lmtd_k'])
        self.assertEqual(d,before)
        self.assertFalse(r['physical_validity_verified'])
        self.assertFalse(r['equipment_access'])

    def test_equal_and_near_equal_limit(self):
        r=calculate(sample(hot_out_c=60))
        self.assertEqual(r['lmtd_k'],40)
        self.assertEqual(r['ua_kw_per_k'],2.5)
        r=calculate(sample(hot_out_c=60.0000000001))
        self.assertTrue(40<=r['lmtd_k']<=40.0000000001)
        self.assertAlmostEqual(r['lmtd_k'],40.00000000005,places=11)

    def test_counterflow_outlet_crossover_is_allowed(self):
        d=sample(hot_in_c=80,hot_out_c=40,cold_in_c=20,cold_out_c=60)
        self.assertEqual(calculate(d)['lmtd_k'],20)
        with self.assertRaises(ValueError):
            calculate(dict(d,arrangement='parallel'))

    def test_temperature_translation_and_duty_scaling(self):
        d=sample();r=calculate(d)
        shifted=dict(d,**{k:d[k]+100 for k in ('hot_in_c','hot_out_c','cold_in_c','cold_out_c')})
        self.assertEqual(calculate(shifted)['lmtd_k'],r['lmtd_k'])
        self.assertAlmostEqual(calculate(sample(heat_kw=200))['ua_kw_per_k'],2*r['ua_kw_per_k'])

    def test_pinch_direction_and_schema_rejections(self):
        for changes in ({'cold_out_c':80},{'cold_out_c':81},{'hot_out_c':20},
                        {'hot_out_c':19},{'hot_out_c':80},{'hot_out_c':81},
                        {'cold_out_c':20},{'cold_out_c':19},{'heat_kw':0},
                        {'arrangement':'crossflow'},{'arrangement':[]},{'hot_in_c':-274}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                calculate(sample(**changes))
        for key in ('hot_in_c','hot_out_c','cold_in_c','cold_out_c','heat_kw'):
            for v in (None,True,'80',[],float('nan'),float('inf'),10**1000):
                with self.subTest(key=key),self.assertRaises(ValueError):
                    calculate(sample(**{key:v}))
        for bad in (None,[],{},dict(sample(),extra=1)):
            with self.assertRaises(ValueError):
                calculate(bad)

    def test_wide_range_and_unrepresentable_ua(self):
        r=calculate(sample(hot_in_c=1e300,hot_out_c=2,cold_in_c=0,cold_out_c=1,heat_kw=1e300))
        self.assertTrue(math.isfinite(r['lmtd_k']))
        self.assertTrue(2<=r['lmtd_k']<=1e300)
        for d in (sample(hot_in_c=2e-300,hot_out_c=1e-300,cold_in_c=0,cold_out_c=0.5e-300,heat_kw=1e308),
                  sample(hot_in_c=1e308,hot_out_c=5e307,cold_in_c=0,cold_out_c=1,heat_kw=5e-324)):
            with self.assertRaises(ValueError):
                calculate(d)

    def test_actual_cli_success_and_fixed_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'exchanger.json'
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'heat_exchanger.py'),str(p)]
            raw=json.dumps(sample()).encode();p.write_bytes(raw)
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertAlmostEqual(json.loads(r.stdout)['lmtd_k'],10/math.log(4/3))
            self.assertEqual(p.read_bytes(),raw)
            for raw in (b'private-invalid',b'\xff',b'{"secret":1,"secret":2}',b' '*4194305,
                        json.dumps(sample(cold_out_c=80)).encode()):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,2)
                self.assertEqual(r.stdout,'')
                self.assertEqual(r.stderr,'error: invalid or unreadable exchanger scenario\n')


if __name__=='__main__':
    unittest.main()
