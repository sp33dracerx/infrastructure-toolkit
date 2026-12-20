import json
from pathlib import Path
import random
import subprocess
import sys
import unittest
from bacnet_oid import encode, decode


class ObjectIdentifierTests(unittest.TestCase):
    def test_known_contents(self):
        self.assertEqual(encode(3, 15), 0x00c0000f)
        self.assertEqual(decode(0x00c0000f), {'object_type': 3, 'instance': 15})
        self.assertEqual(encode(8, 123), 0x0200007b)

    def test_boundaries_no_truncation(self):
        for kind, instance, packed in [(0, 0, 0), (1023, 4194303, 4294967295),
                                       (1, 0, 4194304), (0, 4194303, 4194303)]:
            self.assertEqual(encode(kind, instance), packed)
            self.assertEqual(decode(packed), {'object_type': kind, 'instance': instance})

    def test_single_bit_fields(self):
        for bit in range(32):
            fields = decode(1 << bit)
            self.assertEqual(fields, {'object_type': 1 << (bit-22) if bit >= 22 else 0,
                                     'instance': 1 << bit if bit < 22 else 0})

    def test_seeded_round_trips(self):
        rng = random.Random(0)
        for _ in range(1000):
            value = rng.randrange(1 << 32)
            fields = decode(value)
            self.assertEqual(encode(**fields), value)

    def test_strict_types_and_ranges(self):
        for value in [True, False, None, 1.0, '1', [], {}, -1, 1 << 32]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                decode(value)
        for kind, instance in [(1024, 0), (0, 4194304), (-1, 0), (0, -1), (True, 0), (0, 1.0)]:
            with self.subTest(kind=kind, instance=instance), self.assertRaises(ValueError):
                encode(kind, instance)

    def test_actual_cli(self):
        cli = Path(__file__).resolve().parents[1] / 'bacnet_oid.py'
        cases = [(['encode', '3', '15'], 0), (['decode', '4294967295'], 0),
                 (['encode', '1024', '0'], 2), (['decode', '4294967296'], 2),
                 (['decode', '-1'], 2), (['decode', '01'], 2), (['decode', '0x10'], 2),
                 (['decode', '1.0'], 2), ([], 2)]
        for args, code in cases:
            p = subprocess.run([sys.executable, str(cli), *args], capture_output=True)
            self.assertEqual(p.returncode, code, p.stderr)
            if code:
                self.assertEqual(p.stdout, b'')
            else:
                j = json.loads(p.stdout)
                self.assertFalse(j['semantic_validation'])
                self.assertFalse(j['network_access'])
                self.assertEqual(bytes.fromhex(j['contents_hex']), j['value'].to_bytes(4, 'big'))
