import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import test_hourly_prices as fixtures
from hourly_prices import validate


START = '2026-01-01T01:00:00Z'
END = '2026-01-01T03:00:00Z'


class WindowTests(unittest.TestCase):
    def test_default_unchanged_and_inclusive_gap_counts(self):
        raw = fixtures.HEADER + fixtures.ROW
        self.assertEqual(validate(raw), validate(raw, window_start=None, window_end=None))
        result = validate(raw, window_start=START, window_end=END)
        self.assertEqual(result['window']['expected_hours_per_observed_node'], 3)
        self.assertEqual(result['window']['nodes'], [{'node':'synthetic.node', 'observed_hours':1, 'missing_hours':2}])
        self.assertFalse(result['coverage_verified'])
        self.assertEqual(result['window']['end_utc'], END)

    def test_complete_single_hour_order_and_multiple_nodes(self):
        a = fixtures.ROW
        b = a.replace('synthetic.node','another')
        raw = fixtures.HEADER+a+b
        result = validate(raw, window_start=START, window_end=START)
        self.assertEqual([r['node'] for r in result['window']['nodes']], ['another','synthetic.node'])
        self.assertTrue(all(r['missing_hours']==0 for r in result['window']['nodes']))
        self.assertEqual(result,validate(fixtures.HEADER+b+a,window_start=START,window_end=START))

    def test_boundaries_outside_and_leap_window_cap(self):
        raw = fixtures.HEADER+fixtures.ROW
        for start,end in ((END,START), ('2026-01-01T02:00:00Z',END),
                          ('2025-12-31T23:00:00Z','2026-01-01T00:00:00Z')):
            with self.assertRaises(ValueError): validate(raw,window_start=start,window_end=end)
        result=validate(raw,window_start='2025-01-01T00:00:00Z',window_end=START)
        self.assertEqual(result['window']['expected_hours_per_observed_node'],8762)
        raw=fixtures.HEADER+fixtures.ROW.replace(START,'2024-01-01T00:00:00Z')
        self.assertEqual(validate(raw,window_start='2024-01-01T00:00:00Z',window_end='2024-12-31T23:00:00Z')['window']['expected_hours_per_observed_node'],8784)
        with self.assertRaises(ValueError): validate(raw,window_start='2024-01-01T00:00:00Z',window_end='2025-01-01T00:00:00Z')

    def test_paired_strict_hourly_utc_options(self):
        raw=fixtures.HEADER+fixtures.ROW
        for bad in (None,True,1,[],START.replace('Z','+00:00'),START.replace(':00:00',':01:00'),'2026-02-30T01:00:00Z'):
            with self.subTest(bad=bad), self.assertRaises(ValueError): validate(raw,window_start=bad,window_end=END)
        with self.assertRaises(ValueError): validate(raw,window_start=START)

    def test_actual_cli_defaults_gap_report_errors_and_source_immutability(self):
        script=Path(__file__).resolve().parents[1]/'hourly_prices.py'
        raw=(fixtures.HEADER+fixtures.ROW).encode()
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'fixture.csv'
            path.write_bytes(raw)
            for extra,code in (([],0),(['--window-start',START,'--window-end',END],0),(['--window-start',START],2),(['--window-start',END,'--window-end',START],2)):
                result=subprocess.run([sys.executable,str(script),str(path),*extra],capture_output=True)
                self.assertEqual(result.returncode,code,result.stderr)
                self.assertEqual(path.read_bytes(),raw)
                if code: self.assertEqual(result.stdout,b'')
                elif extra: self.assertEqual(json.loads(result.stdout)['window']['nodes'][0]['missing_hours'],2)
                else: self.assertEqual(json.loads(result.stdout),validate(raw.decode()))
