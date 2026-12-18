# BTC mining versus buying: matched-budget scenarios

## Optional cash-paid upfront loan fee

Inside financing, optional upfront_fee_usd is a finite nonnegative USD amount paid from owner capital at time zero. It defaults to zero. It is not borrowed, capitalized, amortized or deducted from recurring budgets. Initial owner capital equals capex_usd minus principal_usd plus upfront_fee_usd. The buying path receives that same initial capital and applies buy_fee when purchasing BTC. Borrowed principal remains exclusive to the equipment purchase. External contributions include the fee once; terminal mining equity does not subtract it a second time. Do not also put this fee in fixed_opex_usd.

When the key is present, financing reports upfront_fee_usd and initial_owner_capital_usd separately from down_payment_usd, interest_usd and payments_usd. The fee does not change the debt balance, installment, interest or principal schedule. Omitting the field preserves prior results exactly; explicit zero preserves financial results and adds the declared fee audit fields. Invalid types, negative/nonfinite fees, an overflowing capital sum or a positive component lost to floating resolution are rejected. Capitalized fees and other loan fields remain unsupported. No APR is calculated. rate_per_period remains the contractual periodic interest assumption, not an APR incorporating fees.

Runnable synthetic example: save the financed.json example below, add "upfront_fee_usd":50 inside its financing object, then run `python mining_compare.py financed.json`. Initial owner capital becomes250 USD and total owner contributions1250 USD. Mining still pays400 twice, holds0.02 BTC and has1200 USD terminal equity including1000 assumed salvage; buying holds0.125 BTC worth1250 USD. Mining trails by50 USD. With rate_per_period=0.1 and all other assumptions unchanged, the difference equals minus50 minus total interest. These are conditional reconciliations with synthetic prices, no mining revenue and unchanged equipment value, not market predictions.

Six regression methods cover matched capital, fee loss, zero/omitted compatibility, unchanged amortization, purchase fees and short horizons, schema/numerical rejection, source immutability and actual CLI success0/rejection2.

Primary source ledger, read2026-12-18 UTC:

- CFPB Loan Estimate explainer: https://www.consumerfinance.gov/owning-a-home/loan-estimate/ . Origination charges and cash-to-close distinguish upfront costs from the down payment. Publication/review time not verified. Mortgage disclosure context only, not an equipment-loan legal requirement.
- CFPB interest rate versus APR: https://www.consumerfinance.gov/ask-cfpb/what-is-the-difference-between-a-loan-interest-rate-and-the-apr-en-733/ . Reviewed2026-08-28, modified2026-08-31. Distinguishes the interest rate from an APR that includes certain fees. This tool does not derive APR or apply consumer-loan rules to equipment finance.

Cash-flow matching and the fee model are original explicit conventions, not prescribed by these sources. No upstream code, tables or prose are redistributed; upstream rights remain. Existing MIT license, Python standard library and dependency pins are unchanged. No credentials, rate limits, lending offers, live quotes or source measurements are involved. Retrieval time is not market freshness. Other fees, lender rounding, irregular accrual, taxes, penalties and refinancing remain excluded.

## CLI input validation

The existing `python mining_compare.py scenario.json` command now reads only local UTF-8 JSON, at most4MiB (4194304 bytes). It reads at most limit+1 bytes to reject oversized input before JSON decoding. A valid document padded with JSON whitespace to exactly the limit is accepted; one byte beyond is rejected. The source file is never modified and no output file is created. Output JSON and the compare(scenario) API are unchanged for valid financed/unfinanced scenarios.

Duplicate keys are rejected in every object, including periods and financing. Keys are compared after JSON escape decoding: buy_fee and buy_\u0066ee therefore collide. Invalid UTF-8, malformed/deep JSON, invalid schemas/numbers, numerical failures and unreadable files exit2 with no stdout and exactly `error: invalid or unreadable mining scenario` plus newline on stderr. This intentionally replaces detailed legacy validation/path errors with fixed text. Standard argparse help and usage handling remain for command-line syntax. Successful evaluation exits0 and emits the same indented JSON as before. Importable main(argv=None) returns0 on success; compare() retains its detailed ValueError behavior for API callers.

Six new real-subprocess methods cover valid-output equality, source immutability, top/nested/escaped duplicates, malformed UTF-8/JSON/schema/depth, exact byte boundary and missing/directory paths. Existing financing/engineering assumptions are unchanged. The byte bound is an application limit, not a hostile-input CPU/memory sandbox, file-type isolation or certified security guarantee.

