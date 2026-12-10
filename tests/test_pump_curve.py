import json
from pathlib import Path
import subprocess
import sys
import unittest
from pump_curve import solve

CURVE = [[0, 50], [100, 30], [200, 0]]

class PumpCurveTests(unittest.TestCase):
    def test_quadratic_reference(self):
        # At Q=100, pump head=30 and system head=10+.002*100^2=30.
        p = solve(CURVE, 10, .002)['operating_point']
        self.assertAlmostEqual(p['flow_m3h'], 100)
        self.assertAlmostEqual(p['head_residual_m'], 0)

    def test_interior_linear_reference(self):
        p = solve([[0, 50], [100, 30]], 40, 0)['operating_point']
        self.assertAlmostEqual(p['flow_m3h'], 50)

    def test_static_head_above_shutoff(self):
        self.assertEqual(solve(CURVE, 60, .002)['status'], 'no_intersection_in_domain')

    def test_never_extrapolates_left(self):
        self.assertIsNone(solve([[100,30],[200,0]], 40, 0)['operating_point'])

    def test_never_extrapolates_right(self):
        self.assertIsNone(solve([[0,50],[100,30]], 10, 0)['operating_point'])

    def test_endpoints(self):
        self.assertEqual(solve(CURVE, 50, 0)['status'], 'zero_flow_boundary')
        self.assertEqual(solve(CURVE, 0, 0)['operating_point']['flow_m3h'], 200)

    def test_speed_scales_domain_but_not_static_head(self):
        a = solve(CURVE, 40, 0, .8)
        self.assertEqual(a['flow_domain_m3h'], [0,160])
        self.assertEqual(a['status'], 'no_intersection_in_domain')

    def test_scaled_point(self):
        p = solve(CURVE, 19.2, 0, .8)['operating_point']
        self.assertAlmostEqual(p['flow_m3h'],80)

    def test_invalid_curves(self):
        for c in ([], [[0,50]], [[0,50],[0,30]], [[1,30],[0,20]],
                  [[0,30],[10,40]], [[0,30],[10,30]], [[-1,30],[10,0]],
                  [[0,30],[10,-1]], [[0,30,1],[10,0]], 'bad',
                  [[True,30],[10,0]], [[0,float('nan')],[10,0]]):
            with self.subTest(curve=c), self.assertRaises(ValueError): solve(c,10,.002)

    def test_invalid_system_and_speed(self):
        for key in ('static_head_m','resistance','speed_ratio'):
            for v in (-1, float('nan'), float('inf'), True, '1'):
                args = dict(static_head_m=10,resistance=.002,speed_ratio=1)
                args[key] = v
                with self.subTest(key=key,v=v), self.assertRaises(ValueError): solve(CURVE,**args)
        with self.assertRaises(ValueError): solve(CURVE,0,0,0)

    def test_overflow_and_underflow(self):
        for c,s,k,r in [(CURVE,0,1e308,1), (CURVE,0,0,1e308), (CURVE,0,0,1e-300)]:
            with self.assertRaises(ValueError): solve(c,s,k,r)

    def test_positive_flow_is_inside_domain(self):
        for static in (0,5,10,20,30,40):
            p = solve(CURVE,static,.002)['operating_point']
            self.assertTrue(0 <= p['flow_m3h'] <= 200)
            self.assertAlmostEqual(p['pump_head_m'],p['system_head_m'])

    def test_cli(self):
        script = Path(__file__).resolve().parents[1]/'pump_curve.py'
        args=[sys.executable,str(script),'--points',json.dumps(CURVE),'--static-head-m','10','--resistance','.002']
        p=subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertAlmostEqual(json.loads(p.stdout)['operating_point']['flow_m3h'],100)
        args[3]='null'
        p=subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,'')

if __name__ == '__main__': unittest.main()
