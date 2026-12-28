"""Independent synthetic power-triangle acceptance. Original MIT.

Local contract audit only; no new external formula or measurement claim.
Next: audit offline telemetry service-status coverage with synthetic fixtures.
"""
import copy
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from power_triangle import calculate


def sample(power=80, pf=0.8, direction='lagging'):
    return dict(real_kw=power, displacement_pf=pf,
                reactive_direction=direction, sinusoidal=True)


class PowerTriangleAudit(unittest.TestCase):
    def test_independent_decimal_ledger_and_signs(self):
        factors = [0.125, 0.25, 0.5, 0.75, 0.8, 0.95,
                   math.nextafter(1.0, 0.0), 1.0]
        with localcontext() as ctx:
            ctx.prec = 100
            for p in [0.125, 1.0, 80.0, 1024.0]:
                for pf in factors:
                    # Exact binary inputs, independent difference-of-squares oracle.
                    dp, df = Decimal.from_float(p), Decimal.from_float(pf)
                    apparent = dp / df
                    reactive = (apparent * apparent - dp * dp).sqrt()
                    for direction, sign in [('lagging', 1), ('leading', -1)]:
                        with self.subTest(p=p, pf=pf, direction=direction):
                            plan = sample(p, pf, direction)
                            before = copy.deepcopy(plan)
                            result = calculate(plan)
                            self.assertTrue(math.isclose(result['apparent_kva'], float(apparent), rel_tol=3e-15))
                            self.assertTrue(math.isclose(result['reactive_kvar'], sign * float(reactive), rel_tol=3e-15))
                            self.assertTrue(math.isclose(math.hypot(p, result['reactive_kvar']), result['apparent_kva'], rel_tol=3e-15))
                            angle = math.degrees(math.atan2(sign * float(reactive), p))
                            self.assertAlmostEqual(result['phase_angle_deg_assumed'], angle, places=12)
                            self.assertFalse(result['measurement_verified'])
                            self.assertFalse(result['equipment_access'])
                            self.assertEqual(plan, before)

    def test_zero_and_numerical_boundaries(self):
        for pf in [math.ulp(0.0), 0.125, math.nextafter(1.0, 0.0), 1.0]:
            for direction in ['leading', 'lagging']:
                result = calculate(sample(0, pf, direction))
                self.assertEqual((result['real_kw'], result['apparent_kva'], result['reactive_kvar']), (0, 0, 0))
                self.assertIsNone(result['phase_angle_deg_assumed'])
                self.assertFalse(result['power_factor_inferred'])
        for power, pf in [(1e308, 0.125), (math.ulp(0.0), math.nextafter(1.0, 0.0))]:
            with self.assertRaises(ValueError):
                calculate(sample(power, pf))
        self.assertGreater(calculate(sample(1e-200, math.nextafter(1.0, 0.0)))['reactive_kvar'], 0)

    def test_actual_cli_contract_and_immutable_input(self):
        script = Path(__file__).resolve().parents[1] / 'power_triangle.py'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'synthetic.json'
            command = [sys.executable, str(script), str(path)]
            for plan in [sample(80, 0.8, 'leading'), sample(0, 1), sample(1, math.nextafter(1.0, 0.0))]:
                raw = json.dumps(plan).encode()
                path.write_bytes(raw)
                run = subprocess.run(command, capture_output=True, text=True, timeout=10)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(json.loads(run.stdout), calculate(plan))
                self.assertEqual(run.stderr, '')
                self.assertEqual(path.read_bytes(), raw)
            for raw in [b'{"private_field":1,"private_field":2}', b'{', b'null', b'\xff']:
                path.write_bytes(raw)
                run = subprocess.run(command, capture_output=True, text=True, timeout=10)
                self.assertEqual((run.returncode, run.stdout, run.stderr),
                                 (2, '', 'error: invalid or unreadable power triangle\n'))
                self.assertEqual(path.read_bytes(), raw)
            path.unlink()
            run = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertEqual((run.returncode, run.stdout, run.stderr),
                             (2, '', 'error: invalid or unreadable power triangle\n'))
