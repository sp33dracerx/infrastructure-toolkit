import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from pump_power import calculate


def fixture():
    return dict(flow_m3_s=0.01, head_m=10, density_kg_m3=1000, gravity_m_s2=10,
                pump_efficiency=0.5, motor_efficiency=0.8, drive_efficiency=0.5)


class PumpPower(unittest.TestCase):
    def test_analytical_stages_and_losses(self):
        r = calculate(fixture())
        self.assertEqual([r[k] for k in ('hydraulic_w','shaft_w','motor_input_w','electrical_input_w')],
                         [1000,2000,2500,5000])
        self.assertEqual([r[k] for k in ('pump_loss_w','motor_loss_w','drive_loss_w','total_loss_w')],
                         [1000,500,2500,4000])
        self.assertFalse(r['operating_point_verified'])

    def test_identity_efficiency(self):
        d=fixture()
        for key in ('pump_efficiency','motor_efficiency','drive_efficiency'):d[key]=1
        r=calculate(d)
        self.assertEqual(r['hydraulic_w'],r['electrical_input_w'])
        self.assertEqual(r['total_loss_w'],0)

    def test_linearity_and_immutable_inputs(self):
        d=fixture();before=copy.deepcopy(d);base=calculate(d)['electrical_input_w']
        self.assertEqual(d,before)
        for key in ('flow_m3_s','head_m','density_kg_m3','gravity_m_s2'):
            changed=dict(d);changed[key]*=2
            self.assertEqual(calculate(changed)['electrical_input_w'],base*2)

    def test_zero_hydraulic_is_not_zero_electric(self):
        for key in ('flow_m3_s','head_m'):
            d=fixture();d[key]=0;r=calculate(d)
            self.assertEqual(r['hydraulic_w'],0)
            self.assertIsNone(r['electrical_input_w'])
            self.assertIsNone(r['total_loss_w'])
            self.assertEqual(r['state'],'not_estimated_zero_hydraulic_duty')

    def test_invalid_values(self):
        for key in fixture():
            for value in (True, '1', None, -1, float('nan'), float('inf')):
                d=fixture();d[key]=value
                with self.subTest(key=key,value=value),self.assertRaises(ValueError):calculate(d)
        for key in ('density_kg_m3','gravity_m_s2','pump_efficiency','motor_efficiency','drive_efficiency'):
            d=fixture();d[key]=0
            with self.assertRaises(ValueError):calculate(d)
        d=fixture();d['pump_efficiency']=80
        with self.assertRaises(ValueError):calculate(d)

    def test_schema_and_units(self):
        for d in (None,{},dict(fixture(),flow_unit='L/s'),dict(fixture(),flow_gpm=1)):
            with self.subTest(d=d),self.assertRaises(ValueError):calculate(d)

    def test_overflow_underflow(self):
        for changes in ({'density_kg_m3':1e308},{'flow_m3_s':5e-324,'density_kg_m3':5e-324},
                        {'drive_efficiency':5e-324},{'density_kg_m3':10**400}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):calculate(dict(fixture(),**changes))

    def test_actual_cli(self):
        script=Path(__file__).resolve().parents[1]/'pump_power.py'
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'power.json'
            for raw,code in [(json.dumps(fixture()).encode(),0),(b'{}',2),(b'\xff',2),
                             (b'{"head_m":1,"head_m":2}',2)]:
                path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True)
                self.assertEqual(r.returncode,code,r.stderr)
                if code:self.assertEqual(r.stdout,b'')
                else:self.assertEqual(json.loads(r.stdout)['electrical_input_w'],5000)
