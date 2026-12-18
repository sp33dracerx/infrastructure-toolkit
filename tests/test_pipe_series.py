from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from pipe_head_loss import calculate, calculate_series


def segment(id='a', **changes):
    s=dict(id=id,internal_diameter_m=0.1,length_m=10,darcy_friction_factor=0.02,minor_loss_coefficient=3)
    s.update(changes);return s


def document(**changes):
    s=dict(flow_m3_s=math.pi*0.1**2/2,gravity_m_s2=10,segments=[segment(),segment('b',internal_diameter_m=0.2)])
    s.update(changes);return s


class SeriesTests(unittest.TestCase):
    def test_different_diameters_and_audit(self):
        s=document();before=deepcopy(s);r=calculate_series(s)
        self.assertEqual(s,before);self.assertEqual([x['id'] for x in r['segments']],['a','b'])
        self.assertAlmostEqual(r['segments'][0]['velocity_m_s'],2)
        self.assertAlmostEqual(r['segments'][1]['velocity_m_s'],0.5)
        self.assertAlmostEqual(r['major_loss_m'],0.4125)
        self.assertAlmostEqual(r['minor_loss_m'],0.6375)
        self.assertAlmostEqual(r['total_loss_m'],1.05)
        self.assertFalse(r['topology_verified']);self.assertFalse(r['equipment_access'])

    def test_each_segment_matches_single_and_order(self):
        s=document();r=calculate_series(s)
        for row,seg in zip(r['segments'],s['segments']):
            one=calculate(dict(flow_m3_s=s['flow_m3_s'],gravity_m_s2=10,**{k:v for k,v in seg.items() if k!='id'}))
            self.assertEqual({k:v for k,v in row.items() if k!='id'},one)
        s['segments'].reverse();rev=calculate_series(s)
        self.assertEqual(rev['total_loss_m'],r['total_loss_m'])
        self.assertEqual([x['id'] for x in rev['segments']],['b','a'])

    def test_zero_flow_and_zero_length(self):
        self.assertEqual(calculate_series(document(flow_m3_s=0))['total_loss_m'],0)
        self.assertAlmostEqual(calculate_series(document(segments=[segment(length_m=0)]))['total_loss_m'],0.6)

    def test_empty_duplicate_invalid_schema(self):
        bad=[None,{},document(extra=1),document(segments=[]),document(segments={}),document(segments=[segment(),segment()]),document(segments=[segment(id='')]),document(segments=[segment(id='a b')]),document(segments=[segment(id=1)]),document(segments=[segment(extra=1)]),document(segments=[segment(flow_m3_s=1)]),document(segments=[None]),document(segments=[segment(internal_diameter_m=0)])]
        for s in bad:
            with self.subTest(s=s),self.assertRaises(ValueError):calculate_series(s)
        for key in ('flow_m3_s','gravity_m_s2'):
            for value in (True,None,'1',-1,float('nan'),float('inf')):
                with self.assertRaises(ValueError):calculate_series(document(**{key:value}))

    def test_segment_limit(self):
        s=document(segments=[segment(str(i),length_m=0,minor_loss_coefficient=0) for i in range(1000)])
        self.assertEqual(calculate_series(s)['total_loss_m'],0)
        s['segments'].append(segment('overflow'))
        with self.assertRaises(ValueError):calculate_series(s)

    def test_total_overflow_after_finite_segments(self):
        s=document(flow_m3_s=math.pi/2,segments=[segment(str(i),internal_diameter_m=1,length_m=0,minor_loss_coefficient=1e308) for i in range(2)])
        # Use finite coefficients; each loss approximately1e308, aggregate exceeds binary range.
        s['gravity_m_s2']=2
        for seg in s['segments']:
            self.assertTrue(math.isfinite(calculate(dict(flow_m3_s=s['flow_m3_s'],gravity_m_s2=2,**{k:v for k,v in seg.items() if k!='id'}))['total_loss_m']))
        with self.assertRaises(ValueError):calculate_series(s)

    def test_actual_cli_modes_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'series.json';raw=json.dumps(document());p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'pipe_head_loss.py'),str(p),'--series']
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),calculate_series(document()));self.assertEqual(p.read_text(),raw)
            for args,raw in ((cmd[:-1],raw.encode()),(cmd,b'{}'),(cmd,b'{"private":1,"private":2}'),(cmd,b'\xff'),(cmd,b'['*1500+b']'*1500)):
                p.write_bytes(raw);r=subprocess.run(args,capture_output=True,text=True)
                self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable pipe-loss document\n'))


if __name__=='__main__':unittest.main()
