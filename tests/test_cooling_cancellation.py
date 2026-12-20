"""Independent derivative references for correlated inverse cooling flow."""
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from cooling import balance
from cooling_flow_uncertainty import estimate


def case():
    return dict(mode='standard', heat_kw=3.0, density_kg_m3=1.0, cp_kj_kg_k=1.0,
                delta_t_k=math.nextafter(math.nextafter(6.0, math.inf), math.inf),
                u_heat_kw=1.0, u_density_kg_m3=0.0, u_cp_kj_kg_k=0.0,
                u_delta_t_k=math.nextafter(2.0, math.inf), properties_note='synthetic',
                heat_delta_t_correlation=1.0, properties_independent=True)


def derivative_reference(data):
    with localcontext() as context:
        context.prec = 100
        h, rho, cp, dt, uh, ut = [Decimal.from_float(float(data[k])) for k in
            ['heat_kw', 'density_kg_m3', 'cp_kj_kg_k', 'delta_t_k', 'u_heat_kw', 'u_delta_t_k']]
        # Opposite quotient sensitivity coefficients at correlation +1.
        return float(abs(Decimal(3600)*uh/(rho*cp*dt)
                         - Decimal(3600)*h*ut/(rho*cp*dt*dt)))


class CancellationTests(unittest.TestCase):
    def test_independent_energy_and_standard_reference(self):
        b = dict(density_kg_m3=1000, cp_kj_kg_k=4, delta_t_k=10, properties_note='synthetic')
        result = balance(**b, flow_m3h=36)
        self.assertEqual(result['heat_kw'], 400)
        self.assertEqual(balance(**b, heat_kw=400)['flow_m3h'], 36)
        r = estimate(**b, mode='standard', independent=True, heat_kw=400,
                     u_heat_kw=4, u_density_kg_m3=10, u_cp_kj_kg_k=.04, u_delta_t_k=.1)
        self.assertAlmostEqual(r['combined_standard_uncertainty_m3h'], .72)

    def test_equal_rounded_ratios_are_not_exact_cancellation(self):
        data = case()
        self.assertEqual(data['u_heat_kw']/data['heat_kw'], data['u_delta_t_k']/data['delta_t_k'])
        expected = derivative_reference(data)
        self.assertGreater(expected, 0)
        actual = estimate(**data)['combined_standard_uncertainty_m3h']
        self.assertGreater(actual, 0)
        self.assertTrue(math.isclose(actual, expected, rel_tol=1e-14, abs_tol=0))
        scaled = dict(data, density_kg_m3=1000, cp_kj_kg_k=4)
        self.assertTrue(math.isclose(estimate(**scaled)['combined_standard_uncertainty_m3h'],
                                     derivative_reference(scaled), rel_tol=1e-14, abs_tol=0))

    def test_true_cancellation_properties_and_range_rejection(self):
        data = dict(case(), delta_t_k=6.0, u_delta_t_k=2.0)
        self.assertEqual(estimate(**data)['combined_standard_uncertainty_m3h'], 0)
        self.assertAlmostEqual(estimate(**dict(data, u_density_kg_m3=.1))[
            'combined_standard_uncertainty_m3h'], 180)
        self.assertAlmostEqual(estimate(**dict(data, heat_delta_t_correlation=-1))[
            'combined_standard_uncertainty_m3h'], 1200)
        for patch in [dict(heat_kw=1e-300, delta_t_k=1e-300, u_heat_kw=1e308, u_delta_t_k=1e308),
                      dict(heat_kw=1e200, delta_t_k=1e200, u_heat_kw=5e-324, u_delta_t_k=5e-324)]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                estimate(**dict(data, **patch))

    def test_actual_cli_positive_residual_and_zero(self):
        script = Path(__file__).resolve().parents[1]/'cooling_flow_uncertainty.py'
        def run(data):
            cmd = [sys.executable, str(script)]
            for key, value in data.items():
                if type(value) is bool:
                    if value:
                        cmd.append('--'+key.replace('_', '-'))
                else:
                    cmd.extend(['--'+key.replace('_', '-'), str(value)])
            return subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        for data, positive in [(case(), True), (dict(case(), delta_t_k=6, u_delta_t_k=2), False)]:
            r = run(data)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stderr, '')
            self.assertEqual(json.loads(r.stdout)['combined_standard_uncertainty_m3h'] > 0, positive)
        r = run(dict(case(), heat_delta_t_correlation=2))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, '')


if __name__ == '__main__':
    unittest.main()
