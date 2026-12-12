# Engineering handoff

## Verified state, 2026-12-12

Added mining_compare.py and eleven tests: offline BTC mining versus direct buying using equal initial capital and equal recurring external budgets. Mining costs use running/idle energy and fixed opex; surplus budget buys BTC. Expected pool rewards are held. Gross hashprice and BTC price are explicit per-period assumptions, not fetched forecasts. Pool and purchase fees apply once. A budget shortfall fails rather than silently adding funds or selling rewards. Terminal equipment salvage is explicit. See MINING_COMPARE.md for full cash-flow conventions, limitations, source ledger and synthetic example. Existing engineering tools remain unchanged.

All 47 tests passed locally, including actual CLI execution and invalid input checks. Published source, tests and documentation matched the locally checked Git blobs byte for byte. GitHub CI passed at 99654b9d1d8c8aa01422d9e9d245d0eedd136227: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/48990890635 . Later documentation-only commits may have separate CI runs. No real market feed, financial account or production equipment was accessed.

## Task graph

Current head/instructions -> primary-source definitions -> matched-budget contract and analytical acceptance cases -> implementation -> full tests/CLI -> privacy/license check -> publication -> remote blob and CI verification. Completed for bounded BTC model. Existing MIT license; no new dependencies.

## Lessons and limitations

- Matching electricity expenses alone is not an equal-capital comparison; match initial and recurring external budgets and define treatment of surplus funds.
- Hashprice already reflects difficulty/subsidy/transaction-fee/price assumptions. Do not double-apply difficulty adjustments. Supply gross hashprice before pool fees.
- Period prices and hashprice are held constant; all BTC is retained and valued at the last price. This is scenario arithmetic, not a forecast.
- Financing, taxes, major equipment replacement, pool variance, payout/network fees, liquidation fees and DOGE/merged mining are unimplemented. No breakeven date or guaranteed profitability is claimed.
- Connector writes returned 403; authorized browser publishing worked. Avoid repeated failed access attempts.

## Next task and backlog

Next bounded capability: offline commissioning readiness/dependency validator. Define prerequisite graph, evidence references and explicit pass/fail/unknown states; detect cycles and missing prerequisites; never imply certification or energization approval. Use synthetic examples and official commissioning guidance.

Then extend financial scenarios only with documented timing/loan and cash-flow contracts; add cooling measurement uncertainty. Maintain this shared toolkit and leave ERCOT maintenance to its existing repositories. Keep public content free of personal credits, private origins and employer/customer artifacts.
