import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from hourly_prices import validate


HEADER = 'interval_end_utc,node,price_usd_per_mwh\n'
ROW = '2026-01-01T01:00:00Z,synthetic.node,-12.500000\n'


class PriceTests(unittest.TestCase):
    def test_negative_zero_and_exact_decimal_summary(self):
        value = HEADER + ROW + '2026-01-01T02:00:00Z,synthetic.node,0\n'
        result = validate(value)
        self.assertEqual(result['rows'], 2)
        self.assertEqual(result['nodes'], 1)
        self.assertEqual(result['price_min_usd_per_mwh'], '-12.500000')
        self.assertEqual(result['price_max_usd_per_mwh'], '0.000000')
        self.assertFalse(result['coverage_verified'])
        self.assertFalse(result['source_authenticity_verified'])

    def test_sort_independence_quoted_csv_and_scoped_duplicates(self):
        a = '2026-01-01T02:00:00Z,synthetic.node,2\n'
        b = '2026-01-01T01:00:00Z,other.node,"1.000001"\n'
        self.assertEqual(validate(HEADER+a+b), validate(HEADER+b+a))
        zero = ROW.replace('-12.500000', '-0')
        plain = b.replace('1.000001', '0.000000')
        self.assertEqual(validate(HEADER+zero+plain), validate(HEADER+plain+zero))
        self.assertEqual(validate(HEADER+ROW+b)['nodes'], 2)
        with self.assertRaises(ValueError): validate(HEADER+ROW+ROW)

    def test_exact_header_rows_and_identifiers(self):
        for raw in ('', HEADER, HEADER+'\n', HEADER+ROW+'extra\n', HEADER+ROW.replace('synthetic.node',''),
                    HEADER+ROW.replace('synthetic.node','a b'), HEADER+ROW.replace('synthetic.node','x'*65),
                    HEADER.replace('node,','node,node,')+ROW, HEADER+ROW.rstrip()+',extra\n', HEADER+ROW+'"unterminated'):
            with self.subTest(raw=raw), self.assertRaises(ValueError): validate(raw)

    def test_timestamp_policy_and_price_grammar(self):
        for bad in ('2026-02-30T01:00:00Z','2026-01-01T24:00:00Z','2026-01-01T01:01:00Z',
                    '2026-01-01T01:00:00+00:00','2026-01-01T01:00:00','2026-1-1T01:00:00Z'):
            with self.assertRaises(ValueError): validate(HEADER+ROW.replace('2026-01-01T01:00:00Z',bad))
        for bad in ('NaN','Infinity','1e3','01','+1',' 1','1.0000001','1000000000',''):
            with self.assertRaises(ValueError): validate(HEADER+ROW.replace('-12.500000',bad))
        self.assertEqual(validate(HEADER+ROW.replace('-12.500000','999999999.999999'))['rows'],1)

    def test_input_bounds_and_types(self):
        for raw in (None, [], b'', True, 'x'*(4*1024*1024+1)):
            with self.assertRaises(ValueError): validate(raw)

    def test_actual_cli_success_rejection_and_immutability(self):
        script = Path(__file__).resolve().parents[1] / 'hourly_prices.py'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.csv'
            for raw, code in (((HEADER+ROW).encode(),0),(b'\xff',2),((HEADER+ROW+ROW).encode(),2)):
                path.write_bytes(raw)
                result = subprocess.run([sys.executable,str(script),str(path)],capture_output=True)
                self.assertEqual(result.returncode,code,result.stderr)
                self.assertEqual(path.read_bytes(),raw)
                if code:
                    self.assertEqual(result.stdout,b'')
                    self.assertNotIn(b'synthetic.node',result.stderr)
                else: self.assertEqual(json.loads(result.stdout),validate(HEADER+ROW))
