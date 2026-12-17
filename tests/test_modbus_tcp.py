import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from modbus_tcp import inspect


def sample(transaction=1, unit=255, function=3, quantity=1, pdu='03020001'):
    return dict(transaction_id=transaction, unit_id=unit, function=function, quantity=quantity,
                adu_hex=f'{transaction:04x}0000{len(bytes.fromhex(pdu))+1:04x}{unit:02x}'+pdu)


class TCPTests(unittest.TestCase):
    def test_normal_headers_endian_values_and_immutability(self):
        for f in (3, 4):
            d = sample(0x1234, 17, f, 3, f'{f:02x}0600008001ffff')
            before = copy.deepcopy(d)
            r = inspect(d)
            self.assertEqual((r['transaction_id'], r['unit_id'], r['length']), (4660, 17, 9))
            self.assertEqual(r['protocol_id'], 0)
            self.assertEqual(r['words'], [0, 32769, 65535])
            self.assertEqual(r['status'], 'normal')
            self.assertTrue(r['request_fields_match'])
            self.assertTrue(r['mbap_structure_valid'])
            for flag in ('request_association_verified', 'authenticity_verified', 'device_access', 'transport_validated'):
                self.assertFalse(r[flag])
            self.assertEqual(d, before)

    def test_identifier_and_quantity_boundaries(self):
        for tid in (0, 65535):
            for uid in (0, 255):
                for q in (1, 125):
                    d = sample(tid, uid, 4, q, '04'+f'{2*q:02x}'+'abcd'*q)
                    self.assertEqual(inspect(d)['words'], [43981]*q)
                    self.assertEqual(len(bytes.fromhex(d['adu_hex'])), 9+q*2)

    def test_exception_preservation_and_function_association(self):
        for f in (3, 4):
            for code in (0, 2, 255):
                r = inspect(sample(function=f, pdu=f'{f+128:02x}{code:02x}'))
                self.assertEqual(r['status'], 'exception')
                self.assertEqual(r['exception_code'], code)
                self.assertIsNone(r['words'])
                self.assertEqual(r['length'], 3)
        with self.assertRaises(ValueError):
            inspect(sample(function=3, pdu='8402'))

    def test_reject_protocol_length_identifiers_and_pdu(self):
        d = sample()
        for raw in ('000100010005ff03020001', '000100000004ff03020001',
                    '000100000006ff03020001', '000100000000ff03020001',
                    '000100000002ff03020001', '0001000000feff03020001',
                    d['adu_hex'][:-2], d['adu_hex']+'00', d['adu_hex']*2,
                    '000200000005ff03020001', '0001000000050103020001',
                    '000100000005ff04020001', '000100000005ff03010001'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                inspect(dict(d, adu_hex=raw))

    def test_schema_types_and_hex_lexemes(self):
        d = sample()
        for key, values in [('transaction_id', [-1, 65536, True, 1.0, '1', None]),
                            ('unit_id', [-1, 256, True, 255.0, '255', None]),
                            ('function', [True, 3.0, '3', 6, None]),
                            ('quantity', [0, 126, True, 1.0, None]),
                            ('adu_hex', [None, [], '', '00'*8, '00'*260,
                                         d['adu_hex']+'\n', '0x'+d['adu_hex'],
                                         '00 '+d['adu_hex'], '０１'*11, 'zz'*11])]:
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    inspect(dict(d, **{key: value}))
        for bad in (None, [], {}, dict(d, extra=1), {k:v for k,v in d.items() if k != 'unit_id'}):
            with self.assertRaises(ValueError):
                inspect(bad)

    def test_actual_cli_normal_exception_and_private_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'capture.json'
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1]/'modbus_tcp.py'), str(p)]
            for d, state in ((sample(), 'normal'), (sample(pdu='8302'), 'exception')):
                raw = json.dumps(d).encode()
                p.write_bytes(raw)
                run = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(json.loads(run.stdout)['status'], state)
                self.assertEqual(p.read_bytes(), raw)
            for raw in (b'private-invalid', b'\xff', b'{"secret":1,"secret":2}', b' '*4194305,
                        json.dumps(dict(sample(), unit_id=1)).encode()):
                p.write_bytes(raw)
                run = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, '')
                self.assertEqual(run.stderr, 'error: invalid or unreadable TCP response document\n')


if __name__ == '__main__':
    unittest.main()
