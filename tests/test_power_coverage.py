"""Original MIT synthetic power aggregation coverage and independent ledger."""
import copy
from decimal import Decimal, localcontext
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from power_aggregate import aggregate


def row(identifier, power=80, pf=0.8, direction='lagging'):
    return dict(id=identifier, real_kw=power, displacement_pf=pf, reactive_direction=direction)


def plan(rows, expected=None):
    d = dict(common_reference=True, sinusoidal=True, loads=rows)
    if expected is not None:
        d['expected_load_ids'] = expected
    return d


class PowerCoverageTests(unittest.TestCase):
    def test_independent_signed_ledger(self):
        with localcontext() as ctx:
            ctx.prec = 100
            for p in [0.125, 1.0, 80.0, 1024.0]:
                for pf in [0.5, 0.8, 0.95, 1.0]:
                    for scale in [0, 0.5, 1, 2]:
                        d = plan([row('a', p, pf), row('b', p * scale, pf, 'leading')])
                        before = copy.deepcopy(d)
                        dp, df = Decimal.from_float(p), Decimal.from_float(pf)
                        lead = Decimal.from_float(float(p * scale))
                        s1, s2 = dp / df, lead / df
                        q = (s1*s1-dp*dp).sqrt() - (s2*s2-lead*lead).sqrt()
                        power = dp + lead
                        apparent = (power*power+q*q).sqrt()
                        r = aggregate(d)
                        self.assertAlmostEqual(r['real_kw'], float(power))
                        self.assertAlmostEqual(r['reactive_kvar'], float(q), delta=3e-14*float(s1+s2))
                        self.assertAlmostEqual(r['apparent_kva'], float(apparent), delta=3e-14*float(s1+s2))
                        self.assertEqual(r, aggregate(plan(list(reversed(d['loads'])))))
                        self.assertEqual(d, before)

    def test_missing_loads_suppress_totals_retain_included_subtotal(self):
        d = plan([row('a')], ['b', 'a'])
        before = copy.deepcopy(d)
        r = aggregate(d)
        self.assertFalse(r['coverage_complete'])
        self.assertEqual(r['missing_load_ids'], ['b'])
        self.assertEqual((r['expected_load_count'], r['included_load_count']), (2, 1))
        for key in ['real_kw', 'reactive_kvar', 'apparent_kva', 'scalar_sum_kva', 'displacement_pf_model', 'net_reactive_direction']:
            self.assertIsNone(r[key])
        self.assertEqual(r['included_real_kw'], 80)
        self.assertAlmostEqual(r['included_reactive_kvar'], 60)
        self.assertFalse(r['assumptions_verified'])
        self.assertEqual(d, before)

    def test_complete_coverage_and_legacy_parity(self):
        rows = [row('b', direction='leading'), row('a')]
        legacy = aggregate(plan(rows))
        r = aggregate(plan(rows, ['a', 'b']))
        self.assertTrue(r['coverage_complete'])
        self.assertEqual(r['missing_load_ids'], [])
        for key, value in legacy.items():
            self.assertEqual(r[key], value)
        self.assertNotIn('coverage_complete', legacy)
        self.assertEqual(r['included_apparent_kva'], 160)

    def test_no_observations_are_unknown_not_zero(self):
        r = aggregate(plan([], ['a']))
        self.assertEqual(r['included_load_count'], 0)
        self.assertFalse(r['coverage_complete'])
        self.assertIsNone(r['included_real_kw'])
        self.assertIsNone(r['real_kw'])
        zero = aggregate(plan([row('a', power=0)], ['a', 'b']))
        self.assertEqual(zero['included_real_kw'], 0)
        self.assertIsNone(zero['real_kw'])
        with self.assertRaises(ValueError):
            aggregate(plan([]))

    def test_invalid_universe_and_assertions_reject(self):
        for expected in [None, True, 'a', [], ['a','a'], ['bad space'], ['a'*65], [1], [str(i) for i in range(1001)]]:
            d = plan([row('a')]);d['expected_load_ids'] = expected
            with self.subTest(expected=repr(expected)[:50]), self.assertRaises(ValueError):
                aggregate(d)
        with self.assertRaises(ValueError):
            aggregate(plan([row('unlisted')], ['a']))
        for flag in ['common_reference', 'sinusoidal']:
            d = plan([], ['a']);d[flag] = False
            with self.assertRaises(ValueError):
                aggregate(d)

    def test_actual_cli_complete_missing_empty_and_rejection(self):
        script = Path(__file__).resolve().parents[1] / 'power_aggregate.py'
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'synthetic.json'
            command = [sys.executable, str(script), str(p)]
            for d in [plan([row('a')]), plan([row('a')], ['a']), plan([row('a')], ['a','b']), plan([], ['a'])]:
                raw = json.dumps(d).encode();p.write_bytes(raw)
                r = subprocess.run(command, capture_output=True, text=True, timeout=10)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(json.loads(r.stdout), aggregate(d))
                self.assertEqual(p.read_bytes(), raw)
            p.write_text(json.dumps(plan([row('unlisted')], ['a'])))
            r = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (2, '', 'error: invalid or unreadable power aggregation\n'))
