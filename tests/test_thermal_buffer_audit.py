"""Independent energy and time checks for the original constant-property model."""
from copy import deepcopy
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from thermal_buffer import calculate


def scenario(**changes):
    data = dict(volume_m3=2.5, density_kg_m3=997.3, cp_kj_kg_k=3.81,
                delta_t_k=7.25, usable_fraction=.63, thermal_duty_kw=17.4,
                properties_note='Synthetic audit constants, no fluid recommendation')
    data.update(changes)
    return data


class ThermalBufferAuditTests(unittest.TestCase):
    def test_independent_decimal_energy_and_time(self):
        for patch in ({}, dict(volume_m3=1e-40, thermal_duty_kw=1e-35),
                      dict(volume_m3=1e40, thermal_duty_kw=1e35)):
            data = scenario(**patch)
            before = deepcopy(data)
            result = calculate(data)
            with localcontext() as context:
                context.prec = 100
                d = {k: Decimal.from_float(float(v)) for k, v in data.items() if k != 'properties_note'}
                mass = d['volume_m3'] * d['density_kg_m3']
                gross = mass * d['cp_kj_kg_k'] * d['delta_t_k']
                usable = gross * d['usable_fraction']
                expected = dict(mass_kg=mass, gross_energy_kj=gross, usable_energy_kj=usable,
                                usable_energy_kwh=usable / Decimal(3600),
                                runtime_seconds=usable / d['thermal_duty_kw'])
            for key, value in expected.items():
                self.assertTrue(math.isclose(result[key], float(value), rel_tol=1e-14, abs_tol=0), key)
            self.assertEqual(data, before)

    def test_mass_equivalence_and_energy_time_closure(self):
        a = calculate(scenario())
        b = calculate(scenario(volume_m3=5, density_kg_m3=498.65))
        for key in ('mass_kg', 'gross_energy_kj', 'usable_energy_kj', 'runtime_seconds'):
            self.assertEqual(a[key], b[key])
        self.assertTrue(math.isclose(a['runtime_seconds'] * 17.4, a['usable_energy_kwh'] * 3600,
                                    rel_tol=1e-14))
        zero = calculate(scenario(usable_fraction=0))
        self.assertEqual(zero['gross_energy_kj'], a['gross_energy_kj'])
        self.assertEqual(zero['runtime_seconds'], 0)

    def test_extreme_range_rejection_and_zero_duty(self):
        for patch in (dict(volume_m3=1e308), dict(cp_kj_kg_k=1e308, delta_t_k=1e308),
                      dict(volume_m3=5e-324, density_kg_m3=5e-324),
                      dict(thermal_duty_kw=5e-324), dict(thermal_duty_kw=0)):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                calculate(scenario(**patch))

    def test_actual_cli_energy_identity_and_range_failure(self):
        script = Path(__file__).resolve().parents[1] / 'thermal_buffer.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'scenario.json'
            for patch, code in (({}, 0), (dict(thermal_duty_kw=5e-324), 2)):
                raw = json.dumps(scenario(**patch)).encode()
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, str(script), str(path)],
                                        capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, code)
                self.assertEqual(path.read_bytes(), raw)
                if code:
                    self.assertEqual(result.stdout, '')
                    self.assertEqual(result.stderr, 'error: invalid or unreadable thermal buffer\n')
                else:
                    output = json.loads(result.stdout)
                    self.assertTrue(math.isclose(output['runtime_seconds'] * 17.4,
                                                output['usable_energy_kj'], rel_tol=1e-14))
                    self.assertFalse(output['model_applicability_verified'])
                    self.assertEqual(result.stderr, '')


if __name__ == '__main__':
    unittest.main()
