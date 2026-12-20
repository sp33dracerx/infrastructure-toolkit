"""Synthetic cash-flow and final-payoff regressions. Original MIT."""
from copy import deepcopy
from decimal import Decimal, localcontext
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from mining_compare import compare


def scenario(count=6):
    return dict(capex_usd=2, initial_btc_price_usd=10, hashrate_ths=1000,
                power_kw=0, idle_kw=0, pool_fee=0, buy_fee=0, salvage_usd=2,
                financing=dict(principal_usd=1, rate_per_period=.1,
                               term_periods=6, payment_timing='end'),
                periods=[dict(days=1, budget_usd=1 if i < 6 else 0, btc_price_usd=10,
                              hashprice_usd_ph_day=0, uptime=1, electricity_usd_kwh=0,
                              fixed_opex_usd=0) for i in range(count)])


def loan_reference(count):
    with localcontext() as ctx:
        ctx.prec = 100
        rate = Decimal.from_float(.1)
        payment = rate / (1 - (1 + rate) ** -6)
        balance = Decimal(1)
        rows = []
        for i in range(count):
            interest = balance * rate
            paid = balance + interest if i == 5 else payment if i < 6 else Decimal(0)
            balance = Decimal(0) if i >= 5 else balance + interest - paid
            rows.append((float(paid), float(interest), float(balance)))
        return rows


class MiningPayoffTests(unittest.TestCase):
    def test_maturity_settles_principal_and_independent_ledger(self):
        data = scenario()
        before = deepcopy(data)
        result = compare(data)
        self.assertEqual(result['financing']['outstanding_usd'], 0)
        for row, expected in zip(result['periods'], loan_reference(6)):
            for key, value in zip(('debt_payment_usd', 'debt_interest_usd', 'debt_balance_usd'), expected):
                self.assertAlmostEqual(row[key], value, delta=1e-14)
        self.assertEqual(result['external_contributions_usd'], 7)
        self.assertAlmostEqual(result['buying_btc'], .7)
        self.assertAlmostEqual(result['mining_minus_buying_usd'], -result['financing']['interest_usd'])
        self.assertEqual(data, before)

    def test_post_maturity_zero_budget_has_no_debt_service(self):
        result = compare(scenario(8))
        self.assertEqual(result['financing']['outstanding_usd'], 0)
        for row in result['periods'][6:]:
            self.assertEqual((row['debt_payment_usd'], row['debt_interest_usd'], row['debt_balance_usd']), (0, 0, 0))
        self.assertEqual(result['external_contributions_usd'], 7)

    def test_partial_horizon_and_underfunding_preserved(self):
        result = compare(scenario(5))
        self.assertGreater(result['financing']['outstanding_usd'], 0)
        self.assertAlmostEqual(result['financing']['outstanding_usd'], loan_reference(5)[-1][2], delta=1e-14)
        self.assertAlmostEqual(result['mining_terminal_usd'], result['mining_btc'] * 10 + 2 - result['financing']['outstanding_usd'])
        data = scenario()
        data['periods'][-1]['budget_usd'] = 0
        with self.assertRaises(ValueError):
            compare(data)

    def test_actual_cli_maturity_and_zero_budget_followup(self):
        script = Path(__file__).resolve().parents[1] / 'mining_compare.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'scenario.json'
            for count in (6, 8):
                raw = json.dumps(scenario(count)).encode()
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)['financing']['outstanding_usd'], 0)
                self.assertEqual(result.stderr, '')
                self.assertEqual(path.read_bytes(), raw)


if __name__ == '__main__':
    unittest.main()
