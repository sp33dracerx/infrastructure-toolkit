"""Independent synthetic mixing ledgers, invariants and CLI boundaries."""
import copy
from decimal import Decimal, localcontext
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from mixing import mix


def fixtures():
    for m1, m2, cp1, cp2, t1, t2 in product(
            (0, .25, 2), (0, .5, 4), (1, 4), (2, 8), (-20, 40), (0, 80)):
        if m1 or m2:
            yield {'streams': [dict(mass_kg_s=m1, cp_kj_kg_k=cp1, temperature_c=t1),
                               dict(mass_kg_s=m2, cp_kj_kg_k=cp2, temperature_c=t2)]}


class MixingAuditTests(unittest.TestCase):
    def test_independent_decimal_energy_ledger(self):
        for d in fixtures():
            with self.subTest(d=d), localcontext() as ctx:
                ctx.prec = 80
                masses = [Decimal(s['mass_kg_s']) for s in d['streams']]
                rates = [m*Decimal(s['cp_kj_kg_k']) for m, s in zip(masses, d['streams'])]
                temperatures = [Decimal(s['temperature_c']) for s in d['streams']]
                incoming = sum(c*t for c, t in zip(rates, temperatures))
                expected = float(incoming/sum(rates))
                before = copy.deepcopy(d)
                r = mix(d)
                self.assertEqual(r['outlet_temperature_c'], expected)
                self.assertEqual(r['total_mass_kg_s'], float(sum(masses)))
                self.assertEqual(r['heat_capacity_rates_kw_k'], list(map(float, rates)))
                self.assertEqual(r['total_heat_capacity_rate_kw_k'], float(sum(rates)))
                outgoing = Decimal.from_float(r['outlet_temperature_c'])*sum(rates)
                self.assertLessEqual(abs(outgoing-incoming), max(Decimal(1), abs(incoming))*Decimal('2e-16'))
                self.assertEqual(d, before)
                self.assertFalse(r['properties_verified'])
                self.assertEqual(r['equipment_authorization'], 'none')

    def test_permutation_common_scaling_and_inactive_stream(self):
        for d in fixtures():
            r = mix(d)
            swapped = mix({'streams': list(reversed(d['streams']))})
            self.assertEqual(swapped['outlet_temperature_c'], r['outlet_temperature_c'])
            self.assertEqual(swapped['heat_capacity_rates_kw_k'], list(reversed(r['heat_capacity_rates_kw_k'])))
            scaled = mix({'streams': [dict(s, mass_kg_s=8*s['mass_kg_s']) for s in d['streams']]})
            self.assertEqual(scaled['outlet_temperature_c'], r['outlet_temperature_c'])
            self.assertEqual(scaled['total_mass_kg_s'], 8*r['total_mass_kg_s'])
            self.assertEqual(scaled['total_heat_capacity_rate_kw_k'], 8*r['total_heat_capacity_rate_kw_k'])
            active = [s for s in d['streams'] if s['mass_kg_s']]
            self.assertTrue(min(s['temperature_c'] for s in active) <= r['outlet_temperature_c'] <= max(s['temperature_c'] for s in active))

    def test_cli_zero_flow_and_fixed_rejections(self):
        script = Path(__file__).resolve().parents[1]/'mixing.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'synthetic.json'
            d = next(fixtures())
            dead = {'streams': [dict(s, mass_kg_s=0) for s in d['streams']]}
            for raw, code in ((json.dumps(d).encode(), 0), (json.dumps(dead).encode(), 2),
                              (b'{"private-marker":1,"private-marker":2}', 2), (b'{}', 2)):
                path.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, code)
                self.assertEqual(path.read_bytes(), raw)
                if code == 0:
                    self.assertEqual(json.loads(r.stdout)['outlet_temperature_c'], 0)
                    self.assertEqual(r.stderr, '')
                else:
                    self.assertEqual(r.stdout, '')
                    self.assertEqual(r.stderr, 'error: invalid or unreadable mixing input\n')
            r = subprocess.run([sys.executable, str(script), str(path.parent/'private-missing.json')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, '')
            self.assertEqual(r.stderr, 'error: invalid or unreadable mixing input\n')


if __name__ == '__main__':
    unittest.main()
