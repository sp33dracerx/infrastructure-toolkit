from copy import deepcopy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from voltage_imbalance import calculate


def sample(a=462,b=463,c=455):
    return dict(v_ab_v=a,v_bc_v=b,v_ca_v=c)


class VoltageImbalanceTests(unittest.TestCase):
    def test_balanced_and_primary_example(self):
        self.assertEqual(calculate(sample(480,480,480))['max_deviation_percent'],0)
        r=calculate(sample())
        self.assertAlmostEqual(r['average_v'],460)
        self.assertAlmostEqual(r['max_deviation_v'],5)
        self.assertAlmostEqual(r['max_deviation_percent'],100*5/460)
        self.assertFalse(r['measurement_verified']);self.assertFalse(r['negative_sequence_calculated'])

    def test_permutation_and_scale_invariance(self):
        expected=calculate(sample())['max_deviation_percent']
        for values in itertools.permutations((462,463,455)):
            self.assertAlmostEqual(calculate(sample(*values))['max_deviation_percent'],expected)
        for scale in (1e-100,1000,1e100):
            r=calculate(sample(462*scale,463*scale,455*scale))
            self.assertAlmostEqual(r['max_deviation_percent'],expected)
            self.assertAlmostEqual(r['average_v']/scale,460)

    def test_asymmetric_and_immutable(self):
        s=sample(200,200,350);before=deepcopy(s);r=calculate(s)
        self.assertEqual(s,before)
        self.assertAlmostEqual(r['average_v'],250)
        self.assertAlmostEqual(r['max_deviation_percent'],40)
        self.assertNotIn('pass',r);self.assertNotIn('derating',r)

    def test_invalid_schema_and_numbers(self):
        for v in (0,-1,True,None,'480',float('nan'),float('inf'),10**400):
            with self.subTest(v=v),self.assertRaises(ValueError):calculate(sample(v))
        for s in (None,[],{},dict(sample(),phase_angle=120)):
            with self.assertRaises(ValueError):calculate(s)
        with self.assertRaises(ValueError):calculate(sample(1e308,1e-308,1))

    def test_large_balanced_finite(self):
        r=calculate(sample(1e308,1e308,1e308))
        self.assertEqual(r['average_v'],1e308)
        self.assertEqual(r['max_deviation_percent'],0)

    def test_actual_cli_and_private_rejections(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'volts.json';raw=json.dumps(sample());p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'voltage_imbalance.py'),str(p)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),calculate(sample()));self.assertEqual(p.read_text(),raw)
            for raw in (b'\xff',b'{"private":1,"private":2}',b'{}',b'['*1500+b']'*1500):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable voltage imbalance document\n'))
            p.unlink();r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable voltage imbalance document\n'))


if __name__=='__main__':unittest.main()
