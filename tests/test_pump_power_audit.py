import copy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from pump_power import calculate


def scenario():
    return dict(flow_m3_s=.5, head_m=2, density_kg_m3=8, gravity_m_s2=4,
                pump_efficiency=.5, motor_efficiency=.5, drive_efficiency=.5)


class PumpPowerAudit(unittest.TestCase):
    def test_independent_stage_and_loss_grid(self):
        count = 0
        for flow, head, density, gravity, pump, motor, drive in itertools.product(
                (.5, 2), (1, 4), (8, 16), (2, 4), (.5, 1), (.5, 1), (.5, 1)):
            d = dict(flow_m3_s=flow, head_m=head, density_kg_m3=density, gravity_m_s2=gravity,
                     pump_efficiency=pump, motor_efficiency=motor, drive_efficiency=drive)
            saved = copy.deepcopy(d); r = calculate(d)
            hydraulic = flow*head*density*gravity
            expected = [hydraulic, hydraulic/pump, hydraulic/(pump*motor), hydraulic/(pump*motor*drive)]
            self.assertEqual([r[k] for k in ('hydraulic_w','shaft_w','motor_input_w','electrical_input_w')], expected)
            losses = [expected[i+1]-expected[i] for i in range(3)]
            self.assertEqual([r[k] for k in ('pump_loss_w','motor_loss_w','drive_loss_w')], losses)
            self.assertEqual(r['total_loss_w'], sum(losses))
            self.assertEqual(r['electrical_input_w'], r['hydraulic_w']+sum(losses))
            self.assertEqual(d, saved); count += 1
        self.assertEqual(count, 128)

    def test_zero_duty_preserves_unknown_downstream_power(self):
        for flow, head in ((0, 2), (.5, 0), (0, 0)):
            r = calculate(dict(scenario(), flow_m3_s=flow, head_m=head))
            self.assertEqual(r['hydraulic_w'], 0)
            for key in ('shaft_w','motor_input_w','electrical_input_w','pump_loss_w','motor_loss_w','drive_loss_w','total_loss_w'):
                self.assertIsNone(r[key])
            self.assertEqual(r['state'], 'not_estimated_zero_hydraulic_duty')
            for key in ('equipment_access','operating_point_verified','equipment_suitability_verified'):
                self.assertFalse(r[key])

    def test_actual_cli_states_private_rejection_and_immutable_files(self):
        script = Path(__file__).resolve().parents[1]/'pump_power.py'
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/'PRIVATE_PATH_MARKER.json'
            cases = [(json.dumps(d).encode(),0) for d in (scenario(),dict(scenario(),head_m=0))]
            cases += [(b'{"PRIVATE_FIELD_MARKER":0,"PRIVATE_FIELD_MARKER":1}',2),(b'"PRIVATE_DOCUMENT_MARKER"x',2)]
            for raw, code in cases:
                p.write_bytes(raw)
                r = subprocess.run([sys.executable,str(script),str(p)],capture_output=True,timeout=5)
                self.assertEqual(r.returncode,code);self.assertEqual(p.read_bytes(),raw)
                if code:
                    self.assertEqual(r.stdout,b'');self.assertEqual(r.stderr,b'error: invalid or unreadable pump-power document\n')
                else:self.assertEqual(json.loads(r.stdout),calculate(json.loads(raw)))
            p.unlink()
            r = subprocess.run([sys.executable,str(script),str(p)],capture_output=True,timeout=5)
            self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b'')
            self.assertEqual(r.stderr,b'error: invalid or unreadable pump-power document\n')
