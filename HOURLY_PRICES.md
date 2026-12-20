# Offline normalized hourly-price CSV validator

Python3.12+, standard library only. From the repository root run
`python3 hourly_prices.py prices.csv`. Exit0 prints a summary; exit2 rejects
input without partial JSON or source values in the CLI error. Input is unchanged.

Synthetic prices.csv, original project schema:

```csv
interval_end_utc,node,price_usd_per_mwh
2026-01-01T01:00:00Z,synthetic.node,-12.500000
2026-01-01T02:00:00Z,synthetic.node,0
```

Returns rows2, nodes1, intervals2, min -12.500000 and max0.000000. These are
synthetic values, not market observations. No price prediction, bill, settlement,
curtailment, dispatch or equipment recommendation is supplied.

The header is exact and ordered as shown, with exactly three fields per row.
One to100000 rows within4 MiB UTF-8; API validate(text) enforces the same byte cap.
Node syntax:1..64 ASCII letters/digits/underscore/dot/hyphen. Pair(node, timestamp)
must be unique. Input ordering is arbitrary. Blank/malformed/extra/header-only
rows reject. Standard-library strict CSV supports quoted fields and CRLF, but
not every permissive CSV dialect. BOM headers are not silently rewritten.

Timestamps must be valid YYYY-MM-DDTHH:00:00Z, hours00..23, representing a declared
UTC hour ending. No local-time, daylight-saving, HE24, market-date or offset
conversion; callers must independently establish their source time convention.
Prices are declared USD/MWh, optional minus sign,1..9 integer digits without
leading zeroes (except zero), optionally1..6 fractional digits. No exponent,
leading plus/whitespace, NaN or Infinity. Negative and zero prices are valid.
Decimal arithmetic preserves the admitted values; extrema print six places,
with signed zero canonicalized. No binary-float price conversion or rounding
of out-of-policy inputs. This price range/precision is application policy, not
a market cap or assertion about an upstream report.

Summary includes distinct node/interval counts and first/last UTC endpoints.
By default it does not echo node IDs or individual prices. Coverage, source authenticity
and freshness remain false. No completeness, interval continuity, full-day,
market membership, unit correctness or data authorization is inferred. Limits
are not a hostile-input CPU/memory sandbox. No network access, credentials,
live adapter, API subscription or rate-limit handling exists in this tool.

## Primary-source ledger and blocked integration

Reviewed2026-12-20 UTC. This original normalized schema is NOT a MISO CSV parser
or adapter, and accepts no claimed upstream format by implication.

- https://www.misoenergy.org/markets-and-operations/real-time--market-data/market-reports/ : current page pauses a previously announced posting discontinuation; readers guides/report catalogue exist. This does not verify a CSV schema.
- https://help.misoenergy.org/knowledgebase/article/KA-01518/en-us : help text describes automated extraction through report directories and Data Exchange.
- https://www.misoenergy.org/meet-miso/legal-and-privacy/ : general terms restrict automated access and reuse/redistribution, and say service-specific conditions can prevail. No general data redistribution license was established here.
- https://help.misoenergy.org/knowledgebase/article/KA-01489/en-us : Data Exchange pricing APIs are documented; published limits are100 calls/minute and24000/day per subscription, subject to change. These are reference facts, not exercised tool limits.
- https://cdn.misoenergy.org/MISO%20Data%20Exchange%20User%20Guide674561.pdf : guide describes accounts, API subscriptions, subscription keys and service terms. No account/subscription was created and no terms accepted.

The available source reader could not retrieve the dated CSV or linked ExPost
readers guide. Schema/timezone/sample compatibility is unverified. Conflicting
access guidance and unresolved reuse permission prevent a live integration claim;
no further data fetch or mirrored report was attempted. MISO prices/captures,
source prose and third-party implementations are not bundled. Original MIT code
and synthetic fixtures only; existing license/dependencies/workflows unchanged.
The references document the investigation and limits, not approval of this tool.

Six synthetic test methods cover exact decimals/negative zero, order/quoting,
scoped duplicates, strict schema/time/price grammar, caps/types, and actual CLI0/2
with immutable source and non-echoing errors. Baseline import failed before the
module existed; all440 product and17 harness tests pass locally after implementation.
Hosted checks and published byte hashes are recorded separately in the checkpoint.

## Optional declared hourly window

Run `python3 hourly_prices.py prices.csv --window-start 2026-01-01T01:00:00Z --window-end 2026-01-01T03:00:00Z`.
For the two-row example above, window.nodes reports synthetic.node with
observed_hours2 and missing_hours1. Both flags are required together; API uses
validate(text, window_start=..., window_end=...). Both None preserves defaults.
Endpoints use the same strict UTC hourly timestamp syntax as rows and are both
inclusive. Equal endpoints define one expected hour. Window size is1..8784
expected hourly endpoints, an application resource policy rather than a calendar
year or market schedule. Integer datetime components count slots without floats.

Any row outside the declared window rejects the entire input, not a silent
subset. Optional window output contains start_utc, end_utc,
expected_hours_per_observed_node and nodes sorted by identifier, with node,
observed_hours and missing_hours. Duplicate node/hour rows still reject; missing
counts are expected slots minus unique observed hours. Gaps are reported with
CLI exit0; invalid windows/rows exit2 without partial JSON. Source is unchanged.

Opt-in window output includes observed node identifiers. It cannot detect nodes
absent from the entire input, because no expected node universe is declared.
Zero missing hours only establishes arithmetic completeness for that declared
window and observed node. coverage_verified, freshness_verified and
source_authenticity_verified remain false. No interpolation, local-time/DST
conversion, MISO schema assertion or current-source validation. Existing MISO
integration blockers and original source dates above remain unchanged.

Five new methods failed before implementation and pass afterward; local445
product and17 harness pass. Tests cover unchanged defaults, inclusive boundaries,
known gaps, deterministic multi-node order, leap-year cap, outside/reversed
windows, malformed or unpaired endpoints and actual CLI0/2/immutability.
This is original local counting logic with no new external protocol/formula
claim, third-party code, dependency/license change or upstream-data refresh.
Published hashes/hosted/deployed evidence are separate in engineering-status.json.

## Declared expected nodes

Pass repeated `--expected-node` options with both window endpoints to declare a node universe explicitly:

```sh
python3 hourly_prices.py prices.csv --window-start 2026-01-01T01:00:00Z --window-end 2026-01-01T03:00:00Z --expected-node synthetic.node --expected-node absent
```

The API accepts `expected_nodes=["synthetic.node", "absent"]`. The list must contain 1 to 4096 unique identifiers using the existing ASCII node grammar. A paired valid window is required. Rows for undeclared nodes reject the input. Window results list all declared nodes in sorted order, including entirely absent nodes with zero observed hours and the full missing-hour count. `window.expected_nodes_declared` is true only in this mode. Summary `nodes` still counts observed nodes.

The default behavior and existing observed-node window mode remain unchanged. Earlier limitations about undetectable entirely absent nodes and rejection of header-only files apply to those modes. With a declared universe and window, an exact header-only CSV is accepted: rows, observed nodes and intervals are zero; observed endpoints and price extrema are null; missing hours are reported for every declared node. Empty text, blank rows and malformed CSV still reject. Missing observations never become zero prices. CLI exit 0 means a valid report, including gaps; exit 2 means invalid input.

The universe and window are caller assertions. This does not establish a complete market universe, data authenticity, upstream freshness or device failure. Coverage/authenticity/freshness/network flags remain false. All processing is offline with no new dependencies, license changes or live-adapter claim.
