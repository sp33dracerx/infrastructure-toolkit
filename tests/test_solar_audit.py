"""Independent solar reserve balances and fixed CLI rejection diagnostics."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from solar_bess import simulate


def plan():
    return dict(capacity_wh=1000, initial_wh=500, charge_w=100, discharge_w=100,
                charge_efficiency_bp=8000, discharge_efficiency_bp=5000,
                intervals=[dict(seconds=3600, solar_w=400, critical_w=100, mining_w=100, reserve_wh=200),
                           dict(seconds=3600, solar_w=0, critical_w=300, mining_w=100, reserve_wh=400)])


class SolarAuditTests(unittest.TestCase):
    def test_independent_two_interval_balance_and_reserve(self):
        data = plan()
        before = deepcopy(data)
        a, b = simulate(data)['intervals']
        self.assertEqual((a['charge_ac_wh'], a['curtailed_solar_wh'], a['conversion_loss_wh'], a['final_stored_wh']),
                         (100, 100, 20, 580))
        self.assertEqual((b['discharge_ac_wh'], b['served_critical_wh'], b['unserved_critical_wh'],
                          b['served_mining_wh'], b['conversion_loss_wh'], b['final_stored_wh']),
                         (90, 90, 210, 0, 90, 400))
        self.assertEqual(data, before)

    def test_closed_form_charge_and_discharge_limits(self):
        for initial in (0, 400, 1000):
            for reserve in (0, 400, 1000):
                for solar in (0, 100, 1000):
                    data = plan()
                    data['initial_wh'] = initial
                    data['intervals'] = [dict(seconds=900, solar_w=solar, critical_w=100,
                                              mining_w=200, reserve_wh=reserve)]
                    row = simulate(data)['intervals'][0]
                    self.assertAlmostEqual(initial + row['solar_wh'], row['final_stored_wh'] +
                        row['served_critical_wh'] + row['served_mining_wh'] + row['curtailed_solar_wh'] + row['conversion_loss_wh'])
                    self.assertLessEqual(row['charge_ac_wh'], 25)
                    self.assertLessEqual(row['discharge_ac_wh'], 25)
                    self.assertLessEqual(row['discharge_ac_wh'], float(max(Fraction(0), Fraction(initial-reserve)) / 2))
                    self.assertGreaterEqual(row['final_stored_wh'], min(initial, reserve))
                    self.assertFalse(row['charge_ac_wh'] and row['discharge_ac_wh'])
                    self.assertGreaterEqual(row['curtailed_solar_wh'], 0)
                    if row['unserved_critical_wh']:
                        self.assertEqual(row['served_mining_wh'], 0)

    def test_missing_input_does_not_disclose_path(self):
        script = Path(__file__).resolve().parents[1] / 'solar_bess.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'synthetic-private-marker.json'
            result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertEqual(result.stderr, 'error: invalid or unreadable solar/BESS plan\n')

    def test_actual_cli_success_and_invalid_field_privacy(self):
        script = Path(__file__).resolve().parents[1] / 'solar_bess.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'plan.json'
            for raw, code in ((json.dumps(plan()).encode(), 0),
                              (b'{"synthetic-private-field":1,"synthetic-private-field":2}', 2),
                              (b'\xff', 2), (b'{}', 2)):
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, code)
                self.assertEqual(path.read_bytes(), raw)
                if code:
                    self.assertEqual(result.stdout, '')
                    self.assertEqual(result.stderr, 'error: invalid or unreadable solar/BESS plan\n')
                else:
                    self.assertEqual(json.loads(result.stdout)['final_stored_wh'], 400)
                    self.assertEqual(result.stderr, '')


if __name__ == '__main__':
    unittest.main()
