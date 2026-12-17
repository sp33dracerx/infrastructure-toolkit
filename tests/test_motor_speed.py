import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import motor_speed


def data(f=60, p=4, r=1755):
    return dict(frequency_hz=f, poles=p, rotor_rpm=r)


class MotorTests(unittest.TestCase):
    def test_analytical_motoring_and_immutable(self):
        d = data(); before = copy.deepcopy(d); r = motor_speed.calculate(d)
        self.assertEqual((r['synchronous_rpm'], r['slip_rpm'], r['slip_percent']), (1800, 45, 2.5))
        self.assertEqual(d, before)
        self.assertFalse(r['equipment_validated'])
        self.assertEqual(r['equipment_authorization'], 'none')

    def test_signed_zero_stall_and_supersynchronous(self):
        for rpm, percent in [(1800, 0), (0, 100), (1890, -5), (-1800, 200)]:
            self.assertEqual(motor_speed.calculate(data(r=rpm))['slip_percent'], percent)

    def test_frequency_and_pole_relationships(self):
        for f in (25, 50, 60, 400):
            for p in (2, 4, 6, 8, 1024):
                ns = motor_speed.calculate(data(f, p, 0))['synchronous_rpm']
                self.assertAlmostEqual(ns * p, 120 * f)
                self.assertAlmostEqual(motor_speed.calculate(data(2*f, p, 0))['synchronous_rpm'], 2*ns)
        self.assertAlmostEqual(motor_speed.calculate(data(60, 2, 3554))['slip_percent'], 46/36)

    def test_schema_and_numeric_rejection(self):
        for bad in (None, [], {}, dict(data(), extra=1)):
            with self.assertRaises(ValueError): motor_speed.calculate(bad)
        for key, values in [('frequency_hz', [0, -1, True, '60', None, float('nan'), float('inf')]),
                            ('poles', [0, 1, 3, 1026, 4.0, True, '4']),
                            ('rotor_rpm', [False, None, '1755', float('-inf'), float('nan')])]:
            for value in values:
                d = data(); d[key] = value
                with self.assertRaises(ValueError): motor_speed.calculate(d)

    def test_numerical_overflow_rejects_instead_of_nonfinite_json(self):
        for d in (data(1e308, 2), data(5e-324, 1024), data(1e-308, 4, 1e308), data(60, 4, 10**400)):
            with self.assertRaises(ValueError): motor_speed.calculate(d)

    def test_actual_cli_success_and_private_error(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'input.json'
            for raw, code in [(json.dumps(data()).encode(), 0), (b'{"private":1,"private":2}', 2), (b'\xff', 2), (b' ' * (4*1024*1024+1), 2), (b'{}', 2)]:
                p.write_bytes(raw)
                r = subprocess.run([sys.executable, motor_speed.__file__, str(p)], capture_output=True)
                self.assertEqual(r.returncode, code, r.stderr)
                if code == 0: self.assertEqual(json.loads(r.stdout)['slip_percent'], 2.5)
                else:
                    self.assertEqual(r.stdout, b'')
                    self.assertEqual(r.stderr, b'error: invalid or unreadable motor-speed input\n')


if __name__ == '__main__':
    unittest.main()
