from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from mining_compare import compare

S = dict(capex_usd=1000,initial_btc_price_usd=10000,hashrate_ths=1000,power_kw=1,
         idle_kw=0,pool_fee=0,buy_fee=0,salvage_usd=500,periods=[dict(days=10,budget_usd=100,
         btc_price_usd=10000,hashprice_usd_ph_day=10,uptime=1,electricity_usd_kwh=.1,fixed_opex_usd=6)])

class MiningCompareTests(unittest.TestCase):
    def test_analytical_budget_and_terminal_values(self):
        r=compare(S)
        self.assertAlmostEqual(r['external_contributions_usd'],1100)
        self.assertAlmostEqual(r['operating_costs_usd'],30)
        self.assertAlmostEqual(r['mining_btc'],.017)
        self.assertAlmostEqual(r['buying_btc'],.11)
        self.assertAlmostEqual(r['mining_terminal_usd'],670)
        self.assertAlmostEqual(r['buying_terminal_usd'],1100)
        self.assertAlmostEqual(r['mining_minus_buying_usd'],-430)

    def test_pool_and_purchase_fees(self):
        r=compare(dict(S,pool_fee=.1,buy_fee=.1))
        self.assertAlmostEqual(r['mining_btc'],.0153)
        self.assertAlmostEqual(r['buying_btc'],.099)

    def test_idle_power_and_no_reward_at_zero_uptime(self):
        s=deepcopy(S); s['idle_kw']=.5; s['periods'][0]['uptime']=0
        r=compare(s)['periods'][0]
        self.assertEqual(r['reward_btc'],0)
        self.assertEqual(r['energy_kwh'],120)
        self.assertEqual(r['opex_usd'],18)

    def test_half_uptime_scales_rewards(self):
        s=deepcopy(S); s['periods'][0]['uptime']=.5
        self.assertAlmostEqual(compare(s)['periods'][0]['gross_reward_usd'],50)

    def test_shortfall_rejected_without_using_rewards(self):
        s=deepcopy(S); s['periods'][0]['budget_usd']=29
        with self.assertRaises(ValueError): compare(s)

    def test_multiple_periods_no_hidden_compounding(self):
        s=deepcopy(S); s['periods']*=2
        r=compare(s)
        self.assertAlmostEqual(r['mining_btc'],.034)
        self.assertAlmostEqual(r['buying_btc'],.12)
        self.assertEqual(r['external_contributions_usd'],1200)

    def test_price_path_and_salvage(self):
        s=deepcopy(S); s['periods'][0]['btc_price_usd']=20000; s['salvage_usd']=0
        r=compare(s)
        self.assertAlmostEqual(r['mining_btc'],.0085)
        self.assertAlmostEqual(r['mining_terminal_usd'],170)
        self.assertAlmostEqual(r['buying_terminal_usd'],2100)

    def test_unknown_and_missing_keys(self):
        for s in (dict(S,extra=1),{},None):
            with self.assertRaises(ValueError): compare(s)
        s=deepcopy(S); s['periods'][0]['extra']=1
        with self.assertRaises(ValueError): compare(s)

    def test_invalid_numbers_and_fractions(self):
        for key in ('capex_usd','power_kw','buy_fee','hashrate_ths'):
            for v in (-1,float('nan'),float('inf'),True,'1'):
                with self.assertRaises(ValueError): compare(dict(S,**{key:v}))
        for key in ('pool_fee','buy_fee'):
            with self.assertRaises(ValueError): compare(dict(S,**{key:1.1}))
        for key in ('uptime','days','btc_price_usd'):
            s=deepcopy(S); s['periods'][0][key]=2 if key=='uptime' else 0
            with self.assertRaises(ValueError): compare(s)

    def test_extreme_range_fails(self):
        s=deepcopy(S); s['periods'][0]['hashprice_usd_ph_day']=1e308
        with self.assertRaises(ValueError): compare(s)

    def test_real_cli_and_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scenario.json'; p.write_text(json.dumps(S))
            args=[sys.executable,str(Path(__file__).resolve().parents[1]/'mining_compare.py'),str(p)]
            r=subprocess.run(args,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertAlmostEqual(json.loads(r.stdout)['mining_btc'],.017)
            p.write_text('{bad')
            r=subprocess.run(args,capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertEqual(r.stdout,'')

if __name__ == '__main__': unittest.main()