Technical source read2026-12-18 UTC: official Python json documentation https://docs.python.org/3/library/json.html , object_pairs_hook semantics and decoder resource warning. The fetched page identifies Python3.15.3; object_pairs_hook has existed since3.1. Implementation uses existing readiness.py MAX_INPUT_BYTES/_unique_object under the repository MIT license, with no new dependency. No upstream code/prose is copied; publisher rights remain. This local validation repair does not refresh financial sources, market data, loan offers or physical measurements, and requires no credentials/API calls/rate-limit contract.


## Optional equipment financing

Existing scenarios without financing retain their calculation/output contract. Add exactly this optional financing object to use a fixed-rate amortizing loan: principal_usd>0 no greater than capex_usd; rate_per_period finite in[0,1]; term_periods a non-boolean integer1..1200; payment_timing exactly end. The only additional optional loan field is upfront_fee_usd, documented above; other fields/timing modes are rejected. The rate is a fraction per scenario period, not an APR, annual rate or percentage. Each period is one equal contractual interest/payment interval even if its days field varies for mining/energy calculations; this is an explicit abstract convention, not day-count accrual. Match those assumptions to the intended scenario. No automatic month/calendar inference.

Time-zero down_payment_usd=capex_usd minus principal_usd. Mining obtains full equipment capex from this contribution plus borrowing; buying receives that same down payment plus any declared upfront fee for BTC. Borrowed principal is not counted as external owner contributions or given to the buying path. Each period both paths receive the same budget_usd. Mining pays electricity/fixed opex and scheduled debt service before any surplus BTC purchase; buying spends its entire same budget on BTC. Rewards remain held and cannot fund a shortfall. Period cash-flow price conventions remain as below; there is no interest paid on temporarily unspent budgets.

Payment magnitude A=P*r/(1-(1+r)^(-n)), with A=P/n when r=0. Implementation uses log1p/expm1 for the denominator. End-period interest=prior balance*r, principal repayment=payment minus interest. The final term payment clears the remaining represented balance plus interest; tiny floating adjustment is possible. No more payments after payoff. A horizon shorter than the loan term retains outstanding debt; mining_terminal_usd and mining_net_usd then represent equity after subtracting that balance from BTC value plus assumed net equipment salvage. Equity may be negative. The balance deduction is a mark-to-model liability, not a lender payoff quote or a cash-funded extra payment. operating_costs_usd excludes principal and interest; financing reports them separately, and period rows expose debt_payment_usd, debt_interest_usd and debt_balance_usd.

Runnable synthetic zero-rate example, save as financed.json:

```json
{"capex_usd":1000,"initial_btc_price_usd":10000,"hashrate_ths":1000,"power_kw":0,"idle_kw":0,"pool_fee":0,"buy_fee":0,"salvage_usd":1000,"financing":{"principal_usd":800,"rate_per_period":0,"term_periods":2,"payment_timing":"end"},"periods":[{"days":30,"budget_usd":500,"btc_price_usd":10000,"hashprice_usd_ph_day":0,"uptime":1,"electricity_usd_kwh":0,"fixed_opex_usd":0},{"days":30,"budget_usd":500,"btc_price_usd":10000,"hashprice_usd_ph_day":0,"uptime":1,"electricity_usd_kwh":0,"fixed_opex_usd":0}]}
```

Run `python mining_compare.py financed.json` and `python -m unittest discover -s tests`. Both paths receive1200 USD owner capital:200 down plus two500 budgets. Mining pays400 per period, acquires0.02 BTC from surplus, owes0 and has1200 terminal equity including1000 assumed salvage. Buying holds0.12 BTC worth1200. These values test arithmetic, not equipment realism. Changing rate_per_period to0.1 gives about460.952381 per installment and121.904762 total interest; with the same unchanged-price/no-revenue/salvage assumptions, mining trails buying by that interest. This is a conditional reconciliation, not a market prediction.

Primary source ledger, read2026-12-18 UTC:

