import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import test_fleet_compare as fixtures
from fleet_compare import compare


class HardwareTests(unittest.TestCase):
    def test_default_and_zero_boundary(self):
        value = fixtures.document()
        self.assertEqual(compare(value), compare(value, include_hardware_errors=False))
        for snap in value.values():
            snap['devices'][0]['hardware_errors'] = 2**63-1
        row = compare(value, include_hardware_errors=True)['devices'][0]
        self.assertEqual(row['hardware_errors_delta'], 0)
        self.assertEqual(row['hardware_errors_state'], 'compared')
        with self.assertRaises(ValueError): compare(value)

    def test_missing_null_and_decrease_are_not_deltas(self):
        for old, new, expected in ((None, 2, 'unknown'), (1, None, 'unknown'), (8, 3, 'counter_decreased')):
            value = fixtures.document()
            value['before']['devices'][0]['hardware_errors'] = old
            value['after']['devices'][0]['hardware_errors'] = new
            row = compare(value, include_hardware_errors=True)['devices'][0]
            self.assertEqual(row['hardware_errors_state'], expected)
            self.assertIsNone(row['hardware_errors_delta'])
            self.assertEqual(row['accepted_delta'], 15)
        row = compare(fixtures.document(), include_hardware_errors=True)['devices'][0]
        self.assertEqual(row['hardware_errors_state'], 'unknown')

    def test_identity_epoch_share_gates_and_no_mutation(self):
        for field, val, expected in (('generation','other','replaced'), ('counter_epoch','next','declared_reset'), ('accepted',0,'counter_decreased')):
            value = fixtures.document()
            value['before']['devices'][0]['hardware_errors'] = 2
            value['after']['devices'][0].update(hardware_errors=5)
            value['after']['devices'][0][field] = val
            before = copy.deepcopy(value)
            row = compare(value, include_hardware_errors=True)['devices'][0]
            self.assertEqual(row['hardware_errors_state'], expected)
            self.assertIsNone(row['hardware_errors_delta'])
            self.assertEqual(value, before)
        value['after']['observed_at'] = value['before']['observed_at']
        with self.assertRaises(ValueError): compare(value, include_hardware_errors=True)

    def test_addition_absence_and_growth(self):
        value = fixtures.document()
        value['before']['devices'][0]['hardware_errors'] = 0
        value['after']['devices'][0]['hardware_errors'] = 7
        self.assertEqual(compare(value, include_hardware_errors=True)['devices'][0]['hardware_errors_delta'], 7)
        value['after']['devices'][0]['id'] = 'another'
        rows = compare(value, include_hardware_errors=True)['devices']
        self.assertEqual([r['hardware_errors_state'] for r in rows], ['added', 'absent_after'])
        self.assertTrue(all(r['hardware_errors_delta'] is None for r in rows))

    def test_strict_option_and_counts(self):
        for flag in (None, 0, 1, [], 'yes'):
            with self.assertRaises(ValueError): compare(fixtures.document(), include_hardware_errors=flag)
        for bad in (True, -1, 2**63, 1.0, '1', [], {}):
            value = fixtures.document()
            value['before']['devices'][0]['hardware_errors'] = bad
            with self.assertRaises(ValueError): compare(value, include_hardware_errors=True)

    def test_actual_cli_success_rejection_immutable_input(self):
        script = Path(__file__).resolve().parents[1] / 'fleet_compare.py'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.json'
            value = fixtures.document()
            raw = json.dumps(value).encode()
            path.write_bytes(raw)
            result = subprocess.run([sys.executable, str(script), '--include-hardware-errors', str(path)], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), compare(value, include_hardware_errors=True))
            self.assertEqual(path.read_bytes(), raw)
            value['after']['devices'][0]['hardware_errors'] = -1
            path.write_text(json.dumps(value))
            result = subprocess.run([sys.executable, str(script), '--include-hardware-errors', str(path)], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b'')
