"""Offline BTC mining versus buying scenarios with matched external cash budgets."""
import argparse
import json
import math
from pathlib import Path

TOP = {'capex_usd', 'initial_btc_price_usd', 'hashrate_ths', 'power_kw',
       'idle_kw', 'pool_fee', 'buy_fee', 'salvage_usd', 'periods'}
PERIOD = {'days', 'budget_usd', 'btc_price_usd', 'hashprice_usd_ph_day',
          'uptime', 'electricity_usd_kwh', 'fixed_opex_usd'}


def value(x, name, positive=False, fraction=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError(f'{name} must be numeric')
    try:
        x = float(x)
    except OverflowError:
        raise ValueError(f'{name} exceeds numerical range') from None
    if not math.isfinite(x) or x < 0 or (positive and x == 0) or (fraction and x > 1):
        raise ValueError(f'invalid {name}: require finite nonnegative values, positive prices/hashrate and fractions in [0,1]')
    return x


def compare(scenario):
    if not isinstance(scenario, dict) or set(scenario) != TOP:
        raise ValueError('scenario must have exactly these keys: ' + ', '.join(sorted(TOP)))
    s = {k: value(v, k, positive=k in ('initial_btc_price_usd', 'hashrate_ths'),
                  fraction=k in ('pool_fee', 'buy_fee'))
         for k, v in scenario.items() if k != 'periods'}
    periods = scenario['periods']
    if not isinstance(periods, list) or not 1 <= len(periods) <= 1200:
        raise ValueError('provide 1..1200 periods')
    bought = s['capex_usd'] * (1-s['buy_fee']) / s['initial_btc_price_usd']
    mined = contributions = expenses = 0.0
    rows = []
    for i, raw in enumerate(periods, 1):
        if not isinstance(raw, dict) or set(raw) != PERIOD:
            raise ValueError(f'period {i} must have exactly these keys: ' + ', '.join(sorted(PERIOD)))
        p = {k: value(v, k, positive=k == 'btc_price_usd', fraction=k == 'uptime') for k,v in raw.items()}
        if not p['days'].is_integer() or not 1 <= p['days'] <= 366:
            raise ValueError('days must be an integer from 1 to 366')
        energy = 24*p['days']*(s['power_kw']*p['uptime'] + s['idle_kw']*(1-p['uptime']))
        opex = energy*p['electricity_usd_kwh'] + p['fixed_opex_usd']
        if not math.isfinite(opex):
            raise ValueError('operating costs exceed numerical range')
        if opex > p['budget_usd']:
            raise ValueError(f'period {i} budget cannot fund operating costs; no extra contributions or reward sales are assumed')
        gross = (s['hashrate_ths']/1000)*p['hashprice_usd_ph_day']*p['days']*p['uptime']
        reward = gross*(1-s['pool_fee'])/p['btc_price_usd']
        surplus = p['budget_usd']-opex
        miner_buy = surplus*(1-s['buy_fee'])/p['btc_price_usd']
        direct_buy = p['budget_usd']*(1-s['buy_fee'])/p['btc_price_usd']
        mined += reward+miner_buy
        bought += direct_buy
        contributions += p['budget_usd']
        expenses += opex
        rows.append(dict(period=i, assumptions=p, energy_kwh=energy, opex_usd=opex,
                         gross_reward_usd=gross, reward_btc=reward, surplus_buy_btc=miner_buy,
                         direct_buy_btc=direct_buy, mining_btc=mined, buying_btc=bought))
    total = s['capex_usd']+contributions
    final_price = p['btc_price_usd']
    mining_value = mined*final_price+s['salvage_usd']
    buying_value = bought*final_price
    result = dict(model='synthetic scenario; matched external contributions; all BTC held',
                  assumptions=s, periods=rows, external_contributions_usd=total,
                  mining_btc=mined, buying_btc=bought, operating_costs_usd=expenses,
                  mining_terminal_usd=mining_value, buying_terminal_usd=buying_value,
                  mining_net_usd=mining_value-total, buying_net_usd=buying_value-total,
                  mining_minus_buying_usd=mining_value-buying_value,
                  limitations=['Scenario assumptions are not forecasts or verified market data.',
                      'No debt, taxes, liquidation fees, pool variance or automatic dispatch.',
                      'Terminal values are marked to last period price; salvage is assumed net USD.',
                      'Floating-point planning arithmetic, not settlement accounting.'])
    # Fail explicitly rather than serialize overflow as Infinity/NaN.
    json.dumps(result, allow_nan=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', help='JSON scenario file; see MINING_COMPARE.md')
    args = parser.parse_args()
    try:
        result = compare(json.loads(Path(args.scenario).read_text()))
    except (ValueError, OSError, OverflowError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
