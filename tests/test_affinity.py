import json
from pathlib import Path
import subprocess
import sys
import unittest

from affinity import estimate

BASE = dict(rpm_from=1800, rpm_to=1440, flow=100, head=30, shaft_kw=15)
ROOT = Path(__file__).resolve().parents[1]


class AffinityTests(unittest.TestCase):
    def test_reference_case(self):
        t = estimate(**BASE)['target']
        self.assertAlmostEqual(t['flow'], 80)
        self.assertAlmostEqual(t['head'], 19.2)
        self.assertAlmostEqual(t['shaft_kw'], 7.68)
        self.assertIsNone(t['electrical_input_kw'])

    def test_identity(self):
        t = estimate(**dict(BASE, rpm_to=1800))['target']
        self.assertEqual((t['flow'], t['head'], t['shaft_kw']), (100, 30, 15))

    def test_round_trip(self):
        t = estimate(**BASE)['target']
        r = estimate(rpm_from=1440, rpm_to=1800, flow=t['flow'], head=t['head'], shaft_kw=t['shaft_kw'])['target']
        for k in ('flow', 'head', 'shaft_kw'):
            self.assertAlmostEqual(r[k], BASE[k])

    def test_electrical_input_is_distinct(self):
        t = estimate(**BASE, motor_efficiency=.9, drive_efficiency=.96)['target']
        self.assertAlmostEqual(t['electrical_input_kw'], 8.88888888888889)

    def test_units_retained_without_conversion(self):
        for flow_unit in ('m3/h', 'L/s', 'US-gpm'):
            for head_unit in ('m', 'ft'):
                t = estimate(**BASE, flow_unit=flow_unit, head_unit=head_unit)['target']
                self.assertEqual(t['flow_unit'], flow_unit)
                self.assertEqual(t['head_unit'], head_unit)
                self.assertAlmostEqual(t['flow'], 80)

    def test_bad_units(self):
        for key, value in [('flow_unit', 'gpm'), ('head_unit', 'psi')]:
            with self.assertRaises(ValueError): estimate(**BASE, **{key: value})

    def test_invalid_values(self):
        for key in BASE:
            for value in (0, -1, float('nan'), float('inf'), True, None, 'bad'):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    estimate(**dict(BASE, **{key: value}))

    def test_efficiency_validation(self):
        for extra in ({'motor_efficiency': .9}, {'drive_efficiency': .95},
                      {'motor_efficiency': 90, 'drive_efficiency': .95},
                      {'motor_efficiency': .9, 'drive_efficiency': 0}):
            with self.assertRaises(ValueError): estimate(**BASE, **extra)

    def test_extreme_ranges_fail_explicitly(self):
        for extra in ({'rpm_from': 1e-300, 'rpm_to': 1e300},
                      {'rpm_from': 1e300, 'rpm_to': 1e-300},
                      {'shaft_kw': 1e308, 'rpm_to': 3600}):
            with self.assertRaises(ValueError): estimate(**dict(BASE, **extra))

    def test_limitation_always_present(self):
        self.assertIn('Static head', ' '.join(estimate(**BASE)['limitations']))
        self.assertIn('corresponding-point', estimate(**BASE)['model'])

    def test_real_cli(self):
        p = subprocess.run([sys.executable, str(ROOT/'affinity.py'), '--rpm-from', '1800',
            '--rpm-to', '1440', '--flow', '100', '--head', '30', '--shaft-kw', '15'],
            capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertAlmostEqual(json.loads(p.stdout)['target']['shaft_kw'], 7.68)

    def test_cli_rejects_nan(self):
        p = subprocess.run([sys.executable, str(ROOT/'affinity.py'), '--rpm-from', 'nan',
            '--rpm-to', '1440', '--flow', '100', '--head', '30', '--shaft-kw', '15'],
            capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stdout, '')


if __name__ == '__main__': unittest.main()
