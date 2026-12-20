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
It does not echo node IDs or individual prices. Coverage, source authenticity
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
