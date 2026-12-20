"""Bounded independent integral oracle for synthetic dyadic thermal profiles."""
from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from thermal_profile import evaluate


def scenario(duties, step=1, fraction=1):
    return dict(storage=dict(volume_m3=1, density_kg_m3=1, cp_kj_kg_k=1,
                             delta_t_k=16, usable_fraction=fraction,
                             properties_note='Synthetic dyadic audit constants'),
                timestep_seconds=step, duties_kw=list(duties))


def oracle(data):
    budget = Fraction(16) * Fraction(data['storage']['usable_fraction'])
    step = Fraction(data['timestep_seconds'])
    demands = [Fraction(duty) * step for duty in data['duties_kw']]
    prefixes = [sum(demands[:i], Fraction(0)) for i in range(len(demands) + 1)]
    depletion = dict(index=None, start_seconds=0, end_seconds=0) if budget == 0 else None
    if budget:
        indices = [i for i, value in enumerate(prefixes[1:]) if value >= budget]
        if indices:
            i = indices[0]
            depletion = dict(index=i, start_seconds=float(i * step), end_seconds=float((i + 1) * step))
    rows = []
    for i, demand in enumerate(demands):
        covered = min(budget, prefixes[i + 1]) - min(budget, prefixes[i])
        rows.append(dict(index=i, start_seconds=float(i * step), end_seconds=float((i + 1) * step),
                         requested_energy_kj=float(demand), cumulative_requested_energy_kj=float(prefixes[i + 1]),
                         covered_energy_kj=float(covered), uncovered_energy_kj=float(demand - covered),
                         remaining_energy_kj=float(max(budget - prefixes[i + 1], 0))))
    return rows, depletion, float(prefixes[-1]), prefixes[-1] <= budget


class ThermalProfileAuditTests(unittest.TestCase):
    def test_integral_grid_exact_exhaustion_and_zero_intervals(self):
        count = 0
        for step in (.25, .5, 1, 2, 4, 8):
            for duties in product((0, .125, .5, 1, 2, 4, 8, 16, 32), repeat=3):
                data = scenario(duties, step)
                expected = oracle(data)
                actual = evaluate(data)
                self.assertEqual((actual['rows'], actual['first_depletion_interval'],
                                  actual['requested_energy_kj'], actual['energy_covered']), expected,
                                 (step, duties))
                count += 1
        self.assertEqual(count, 4374)

    def test_empty_storage_elapsed_zero_duty_and_immutability(self):
        for fraction in (0, .5, 1):
            data = scenario([0, 0, 16, 0, 2], step=.5, fraction=fraction)
            before = deepcopy(data)
            actual = evaluate(data)
            self.assertEqual((actual['rows'], actual['first_depletion_interval'],
                              actual['requested_energy_kj'], actual['energy_covered']), oracle(data))
            self.assertEqual(data, before)
            self.assertEqual(actual['rows'][-1]['end_seconds'], 2.5)
            self.assertFalse(actual['model_applicability_verified'])

    def test_actual_cli_boundary_and_zero_duty_elapsed_time(self):
        script = Path(__file__).resolve().parents[1] / 'thermal_profile.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'profile.json'
            data = scenario([0, 8, 0, 8, 0])
            raw = json.dumps(data).encode()
            path.write_bytes(raw)
            result = subprocess.run([sys.executable, str(script), str(path)],
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            actual = json.loads(result.stdout)
            self.assertEqual((actual['rows'], actual['first_depletion_interval'],
                              actual['requested_energy_kj'], actual['energy_covered']), oracle(data))
            self.assertEqual(path.read_bytes(), raw)
            self.assertEqual(result.stderr, '')


if __name__ == '__main__':
    unittest.main()
