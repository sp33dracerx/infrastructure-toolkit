import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from stream_balance import calculate


def sample():
    return dict(hot=dict(mass_flow_kg_s=2,cp_kj_kg_k=4,in_c=50,out_c=40,properties_note='synthetic constant property'),
                cold=dict(mass_flow_kg_s=1,cp_kj_kg_k=4,in_c=20,out_c=40,properties_note='synthetic constant property'),tolerance_kw=0)


class StreamBalanceTests(unittest.TestCase):
    def test_balanced_analytical_and_immutable(self):
        d=sample();before=copy.deepcopy(d);r=calculate(d)
        self.assertEqual((r['hot_heat_kw'],r['cold_heat_kw'],r['residual_kw']),(80,80,0))
        self.assertTrue(r['within_tolerance']);self.assertFalse(r['physical_validity_verified'])
        self.assertFalse(r['equipment_access']);self.assertEqual(d,before)

    def test_signed_residual_and_inclusive_absolute_tolerance(self):
        d=sample();d['cold']['mass_flow_kg_s']=0.5
        for tolerance,wanted in ((39.99,False),(40,True),(41,True)):
            d['tolerance_kw']=tolerance;r=calculate(d)
            self.assertEqual(r['residual_kw'],40);self.assertEqual(r['within_tolerance'],wanted)
        d['cold']['mass_flow_kg_s']=2
        self.assertEqual(calculate(d)['residual_kw'],-80)

    def test_zero_flow_and_zero_delta_are_explicit(self):
        d=sample();d['hot']['mass_flow_kg_s']=0
        self.assertEqual(calculate(d)['hot_heat_kw'],0)
        self.assertFalse(calculate(d)['within_tolerance'])
        d['cold']['out_c']=d['cold']['in_c']
        self.assertTrue(calculate(d)['within_tolerance'])

    def test_temperature_translation_and_mass_scaling(self):
        d=sample();r=calculate(d)
        for stream in ('hot','cold'):
            d[stream]['in_c']+=100;d[stream]['out_c']+=100
        self.assertEqual(calculate(d),r)
        d['hot']['mass_flow_kg_s']*=2
        self.assertEqual(calculate(d)['hot_heat_kw'],160)

    def test_schema_direction_domains_and_unrepresentable_products(self):
        for bad in (None,[],{},dict(sample(),extra=True)):
            with self.assertRaises(ValueError):calculate(bad)
        for stream,key,v in [('hot','out_c',51),('cold','out_c',19),('hot','in_c',-274),
                             ('hot','mass_flow_kg_s',-1),('cold','cp_kj_kg_k',0),
                             ('hot','properties_note',''),('cold','properties_note','x'*2001),
                             ('hot','cp_kj_kg_k',1e308),('hot','mass_flow_kg_s',5e-324)]:
            d=sample();d[stream][key]=v
            if v==5e-324:d[stream]['cp_kj_kg_k']=5e-324
            with self.subTest(key=key,v=v),self.assertRaises(ValueError):calculate(d)
        for key in ('mass_flow_kg_s','cp_kj_kg_k','in_c','out_c'):
            for v in (True,None,'1',float('nan'),float('inf'),10**1000):
                d=sample();d['hot'][key]=v
                with self.assertRaises(ValueError):calculate(d)
        for v in (-1,True,None,float('inf')):
            d=sample();d['tolerance_kw']=v
            with self.assertRaises(ValueError):calculate(d)

    def test_actual_cli_valid_mismatch_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'balance.json';cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'stream_balance.py'),str(p)]
            for d,expected in ((sample(),True),(dict(sample(),tolerance_kw=0),False)):
                if not expected:d['hot']['mass_flow_kg_s']=0
                raw=json.dumps(d).encode();p.write_bytes(raw)
                r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['within_tolerance'],expected)
                self.assertEqual(raw,p.read_bytes())
            for raw in (b'private-invalid',b'\xff',b'{"x":1,"x":2}',b' '*4194305,b'{}'):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
                self.assertEqual(r.stderr,'error: invalid or unreadable stream balance\n')
