from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from mining_compare import compare


def fixture(fee=50,rate=0):
    return dict(capex_usd=1000,initial_btc_price_usd=10000,hashrate_ths=1000,power_kw=0,idle_kw=0,pool_fee=0,buy_fee=0,salvage_usd=1000,financing=dict(principal_usd=800,rate_per_period=rate,term_periods=2,payment_timing='end',upfront_fee_usd=fee),periods=[dict(days=30,budget_usd=500,btc_price_usd=10000,hashprice_usd_ph_day=0,uptime=1,electricity_usd_kwh=0,fixed_opex_usd=0) for _ in range(2)])


class MiningUpfrontFeeTests(unittest.TestCase):
    def test_matched_initial_capital_and_fee_loss(self):
        s=fixture();before=deepcopy(s);r=compare(s)
        self.assertEqual(r['external_contributions_usd'],1250)
        self.assertEqual(r['financing']['initial_owner_capital_usd'],250)
        self.assertEqual(r['financing']['upfront_fee_usd'],50)
        self.assertAlmostEqual(r['buying_btc'],.125);self.assertAlmostEqual(r['mining_btc'],.02)
        self.assertAlmostEqual(r['mining_minus_buying_usd'],-50);self.assertEqual(s,before)

    def test_zero_fee_financial_and_legacy_equality(self):
        s=fixture(0);a=compare(s);del s['financing']['upfront_fee_usd'];b=compare(s)
        del a['financing']['assumptions']['upfront_fee_usd']
        del a['financing']['upfront_fee_usd'];del a['financing']['initial_owner_capital_usd']
        self.assertEqual(a,b)
        del s['financing'];r=compare(s);self.assertNotIn('financing',r)

    def test_fee_does_not_change_amortization_or_periods(self):
        a=compare(fixture(0,.1));b=compare(fixture(50,.1))
        for x,y in zip(a['periods'],b['periods']):
            self.assertEqual({k:v for k,v in x.items() if k!='buying_btc'}, {k:v for k,v in y.items() if k!='buying_btc'})
        for k in ('scheduled_payment_usd','payments_usd','interest_usd','outstanding_usd'):
            self.assertEqual(a['financing'][k],b['financing'][k])
        self.assertAlmostEqual(b['mining_minus_buying_usd'],-50-b['financing']['interest_usd'])

    def test_purchase_fees_and_short_horizon(self):
        s=fixture();s['buy_fee']=.1;s['periods']=s['periods'][:1];r=compare(s)
        self.assertEqual(r['external_contributions_usd'],750)
        self.assertAlmostEqual(r['buying_btc'],.0675)
        self.assertEqual(r['financing']['outstanding_usd'],400)
        self.assertAlmostEqual(r['mining_terminal_usd'],690)

    def test_bad_fee_schema_and_numerical_range(self):
        for fee in (-1,True,None,'50',float('nan'),float('inf'),10**400,1e-320):
            with self.subTest(fee=fee),self.assertRaises(ValueError):compare(fixture(fee))
        s=fixture(1e308);s['capex_usd']=1e308
        with self.assertRaises(ValueError):compare(s)
        s=fixture();s['financing']['capitalized_fee_usd']=1
        with self.assertRaises(ValueError):compare(s)
        s=fixture();s['upfront_fee_usd']=s['financing'].pop('upfront_fee_usd')
        with self.assertRaises(ValueError):compare(s)

    def test_actual_cli_and_private_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'scenario.json';raw=json.dumps(fixture());p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'mining_compare.py'),str(p)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['external_contributions_usd'],1250)
            self.assertEqual(p.read_text(),raw)
            p.write_text(json.dumps(fixture(-1)));r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
            self.assertEqual(r.stderr,'error: invalid or unreadable mining scenario\n')


if __name__=='__main__':
    unittest.main()
