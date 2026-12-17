import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from modbus_pdu import decode


class ModbusPDUTests(unittest.TestCase):
    def test_normal_functions_big_endian_and_immutable(self):
        for function in (3, 4):
            d = dict(function=function, quantity=3, pdu_hex=f'{function:02x}0600008001ffff')
            before = copy.deepcopy(d)
            r = decode(d)
            self.assertEqual(r['words'], [0, 32769, 65535])
            self.assertEqual(r['status'], 'normal')
            self.assertIsNone(r['exception_code'])
            self.assertFalse(r['request_association_verified'])
            self.assertFalse(r['device_access'])
            self.assertEqual(d, before)

    def test_exact_quantity_boundaries(self):
        for q in (1, 125):
            d = dict(function=4, quantity=q, pdu_hex='04'+f'{q*2:02X}'+'ABCD'*q)
            self.assertEqual(decode(d)['words'], [43981]*q)
            with self.assertRaises(ValueError):
                decode(dict(d, quantity=q+1))

    def test_exceptions_preserved_including_unknown_codes(self):
        for f in (3, 4):
            for code in (0, 1, 2, 4, 11, 255):
                r = decode(dict(function=f, quantity=125, pdu_hex=f'{f+128:02x}{code:02x}'))
                self.assertEqual(r['status'], 'exception')
                self.assertEqual(r['exception_code'], code)
                self.assertIsNone(r['words'])

    def test_function_count_truncation_and_trailing_bytes(self):
        for pdu in ('04020001', '8402', '03010001', '030200', '0302000100',
                    '03000001', '03040001', '830200', '03', '', '0302000103020002'):
            with self.subTest(pdu=pdu), self.assertRaises(ValueError):
                decode(dict(function=3, quantity=1, pdu_hex=pdu))

    def test_schema_and_lexical_rejections(self):
        good = dict(function=3, quantity=1, pdu_hex='03020001')
        for key, values in [('function', [True, 3.0, '3', 6, None]),
                            ('quantity', [True, 1.0, '1', 0, 126, None]),
                            ('pdu_hex', [None, [], '03 02 00 01', '03020001\n',
                                         '0x03020001', '０３０２０００１', 'GG', '00'*253])]:
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    decode(dict(good, **{key: value}))
        for bad in (None, [], {}, dict(good, extra=1)):
            with self.assertRaises(ValueError):
                decode(bad)

    def test_actual_cli_normal_exception_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'capture.json'
            command = [sys.executable, str(Path(__file__).resolve().parents[1]/'modbus_pdu.py'), str(p)]
            for raw, status in [(b'{"function":3,"quantity":1,"pdu_hex":"03020001"}', 'normal'),
                                (b'{"function":4,"quantity":1,"pdu_hex":"8402"}', 'exception')]:
                p.write_bytes(raw)
                r = subprocess.run(command, capture_output=True, text=True, timeout=10)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(json.loads(r.stdout)['status'], status)
                self.assertEqual(p.read_bytes(), raw)
            for raw in (b'private-invalid', b'\xff', b'{"secret":1,"secret":2}', b' '*4194305):
                p.write_bytes(raw)
                r = subprocess.run(command, capture_output=True, text=True, timeout=10)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, '')
                self.assertEqual(r.stderr, 'error: invalid or unreadable response document\n')
