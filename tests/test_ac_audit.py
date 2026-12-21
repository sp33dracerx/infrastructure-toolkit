import copy
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from ac_capacity import budget


def scenario():
    return dict(phases=1, voltage_reference='across_load', voltage_v=240,
                real_power_kw=24, power_factor=.5, usable_current_a=100)


class ACAudit(unittest.TestCase):
    def test_known_line_current_grid_and_inverse_capacity(self):
        count = 0
        for phases, voltage, pf, current, rating in itertools.product((1, 3), (120, 480), (.5, 1), (0, 20, 80), (10, 40)):
            factor = 1 if phases == 1 else math.sqrt(3)
            power = current * voltage * pf * factor / 1000
            d = dict(phases=phases, voltage_reference='across_load' if phases == 1 else 'line_to_line',
                     voltage_v=voltage, real_power_kw=power, power_factor=pf, usable_current_a=rating)
            saved = copy.deepcopy(d); r = budget(d)
            self.assertAlmostEqual(r['line_current_a'], current)
            self.assertAlmostEqual(r['apparent_power_kva']*1000, current*voltage*factor)
            self.assertAlmostEqual(r['current_headroom_a'], rating-current)
            self.assertAlmostEqual(r['utilization_fraction'], current/rating)
            self.assertEqual(r['within_supplied_rating'], current <= rating)
            self.assertAlmostEqual(r['usable_real_power_kw_at_input_pf'], rating*voltage*factor*pf/1000)
            capacity = budget(dict(d, real_power_kw=r['usable_real_power_kw_at_input_pf']))
            self.assertAlmostEqual(capacity['line_current_a'], rating)
            self.assertEqual(d, saved); count += 1
        self.assertEqual(count, 48)

    def test_voltage_reference_rejection_and_no_implicit_derating(self):
        for phases, wrong in ((1, 'line_to_line'), (3, 'across_load'), (3, 'line_to_neutral')):
            with self.assertRaises(ValueError): budget(dict(scenario(), phases=phases, voltage_reference=wrong))
        d = scenario(); d.update(power_factor=1, real_power_kw=24)
        r = budget(d)
        self.assertEqual(r['line_current_a'], 100)
        self.assertTrue(r['within_supplied_rating']); self.assertEqual(r['current_headroom_a'], 0)
        for key in ('rating_verified', 'code_compliance_verified', 'equipment_access'):
            self.assertFalse(r[key])

    def test_actual_cli_overload_and_private_rejection(self):
        script = Path(__file__).resolve().parents[1]/'ac_capacity.py'
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/'PRIVATE_PATH_MARKER.json'
            cases = [(json.dumps(scenario()).encode(), 0),
                     (b'{"PRIVATE_FIELD_MARKER":0,"PRIVATE_FIELD_MARKER":1}', 2), (b'"PRIVATE_DOCUMENT_MARKER"x', 2)]
            for raw, code in cases:
                p.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(p)], capture_output=True, timeout=5)
                self.assertEqual(r.returncode, code); self.assertEqual(p.read_bytes(), raw)
                if code:
                    self.assertEqual(r.stdout, b''); self.assertEqual(r.stderr, b'error: invalid or unreadable AC scenario\n')
                else:
                    self.assertEqual(json.loads(r.stdout), budget(json.loads(raw)))
                    self.assertFalse(json.loads(r.stdout)['within_supplied_rating'])
            p.unlink()
            r = subprocess.run([sys.executable, str(script), str(p)], capture_output=True, timeout=5)
            self.assertEqual(r.returncode, 2); self.assertEqual(r.stdout, b'')
            self.assertEqual(r.stderr, b'error: invalid or unreadable AC scenario\n')
