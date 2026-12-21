"""Independent high-precision terminal-temperature fixtures; synthetic only."""
import copy
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from heat_exchanger import calculate


def scenario(layout, hi=80, ho=50, ci=20, co=40, heat=100):
    return dict(arrangement=layout, hot_in_c=hi, hot_out_c=ho,
                cold_in_c=ci, cold_out_c=co, heat_kw=heat)


def oracle(d):
    with localcontext() as ctx:
        ctx.prec = 100
        hi, ho, ci, co = [Decimal.from_float(float(d[k])) for k in
                         ('hot_in_c', 'hot_out_c', 'cold_in_c', 'cold_out_c')]
        a, b = (hi-co, ho-ci) if d['arrangement'] == 'counterflow' else (hi-ci, ho-co)
        mean = a if a == b else (a-b)/(a.ln()-b.ln())
        return [float(a), float(b)], float(mean), float(Decimal(d['heat_kw'])/mean)


class ExchangerAuditTests(unittest.TestCase):
    def test_high_precision_terminal_grid(self):
        cases = []
        for a in (1, 20, 40, 40.0000000001, 1e100):
            for b in (1, 20, 40):
                # Strict stream directions and arbitrary positive end approaches.
                cases.append(scenario('counterflow', a+b+1, b, 0, b+1))
        for rise in (1, 4, 10):
            for b in (1, 20, 40):
                cases.append(scenario('parallel', b+2*rise, b+rise, 0, rise))
        for d in cases:
            before = copy.deepcopy(d)
            with self.subTest(d=d):
                ends, mean, ua = oracle(d)
                r = calculate(d)
                self.assertEqual(r['terminal_differences_k'], ends)
                self.assertTrue(math.isclose(r['lmtd_k'], mean, rel_tol=3e-14))
                self.assertTrue(math.isclose(r['ua_kw_per_k'], ua, rel_tol=3e-14))
                self.assertLessEqual(min(ends), r['lmtd_k'])
                self.assertLessEqual(r['lmtd_k'], max(ends))
                self.assertFalse(r['physical_validity_verified'])
                self.assertFalse(r['equipment_access'])
                self.assertEqual(d, before)

    def test_limit_translation_and_duty_scaling(self):
        for d in (scenario('counterflow', 80, 60),
                  scenario('counterflow', 80, 60.0000000001),
                  scenario('parallel')):
            original = calculate(d)
            shifted = dict(d, **{k:d[k]+32 for k in
                           ('hot_in_c', 'hot_out_c', 'cold_in_c', 'cold_out_c')})
            self.assertTrue(math.isclose(calculate(shifted)['lmtd_k'],
                                        original['lmtd_k'], rel_tol=1e-14))
            doubled = calculate(dict(d, heat_kw=200))
            self.assertEqual(doubled['lmtd_k'], original['lmtd_k'])
            self.assertEqual(doubled['ua_kw_per_k'], 2*original['ua_kw_per_k'])

    def test_cli_crossover_rejection_and_immutable_input(self):
        script = Path(__file__).resolve().parents[1]/'heat_exchanger.py'
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'synthetic.json'
            counter = scenario('counterflow', 80, 40, 20, 60)
            for d, code in ((counter, 0), (dict(counter, arrangement='parallel'), 2),
                            (scenario('counterflow', co=80), 2)):
                raw = json.dumps(d).encode(); p.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(p)],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(p.read_bytes(), raw)
                if code == 0:
                    out = json.loads(r.stdout)
                    self.assertEqual(out['lmtd_k'], 20)
                    self.assertEqual(out['ua_kw_per_k'], 5)
                    self.assertEqual(r.stderr, '')
                else:
                    self.assertEqual(r.stdout, '')
                    self.assertEqual(r.stderr, 'error: invalid or unreadable exchanger scenario\n')


if __name__ == '__main__':
    unittest.main()