- numpy-financial PMT official documentation: https://numpy.org/numpy-financial/latest/_api_stubs/numpy_financial.pmt.html . Periodic compounding, end-payment convention, zero-rate equation and PMT equation. Publication time unknown. Formula context only; no package dependency or copied implementation/source prose.
- CFPB, How does paying down a mortgage work?: https://www.consumerfinance.gov/ask-cfpb/how-does-paying-down-a-mortgage-work-en-1943/ . Page reviewed2026-11-20, modified2026-11-25. Explains principal/interest allocation and fixed-payment amortization. General concept reference, not a claim that equipment loans follow mortgage rules or lender terms.

Upstream rights retained; original code/tests use existing MIT. No API credentials/rate limits or live quotes/data fetched. Retrieval time is not market freshness. Counterevidence: other loan fees, lender rounding, taxes, insurance, irregular accrual, penalties, balloons, refinancing and eligibility can change cash flows; they are not modeled. Fixed opex must not double-count modeled loan payments. Results are floating planning estimates, not settlement accounting, a credit offer, investment advice or verified lending suitability. Nonfinite payment/outputs or amortization that loses positive principal reduction fail explicitly; even mathematically valid extreme loans may exceed this finite-resolution model. Existing unfinanced exclusions remain applicable where no financing object is supplied. BTC only; DOGE/merged mining remain unimplemented. No transactions, applications, live equipment or production writes.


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

## Cash-flow contract without financing

At time zero mining spends capex_usd on equipment; buying spends the same amount on BTC at initial_btc_price_usd. Every period both paths receive exactly budget_usd of new external capital. Mining uses that budget to fund electricity and fixed costs, and buys BTC with any surplus at the period price. Buying spends its whole period budget on BTC at that same price. Mining rewards are retained in BTC; they are not sold to pay costs or reinvested in hashrate. No returns compound automatically.

Inputs are fixed within each period. Days must be whole numbers from 1 to 366; 1..1200 periods are accepted. Periods need not be calendar months. Both BTC purchases and reward conversion use the period price, a simplifying convention rather than intraperiod price simulation. The terminal price is the last period price. Mining alone receives salvage_usd as net terminal USD; this is an assumption, not a resale estimate.

Energy_kWh = 24 * days * (power_kw * uptime + idle_kw * (1 - uptime)). Include all running cooling/auxiliary demand in power_kw and downtime demand in idle_kw. Fixed costs apply even at zero uptime. Gross_reward_USD = hashrate_ths / 1000 * hashprice_usd_ph_day * days * uptime. Apply pool_fee once, then divide by period BTC price to obtain expected reward BTC. Supply gross hashprice before pool fees. Buy_fee is a fraction of each purchase budget deducted before acquiring BTC. Fractions are 0..1, not percentages.

If operating costs exceed the period budget, the model fails explicitly. It does not secretly add money, sell rewards or optimize curtailment. Supply a sufficient equal budget to both paths, or use a separate model for reward-funded operation. Initial capex should include installation and required infrastructure. Without financing, no debt or interest is modeled. Neither mode includes taxes, depreciation deductions, pool payout variance, payout/network fees, capital upgrades or liquidation fees are modeled. Fixed costs can include recurring maintenance, but major replacements need a future extension. Floating-point arithmetic is for planning, not settlement accounting.

## Source ledger and interpretation

Consulted 2026-12-12; no publication dates shown on retrieved pages:

- Luxor, Hashprice: https://docs.luxor.tech/hashrateindex/hashprice . Defines expected revenue per PH/s per day and the 1 PH/s = 1,000 TH/s conversion. BTC price, network difficulty, subsidy and transaction fees affect hashprice. The input path must express those assumptions consistently; do not apply a second difficulty adjustment on top of it.
- Bitcoin Developer Guide, Mining: https://developer.bitcoin.org/devguide/mining.html . Describes pooled rewards and differing distribution systems; modeled expected revenue does not replicate every pool contract or variance.

Only definitions and technical links are referenced; no market data, source text or proprietary datasets are bundled. Provider rights remain applicable. The matched-budget contract is an original modeling choice, not a claim prescribed by either source. The tool models BTC only; DOGE/merged mining remain unimplemented. Optional equipment financing is documented above.

## Verification and changelog

0.4.0 addition, 2026-12-12: JSON CLI and importable `mining_compare.compare` function, strict input keys, finite-number validation, matched contributions, running/idle energy, fee and salvage assumptions, period audit rows and explicit shortfall errors. Eleven new tests cover analytical results, fees, zero/partial uptime, budget shortfalls, multiple periods, price changes, malformed inputs and actual CLI execution. Combined suite: 47 tests.
