# BTC mining versus buying: matched-budget scenarios

Python 3.10+, standard library only. Existing MIT license applies. This is an offline scenario model, not a forecast, trading service or return guarantee. No personal holdings, credentials or external API calls are used.

Save this synthetic example as scenario.json, then run `python mining_compare.py scenario.json` and `python -m unittest discover -s tests -v`:

```json
{
  "capex_usd": 1000,
  "initial_btc_price_usd": 10000,
  "hashrate_ths": 1000,
  "power_kw": 1,
  "idle_kw": 0,
  "pool_fee": 0,
  "buy_fee": 0,
  "salvage_usd": 500,
  "periods": [{
    "days": 10,
    "budget_usd": 100,
    "btc_price_usd": 10000,
    "hashprice_usd_ph_day": 10,
    "uptime": 1,
    "electricity_usd_kwh": 0.1,
    "fixed_opex_usd": 6
  }]
}
```

These values are chosen for arithmetic verification, not real equipment or market recommendations. Expected result: both paths receive $1,100 external capital. Mining consumes $30 operating costs, produces 0.01 BTC and buys 0.007 BTC with the $70 surplus. Its terminal value is $670 including assumed $500 net salvage. Buying holds 0.11 BTC, worth $1,100 at the terminal scenario price. The modeled difference is minus $430 for mining.

## Cash-flow contract

At time zero mining spends capex_usd on equipment; buying spends the same amount on BTC at initial_btc_price_usd. Every period both paths receive exactly budget_usd of new external capital. Mining uses that budget to fund electricity and fixed costs, and buys BTC with any surplus at the period price. Buying spends its whole period budget on BTC at that same price. Mining rewards are retained in BTC; they are not sold to pay costs or reinvested in hashrate. No returns compound automatically.

Inputs are fixed within each period. Days must be whole numbers from 1 to 366; 1..1200 periods are accepted. Periods need not be calendar months. Both BTC purchases and reward conversion use the period price, a simplifying convention rather than intraperiod price simulation. The terminal price is the last period price. Mining alone receives salvage_usd as net terminal USD; this is an assumption, not a resale estimate.

Energy_kWh = 24 * days * (power_kw * uptime + idle_kw * (1 - uptime)). Include all running cooling/auxiliary demand in power_kw and downtime demand in idle_kw. Fixed costs apply even at zero uptime. Gross_reward_USD = hashrate_ths / 1000 * hashprice_usd_ph_day * days * uptime. Apply pool_fee once, then divide by period BTC price to obtain expected reward BTC. Supply gross hashprice before pool fees. Buy_fee is a fraction of each purchase budget deducted before acquiring BTC. Fractions are 0..1, not percentages.

If operating costs exceed the period budget, the model fails explicitly. It does not secretly add money, sell rewards or optimize curtailment. Supply a sufficient equal budget to both paths, or use a separate model for reward-funded operation. Initial capex should include installation and required infrastructure. No debt, interest, taxes, depreciation deductions, pool payout variance, payout/network fees, capital upgrades or liquidation fees are modeled. Fixed costs can include recurring maintenance, but major replacements need a future extension. Floating-point arithmetic is for planning, not settlement accounting.

## Source ledger and interpretation

Consulted 2026-12-12; no publication dates shown on retrieved pages:

- Luxor, Hashprice: https://docs.luxor.tech/hashrateindex/hashprice . Defines expected revenue per PH/s per day and the 1 PH/s = 1,000 TH/s conversion. BTC price, network difficulty, subsidy and transaction fees affect hashprice. The input path must express those assumptions consistently; do not apply a second difficulty adjustment on top of it.
- Bitcoin Developer Guide, Mining: https://developer.bitcoin.org/devguide/mining.html . Describes pooled rewards and differing distribution systems; modeled expected revenue does not replicate every pool contract or variance.

Only definitions and technical links are referenced; no market data, source text or proprietary datasets are bundled. Provider rights remain applicable. The matched-budget contract is an original modeling choice, not a claim prescribed by either source. The current tool models BTC only; DOGE/merged mining and financing remain unimplemented.

## Verification and changelog

0.4.0 addition, 2026-12-12: JSON CLI and importable `mining_compare.compare` function, strict input keys, finite-number validation, matched contributions, running/idle energy, fee and salvage assumptions, period audit rows and explicit shortfall errors. Eleven new tests cover analytical results, fees, zero/partial uptime, budget shortfalls, multiple periods, price changes, malformed inputs and actual CLI execution. Combined suite: 47 tests.
