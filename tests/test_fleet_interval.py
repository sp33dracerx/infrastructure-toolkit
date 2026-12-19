import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import test_fleet_compare as fixtures
from fleet_compare import compare


class IntervalTests(unittest.TestCase):
    def test_boundary_default_immutability_and_hardware_mode(self):
        value = fixtures.document()
        before = copy.deepcopy(value)
        plain = compare(value)
        bound = plain['elapsed_microseconds']
        self.assertEqual(compare(value, maximum_elapsed_microseconds=bound), plain)
        self.assertEqual(compare(value, maximum_elapsed_microseconds=None), plain)
        self.assertEqual(compare(value, maximum_elapsed_microseconds=bound+1), plain)
        self.assertEqual(value, before)
        with self.assertRaises(ValueError): compare(value, maximum_elapsed_microseconds=bound-1)
        row = compare(value, include_hardware_errors=True, maximum_elapsed_microseconds=bound)['devices'][0]
        self.assertEqual(row['hardware_errors_state'], 'unknown')
        self.assertFalse(plain['timestamps_verified'])

    def test_one_microsecond_and_integer_range(self):
        value = fixtures.document()
        value['after']['observed_at'] = '2026-01-01T00:00:00.000001+00:00'
        self.assertEqual(compare(value, maximum_elapsed_microseconds=1)['elapsed_microseconds'], 1)
        self.assertEqual(compare(value, maximum_elapsed_microseconds=2**63-1)['elapsed_microseconds'], 1)
        for stamp in ('2026-01-01T00:00:00.000002Z', '2026-01-02T00:00:00Z'):
            value['after']['observed_at'] = stamp
            with self.assertRaises(ValueError): compare(value, maximum_elapsed_microseconds=1)
        value['after']['observed_at'] = value['before']['observed_at']
        with self.assertRaises(ValueError): compare(value, maximum_elapsed_microseconds=1)

    def test_invalid_bounds_are_not_coerced(self):
        for bad in (True, False, 0, -1, 1.0, '1', [], {}, 2**63):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                compare(fixtures.document(), maximum_elapsed_microseconds=bad)

    def test_actual_cli_integer_policy_and_no_partial_output(self):
        script = Path(__file__).resolve().parents[1] / 'fleet_compare.py'
        value = fixtures.document()
        bound = compare(value)['elapsed_microseconds']
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.json'
            raw = json.dumps(value).encode()
            path.write_bytes(raw)
            for option, code in ((str(bound), 0), (str(bound-1), 2), ('0', 2), ('-1', 2), ('1.0', 2), ('True', 2), (str(2**63), 2)):
                result = subprocess.run([sys.executable, str(script), str(path), '--maximum-elapsed-microseconds', option], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code: self.assertEqual(result.stdout, b'')
                else: self.assertEqual(json.loads(result.stdout), compare(value))
                self.assertEqual(path.read_bytes(), raw)
