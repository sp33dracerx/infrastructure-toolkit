import copy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import solar_bess
from test_solar_bess import plan


class SummaryTests(unittest.TestCase):
    def test_analytical_energy_ledger(self):
        p = plan()
        saved = copy.deepcopy(p)
        r = solar_bess.summarize(p)
        self.assertEqual((r['interval_count'], r['total_seconds']), (2, 7200))
        expected = dict(solar_wh=1000, critical_wh=300, mining_wh=300,
                        served_critical_wh=300, served_mining_wh=100,
                        unserved_critical_wh=0, unserved_mining_wh=200,
                        charge_ac_wh=1000, discharge_ac_wh=400,
                        curtailed_solar_wh=0, conversion_loss_wh=600,
                        initial_stored_wh=0, final_stored_wh=0)
        for key, value in expected.items():
            self.assertEqual(r[key], value, key)
        self.assertFalse(r['equipment_access'])
        self.assertFalse(r['ratings_verified'])
        self.assertEqual(p, saved)

    def test_storage_endpoints_are_not_summed(self):
        p = plan(initial_wh=900, intervals=[dict(seconds=900, solar_w=2000, critical_w=200, mining_w=400)] * 3)
        r = solar_bess.summarize(p)
        self.assertEqual((r['initial_stored_wh'], r['final_stored_wh']), (900, 1000))
        self.assertEqual(r['curtailed_solar_wh'], 925)
        self.assertEqual(r['conversion_loss_wh'], 25)
        self.assertEqual(r['initial_stored_wh'] + r['solar_wh'], r['final_stored_wh'] +
                         r['served_critical_wh'] + r['served_mining_wh'] + r['curtailed_solar_wh'] + r['conversion_loss_wh'])

    def test_variable_seconds_and_fractional_totals(self):
        rows = [dict(seconds=s, solar_w=7, critical_w=3, mining_w=2) for s in (1, 7, 901)]
        r = solar_bess.summarize(plan(capacity_wh=0, intervals=rows))
        self.assertEqual(r['total_seconds'], 909)
        self.assertAlmostEqual(r['solar_wh'], 7 * 909 / 3600)
        self.assertAlmostEqual(r['served_critical_wh'], 3 * 909 / 3600)
        self.assertAlmostEqual(r['curtailed_solar_wh'], 2 * 909 / 3600)
        self.assertEqual(r['conversion_loss_wh'], 0)

    def test_timestamps_reserves_and_default_preserved(self):
        p = plan()
        old = solar_bess.simulate(p)
        for row, start in zip(p['intervals'], ('2024-01-01T00:00:00Z', '2024-01-01T01:00:00Z')):
            row.update(start_utc=start, reserve_wh=100)
        saved = copy.deepcopy(p)
        rows = solar_bess.simulate(p)['intervals']
        r = solar_bess.summarize(p)
        self.assertEqual(r['total_seconds'], 7200)
        for key in ('served_mining_wh', 'conversion_loss_wh', 'curtailed_solar_wh'):
            self.assertEqual(r[key], math.fsum(row[key] for row in rows))
        self.assertNotIn('reserve_wh', r)
        self.assertNotIn('start_utc', r)
        self.assertEqual(p, saved)
        self.assertEqual(solar_bess.simulate(plan()), old)

    def test_validation_reused_including_continuity(self):
        for p in ({}, plan(intervals=[]), plan(capacity_wh=True),
                  plan(intervals=[dict(seconds=0, solar_w=0, critical_w=0, mining_w=0)])):
            with self.assertRaises(ValueError):
                solar_bess.summarize(p)
        p = plan()
        p['intervals'][0]['start_utc'] = '2024-01-01T00:00:00Z'
        p['intervals'][1]['start_utc'] = '2024-01-01T01:00:01Z'
        with self.assertRaises(ValueError):
            solar_bess.summarize(p)

    def test_actual_cli_summary_default_rejection_and_immutable_input(self):
        script = Path(__file__).resolve().parents[1] / 'solar_bess.py'
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'plan.json'
            for p, flags, code in ((plan(), [], 0), (plan(), ['--summary'], 0), ({}, ['--summary'], 2)):
                raw = json.dumps(p).encode()
                path.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(path), *flags],
                                   capture_output=True, text=True, timeout=5)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(path.read_bytes(), raw)
                if code:
                    self.assertEqual(r.stdout, '')
                    self.assertEqual(r.stderr, 'error: invalid or unreadable solar/BESS plan\n')
                else:
                    expected = solar_bess.summarize(p) if flags else solar_bess.simulate(p)
                    self.assertEqual(r.stdout, json.dumps(expected, indent=2, allow_nan=False) + '\n')
