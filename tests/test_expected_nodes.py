import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import test_hourly_prices as fixtures
from hourly_prices import validate


START='2026-01-01T01:00:00Z'
END='2026-01-01T03:00:00Z'


class ExpectedNodeTests(unittest.TestCase):
    def test_defaults_and_declared_absent_nodes(self):
        raw=fixtures.HEADER+fixtures.ROW
        self.assertEqual(validate(raw),validate(raw,expected_nodes=None))
        nodes=['synthetic.node','absent']
        before=copy.deepcopy(nodes)
        result=validate(raw,window_start=START,window_end=END,expected_nodes=nodes)
        self.assertEqual(result['nodes'],1)
        self.assertEqual(result['window']['nodes'],[
            {'node':'absent','observed_hours':0,'missing_hours':3},
            {'node':'synthetic.node','observed_hours':1,'missing_hours':2}])
        self.assertTrue(result['window']['expected_nodes_declared'])
        self.assertFalse(result['coverage_verified'])
        self.assertEqual(nodes,before)

    def test_header_only_reports_missing_without_fabricated_prices(self):
        result=validate(fixtures.HEADER,window_start=START,window_end=START,expected_nodes=['absent'])
        self.assertEqual(result['rows'],0)
        self.assertEqual(result['nodes'],0)
        self.assertIsNone(result['price_min_usd_per_mwh'])
        self.assertIsNone(result['price_max_usd_per_mwh'])
        self.assertIsNone(result['first_interval_end_utc'])
        self.assertIsNone(result['last_interval_end_utc'])
        self.assertEqual(result['window']['nodes'],[{'node':'absent','observed_hours':0,'missing_hours':1}])
        with self.assertRaises(ValueError): validate(fixtures.HEADER)

    def test_unexpected_nodes_reject_and_order_is_deterministic(self):
        raw=fixtures.HEADER+fixtures.ROW
        with self.assertRaises(ValueError): validate(raw,window_start=START,window_end=END,expected_nodes=['other'])
        a=validate(raw,window_start=START,window_end=END,expected_nodes=['synthetic.node','absent'])
        b=validate(raw,window_start=START,window_end=END,expected_nodes=['absent','synthetic.node'])
        self.assertEqual(a,b)

    def test_invalid_universe_and_window_requirement(self):
        raw=fixtures.HEADER+fixtures.ROW
        for bad in ([],True,'node',{},['x','x'],[None],[True],[[]],[''],['a b'],['x'*65],['é']):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(raw,window_start=START,window_end=END,expected_nodes=bad)
        with self.assertRaises(ValueError): validate(raw,expected_nodes=['synthetic.node'])

    def test_universe_bounds_and_malformed_empty_input(self):
        nodes=['synthetic.node']+['n'+str(i) for i in range(4095)]
        result=validate(fixtures.HEADER+fixtures.ROW,window_start=START,window_end=START,expected_nodes=nodes)
        self.assertEqual(len(result['window']['nodes']),4096)
        self.assertEqual(sum(r['missing_hours'] for r in result['window']['nodes']),4095)
        with self.assertRaises(ValueError): validate(fixtures.HEADER,window_start=START,window_end=END,expected_nodes=nodes+['extra'])
        for bad in ('',fixtures.HEADER+'\n',fixtures.HEADER+'bad\n'):
            with self.assertRaises(ValueError): validate(bad,window_start=START,window_end=END,expected_nodes=['absent'])

    def test_actual_cli_repeated_nodes_empty_report_and_rejections(self):
        script=Path(__file__).resolve().parents[1]/'hourly_prices.py'
        args=['--window-start',START,'--window-end',END]
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'fixture.csv'
            for raw,extra,code in ((fixtures.HEADER,args+['--expected-node','absent'],0),
                                   (fixtures.HEADER+fixtures.ROW,args+['--expected-node','synthetic.node','--expected-node','absent'],0),
                                   (fixtures.HEADER+fixtures.ROW,args+['--expected-node','other'],2),
                                   (fixtures.HEADER,args+['--expected-node','x','--expected-node','x'],2),
                                   (fixtures.HEADER,['--expected-node','absent'],2)):
                path.write_text(raw)
                result=subprocess.run([sys.executable,str(script),str(path),*extra],capture_output=True)
                self.assertEqual(result.returncode,code,result.stderr)
                self.assertEqual(path.read_text(),raw)
                if code:
                    self.assertEqual(result.stdout,b'')
                    self.assertNotIn(b'synthetic.node',result.stderr)
                else: self.assertEqual(json.loads(result.stdout)['window']['nodes'][0]['missing_hours'],3)
