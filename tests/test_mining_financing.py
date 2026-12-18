from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from mining_compare import compare


def scenario(rate=0,term=2,count=2):
    return dict(capex_usd=1000,initial_btc_price_usd=10000,hashrate_ths=1000,power_kw=0,idle_kw=0,pool_fee=0,buy_fee=0,salvage_usd=1000,financing=dict(principal_usd=800,rate_per_period=rate,term_periods=term,payment_timing='end'),periods=[dict(days=30,budget_usd=500,btc_price_usd=10000,hashprice_usd_ph_day=0,uptime=1,electricity_usd_kwh=0,fixed_opex_usd=0) for _ in range(count)])


class MiningFinancingTests(unittest.TestCase):
    def test_zero_rate_matched_budget_and_payoff(self):
        s=scenario();before=deepcopy(s);r=compare(s)
        self.assertEqual(r['external_contributions_usd'],1200)
        self.assertAlmostEqual(r['buying_btc'],.12);self.assertAlmostEqual(r['mining_btc'],.02)
        self.assertEqual(r['financing']['down_payment_usd'],200)
        self.assertEqual(r['financing']['outstanding_usd'],0)
        self.assertEqual(r['financing']['payments_usd'],800)
        self.assertAlmostEqual(r['mining_minus_buying_usd'],0);self.assertEqual(s,before)

    def test_interest_analytic_one_period_and_terminal_debt(self):
        r=compare(scenario(.1,2,1));p=r['periods'][0]
        self.assertAlmostEqual(p['debt_payment_usd'],800*.1/(1-1/1.1**2))
        self.assertAlmostEqual(p['debt_interest_usd'],80)
        self.assertAlmostEqual(p['debt_balance_usd'],800-(p['debt_payment_usd']-80))
        self.assertAlmostEqual(r['mining_terminal_usd'],r['mining_btc']*10000+1000-p['debt_balance_usd'])
        self.assertEqual(r['external_contributions_usd'],700)

    def test_payoff_then_no_more_payments_and_negative_equity(self):
        r=compare(scenario(0,1,3)|{'periods':[dict(scenario()['periods'][0],budget_usd=900)]*3})
        self.assertEqual([p['debt_payment_usd'] for p in r['periods']],[800,0,0])
        s=scenario(0,2,1);s['salvage_usd']=0;s['periods'][0]['budget_usd']=400
        self.assertEqual(compare(s)['mining_terminal_usd'],-400)

    def test_budget_shortfall_no_reward_sales(self):
        s=scenario();s['periods'][0]['budget_usd']=399;s['periods'][0]['hashprice_usd_ph_day']=100000
        with self.assertRaises(ValueError):compare(s)

    def test_invalid_financing(self):
        for f in (None,{},[],dict(scenario()['financing'],extra=1),dict(scenario()['financing'],payment_timing='begin')):
            with self.assertRaises(ValueError):compare(scenario()|{'financing':f})
        for field,values in [('principal_usd',[0,-1,1001,True,float('inf')]),('rate_per_period',[-1,True,float('nan'),1.01]),('term_periods',[0,1.5,True,1201])]:
            for v in values:
                s=scenario();s['financing'][field]=v
                with self.subTest(field=field,v=v),self.assertRaises(ValueError):compare(s)

    def test_legacy_unchanged_and_fees(self):
        s=scenario();del s['financing'];r=compare(s)
        self.assertNotIn('financing',r);self.assertEqual(r['external_contributions_usd'],2000)
        s=scenario();s['buy_fee']=.1;r=compare(s)
        self.assertAlmostEqual(r['buying_btc'],.108);self.assertAlmostEqual(r['mining_btc'],.018)

    def test_actual_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'scenario.json';raw=json.dumps(scenario());p.write_text(raw)
            cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'mining_compare.py'),str(p)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['financing']['outstanding_usd'],0)
            self.assertEqual(p.read_text(),raw)
            p.write_text(json.dumps(scenario()|{'financing':None}));r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

    def test_interest_reconciliation_and_numerical_limits(self):
        r=compare(scenario(.1))
        self.assertAlmostEqual(r['financing']['payments_usd'],800+r['financing']['interest_usd'])
        self.assertAlmostEqual(r['mining_minus_buying_usd'],-r['financing']['interest_usd'])
        self.assertEqual(r['financing']['outstanding_usd'],0)
        r=compare(scenario(1e-15));self.assertAlmostEqual(r['financing']['scheduled_payment_usd'],400)
        with self.assertRaises(ValueError):compare(scenario(1,1200,1))


if __name__=='__main__':
    unittest.main()
