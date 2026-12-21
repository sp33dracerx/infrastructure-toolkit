"""Independent synthetic SI balances and CLI boundaries; no fluid specification."""
from fractions import Fraction
from itertools import product
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

from cooling import balance


NOTE = 'Synthetic constant properties, not a fluid specification'
SCRIPT = Path(__file__).resolve().parents[1] / 'cooling.py'


class CoolingAuditTests(unittest.TestCase):
    def test_exact_mass_flow_ledger_both_directions(self):
        # Derive independent fixtures from mass flow, not an API round trip.
        for rho, cp, dt, mass in product(
                (800, 1000, 1200), (Fraction(3, 2), 4),
                (Fraction(1, 2), 5, 20), (0, Fraction(1, 8), 1, 7)):
            volume = Fraction(mass) * 3600 / rho
            heat = mass * cp * dt
            props = dict(density_kg_m3=rho, cp_kj_kg_k=float(cp),
                         delta_t_k=float(dt), properties_note=NOTE)
            for supplied in ({'flow_m3h': float(volume)}, {'heat_kw': float(heat)}):
                with self.subTest(rho=rho, cp=cp, dt=dt, mass=mass, supplied=supplied):
                    result = balance(**props, **supplied)
                    for field, expected in (('heat_kw', heat), ('flow_m3h', volume),
                                            ('mass_flow_kg_s', mass)):
                        self.assertTrue(math.isclose(result[field], float(expected),
                                                     rel_tol=2e-14, abs_tol=0),
                                        (field, result[field], expected))
                    self.assertEqual(result['properties_note'], NOTE)
                    self.assertEqual(result['density_kg_m3'], rho)
                    self.assertEqual(result['cp_kj_kg_k'], float(cp))
                    self.assertEqual(result['delta_t_k'], float(dt))

    def test_independent_direction_and_property_sensitivity(self):
        props = dict(density_kg_m3=800, cp_kj_kg_k=2,
                     delta_t_k=10, properties_note=NOTE)
        # Fixed heat: doubled density, cp or delta-T each halves volume flow.
        self.assertAlmostEqual(balance(**props, heat_kw=40)['flow_m3h'], 9)
        for field in ('density_kg_m3', 'cp_kj_kg_k', 'delta_t_k'):
            changed = dict(props, **{field: props[field] * 2})
            with self.subTest(field=field):
                self.assertAlmostEqual(balance(**changed, heat_kw=40)['flow_m3h'], 4.5)
                self.assertAlmostEqual(balance(**changed, flow_m3h=9)['heat_kw'], 80)

    def test_numerical_failures_are_explicit_in_both_directions(self):
        props = dict(density_kg_m3=1000, cp_kj_kg_k=4,
                     delta_t_k=5, properties_note=NOTE)
        cases = [dict(flow_m3h=1e-323), dict(heat_kw=1e-323),
                 dict(flow_m3h=1e308), dict(heat_kw=1e308, density_kg_m3=1e-300),
                 dict(heat_kw=1, cp_kj_kg_k=1e308, delta_t_k=1e308),
                 dict(flow_m3h=1, cp_kj_kg_k=1e-300, delta_t_k=1e-300),
                 dict(heat_kw=1, density_kg_m3=10**400)]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                balance(**dict(props, **case))

    def test_actual_cli_directions_zero_and_rejection(self):
        args = [sys.executable, str(SCRIPT), '--density-kg-m3', '800',
                '--cp-kj-kg-k', '2', '--delta-t-k', '10', '--properties-note', NOTE]
        for option, value, expected in (('--flow-m3h', '9', (40, 9, 2)),
                                         ('--heat-kw', '40', (40, 9, 2)),
                                         ('--heat-kw', '0', (0, 0, 0))):
            with self.subTest(option=option, value=value):
                p = subprocess.run(args + [option, value], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(p.stderr, '')
                out = json.loads(p.stdout)
                for key, wanted in zip(('heat_kw', 'flow_m3h', 'mass_flow_kg_s'), expected):
                    self.assertAlmostEqual(out[key], wanted)
                self.assertEqual(out['properties_note'], NOTE)
        for extra in (['--heat-kw', '-1'], ['--heat-kw', 'nan'],
                      ['--flow-m3h', '1e-323'], ['--heat-kw', '1', '--flow-m3h', '1']):
            with self.subTest(extra=extra):
                p = subprocess.run(args + extra, capture_output=True, text=True)
                self.assertEqual(p.returncode, 2)
                self.assertEqual(p.stdout, '')
                self.assertNotIn('Traceback', p.stderr)


if __name__ == '__main__':
    unittest.main()
