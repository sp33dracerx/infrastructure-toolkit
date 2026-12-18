from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from pipe_head_loss import calculate


def sample(**changes):
    s = dict(internal_diameter_m=0.1, length_m=10, flow_m3_s=math.pi*0.1**2/4*2,
             gravity_m_s2=10, darcy_friction_factor=0.02, minor_loss_coefficient=3)
    s.update(changes)
    return s


class PipeLossTests(unittest.TestCase):
    def test_analytical_components_and_immutability(self):
        s=sample(); before=deepcopy(s); r=calculate(s)
        self.assertAlmostEqual(r['velocity_m_s'],2)
        self.assertAlmostEqual(r['major_loss_m'],0.4)
        self.assertAlmostEqual(r['minor_loss_m'],0.6)
        self.assertAlmostEqual(r['total_loss_m'],1)
        self.assertEqual(s,before)
        self.assertFalse(r['coefficients_verified']); self.assertFalse(r['equipment_access'])

    def test_fixed_coefficient_scaling(self):
        r=calculate(sample()); q=calculate(sample(flow_m3_s=sample()['flow_m3_s']*2))
        self.assertAlmostEqual(q['total_loss_m'],4*r['total_loss_m'])
        self.assertAlmostEqual(calculate(sample(length_m=20))['major_loss_m'],0.8)
        self.assertAlmostEqual(calculate(sample(darcy_friction_factor=0.04))['major_loss_m'],0.8)
        self.assertAlmostEqual(calculate(sample(internal_diameter_m=0.2))['major_loss_m'],0.4/32)
        self.assertAlmostEqual(calculate(sample(internal_diameter_m=0.2))['minor_loss_m'],0.6/16)
        self.assertAlmostEqual(calculate(sample(gravity_m_s2=20))['total_loss_m'],0.5)

    def test_zero_flow_length_and_minor_losses(self):
        r=calculate(sample(flow_m3_s=0, internal_diameter_m=1e-300))
        self.assertEqual([r[k] for k in ('velocity_m_s','major_loss_m','minor_loss_m','total_loss_m')],[0]*4)
        self.assertAlmostEqual(calculate(sample(length_m=0))['total_loss_m'],0.6)
        self.assertAlmostEqual(calculate(sample(minor_loss_coefficient=0))['total_loss_m'],0.4)
        self.assertEqual(calculate(sample(length_m=0,minor_loss_coefficient=0))['total_loss_m'],0)

    def test_exact_si_schema_and_validation(self):
        for key in sample():
            for bad in (True,None,'1',float('nan'),float('inf'),-1,10**400):
                with self.subTest(key=key,bad=bad),self.assertRaises(ValueError):calculate(sample(**{key:bad}))
        for key in ('internal_diameter_m','gravity_m_s2','darcy_friction_factor'):
            with self.assertRaises(ValueError):calculate(sample(**{key:0}))
        for bad in (None,[],{},sample(fanning_friction_factor=0.005),sample(flow_l_s=1)):
            with self.assertRaises(ValueError):calculate(bad)
        s=sample();s['fanning_friction_factor']=s.pop('darcy_friction_factor')
        with self.assertRaises(ValueError):calculate(s)

    def test_numerical_range_rejects(self):
        for s in (sample(internal_diameter_m=1e-300),sample(flow_m3_s=1e-300),
                  sample(gravity_m_s2=1e-320),sample(length_m=1e308),
                  sample(minor_loss_coefficient=1e308,flow_m3_s=1)):
            with self.assertRaises(ValueError):calculate(s)

    def test_actual_cli_private_rejection_and_input_immutable(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'input.json'; raw=json.dumps(sample()); p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'pipe_head_loss.py'),str(p)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr); self.assertEqual(json.loads(r.stdout),calculate(sample()))
            self.assertEqual(p.read_text(),raw)
            for raw in (b'\xff',b'{"private":1,"private":2}',b'{}',b'['*1500+b']'*1500,b' '*(4194305)):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable pipe-loss document\n'))
            p.unlink();r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual((r.returncode,r.stdout,r.stderr),(2,'','error: invalid or unreadable pipe-loss document\n'))


if __name__=='__main__':unittest.main()
