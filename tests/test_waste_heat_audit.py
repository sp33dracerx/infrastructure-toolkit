import copy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from waste_heat import plan


def row(key='a', **values):
    return dict(id=key, hours=2, mining_kw=8, heat_fraction=.5,
                recovery_fraction=.5, demand_kw=3, parasitic_kw=1, **values)


class WasteHeatAudit(unittest.TestCase):
    def test_independent_binary_exact_balance_grid(self):
        count = 0
        for mining, heat, recovery, demand, parasitic, hours in itertools.product(
                (0, 8), (0, .5, 1), (0, .5, 1), (0, 2, 16), (0, 4), (.5, 2)):
            p = dict(intervals=[dict(id='a', mining_kw=mining, heat_fraction=heat,
                recovery_fraction=recovery, demand_kw=demand, parasitic_kw=parasitic, hours=hours)])
            saved = copy.deepcopy(p)
            t = plan(p)['totals']
            source = mining * heat * hours
            potential = source * recovery
            served = min(potential, demand * hours)
            self.assertEqual(t, dict(mining_kwh=mining*hours, parasitic_kwh=parasitic*hours,
                source_heat_kwh=source, recoverable_heat_kwh=potential, served_heat_kwh=served,
                unused_recoverable_kwh=potential-served, unrecovered_source_kwh=source-potential,
                unmet_heat_kwh=demand*hours-served, total_electric_kwh=(mining+parasitic)*hours))
            self.assertEqual(p, saved)
            count += 1
        self.assertEqual(count, 216)

    def test_no_cross_interval_heat_and_permutation_invariance(self):
        a = row(); a.update(mining_kw=0, demand_kw=20, parasitic_kw=4)
        b = row('b'); b.update(demand_kw=0)
        p = dict(intervals=[a, b]); r = plan(p)
        self.assertEqual(r['totals']['served_heat_kwh'], 0)
        self.assertEqual(r['totals']['unmet_heat_kwh'], 40)
        self.assertEqual(r['totals']['parasitic_kwh'], 10)
        p['intervals'].reverse()
        self.assertEqual(plan(p)['totals'], r['totals'])
        for key in ('equipment_access', 'heat_storage_modeled', 'savings_verified', 'temperature_suitability_verified'):
            self.assertFalse(r[key])

    def test_actual_cli_private_input_diagnostics_and_immutability(self):
        script = Path(__file__).resolve().parents[1] / 'waste_heat.py'
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'PRIVATE_PATH_MARKER.json'
            for raw, code in ((json.dumps(dict(intervals=[row()])).encode(), 0),
                              (b'{"PRIVATE_FIELD_MARKER":0,"PRIVATE_FIELD_MARKER":1}', 2),
                              (b'"PRIVATE_DOCUMENT_MARKER"x', 2)):
                path.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, timeout=5)
                self.assertEqual(r.returncode, code)
                self.assertEqual(path.read_bytes(), raw)
                if code:
                    self.assertEqual(r.stdout, b'')
                    self.assertEqual(r.stderr, b'error: invalid or unreadable waste-heat document\n')
                else:
                    self.assertEqual(json.loads(r.stdout), plan(json.loads(raw)))
            path.unlink()
            r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, timeout=5)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stderr, b'error: invalid or unreadable waste-heat document\n')
