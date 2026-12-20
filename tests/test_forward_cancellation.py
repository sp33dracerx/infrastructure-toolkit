"""Independent sensitivity checks for anticorrelated forward cooling heat."""
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from cooling_uncertainty import estimate


def case():
    return dict(mode='standard', density_kg_m3=3600.0, cp_kj_kg_k=1.0,
                flow_m3h=3.0, delta_t_k=math.nextafter(math.nextafter(6.0, math.inf), math.inf),
                u_density_kg_m3=0.0, u_cp_kj_kg_k=0.0, u_flow_m3h=1.0,
                u_delta_t_k=math.nextafter(2.0, math.inf), properties_note='synthetic',
                flow_delta_t_correlation=-1.0, properties_independent=True)


def derivative_reference(data):
    with localcontext() as context:
        context.prec = 100
        rho, cp, flow, dt, uf, ut = [Decimal.from_float(float(data[k])) for k in
            ['density_kg_m3', 'cp_kj_kg_k', 'flow_m3h', 'delta_t_k', 'u_flow_m3h', 'u_delta_t_k']]
        return float(abs(rho*cp/Decimal(3600)*(dt*uf-flow*ut)))


class ForwardCancellationTests(unittest.TestCase):
    def test_independent_analytical_standard_case(self):
        data = dict(mode='standard', independent=True, density_kg_m3=1000,
                    cp_kj_kg_k=4, flow_m3h=36, delta_t_k=10,
                    u_density_kg_m3=10, u_cp_kj_kg_k=.04, u_flow_m3h=.36,
                    u_delta_t_k=.1, properties_note='synthetic')
        result = estimate(**data)
        self.assertEqual(result['heat_kw'], 400)
        self.assertAlmostEqual(result['combined_standard_uncertainty_kw'], 8)

    def test_rounded_ratio_equality_is_not_exact_cancellation(self):
        data = case()
        self.assertEqual(data['u_flow_m3h']/data['flow_m3h'], data['u_delta_t_k']/data['delta_t_k'])
        expected = derivative_reference(data)
        self.assertGreater(expected, 0)
        actual = estimate(**data)['combined_standard_uncertainty_kw']
        self.assertGreater(actual, 0)
        self.assertTrue(math.isclose(actual, expected, rel_tol=1e-14, abs_tol=0))
        scaled = dict(data, density_kg_m3=1000, cp_kj_kg_k=4)
        self.assertTrue(math.isclose(estimate(**scaled)['combined_standard_uncertainty_kw'],
                                     derivative_reference(scaled), rel_tol=1e-14, abs_tol=0))

    def test_genuine_cancellation_property_terms_and_extremes(self):
        data = dict(case(), delta_t_k=6, u_delta_t_k=2)
        self.assertEqual(estimate(**data)['combined_standard_uncertainty_kw'], 0)
        self.assertAlmostEqual(estimate(**dict(data, u_density_kg_m3=360))[
            'combined_standard_uncertainty_kw'], 1.8)
        self.assertAlmostEqual(estimate(**dict(data, flow_delta_t_correlation=1))[
            'combined_standard_uncertainty_kw'], 12)
        for patch in [dict(flow_m3h=1e-300, delta_t_k=1e300, u_flow_m3h=1e308, u_delta_t_k=1e308),
                      dict(flow_m3h=1e200, delta_t_k=1e-200, u_flow_m3h=5e-324, u_delta_t_k=0)]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                estimate(**dict(data, **patch))

    def test_actual_cli_positive_zero_and_invalid_correlation(self):
        script = Path(__file__).resolve().parents[1]/'cooling_uncertainty.py'
        def run(data):
            args = [sys.executable, str(script)]
            for key, value in data.items():
                if type(value) is bool:
                    if value:
                        args.append('--'+key.replace('_', '-'))
                else:
                    args.extend(['--'+key.replace('_', '-'), str(value)])
            return subprocess.run(args, capture_output=True, text=True, timeout=10)
        for data, positive in [(case(), True), (dict(case(), delta_t_k=6, u_delta_t_k=2), False)]:
            result = run(data)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, '')
            self.assertEqual(json.loads(result.stdout)['combined_standard_uncertainty_kw'] > 0, positive)
        result = run(dict(case(), flow_delta_t_correlation=-2))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()

