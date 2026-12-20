"""Offline BTC mining versus buying scenarios with matched external cash budgets."""
import argparse
import json
import math
import sys
from readiness import MAX_INPUT_BYTES, _unique_object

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
    if not isinstance(scenario, dict) or set(scenario) not in (TOP, TOP | {'financing'}):
        raise ValueError('scenario must have exactly these keys: ' + ', '.join(sorted(TOP)))
    s = {k: value(v, k, positive=k in ('initial_btc_price_usd', 'hashrate_ths'),
                  fraction=k in ('pool_fee', 'buy_fee'))
         for k, v in scenario.items() if k not in ('periods', 'financing')}
    periods = scenario['periods']
    if not isinstance(periods, list) or not 1 <= len(periods) <= 1200:
        raise ValueError('provide 1..1200 periods')
    financed = 'financing' in scenario
    balance = payment = rate = interest_total = payment_total = upfront_fee = 0.0
    down = s['capex_usd']
    if financed:
        f = scenario['financing']
        fields = {'principal_usd', 'rate_per_period', 'term_periods', 'payment_timing'}
        if not isinstance(f, dict) or set(f) not in (fields, fields | {'upfront_fee_usd'}):
            raise ValueError('invalid financing schema')
        balance = value(f['principal_usd'], 'principal_usd', positive=True)
        rate = value(f['rate_per_period'], 'rate_per_period', fraction=True)
        term = f['term_periods']
        if isinstance(term, bool) or not isinstance(term, int) or not 1 <= term <= 1200 or f['payment_timing'] != 'end':
            raise ValueError('require integer term 1..1200 and end-period payments')
        if balance > down:
            raise ValueError('loan principal exceeds equipment capex')
        down -= balance
        upfront_fee = value(f.get('upfront_fee_usd', 0), 'upfront_fee_usd')
        payment = balance/term if rate == 0 else balance*rate/(-math.expm1(-term*math.log1p(rate)))
        if not math.isfinite(payment) or payment <= 0:
            raise ValueError('loan payment exceeds numerical range')
    initial_capital = down+upfront_fee
    if not math.isfinite(initial_capital) or (upfront_fee > 0 and initial_capital <= down) or (down > 0 and upfront_fee > 0 and initial_capital <= upfront_fee):
        raise ValueError('initial owner capital loses finite numerical resolution')
    bought = initial_capital * (1-s['buy_fee']) / s['initial_btc_price_usd']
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
        debt_interest = debt_payment = 0.0
        if financed and balance > 0:
            debt_interest = balance*rate
            debt_payment = balance+debt_interest if i == term else min(payment, balance+debt_interest)
            # A full computed payoff settles principal without a rounded residual.
            principal_paid = balance if debt_payment == balance+debt_interest else debt_payment-debt_interest
            next_balance = max(balance-principal_paid, 0.0)
            if not all(math.isfinite(x) for x in (debt_interest, debt_payment, next_balance)) or principal_paid <= 0 or next_balance >= balance:
                raise ValueError('amortization loses finite numerical resolution')
            balance = next_balance
        if not math.isfinite(opex+debt_payment) or opex+debt_payment > p['budget_usd']:
            raise ValueError(f'period {i} budget cannot fund operating costs and scheduled debt service; no extra contributions or reward sales are assumed')
        gross = (s['hashrate_ths']/1000)*p['hashprice_usd_ph_day']*p['days']*p['uptime']
        reward = gross*(1-s['pool_fee'])/p['btc_price_usd']
        surplus = p['budget_usd']-opex-debt_payment
        miner_buy = surplus*(1-s['buy_fee'])/p['btc_price_usd']
        direct_buy = p['budget_usd']*(1-s['buy_fee'])/p['btc_price_usd']
        mined += reward+miner_buy
        bought += direct_buy
        contributions += p['budget_usd']
        expenses += opex
        rows.append(dict(period=i, assumptions=p, energy_kwh=energy, opex_usd=opex,
                         gross_reward_usd=gross, reward_btc=reward, surplus_buy_btc=miner_buy,
                         direct_buy_btc=direct_buy, mining_btc=mined, buying_btc=bought))
        if financed:
            rows[-1].update(debt_payment_usd=debt_payment, debt_interest_usd=debt_interest, debt_balance_usd=balance)
            payment_total += debt_payment
            interest_total += debt_interest
    total = initial_capital+contributions
    final_price = p['btc_price_usd']
    mining_value = mined*final_price+s['salvage_usd']-balance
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
    if financed:
        result['financing'] = dict(assumptions=dict(f), down_payment_usd=down,
                                   scheduled_payment_usd=payment, payments_usd=payment_total,
                                   interest_usd=interest_total, outstanding_usd=balance)
        result['limitations'][1] = 'Fixed-rate end-period debt only; no taxes, loan fees, penalties, refinancing or dispatch.'
        result['limitations'].append('Terminal mining value is equity after remaining debt; rates are per model period, not inferred annual rates.')
        if 'upfront_fee_usd' in f:
            result['financing'].update(upfront_fee_usd=upfront_fee, initial_owner_capital_usd=initial_capital)
        if upfront_fee > 0:
            result['limitations'][1] = 'Fixed-rate debt with declared upfront fee only; no taxes, other loan fees, penalties, refinancing or dispatch.'
    # Fail explicitly rather than serialize overflow as Infinity/NaN.
    json.dumps(result, allow_nan=False)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', help='UTF-8 JSON scenario, maximum 4 MiB; see MINING_COMPARE.md')
    args = parser.parse_args(argv)
    try:
        with open(args.scenario, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input exceeds byte limit')
        result = compare(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (ValueError, OSError, OverflowError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable mining scenario\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
