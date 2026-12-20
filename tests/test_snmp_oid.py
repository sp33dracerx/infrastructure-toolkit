"""Synthetic numeric OID boundaries and actual CLI checks."""
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

from snmp_oid import MAX_TEXT, parse_oid


class OIDTests(unittest.TestCase):
    def test_known_numeric_sequences(self):
        for text, expected in [('0.0', (0, 0)), ('0.39', (0, 39)),
                               ('1.39', (1, 39)), ('2.40', (2, 40)),
                               ('2.4294967295', (2, 4294967295)),
                               ('1.3.6.1.4.1.0', (1, 3, 6, 1, 4, 1, 0))]:
            with self.subTest(text=text):
                self.assertEqual(parse_oid(text), expected)

    def test_root_second_and_unsigned_bounds(self):
        for text in ['3.0', '4294967295.0', '0.40', '1.40',
                     '2.4294967296', '2.0.4294967296']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_oid(text)
        self.assertEqual(parse_oid('2.0.4294967295'), (2, 0, 4294967295))

    def test_exact_arc_and_text_limits(self):
        largest = '2.' + '.'.join(['4294967295'] * 127)
        self.assertEqual(len(largest), 1398)
        self.assertEqual(MAX_TEXT, 1398)
        self.assertEqual(parse_oid(largest), (2,) + (4294967295,) * 127)
        self.assertEqual(len(parse_oid('0.' + '.'.join(['0'] * 127))), 128)
        for text in ['2', '2.' + '.'.join(['0'] * 128), largest + '0',
                     '2.' + '9' * 100000]:
            with self.subTest(length=len(text)), self.assertRaises(ValueError):
                parse_oid(text)

    def test_strict_text_and_input_types(self):
        invalid = ['', '.1.3', '1.3.', '1..3', '01.3', '1.03', '+1.3',
                   '1.+3', '1.-1', '1.3\n', ' 1.3', '1.3 ', '1. 3',
                   '1.٣', '１.3', '1.3\x00', '1e0.3', '1/3', 'iso.3',
                   'urn:oid:1.3', '1.00000000000', None, True, 13, 1.3,
                   b'1.3', [1, 3], {'oid': '1.3'}]
        for value in invalid:
            with self.subTest(value=repr(value)), self.assertRaises(ValueError):
                parse_oid(value)

    def test_seeded_canonical_round_trips(self):
        rng = random.Random(73)
        for _ in range(1000):
            root = rng.randrange(3)
            arcs = (root, rng.randrange(40 if root < 2 else 2**32))
            arcs += tuple(rng.randrange(2**32) for _ in range(rng.randrange(127)))
            text = '.'.join(map(str, arcs))
            self.assertEqual(parse_oid(text), arcs)
            self.assertEqual('.'.join(map(str, parse_oid(text))), text)

    def test_actual_cli_success_rejection_and_help(self):
        script = Path(__file__).resolve().parents[1] / 'snmp_oid.py'
        def run(*args):
            return subprocess.run([sys.executable, str(script), *args],
                                  capture_output=True, text=True, timeout=10)
        success = run('2.40.0')
        self.assertEqual(success.returncode, 0, success.stderr)
        self.assertEqual(success.stderr, '')
        self.assertEqual(json.loads(success.stdout), {
            'schema_version': 1, 'oid': '2.40.0', 'arcs': [2, 40, 0],
            'arc_count': 3, 'assignment_verified': False, 'network_access': False})
        for text in ['1.40', '2.4294967296', '2.0.private-marker',
                     '1.3\n', '2.' + '.'.join(['0'] * 128)]:
            rejected = run(text)
            self.assertEqual(rejected.returncode, 2)
            self.assertEqual(rejected.stdout, '')
            self.assertEqual(rejected.stderr, 'error: invalid numeric OID\n')
        self.assertEqual(run('--help').returncode, 0)
        self.assertEqual(run().returncode, 2)


if __name__ == '__main__':
    unittest.main()
