## Optional expected-load power coverage

power_aggregate.py now accepts expected_load_ids. Missing declared loads suppress full totals with null, retain included_ subtotals and report explicit missing IDs. An empty supplied list is valid only with a declared universe and never becomes zero power. Omission preserves legacy output. See [coverage contract and runnable JSON](POWER_AGGREGATE.md); run python3 -m unittest discover -s tests -p test_power_coverage.py. Original MIT, standard library and no equipment access; declared coverage is not verified physical completeness.

## Curtailment CLI privacy and state-boundary audit

Known invalid/unreadable plan errors now emit a fixed diagnostic without echoing caller paths or JSON field names. Detailed API validation and simulation output remain unchanged; this is not general argument/log redaction.

Three new methods cover504 sampled state scenarios using an independent elapsed-off ledger, priority ties across all six input orders, energy accounting and actual CLI0/1/2 with immutable inputs. Run `python -m unittest discover -s tests -p test_curtailment_audit.py`. One privacy method failed before correction; all570 product/17 harness passed afterward. Temporary bypassed-delay mutant rejected. No scheduling defect or physical validation demonstrated; CURTAILMENT.md retains the original greedy policy, installation, example and limits. No dispatch or equipment writes.

## Independent water-balance acceptance audit

Three new methods check648 synthetic combinations against a per-litre reference, multi-interval outage/recovery, continuation at interval boundaries and actual CLI0/2 with immutable inputs. Run `python -m unittest discover -s tests -p test_water_audit.py`. All567 product and17 harness tests passed locally. An ignored-pump-outage mutant was rejected; no production defect demonstrated or simulator change. Policy remains fill, spill, then withdraw within each interval; continuation does not imply invariance when subdividing an interval. CLI exit0 can contain unmet demand. No physical validation, pump control or operating recommendation. Existing installation/schema/examples remain below.

## Independent mixing conservation audit

Three new methods check128 synthetic two-stream scenarios against an independent80-digit Decimal energy ledger, with zero-flow boundaries, stream permutation, common mass-flow scaling, active-temperature bounds and actual CLI0/2 with immutable inputs/fixed rejection diagnostics. Run `python -m unittest discover -s tests -p test_mixing_audit.py`. All564 product and17 harness tests passed locally. Temporary omitted-specific-heat mutant rejected; no production defect demonstrated or calculator change. Properties and fluid compatibility remain unverified; no equipment control or design approval. Existing installation, schema and runnable examples remain below.

## Independent exchanger acceptance audit

Three new methods check 24 synthetic parallel/counterflow fixtures against a 100-digit Decimal reference, equal/near-equal terminal limits, translation, duty scaling and real CLI0/2 with immutable inputs. Run `python -m unittest discover -s tests -p test_exchanger_audit.py`. All561 product and17 harness tests passed locally. Wrong terminal-pairing mutant rejected; no production defect demonstrated or calculator change. Synthetic numerical acceptance does not establish stream energy consistency, equipment capacity, physical suitability or sizing approval. Existing installation/schema/examples remain below.

## Independent cooling balance audit

Four additional regression methods check 144 synthetic heat/flow cases against exact mass-flow fixtures, property sensitivity, explicit numerical failures and actual CLI exits 0/2. Run `python -m unittest discover -s tests -p test_cooling_audit.py`. All 558 product and 17 harness tests passed locally. A temporary wrong unit-conversion divisor was rejected. No calculation defect was demonstrated; cooling.py and its explicit-property SI contract remain unchanged. Synthetic tests do not validate fluid properties or equipment capacity. Existing installation, runnable examples and applicability are in COOLING.md.

## Pump-power CLI privacy and balance audit

Known input errors now use a fixed diagnostic without echoing caller paths or JSON field names. API validation and accepted calculations remain unchanged; this is not general argument/log redaction.

Three new methods cover128 hydraulic/shaft/motor/drive power and loss cases, efficiency endpoints, zero-duty unknown downstream power and actual CLI0/2 privacy/immutability. Run `python -m unittest discover -s tests -p test_pump_power_audit.py`. All554 product/17 harness tests passed locally; a temporary multiplied-efficiency mutant was rejected. No accounting defect or equipment suitability was demonstrated. Existing SI schema, installation and applicability remain below.

## AC CLI privacy and voltage-reference audit

Known unreadable/invalid input errors use a fixed diagnostic without echoing caller paths or JSON field names. API validation errors and accepted calculations remain unchanged; this is not general argument/log redaction.

Three new regression methods cover48 single/balanced-three-phase cases, inverse capacity, mismatched voltage references, no implicit derating and actual CLI0/2 privacy/immutability. Run `python -m unittest discover -s tests -p test_ac_audit.py`. Local551 product/17 harness passed; temporary omitted-three-phase-factor mutant rejected. No calculation defect demonstrated. Installation, schema and limits remain in AC_CAPACITY.md; caller ratings do not establish compliance.

## Battery CLI rejection privacy and accounting audit

Known input failures now emit a fixed diagnostic without echoing caller paths or JSON field names. Detailed API errors, valid calculations and CLI exit0/2 behavior remain. This is not general argument/log redaction.

Three new regression methods cover192 analytical DC-energy/efficiency/AC-limit scenarios, split-horizon conservation, one-way conversion and actual CLI states with immutable files. Run `python -m unittest discover -s tests -p test_battery_audit.py`. Local548 product/17 harness passed; a temporary omitted-parasitic power-limit mutant was rejected. No accounting defect or equipment suitability was demonstrated. Existing installation, schema and applicability remain in BATTERY_RUNTIME.md.

## Independent generator accounting acceptance

Four new regression methods cover192 binary-exact fuel/power scenarios, split-horizon conservation, independent fuel/electrical scaling, all three CLI states, missing-path privacy and immutable input. Run `python -m unittest discover -s tests -p test_generator_audit.py`.

The existing generator model passed. Temporary copies omitting parasitics from the power limit or consuming target fuel after exhaustion were rejected. No production behavior change or new equipment-validity claim. Local545 product and17 harness tests passed; fuel rate, ratings and transfer remain unverified assumptions.

## Waste-heat CLI rejection privacy and balance audit

Known unreadable/invalid input errors now emit a fixed diagnostic without echoing caller paths or JSON field names. Detailed API validation errors and valid calculation output remain unchanged; this is not general argument/log redaction. Three new regression methods cover216 binary-exact analytical cases, seasonal mismatch, parasitic separation, input immutability and actual CLI0/2. A temporary demand-limit bypass was rejected. Local541 product and17 harness tests passed. No accounting defect was demonstrated, field validation or equipment access performed.

## Independent punch-list closure acceptance

Four additional regression methods exercise 1,152 independent acceptance combinations, transitive retests, chronology, open items, input immutability, and actual CLI exits 0/1/2. Run them with `python -m unittest discover -s tests -p test_punch_audit.py`.

The existing closure implementation passed this audit. Temporary copies bypassing either revision checks or prerequisite readiness were rejected by the tests. Closure semantics remain unchanged. Local verification passed 538 product tests and 17 harness tests. Evidence contents and acceptance remain unverified metadata; no equipment authorization is supplied.

## Optional maintenance due-soon window

Add optional root `due_soon_days` to a maintenance plan, then run `python maintenance_due.py plan.json` or call `evaluate(plan)`. The window must be an integer from 0 through 36500; booleans, null, fractions and strings reject. Tasks with accepted completion/evidence references and `0 < days_until_due <= due_soon_days` receive state `due_soon`. Due today stays `due`, past due stays `overdue`, future tasks outside the window stay `scheduled`, and missing completion or evidence stays `unknown`. Evidence references remain unauthenticated.

Save this synthetic example as plan.json:

```json
{"as_of":"2024-03-01","due_soon_days":7,"tasks":[{"id":"filter-check","asset":"pump","interval_days":9,"last_completed":"2024-02-28","evidence":"record-1"}]}
```

The task is due on 2024-03-08, seven UTC calendar days after as_of, and is due_soon. Moving interval_days to 10 leaves it scheduled. A zero window labels no future task due_soon. The supplied window is echoed in output only when present; omission preserves the legacy schema and serialized result. The implementation compares exact calendar-day differences, without constructing an end-of-window date that could overflow near year 9999. Existing due-date overflow still rejects. Inputs and task ordering remain unchanged.

Test with `python -m unittest discover -s tests -p test_due_soon.py`. Six new analytical/validation/calendar/actual CLI methods bring local acceptance to 534 product and 17 harness tests. Python 3.10+, existing MIT standard-library code and private-error CLI behavior retained; no dependency or workflow/pin changes. This is caller-defined bookkeeping, with no interval recommendation, equipment suitability, authenticated evidence, dispatch or source-freshness claim.

Source ledger: local extension of the existing explicit UTC calendar-date model and maintenance contract; prior source references and review dates remain below. Inclusive due-soon classification is an original reporting convention, not an external maintenance requirement. No new external standard/API/formula claim or source-data fetch was needed, and no upstream text/code copied. Offline operation requires no credentials or service rate limits.

## Modbus audit and CLI rejection privacy

Known input/read/decode/schema failures in `modbus_map.py`, `modbus_batches.py` and `modbus_responses.py` now return fixed diagnostics ending in Modbus map, Modbus batch plan and Modbus responses respectively, with prefix `error: invalid or unreadable `. Exit2 and no JSON remain. Caller file paths, duplicate field names and other raw exception details are omitted. Detailed API errors, argparse help/usage, accepted output, address/width/batching/word extraction stay unchanged. This is narrow diagnostic privacy, not general argument/log redaction.

Run `python -m unittest discover -s tests -p test_modbus_audit.py`. Four new methods cover all supported16/32-bit type address endpoints,125/126 PDU quantities,20 independent near-zero/near65535 layouts with varied request caps/gaps, occupied-register sets, point offsets, gap counts, reversed response order, big-word extraction, truncation rejection and immutable actual CLI0/2 cases. Both boundary/coverage methods passed before correction; both privacy methods failed, and separate CLI probes confirmed missing-path/duplicate-field disclosure in all three scripts. No address/coverage calculation defect demonstrated in this bounded audit. Full local acceptance:528 product and17 harness tests.

Original MIT stdlib and existing installation/examples/source ledger retained; no dependencies, workflow/shared pin or equipment behavior changed. Official primary-reference fetch attempted2026-12-20UTC at https://www.modbus.org/docs/Modbus_Application_Protocol_V1_1b3.pdf was unavailable. No newly verified protocol requirement or source-data freshness is claimed. This local handler/test repair needs no copied upstream material or service credentials/rate limits. Existing zero-based conventions and physical/authenticity limits remain.

## Offline fleet efficiency rollup

Run `python mining_efficiency.py fleet.json --fleet` or call `calculate_fleet(document)`. Existing single-snapshot API/default CLI stay unchanged. Save this synthetic plan as fleet.json:

```json
{"matched_interval":true,"disjoint_power":true,"power_boundary":"miner_ac","members":[{"id":"a","hashrate_th_s":100,"power_w":3000},{"id":"b","hashrate_th_s":300,"power_w":6000}]}
```

Output is complete with400TH/s,9000W and22.5J/TH: sum paired watts divided by sum paired TH/s, not mean member J/TH (25 here). Root fields must be exactly those shown; booleans are strict, boundary is miner_ac or site_ac, members1..4096, each member exactly id/hashrate_th_s/power_w. IDs are unique1..64 ASCII identifiers using existing readiness identifier rules. Readings are finite nonnegative numbers or null; booleans reject.

Missing either reading excludes the entire pair. member_count/included_count/excluded_ids/coverage_complete expose coverage; totals describe included pairs only. observed_joules_per_th may report a partial subset; joules_per_th stays null unless coverage is complete. No included pair gives null totals and unavailable status. False matched_interval or disjoint_power suppresses both ratios with unmatched_interval or power_overlap_unknown status. Otherwise zero totals yield zero_both/zero_hashrate/zero_power and null ratios. Coverage remains independently explicit even in these states. Positive power at zero member hashrate remains included in fleet consumption. Floating totals/ratios use math.fsum and reject overflow or positive-ratio underflow; these are numerical estimates, not measured accuracy.

Callers assert a common sample interval and disjoint power boundaries. Do not combine an upstream site meter with downstream miner readings. This tool cannot authenticate intervals, meter boundaries, missing-data bias, ratings or hardware identity. No polling, source freshness, profit/savings or equipment operations. Inputs immutable; invalid CLI input exits2 with fixed diagnostic/no JSON. Test `python -m unittest discover -s tests -p test_fleet_efficiency.py`; six new methods bring local acceptance to524 product and17 harness tests. Python3.10+, original MIT stdlib, no dependency/workflow/pin changes.

Source ledger reviewed2026-12-20UTC: [NIST SI Units](https://www.nist.gov/pml/owm/metric-si/si-units) for base/derived-unit and prefix context. Ratio-of-sums and coverage policy are original model choices, not NIST-prescribed fleet procedures. Existing single-snapshot W/(TH/s)=J/TH interpretation retained. NIST SP811 chapter4 fetch was unavailable, so no newly verified chapter-specific claim. Public documentation reference only, no upstream text/code copied; offline operation has no API credentials/rate limits or live measurement/publication timestamps.

## Solar/BESS energy summary

Run `python solar_bess.py solar-plan.json --summary` using the complete example below, or call `solar_bess.summarize(plan)`. Default CLI output and `simulate(plan)` remain unchanged. Summary returns schema_version1, interval_count, total_seconds, eleven accumulated Wh fields (solar, critical/mining requested, served/unserved critical/mining, AC charge/discharge, curtailed solar and conversion losses), plus initial_stored_wh/final_stored_wh and existing no-equipment/no-rating/no-whole-miner flags. Storage values are first/last endpoints, never summed.

For the example below:2 intervals,7200 seconds,1000 solar Wh,300 critical Wh served,100 mining Wh served,200 mining Wh unserved,600 conversion-loss Wh and0 final stored Wh. Summary uses the existing validated simulation, including reserve/timestamp/continuity checks. It applies math.fsum to already-rounded interval energy outputs; totals are floating estimates rather than exact rational aggregates, so conservation comparisons require suitable numerical tolerance. Integer durations sum exactly. It does not sum reserve levels or infer source timestamps, physical validation, savings or dispatch. Inputs remain immutable; invalid plans retain exit2/fixed diagnostic/no JSON.

Test with `python -m unittest discover -s tests -p test_solar_summary.py`. Six analytical/variable-duration/storage/validation/actual CLI methods bring local acceptance to518 product and17 harness tests. Original MIT, Python3.10+ standard library, no new dependencies or workflow/pin changes. This local reporting addition reuses the existing model and source ledger, makes no new external protocol/formula claim and requires no service credentials/rate limits or source-data refresh.

## Optional UTC timestamps for solar/BESS intervals

Add `start_utc` to every interval or omit it from every interval. Accepted syntax is exactly 20 ASCII characters `YYYY-MM-DDTHH:MM:SSZ`, with a valid Gregorian date in years0001..9999 and seconds00..59. Offset forms, fractional seconds, lowercase separators, leap-second labels and local times reject. The interval end must fit the same calendar range. Each subsequent start must equal the preceding start plus its integer `seconds`, rejecting gaps, overlaps, duplicate starts and reverse order. Input order is retained; no sorting or inferred intervals.

Timestamped output rows add `start_utc` and exclusive `end_utc`. Untimestamped schema/version/output and energy/reserve arithmetic remain unchanged. Timing uses idealized 86400-second days, without leap-second adjustment or timezone conversion. Times are caller assertions, not authenticated measurements, current data, weather observations or dispatch instructions.

Python3.10+, standard library and original MIT license. Save the following as `solar-plan.json`, then run `python solar_bess.py solar-plan.json`:

```json
{"capacity_wh":1000,"initial_wh":0,"charge_w":1000,"discharge_w":1000,"charge_efficiency_bp":8000,"discharge_efficiency_bp":5000,"intervals":[{"seconds":3600,"solar_w":1000,"critical_w":0,"mining_w":0,"start_utc":"2024-02-29T23:00:00Z"},{"seconds":3600,"solar_w":0,"critical_w":300,"mining_w":300,"start_utc":"2024-03-01T00:00:00Z"}]}
```

The first interval ends at `2024-03-01T00:00:00Z`; the second ends at `2024-03-01T01:00:00Z`. Energy results remain final stored0Wh, second-interval critical served300Wh and mining served100Wh. Changing the second start to `2024-03-01T00:00:01Z` rejects with exit2, fixed private diagnostic and no JSON. Inputs remain unchanged. Test with `python -m unittest discover -s tests -p test_solar_timestamps.py`. Six new methods cover legacy parity, leap/year rollover, variable durations, reserve coexistence, strict syntax, bounds, continuity and actual CLI0/2. Local acceptance:512 product and17 harness tests.

Technical source ledger, reviewed2026-12-20UTC: [RFC3339 sections5.6/5.7](https://www.rfc-editor.org/rfc/rfc3339.html) specifies a broader timestamp grammar; this implementation deliberately supports the narrower whole-second uppercase-Z subset. [Python datetime documentation](https://docs.python.org/3/library/datetime.html) documents aware UTC values, years1..9999, idealized days and arithmetic overflow. Public documentation was read for reference only; no upstream text/code redistributed, credentials or API calls required by the tool, and no data-rate-limit/freshness claim. Calendar continuity is a model convention, not prescribed by RFC3339.

## Evidence history CLI rejection privacy and transitive audit

`readiness_history.py` now returns fixed `error: invalid or unreadable readiness history` for known read/decode/schema failures, exit2 and no JSON. Missing file paths and caller-supplied duplicate JSON field names are omitted. Detailed API exceptions, argparse usage/help, accepted output and exit0/1 readiness states remain. This is not general argument/log redaction.

Run `python -m unittest discover -s tests -p test_history_audit.py`. Four new methods check a three-task transitive retest chain, current prerequisite pins at each level, six current-status/acceptance cases, failure preservation, superseded revisions, order/input immutability and actual CLI exits0/1/2. The two disclosure methods failed before correction; the two history audits passed without a demonstrated state-rule defect. Full local acceptance:506 product and17 harness tests passed.

Existing installation, examples, commissioning source ledger, original MIT and stdlib dependencies remain. No revision/acceptance/chronology algorithm, workflow/pin or equipment behavior changed. Synthetic metadata is not authenticated evidence, certification or energization approval. This local diagnostic/test addition introduces no new external commissioning requirement, source fetch or upstream freshness claim.

## Solar/BESS CLI rejection privacy and balance audit

Known input/read/decode/schema failures in `solar_bess.py` now return the fixed diagnostic `error: invalid or unreadable solar/BESS plan`, exit 2 and no JSON. File paths and caller-supplied duplicate field names are omitted from these diagnostics. API exception detail, argparse help/usage and simulation arithmetic remain unchanged; this is not general argument/log redaction.

Run `python -m unittest discover -s tests -p test_solar_audit.py`. Four new methods cover an independent two-interval energy/reserve ledger, 27 empty/full/reserve/solar combinations with conservation and AC power/priority checks, real CLI success, immutable files and missing/duplicate/decode/schema rejection. Two disclosure regressions failed before correction; both balance methods passed. Full local acceptance: 502 product and 17 harness tests passed.

No accounting defect was demonstrated by this bounded audit. Original MIT and stdlib only; no dependency, license, workflow/pin, API schema or device operation changes. Existing installation, examples, solar source ledger and explicit model limits remain below. Pure local diagnostic/test work adds no external formula, measured solar data, physical rating validation or upstream freshness claim.

## Mining financing payoff correction

A full computed payoff now settles the modeled principal explicitly, preventing subtraction roundoff from leaving a residual balance and rejecting a later zero-budget period. Reproducer: synthetic principal USD1, rate0.1 per model period and term6 previously left about2.7755575615628914e-17 USD after the final payment. A payment equal to computed principal plus period interest sets principal paid to the current balance. There is no epsilon or arbitrary residual-debt forgiveness. Partial-horizon debt, payment amounts, budget rejection, matched contributions and scenario assumptions remain.

Run `python -m unittest discover -s tests -p test_mining_payoff.py` for four regressions, including independent100-digit Decimal loan/cash-flow comparisons, zero mining output, short-horizon debt, underfunding and actual CLI maturity/follow-up cases. Python3.10+, stdlib, existing original MIT license. Full local acceptance:498 product and17 harness passed. This is planning arithmetic, not settlement accounting, a market forecast or an actual lender quote. No dependencies, workflow pins, credentials, network/device actions or live data changed.

Primary context reviewed2026-12-20UTC: [CFPB payoff amount versus current balance](https://www.consumerfinance.gov/ask-cfpb/what-is-a-payoff-amount-and-is-it-the-same-as-my-current-balance-en-205/), page reviewed2026-08-28, modified2026-08-31. Its mortgage context includes interest and potentially fees/penalties beyond principal. This tool retains its explicitly limited fixed-period scenario model; the original numerical settlement correction is not prescribed or validated by CFPB. No upstream prose/code or customer data copied.

## Independent sampled thermal-profile acceptance

`python -m unittest discover -s tests -p test_thermal_profile_audit.py` runs three new audit methods. An independent Fraction prefix-integral oracle checks 4,374 three-interval profiles across six timesteps and nine dyadic duties, plus zero/partial storage, zero-duty elapsed time, immutable input and a real CLI boundary case. Exact dyadic inputs make equality checks useful without a floating-point tolerance. The suite rejects isolated temporary late-depletion and shifted-start mutations; baseline passes.

Local acceptance: 494 product and 17 harness tests passed. No concrete runtime defect was demonstrated; thermal_profile.py is unchanged. The oracle is bounded synthetic arithmetic coverage, not an exhaustive numerical proof, continuous depletion timestamp, physical-property/loss/stratification validation or equipment authorization. Existing Python installation, examples, sensible-storage provenance and model limits remain below. Original MIT, stdlib only; no dependencies, workflow pins, live data or equipment operations changed. Pure local acceptance work adds no new external source claim or freshness.

## Thermal buffer independent acceptance audit

Four additional offline audit methods compare all energy/runtime outputs with a 100-digit Decimal reference, test equivalent mass scenarios and energy-time closure, preserve gross energy at zero usable fraction, exercise explicit range/zero-duty rejection, and run actual CLI success/failure with immutable input. Run `python -m unittest discover -s tests -p test_thermal_buffer_audit.py`. Full local acceptance: 491 product and 17 harness tests passed.

No calculation defect was demonstrated in this bounded audit; thermal_buffer.py is unchanged. These synthetic arithmetic checks do not establish physical accuracy, property validity, thermal losses, equipment suitability or exhaustive floating-point correctness. Existing installation, examples, MIT license, sensible-storage source ledger and applicability limits below remain authoritative. This local acceptance-test addition makes no new external formula or source-freshness claim and introduces no dependency, workflow, network or equipment operation.

## Forward cooling uncertainty cancellation correction

`cooling_uncertainty.py` now preserves a nonzero residual at flow/delta-T correlation -1 when distinct input ratios previously rounded to the same float. This narrow path subtracts exact rational ratios of the validated binary float inputs, then rounds once. True exact cancellation remains zero; unsupported range and underflow remain explicit errors. Other modes, nominal balance and CLI schema are retained.

Run `python -m unittest discover -s tests -p test_forward_cancellation.py` for four offline checks, including actual CLI exits 0/2. The synthetic flow3, delta-T6.000000000000002, u_flow1 and u_delta-T2.0000000000000004 case with density3600 and heat capacity1 has a positive residual near4.440892098500626e-16kW against a separate100-digit product-derivative reference. A prior decimal-intended zero fixture now uses exactly representable inputs. Binary input values define this numerical contract; small residuals are not physical measurement resolution.

Primary formula source: [NIST TN1297 AppendixA, law of propagation of uncertainty](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty), equationA-3,1994 edition context, reviewed2026-12-20UTC; page update2025-09-11 is document metadata. The source supports first-order sensitivity/covariance propagation, not the original rational implementation. No external code or prose copied; original MIT and stdlib only. No API credentials, rate limit or live data involved. This change does not validate correlation, fluid properties, large-relative-uncertainty linearization, coverage probability or equipment sizing.

## Correlated inverse-flow cancellation correction

The inverse-flow standard-uncertainty path now preserves a nonzero residual when correlation is exactly+1 and two distinct relative uncertainties merely round to equal binary floats. It subtracts exact rational ratios of the already validated binary-float inputs before converting that residual to float. Genuine equal ratios still cancel; other property uncertainties remain in the combined result. Range/underflow rejection stays explicit. This is a narrow numerical correction, not general arbitrary-precision propagation, certified interval arithmetic or validation of supplied correlations/properties. Independent and interval modes retain their existing contracts; no coverage probability or physical equipment sizing claim.

Synthetic CLI example on Python3.10+ standard library, no dependency installation:

```sh
python3 cooling_flow_uncertainty.py --mode standard --heat-kw 3 --density-kg-m3 1 --cp-kj-kg-k 1 --delta-t-k 6.000000000000002 --u-heat-kw 1 --u-density-kg-m3 0 --u-cp-kj-kg-k 0 --u-delta-t-k 2.0000000000000004 --heat-delta-t-correlation 1 --properties-independent --properties-note synthetic
python3 -m unittest discover -s tests -p test_cooling_cancellation.py
```

The first-order combined result is approximately4.440892098500623e-14 m3/h rather than the previous false zero. These synthetic properties/uncertainties are numerical fixtures, not a real fluid or a claim that a large-relative-uncertainty first-order model is physically adequate. Four methods check independent energy balance, a100-digit Decimal derivative reference, true/false cancellation, property contributions, negative correlation, extreme range failures and actual CLI0/2. Fraction is part of the Python standard library; original MIT implementation, no external code or specification prose copied.

Primary mathematical provenance reread2026-12-20UTC: [NIST TN1297 Appendix A](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty), 1994 edition context, equationA-3 covariance terms and first-order sensitivity coefficients. The public page states updated2025-09-11; that is document metadata, not measurement freshness. For inverse flow the heat and delta-T derivatives have opposite signs. Rational evaluation is the project numerical implementation choice, not a method prescribed or certified by NIST. No upstream dataset, credentials, live reads/writes or API rate limits.

## Service history audit and maintenance CLI diagnostics

Run `python3 -m unittest discover -s tests -p test_service_audit.py` for synthetic duration/rework, horizon, missing-evidence and actual maintenance CLI checks. No history/status defect was demonstrated under the existing declared policies. The audit independently checks100 seconds across rework states and all four completion/evidence presence combinations. Future completions and horizons before latest events reject; missing maintenance evidence/date stays unknown. These are bounded regression examples, not proof of every possible history.

`python3 maintenance_due.py maintenance.json` retains the documented installation/example and success JSON below. Known runtime read/decode/schema failures now exit2 with fixed stderr `error: invalid or unreadable maintenance plan` and no JSON. Raw paths, input fragments and duplicate-field names are not echoed by that handler. This changes diagnostic text; use exit status rather than parsing former exception messages. API exception detail, successful report fields and ordinary argparse usage/help remain. No general output/argument redaction, evidence authentication, maintenance suitability or hostile-resource sandbox claim.

The correction and audit concern local behavior only; no new external protocol/formula/source claims are introduced. Existing date/arithmetic source ledger, original MIT licensing and dependency/workflow pins remain applicable. No live data, equipment access, dispatch, credentials or source freshness.

## Offline SNMP point inventory

Python3.10+ standard library, no dependencies to install. Save inventory.json:

```json
{"points":[{"device":"synthetic.a","oid":"1.3.6.1.2.1.1.3.0","unit":"declared-unit"}]}
```

```sh
python3 snmp_points.py inventory.json
python3 -m unittest discover -s tests -p test_snmp_points.py
```

API `snmp_points.evaluate(plan)` accepts exactly points, a list of1..4096 exact device/oid/unit records. Device is a caller-defined case-sensitive ASCII label matching `[A-Za-z0-9_.-]{1,64}`; it is not an address or authenticated identity. Unit is1..64 printable ASCII characters without leading/trailing whitespace; internal spaces and explicit unknown labels are permitted. No unit registry, dimensional analysis or conversion is performed. OIDs use existing snmp_oid.parse_oid canonical numeric grammar and bounds. Duplicate(device label,numeric OID) pairs reject even when unit differs; the same OID under distinct labels is allowed. Output sorts by device label then numeric arc tuple, so1.3.2 precedes1.3.10. Inputs are not mutated. Units_verified, semantic_validation and network_access are false in the JSON output.

CLI reads at most1MiB plus one rejection byte, rejects oversized UTF-8 JSON, duplicate keys, nonstandard constants, malformed/deep input and invalid records. Success exits0; runtime input/read failures exit2 with fixed diagnostic and no partial JSON. API takes already-allocated dictionaries; neither API nor CLI is a hostile-process sandbox. No live fetch, discovery, credentials, BER/SNMP packets, MIB assignment/type/index validation, device authorization or vendor compatibility claim. Labels do not establish physical uniqueness across networks.

Primary provenance: [RFC2578](https://www.rfc-editor.org/rfc/rfc2578.html), April1999 sections3.5/3.6, reread2026-12-20UTC for numeric OID limits and the distinction between numeric values and registered meanings. Existing snmp_oid source ledger supplies root constraints. JSON shape, device/unit labels and size policies are original project choices, not RFC requirements. Original MIT code extends the existing MIT inventory pattern; no specification text/code or external datasets redistributed. Public reference remains subject to its source copyright notices. No API credentials, live-source rate limits, measurement or publication freshness applies.

## Offline SNMP numeric OID validation

Python3.10+ standard library, no installation dependencies:

```sh
python3 snmp_oid.py 1.3.6.1.2.1.1.3.0
python3 -m unittest discover -s tests -p test_snmp_oid.py
```

API `snmp_oid.parse_oid(text)` returns an immutable tuple of integers or raises ValueError. Accepts only a plain string containing2..128 ASCII decimal arcs separated by single dots. Root must be0,1 or2. Second arc is0..39 under root0 or1; under root2 it may reach4294967295. Every remaining arc is0..4294967295. Strict canonical text policy rejects leading zeros except zero itself, leading/trailing dots, signs, whitespace, names, Unicode digits and URN prefixes. This is a narrow numeric input contract, not a universal SNMP CLI syntax. Maximum1398 characters follows from one root digit and127 ten-digit arcs with separators; length is checked before splitting or integer conversion. Caller/OS argument allocation occurs before validation; this is not a hostile-process sandbox.

Success exits0 with schema_version, oid, arcs, arc_count, assignment_verified=false and network_access=false. Numeric validation errors exit2 with fixed runtime diagnostic and no JSON. Ordinary argparse usage/help behavior remains. Numeric structure does not establish registry assignment, MIB type/index semantics, scalar instance correctness, access permission or vendor support. No BER/CBOR encoder/parser, network reads, discovery, authentication or device writes.

Primary source ledger, reviewed2026-12-20UTC: [RFC2578](https://www.rfc-editor.org/rfc/rfc2578.html), April1999 sections3.5/7.1.3, supplies SMIv2 arc count/value limits and root values. [RFC9090](https://www.rfc-editor.org/rfc/rfc9090.html), July2021 section2, explains the root-dependent second-arc restriction; no CBOR/BER functionality is implemented. [RFC3061](https://www.rfc-editor.org/rfc/rfc3061.html), February2001 section2, provides dotted numeric text context; rejecting prefixes is this tool's policy, not a claim to validate URNs. Original MIT implementation and synthetic tests; no RFC text/code or third-party datasets redistributed. References publicly read for technical provenance, with RFC copyright/license notices retained at their source. No credentials, live data, API rate limits or upstream measurement/publication freshness applies.

## Offline BACnet point inventory

Python3.10+ standard library; no dependency installation. From this repository, save points.json:

```json
{"points":[{"device":"synthetic.a","object_type":3,"instance":15,"unit":"declared-unit"}]}
```

```sh
python3 bacnet_points.py points.json
python3 -m unittest discover -s tests -p test_bacnet_points.py
```

API `bacnet_points.evaluate(plan)` takes a dictionary with exactly `points`, a list of1..4096 dictionaries containing exactly device/object_type/instance/unit. Device labels are case-sensitive caller-defined ASCII identifiers matching `[A-Za-z0-9_.-]{1,64}`. They are not BACnet device instances, network addresses or authenticated identities. Unit is1..64 printable ASCII characters with no leading/trailing whitespace; internal spaces are allowed. Labels such as unknown are accepted explicitly; no unit registry, dimensional analysis, conversion or correctness check is performed.

Object type/instance use existing bacnet_oid.encode strict integer bounds0..1023 and0..4194303; booleans/floats/strings reject. Raw reserved/wildcard values remain representable without semantic endorsement. Duplicate(device label, packed object identifier) rejects, even when unit labels differ. The same identifier under another case-sensitive device label is allowed. Returned points are sorted by device/identifier and include object_identifier; the example yields12582927. Device_count counts declared labels only. Input objects/files are unchanged.

CLI reads at most1MiB+one sentinel byte and rejects inputs above1MiB UTF-8, duplicate JSON keys, nonstandard constants, malformed/excessively nested input or invalid records. Success exits0 and emits JSON after validation; runtime input/read failure exits2 with a fixed diagnostic and no partial JSON, echoed input or path. Normal argparse usage errors retain usage help. API input dictionaries are structurally bounded; CLI byte cap does not apply to already-created Python objects and is not a hostile-resource sandbox. units_verified/semantic_validation/network_access remain false. No protocol packets, discovery, vendor compatibility, verified physical uniqueness, device writes or equipment authorization.

Primary source ledger: [OPC Foundation OPC30030 v2.00.1 section10.2.1](https://reference.opcfoundation.org/specs/OPC-30030/10.2.1), reread2026-12-20UTC, documents the10/22-bit layout used by existing bacnet_oid. The JSON schema, labels, duplicate scope and bounds are original local policy, not a standardized BACnet point-map format. Original MIT code and synthetic tests; no specification text/code copied or redistribution permission inferred. No new dependencies, API credentials, rate limits, live integration or upstream measurements.

## Offline BACnet object identifier

Requires Python 3.10+ only; no dependency installation. Run from this repository:

```sh
python3 bacnet_oid.py encode 3 15
python3 bacnet_oid.py decode 12582927
python3 -m unittest discover -s tests -p test_bacnet_oid.py
```

API: `encode(object_type, instance)` returns an integer; `decode(value)` returns numeric fields. Type uses the upper 10 bits (0..1023); instance uses the lower 22 bits (0..4194303). Unsigned values span 0..4294967295. Packing is `(object_type << 22) | instance`. JSON includes four big-endian contents octets as hexadecimal, without an application tag or packet. The example yields `00c0000f`. CLI accepts canonical unsigned decimal only; success exits 0, invalid input exits 2 without partial JSON. API rejects booleans, non-integers and out-of-range fields. No masking of invalid inputs.

This is raw bit-field arithmetic. Reserved/wildcard combinations are represented without semantic endorsement. No type-name registry, object uniqueness, device compatibility, discovery, packet parsing, device writes or live validation. `semantic_validation` and `network_access` remain false.

Technical source ledger: [OPC Foundation OPC 30030 v2.00.1 section 10.2.1](https://reference.opcfoundation.org/specs/OPC-30030/10.2.1), public reference reviewed 2026-12-20 UTC. It documents the field layout, octet order and known example. Original MIT implementation and synthetic tests; source linked for technical facts, no specification text/code redistributed and no grant to redistribute the specification inferred. No API credentials, service requests or rate limits apply to this offline CLI. This is not a complete BACnet or OPC UA implementation.

Optional hourly-price coverage now accepts a caller-declared node universe, including entirely absent nodes. See [HOURLY_PRICES.md](HOURLY_PRICES.md).

# Infrastructure Toolkit

Optional per-node hourly gaps: `python3 hourly_prices.py prices.csv --window-start 2026-01-01T01:00:00Z --window-end 2026-01-01T03:00:00Z`. Inclusive UTC hourly endpoints, bounded windows and observed-node counts are documented in [HOURLY_PRICES.md](HOURLY_PRICES.md). Default output is unchanged; full market coverage remains unverified.

Offline hourly-price validation: `python3 hourly_prices.py prices.csv`. See [HOURLY_PRICES.md](HOURLY_PRICES.md) for the original UTC/USD-per-MWh schema, synthetic example and source ledger. Exact decimal prices, duplicate checks and explicit unknown coverage/freshness. MISO format/live integration remains unverified.

Optional snapshot interval policy: `python3 fleet_compare.py --maximum-elapsed-microseconds 86400000001 history.json`. See [FLEET_COMPARE.md](FLEET_COMPARE.md) for the synthetic fixture, exact integer boundaries and unverified timestamp semantics. Default behavior is unchanged.

Optional offline hardware-error deltas: `python3 fleet_compare.py --include-hardware-errors history.json`. See [FLEET_COMPARE.md](FLEET_COMPARE.md) for synthetic input, explicit unknown/reset states and caller-declared identity/epoch limits. Default comparison output is unchanged.

## Optional per-device cgminer counters

`python3 cgminer_devs.py --include-counters response.json` retains reported
Accepted, Rejected and Hardware Errors counts for offline ASC/PGA fixtures.
Missing counters and reset epoch remain null; present values require exact
nonnegative integers in 0..2^63-1. Default output stays unchanged.
See [CGMINER_DEVS.md](CGMINER_DEVS.md) for the synthetic input, source ledger,
validation and limits. No device access, interval/error-rate calculation or
verified counter epoch, freshness, authenticity or vendor compatibility.

## Offline static-reservoir NPSH available

Python3.12+, no dependency installation. Save npsh.json and run `python npsh_available.py npsh.json`:

```json
{"surface_pressure_pa_abs":101000,"vapor_pressure_pa_abs":1000,"density_kg_m3":1000,"gravity_m_s2":10,"surface_elevation_m":2,"suction_loss_m":1}
```

This synthetic arithmetic fixture returns pressure_head_margin_m10 and npsha_m11, both meters of the declared liquid. It is not a water-property table or site scenario. Exact six-field schema; all numbers finite and nonboolean. Surface absolute pressure, density and gravity must be positive; absolute vapor pressure and suction loss nonnegative. Elevation is signed: free surface above pump datum positive, below negative. No defaults or automatic pressure/unit/property conversion. Gauge-named keys reject, but mislabeled numeric values cannot be detected. Supply absolute surface pressure directly, including the atmospheric contribution where applicable; no atmosphere lookup or second atmospheric term.

NPSHa=(P_surface_abs-P_vapor_abs)/(density*gravity)+surface_elevation-suction_loss. This is a single static supply-reservoir balance with negligible free-surface velocity and steady incompressible liquid. The datum must be the applicable pump suction reference. Supply density/vapor pressure for the same fluid, temperature and condition, and dissipative suction losses for the intended flow. The flow, piping and losses are not solved. There is no separate suction velocity-head subtraction in this reservoir formulation. It is not a suction-gauge measurement formula or closed-loop network solver.

Signed and zero results are retained: changing elevation to-20 yields-11m. Neither positive nor negative arithmetic establishes pump suitability, a safety margin or actual phase stability. NPSH required is not supplied or inferred; no comparison, acceptance verdict or cavitation-free claim. No fluid lookup, uncertainty, dissolved gas, compressibility, transient/acceleration head, diaphragm-pump performance, tank depletion, live instrumentation or equipment controls. Outputs retain all declared inputs; npsh_required_known, pump_suitability_verified, properties_verified and equipment_access are false.

Implementation divides the pressure difference by density then gravity and uses math.fsum for the signed head terms. Nonfinite results and a nonzero pressure difference lost to zero head reject. Some mathematically finite extreme cases exceed this evaluation range. Binary floating estimates are not certified bounds. Three selected60-digit Decimal comparisons differed by less than3.5e-16m; not a universal error bound.

CLI reads immutable local UTF-8 JSON up to4MiB, rejects duplicates/malformed/deep/schema/numerical/file errors, exits2 with empty stdout and exactly `error: invalid or unreadable NPSH document` plus newline. Successful sorted JSON exits0; standard argparse syntax/help and detailed calculate(document) ValueError diagnostics remain. Byte limit is not a hostile-input resource sandbox. Run `python -m unittest discover -s tests -p test_npsh_available.py` or the full suite. Six analytical/signed/pressure/elevation/loss/range/actual CLI methods bring toolkit to392 tests;17 harness tests pass.

Primary source ledger read2026-12-18UTC:

- [Yamada Engineering Handbook2014](https://www.yamadapump.com/assets/literature/guides/YAMADA%20Engineering%20Handbook%202014.pdf), printed page5/PDF page8 NPSH pressure/elevation/pipe-loss convention; following acceleration-head discussion supplies an explicit limit of this steady model. File labeled2014; exact publication date unverified. No pump compatibility claim.
- [DOE Pump Selection Considerations](https://www.energy.gov/sites/default/files/2014/05/f16/pump_selection.pdf), Pumping Systems Tip Sheet2, October2005, fluid-property and operating-range context. No source rule-of-thumb margin is implemented or presented as a universal requirement.

Formula context only; original SI implementation and synthetic fixtures use existing MIT project license/shared finite/JSON helpers. No upstream prose, figures, tables, code or paid standards copied; upstream rights retained. No dependencies/workflows/pins/permissions changed, credentials/API rate-limit contract/live upstream data or field measurements used. Retrieval time is not operational freshness.

## Offline shaft torque from mechanical power

Python3.12+, standard library and existing repository helpers only. Save torque.json and run `python shaft_torque.py torque.json`:

```json
{"shaft_kw":15,"rpm":1500}
```

Expected torque_nm about95.4929658551372 N m and angular_speed_rad_s about157.07963267949 rad/s. These are steady magnitudes at the same declared shaft operating point. Inputs are exact keys shaft_kw (finite nonnegative mechanical shaft-output kW) and rpm (finite positive shaft revolutions/minute). Do not substitute electrical input kW or synchronous speed. No efficiency or slip is inferred.

T=P/omega, omega=rpm*2*pi/60 and P_W=1000*shaft_kw; equivalently T_Nm=(shaft_kw/rpm)*60000/(2*pi). The implementation uses math.tau and divides before scaling to reduce avoidable intermediate overflow. No rounded9550 or horsepower constant is used. Zero shaft power at positive speed returns zero modeled transmitted torque; this is an arithmetic assumption, not a friction/coasting model. Zero speed rejects: this relationship cannot determine starting or stall torque. Negative direction/regeneration, transients, inertia, acceleration, gearbox/loss curves, thermal limits, motor/drive ratings and equipment suitability are outside scope. No motor/drive settings, network access or actuation.

Output includes input audit values, angular speed and torque with explicit units; electrical_input_inferred, starting_torque_calculated, measurement_verified and equipment_access are false. Binary floating estimates are not certified bounds or field validation. Extreme input combinations with overflow or positive-result underflow reject; some mathematically finite cases can exceed the chosen evaluation range.

CLI reads immutable local UTF-8 JSON, maximum4MiB, rejects duplicate keys/deep/malformed/schema/numerical/file errors and returns fixed `error: invalid or unreadable shaft torque document` plus newline on stderr, exit2 and empty stdout. Successful sorted JSON exits0; standard argparse syntax/help remains. calculate(document) provides detailed ValueError diagnostics. No output file is created; byte bound is not a hostile-input resource sandbox. Run `python -m unittest discover -s tests -p test_shaft_torque.py` or the full suite. Six new analytical/scaling/zero/validation/range/actual CLI methods bring toolkit to386 tests;17 harness tests pass. Three independent60-digit Decimal reference cases differ by less than3.1e-14 N m, a selected check rather than a universal error bound.

Primary source ledger, read2026-12-18UTC:

- [DOE Improving Motor and Drive System Performance](https://www.energy.gov/sites/prod/files/2014/04/f15/amo_motors_sourcebook_web.pdf), motor operating characteristics/shaft horsepower context and torque-speed-power relation; PDF footer February2014. No current equipment-rating or standard applicability asserted.
- [NIST SP811 AppendixB.9](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9), rpm to rad/s and minute to second conventions; page updated2025-08-18. Original SI derivation uses2*pi radians/revolution,60 seconds/minute and1000W/kW.

Original code/fixtures use existing MIT license and finite/JSON helpers. No upstream prose, tables, figures, code or paid standards copied; source rights remain upstream. Dependencies/workflows/pinned harness unchanged. No credentials, API rate-limit contract, live measurements or source-data refresh. Retrieval time is not measurement freshness.

## Offline voltage imbalance metric

Python3.12+, no dependency installation. Save this synthetic volts.json and run `python voltage_imbalance.py volts.json`:

```json
{"v_ab_v":462,"v_bc_v":463,"v_ca_v":455}
```

Inputs are three positive finite line-to-line RMS magnitudes in volts, declared for the same operating condition. Exact keys only; zero, negatives, booleans, strings, null and nonfinite values reject. Output reports average_v, max_deviation_v and max_deviation_percent with input audit values and verification flags false. Example: average460 V, maximum deviation5 V, about1.08695652173913 percent. Balanced480/480/480 returns0 percent.

The arithmetic metric is100 times maximum absolute deviation from the arithmetic average, divided by that average. Implementation normalizes to the largest input before summing to avoid overflow with large balanced inputs, then rescales voltage outputs. Extreme ratios that underflow to zero or nonrepresentable results reject; binary floating estimates have no certified uncertainty/rounding bounds.

This does not calculate negative-sequence/positive-sequence voltage ratio, phase sequence, angles, harmonic distortion, current imbalance, motor temperature/efficiency or derating. It does not validate physical consistency, simultaneous sampling, instrument accuracy, RMS method or actual operating conditions. Zero-voltage/phase-loss cases are outside this positive-input calculator. No thresholds, pass/fail verdict, motor suitability, code compliance, relay/drive settings or field-measurement instructions. No network/equipment access, dispatch or writes.

CLI reads local UTF-8 JSON up to4MiB, rejects duplicate keys and deep/malformed input, leaves its source immutable and prints sorted JSON on success0. Input/file/schema/numerical errors exit2 with empty stdout and fixed `error: invalid or unreadable voltage imbalance document` plus newline. Argparse syntax/help handling remains standard. calculate(document) retains detailed ValueError API diagnostics. The byte bound is not a hostile-input resource sandbox.

Run `python -m unittest discover -s tests -p test_voltage_imbalance.py` or the full suite. Six new analytical/synthetic/actual CLI methods verify balanced and reference cases, asymmetric deviation, permutation/scale invariance, immutable inputs, schema/numerical rejection and large finite values.380 product/17 harness tests pass. Independent60-digit Decimal comparisons for three analytical inputs differ by at most6.4e-15 percentage points; this selected check is not a general error bound.

Primary ledger read2026-12-18UTC: [DOE Motor Systems Tip Sheet7, Eliminate Voltage Unbalance](https://www.energy.gov/sites/prod/files/2014/04/f15/eliminate_voltage_unbalanced_motor_systemts7.pdf), document footer November2012. Formula/example context only; its reference to MG-1-2011 is not a claim about current standards or warranties. No paid standard, upstream prose, tables or figures reproduced. Original implementation/tests use existing MIT project license and existing stdlib/shared helpers. No dependencies/pins/permissions changed, credentials/API rate limits/live data or field measurements used. Retrieval time is not measurement freshness.

## Sampled pump availability in water balance

Each water_balance.py interval may add pump_available as a strict JSON boolean. Omission defaults true and preserves prior results/output. False sets effective pump_limit_l and served_l to zero for the entire interval; inflow, spill, storage and unmet demand still accumulate. A supplied key is echoed in that output interval; explicit true preserves numeric results and adds only this audit field. Unknown keys, numeric0/1, null and strings reject. All other bounds and private CLI0/2 behavior remain.

Save as water.json and run `python water_balance.py water.json` with Python3.12+; no installation required:

```json
{"capacity_l":100,"initial_l":50,"pump_l_s":1,"intervals":[{"seconds":10,"inflow_l":60,"demand_l":30,"pump_available":false},{"seconds":20,"inflow_l":0,"demand_l":30,"pump_available":true}]}
```

Expected totals:60 L inflow,60 L demand,20 L served,40 L unmet,10 L overflow and80 L final storage. First interval serves0; the second recovers to its20 L capacity. Conservation holds per interval and cumulatively. Existing fill-spill-before-withdraw order is unchanged, so simultaneous net-flow assumptions can differ. Whole liters/seconds and declared pump_l_s retain their existing bounds; unavailable pump capacity is0 regardless of nominal rate. Tests: `python -m unittest discover -s tests -p test_water_availability.py` and full suite. Six new analytical/synthetic/actual CLI methods bring toolkit to374 tests;17 harness tests pass. Inputs remain immutable.

Availability is supplied as a constant assumption for each whole interval. Split intervals externally for transitions; no inferred failure/reliability, partial duty, sensor validation, hysteresis, restart delay, head/pressure curves, network hydraulics, power or hydraulic transients are modeled. True does not establish actual flow or readiness. No pump/valve/device/network access or actuation.

Primary ledger read2026-12-18UTC: [EPA EPANET2.2 status conventions](https://usepa.github.io/EPANET2.2/input_keywords.html) distinguish link status and settings; [EPA hydraulic algorithms](https://github.com/USEPA/EPANET2.2/blob/master/User_Manual/docs/12_analysis_algorithms.rst) include head-dependent pump/tank constraints. Release2.2 context; individual page publication times unknown. These are counterexamples to treating availability as guaranteed flow, not this tool schema or an EPANET compatibility claim. This original sampled capacity gate does not implement that solver. No upstream code/prose/tables copied; upstream rights retained. MIT stdlib/dependencies/pins unchanged. No credentials/API rate limits/live data or field measurements; retrieval time is not operational freshness.

## Water-balance CLI error privacy

`python water_balance.py water.json` now rejects unreadable paths, malformed UTF-8/JSON, duplicate keys, excessive depth, oversized input and invalid schemas with exit2, empty stdout and exactly `error: invalid or unreadable water balance document` plus newline. Input values and paths are excluded from these errors. CLI syntax/help remain argparse behavior; simulate() retains detailed ValueError diagnostics. Valid output and fill-spill-withdraw accounting are unchanged.

Runnable synthetic water.json:

```json
{"capacity_l":100,"initial_l":50,"pump_l_s":1,"intervals":[{"seconds":10,"inflow_l":60,"demand_l":30}]}
```

Run `python water_balance.py water.json` and `python -m unittest discover -s tests -p test_water_cli_input.py`. Expected:10 L overflow,10 L served,20 L unmet and90 L remaining. All inputs are whole liters/seconds with existing schema bounds. Input files remain immutable; the CLI creates no output file. The existing4MiB read bound accepts valid JSON padded to4194304 bytes and rejects4194305. This is not a hostile-input resource sandbox or equipment validation. No pump/valve/network access.

Six new real-subprocess methods verify exact valid output, source immutability, nested/escaped duplicate keys, invalid UTF-8/JSON/depth/schema/numbers, byte boundary and missing/directory paths. This local diagnostic repair uses the existing module/shared JSON helpers under MIT; no formula/protocol/API changes, new dependencies or external research were required. Prior technical source ledgers and pins remain unchanged; no new source-data or measurement freshness claimed.

## Optional upfront loan fee

Mining comparison accepts an optional cash-paid upfront_fee_usd inside financing. Both paths receive the same down-payment-plus-fee owner capital; the fee does not change the loan schedule. Synthetic tests reconcile its cost separately from interest. See [MINING_COMPARE.md](MINING_COMPARE.md) for the runnable example, explicit assumptions and primary sources. No APR, lending offer or live transaction.

## Mining CLI input validation

The existing mining comparison CLI now enforces a4MiB UTF-8 input bound, rejects duplicate JSON keys at every nesting level and returns fixed private error text. Valid financed/unfinanced JSON output and calculation semantics remain unchanged. See [MINING_COMPARE.md](MINING_COMPARE.md) for exact boundaries, exit codes, API behavior and limitations. No added dependencies, permissions or financial features.

## Optional equipment financing for mining scenarios

`mining_compare.compare` and the existing CLI now accept optional fixed-rate end-period equipment financing. The buying path receives the same owner down payment and recurring budgets; mining pays scheduled debt service, and terminal equity deducts remaining debt. Unfinanced results remain unchanged. See [MINING_COMPARE.md](MINING_COMPARE.md) for the runnable synthetic example, per-period rate/timing contract, primary sources and exclusions. Original MIT/stdlib; no added dependencies or transactions.

## Offline thermal-buffer duty profile

Python3.10+, stdlib, original MIT. Save as profile.json and run `python thermal_profile.py profile.json` or call `thermal_profile.evaluate(document)`:

```json
{"storage":{"volume_m3":1,"density_kg_m3":1000,"cp_kj_kg_k":4,"delta_t_k":10,"usable_fraction":0.9,"properties_note":"Synthetic constants"},"timestep_seconds":600,"duties_kw":[10,20,40]}
```

Synthetic result:36000 kJ initial usable storage;42000 kJ requested;6000 kJ uncovered in the final interval; first depletion bounds[1200,1800] seconds, index2. This is energy accounting, not measured or guaranteed cooling service. Run `python -m unittest discover -s tests` for analytical and actual CLI checks.

Exact root keys: storage, timestep_seconds, duties_kw. Storage has exactly the six fields in the example, validated through thermal_buffer.py without a user duty field; its positive constant-property numeric limits and bounded nonblank property note apply. The internal1 kW validation duty is a numerical implementation detail, not a profile load. timestep_seconds is finite positive non-boolean, duties_kw a list of1..1000 finite nonnegative non-boolean thermal kW values. Array order defines contiguous equal-duration intervals starting at0 seconds. Each sample is a constant duty across its interval, not an instantaneous point requiring interpolation. Zero duty draws no energy. No recharge or negative duty.

Requested interval kJ=duty_kW*timestep_seconds. Cumulative requests use math.fsum; remaining=max(initial minus cumulative requests,0). Energy covered per interval is min(previous remaining,request), and uncovered=request minus covered. Rows retain both requests and deficits after depletion. energy_covered means every request fits this energy-only model; no heat-transfer power constraint is validated.

first_depletion_interval is the first inclusive interval bounding exhaustion, not an estimated subinterval time. Exact end-boundary exhaustion belongs to the interval ending there, even if later duty is zero. No exhaustion within horizon returns null. Initially zero storage returns index:null and bounds[0,0], even with zero demand; zero-demand profiles can still be energy_covered. These are original output conventions.

Overflow, positive energy/time underflow, lost cumulative-demand resolution and a positive covered draw that fails to reduce the represented remaining balance are rejected. Floating estimates can still round; no certified interval arithmetic, no inferred wall-clock timestamps, no hostile-resource sandbox. CLI reads local UTF-8 JSON up to4MiB; duplicate keys/schema/type/size/UTF-8 failures exit2 with fixed private error text and no JSON, valid evaluation exits0 including an energy deficit. Input is immutable; no output files or equipment/network operations.

Primary source reread2026-12-18 UTC: DOE Energy Storage Handbook Chapter12 Thermal Energy Storage Technologies, Sandia-hosted, section2.1 equation1 printed page4: https://www.sandia.gov/ess-ssl/wp-content/uploads/2020/12/ESHB_Ch12_Thermal_Ho.pdf . Supports sensible-storage basis inherited from thermal_buffer; this sampled draw policy is original. Source publication timestamp unknown; URL path does not establish it. Publisher retains upstream rights; no prose, tables or source code copied. Original code/fixtures reuse existing MIT modules with no new dependencies. No credentials/rate limits or live-data freshness claims.

Counterevidence: real losses, temperature changes, stratification and discharge/heat-exchanger limits can invalidate energy-only coverage. Model excludes them, phase change, charging, thermal parasitic inference, pressure/temperature safety validation and controls. Properties, profile and applicability remain user assertions; model_applicability_verified and equipment_access remain false. Thermal kW/kJ are distinct from electrical backup power/energy. See the constant-duty thermal-buffer section below for property definitions.


## Offline sensible thermal buffer

Python 3.10+, standard library, original repository MIT license. Save this synthetic scenario as buffer.json, then run `python thermal_buffer.py buffer.json` or call `thermal_buffer.calculate(document)`:

```json
{"volume_m3":1,"density_kg_m3":1000,"cp_kj_kg_k":4,"delta_t_k":10,"usable_fraction":0.9,"thermal_duty_kw":10,"properties_note":"Synthetic constant properties"}
```

Result:1000 kg mass,40000 kJ gross sensible energy,36000 kJ (10 kWh thermal) usable energy and3600 seconds at10 kW thermal duty. Properties are synthetic, not a water/fluid recommendation. Run `python -m unittest discover -s tests` for analytical and actual CLI regressions.

Exact schema: all seven fields above, no extras. Finite non-boolean numbers; volume_m3>=0, density_kg_m3/cp_kj_kg_k/delta_t_k/thermal_duty_kw>0, usable_fraction in[0,1]. properties_note is nonblank text up to2000 characters describing fluid, concentration and representative temperature interval. No fluid defaults. delta_t_k is a positive temperature-window magnitude, not an absolute temperature or measured supply/return difference. Volume is participating fluid volume before the explicit usable-energy fraction; do not derate it twice unless independently justified. Zero volume/fraction yields zero usable energy and runtime. Zero duty is rejected rather than reporting infinite runtime.

Model: mass=rho*V; gross kJ=mass*cp*deltaT; usable kJ=gross*f; kWh=usable/3600; seconds=usable_kJ/thermal_duty_kW. Density and heat capacity are representative constants. The usable fraction is an asserted planning factor, not a measured efficiency, heat-loss model or heat-exchanger rating. Constant thermal duty includes any thermal parasitic load the scenario intends to cover. Electrical parasitics are not automatically converted to thermal duty or electrical backup runtime.

Primary source read2026-12-18 UTC: DOE Energy Storage Handbook Chapter12, Thermal Energy Storage Technologies, Sandia National Laboratories, section2.1 equation1, printed page4: https://www.sandia.gov/ess-ssl/wp-content/uploads/2020/12/ESHB_Ch12_Thermal_Ho.pdf . Source expresses sensible storage with a temperature integral; this tool uses its constant-property specialization. The2020/12 URL is not a verified publication timestamp. Upstream rights remain with publisher; no source prose, tables or code redistributed. Schema, tests and usable-fraction convention are original. No API credentials/rate limits or live measurements; retrieval time is not data freshness.

Counterevidence/applicability: storage energy alone does not establish discharge power or useful temperature at a load. Heat-transfer rate, stratification, mixing, ambient loss, temperature-varying properties, phase change, charging, pressure, freeze/boil limits and equipment safety are excluded. No flow/network/control operations or verified runtime guarantee. properties_verified, model_applicability_verified and equipment_access remain false. Input is immutable; CLI reads local UTF-8 JSON up to4MiB, rejects duplicate keys, invalid schemas and finite-range/zero-underflow failures with fixed private error text, exit2 and no JSON. Success exits0. Intermediate overflow may reject a mathematically representable final answer; floating estimates are not certified intervals or a hostile-input sandbox.


## Offline import-load power aggregation

Calculate common-reference sinusoidal import-load totals with `python power_aggregate.py loads.json`. Real and signed reactive components are added separately; the report retains `scalar_sum_kva` alongside combined apparent power. Requires explicit common-reference and sinusoidal assertions; no measured cancellation, imbalance or equipment-capacity claim. See [POWER_AGGREGATE.md](POWER_AGGREGATE.md) for the runnable synthetic example, strict schema, formulas, source ledger and limitations. Python 3.10+, original MIT, no added dependencies.

## Offline sinusoidal power triangle

Python3.10+, stdlib, existing MIT. Save the following as power.json:

```json
{"real_kw":80,"displacement_pf":0.8,"reactive_direction":"lagging","sinusoidal":true}
```

Run `python3 power_triangle.py power.json`, or call `power_triangle.calculate(document)`. The synthetic example gives100 kVA apparent power, +60 kvar reactive power and an assumed36.86989764584401 degree lag angle. Test with `python3 -m unittest discover -s tests`.

Exact keys shown above are required. real_kw is finite non-boolean nonnegative import/load real power; displacement_pf is a finite non-boolean magnitude in(0,1]. reactive_direction is leading or lagging; sinusoidal must be literal true. A signed vendor PF register cannot be supplied directly: determine its magnitude and separate direction from documented meter conventions. The explicit assumption is a declaration, not waveform verification.

For sinusoidal voltage/current, S=P/pf, |Q|=S*sqrt((1-pf)*(1+pf)), and |angle|=acos(pf) in degrees. Positive real power means consumed/imported load; Q is positive for lagging/inductive and negative for leading/capacitive under this documented convention. This is a Q convention, not a signed-PF register convention. Unity PF produces exactly zero Q/angle. The factored expression avoids subtracting squared powers near unity and overflow from squaring huge powers. Finite positive outputs are required for nonzero real power; a nonunity Q that underflows to zero rejects. Binary floating-point results are estimates, not interval arithmetic.

At zero real power all power components are zero and phase_angle_deg_assumed is null. Supplied PF/direction remain labeled assumptions; zero load cannot identify measured PF or angle. PF0 is excluded, so pure reactive loads and export/generation quadrants are outside scope. CLI0 means valid calculation; CLI2 fixed private diagnostic/no partial JSON for read/UTF8/duplicate-key/schema/domain/4MiB failures. Input is not mutated.

Use only the stated sinusoidal model: true PF may include harmonic distortion and cannot generally be substituted for displacement PF to infer Q from this triangle. No waveform/harmonic/imbalance/phase aggregation, measurement/sign-convention inference, frequency/current/voltage/capacitor sizing, protection, tariff, power-quality/capacity/code compliance, physical validity or operating approval. No equipment/network access or writes. Existing AC-capacity contract is unchanged and not automatically integrated.

Primary references read2026-12-17: [Schneider EasyLogic PM2200 manual NHA2778902-12 printed87-89](https://www.productinfo.schneider-electric.com/pm2200/5afc2b5546e0fb00011e5e9d/PM2200%20series%20User%20Manual/English/NHA2778902-12.pdf#page=88), units, load quadrants, true versus displacement PF and differing signed PF conventions; [Bureau of Mines RI9029(1986), Waveform Analysis of Electric Furnace Arcs as a Diagnostic Tool, appendixC printed17-18 equationsC2-C8](https://stacks.cdc.gov/view/cdc/10775/cdc_10775_DS1.pdf#page=22), sinusoidal P/Q relations and nonsinusoidal counterexample. The search metadata title for the latter differs from its PDF cover; the cover title/revision were used. Only technical facts referenced; no upstream prose/code/figures/tables/paid standards/private site materials copied. Original schema/code/synthetic fixtures MIT; upstream rights retained. Historical references/read times are not source-data freshness or current equipment validity; no API credentials/rates/live integration.

## Offline independent stream heat-balance comparison

Python3.10+, stdlib, existing MIT. Run `python3 stream_balance.py balance.json`, or call `stream_balance.calculate(document)`. Example balance.json:

```json
{"hot":{"mass_flow_kg_s":2,"cp_kj_kg_k":4,"in_c":50,"out_c":40,"properties_note":"synthetic constant property"},"cold":{"mass_flow_kg_s":1,"cp_kj_kg_k":4,"in_c":20,"out_c":40,"properties_note":"synthetic constant property"},"tolerance_kw":0}
```

The synthetic example gives hot_heat_kw=80, cold_heat_kw=80, residual_kw=0 and within_tolerance=true. Independent duties use mass flow in kg/s times heat capacity in kJ/(kg K) times temperature change in K, yielding kW. Hot duty uses inlet minus outlet; cold duty uses outlet minus inlet. Residual is hot minus cold, so either sign is preserved. The comparison is abs(residual_kw)<=tolerance_kw using binary floating-point with no hidden epsilon or relative tolerance. A supplied tolerance is an original numerical policy, not uncertainty propagation, a standardized acceptance criterion or certification.

Exact root keys hot/cold/tolerance_kw and exact stream keys shown above are required. Mass flow and tolerance must be finite non-boolean nonnegative numbers; heat capacity is positive. Finite Celsius temperatures must be at least-273.15, hot must cool or remain equal, cold must warm or remain equal. Property notes must be nonblank text up to2000 characters without ASCII controls/DEL; supply fluid composition and property temperature interval in real scenarios. Notes/properties are unverified; notes are not echoed. Explicit zero flow or zero temperature change gives zero duty. Otherwise nonpositive/nonfinite intermediate capacity or duty rejects, including underflow; extreme values may reject even if a rearranged product could be representable. Inputs are not mutated.

CLI0 means a valid comparison was calculated, including mismatch; inspect within_tolerance. CLI2 returns a fixed diagnostic/no partial JSON for read/UTF8/duplicate-key/schema/domain/input-limit errors. Input limit4MiB. No missing/invalid readings are replaced with zero. Tests: `python3 -m unittest discover -s tests`.

Assumes representative constant properties, steady single-phase sensible streams with consistent boundaries/times. No flow/temperature/property verification, calibration/uncertainty propagation, latent heat, heat-loss attribution, thermal storage, shaft work, pressure/kinetic/potential corrections, stream coupling, arrangement/pinch feasibility, UA/area inference or equipment rating/operating approval. Two matching zero duties are numerically within tolerance but do not prove useful heat exchange. Use the separate ideal LMTD tool only within its own documented assumptions; these tools are not automatically integrated. No network/device access or control.

Primary references read2026-12-17: [DOE-HDBK-1012/2-92 Rev0 HT-02 printed36](https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1012-92_VOL2.pdf#page=58) distinguishes stream energy balance and UA relation; [DOE-HDBK-1012/1-92 Rev0 HT-01 printed20-21](https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1012-92_VOL1.pdf#page=47) defines constant-pressure heat capacity and sensible versus latent heat. A nearby volume1 sentence mislabels the constant-property temperature-change expression as latent heat; the model explicitly excludes phase change and follows the sensible interpretation. Technical facts referenced only; no handbook prose/code/figures/tables/private site data redistributed. Original schema/code/synthetic fixtures under existing MIT. Historical source dates/URL folders/read times do not imply fresh measurements or current equipment validity; no credentials/API rate limits/live integration.

## Offline exchanger terminal LMTD and UA

Python3.10+, stdlib only, existing MIT. From this repository, API heat_exchanger.calculate(document):

```sh
python3 heat_exchanger.py exchanger.json
python3 -m unittest discover -s tests -p test_heat_exchanger.py
```

Save this original synthetic exchanger.json:

```json
{"arrangement":"counterflow","hot_in_c":80,"hot_out_c":50,"cold_in_c":20,"cold_out_c":40,"heat_kw":100}
```

Returns terminal_differences_k[40,30], lmtd_k approximately34.760595 and ua_kw_per_k approximately2.876821. heat_kw is supplied heat-transfer DUTY, not electrical input or a verified measured balance. Root requires exactly the six fields shown. arrangement is counterflow or parallel only. All five numerical fields must be finite int/float excluding bool/string/null. Temperatures are absolute Celsius at least-273.15; heat_kw must be positive. Hot inlet must exceed hot outlet and cold outlet exceed cold inlet. Equality/no stream temperature change is deliberately unsupported by this sensible-only policy. Zero duty rejects. No Kelvin/Fahrenheit conversion or guessed units. Input remains unchanged.

| Layout | First end difference | Second end difference |
| --- | --- | --- |
| counterflow | hot_in_c-cold_out_c | hot_out_c-cold_in_c |
| parallel | hot_in_c-cold_in_c | hot_out_c-cold_out_c |

Both local end differences must be finite and strictly positive. Zero approach/pinch or local sign reversal rejects. A counterflow cold outlet warmer than the hot outlet can pass because they are opposite ends; the same temperatures can reject in parallel flow. Labels do not establish that an installed device has this topology. Differences in Celsius numerically equal kelvin differences. Define positive ends a,b. LMTD=(a-b)/ln(a/b), with exact equal-input limit LMTD=a. UA=heat_kw/LMTD has kW/K units. UA is a combined overall conductance, NOT U, area, nameplate capacity, effectiveness, efficiency or a sizing/operation approval. A known area or heat-transfer coefficient is not inferred. Terminal differences are reported in layout order; internal sorting for logarithmic evaluation does not relabel streams.

This ideal steady single-pass, sensible two-stream model assumes representative temperatures, no phase change, negligible external heat exchange, and applicable overall conductance. It does not validate stream mass/enthalpy balances or duty consistency, fluid compatibility/properties, phase stability, pressure, fouling, heat losses, measured uncertainty, maximum/minimum temperatures, flow limits, pressure drop, pump power, internal profiles or exchanger ratings. No crossflow/multipass correction factor, geometry, area sizing, transient simulation, controls or equipment access. Other layouts need their own correction/model; this tool applies no implicit F factor. No network/device calls or operational authorization. physical_validity_verified and equipment_access remain false.

Float arithmetic is used. Equal differences take the analytic limit; near-equal differences use log1p to avoid subtracting nearly equal logarithms. Wide differences use a difference of logarithms to avoid overflowing their ratio. Positive result overflow/underflow-to-zero rejects; floating error is not bounded or certified interval arithmetic. A representable computed difference can lose information already rounded in its temperatures. No claim of precision beyond supplied data.

CLI0 gives a valid calculation; API raises ValueError and CLI2 gives a fixed private diagnostic/no partial JSON on schema/numeric/read/UTF8/duplicate-key/over4MiB failures. Seven new analytical/synthetic/actualCLI0/2 methods and312 toolkit tests pass locally;17 harness checks pass. Exact public bytes and hosted/deployed evidence are recorded separately in engineering-status.

Primary references read2026-12-17UTC: https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1018-93_VOL1.pdf#page=75 , DOE-HDBK-1018/1-93 Rev0 ModuleME-02 printed7-8 equations2-1/2-2 (terminal pairing/log mean and overall conductance); https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1012-92_VOL2.pdf#page=58 , DOE-HDBK-1012/2-92 Rev0 ModuleHT-02 printed36 (heat balance versus UA relation). Historical references, not current equipment rules; URL folder/crawler dates do not establish document freshness. SI conversion/policy/schema/code/fixtures are original. Technical formulas referenced only; no upstream prose/code/figures/tables/paid standards or private site data redistributed. Original code covered by project MIT, upstream rights retained. No dependency/license/workflow/shared harness change, API credentials/rate limits/live measurements or source-data refresh.


## Offline mining hash/power energy intensity

Python3.10+, standard library only, existing MIT license. Run from this repository; API mining_efficiency.calculate(document):

```sh
python3 mining_efficiency.py snapshot.json
python3 -m unittest discover -s tests -p test_mining_efficiency.py
```

Save this original synthetic snapshot.json, not an equipment rating:

```json
{"hashrate_th_s":100,"power_w":3000,"matched_interval":true,"power_boundary":"miner_ac"}
```

Returns status calculated and joules_per_th30. Arithmetic: W/(TH/s)=J/TH because W=J/s. TH/s means decimal10^12 hash operations per second, never H/s, GH/s, shares/s or a binary prefix. This quantity is energy intensity, not a percentage or thermodynamic efficiency. Lower is less declared energy per hashing work only when algorithm, boundary, method, intervals and operating conditions are comparable. No automatic algorithm or vendor inference.

Root requires exactly all four fields. hashrate_th_s and power_w each accept null for unknown, or finite nonnegative int/float numbers excluding bool/string. Values convert to binary floats; nonfinite/unrepresentable values reject. Positive division overflow or nonzero-to-zero underflow rejects rather than inventing a finite result. No uncertainty/roundoff bounds. matched_interval must be an explicit Boolean assertion that rate and electrical real-power averages cover the SAME time interval and the SAME equipment population. True is an unverified caller assertion, not timestamp validation. Do not combine a lifetime hashrate with instantaneous watts, different averaging windows, nameplate power or different populations and call it measured efficiency. Unknown interval matching must be represented false. No interval duration/timestamp parsing or integration is implemented.

power_boundary is exactly miner_ac or site_ac. miner_ac means total AC real power at the miner input including its PSU losses and included fans. site_ac means caller-defined total site AC power for exactly the represented mining population, including whichever cooling/network/auxiliary loads the caller explicitly includes. The labels are assertions, not PUE or meter/topology verification. Do not double-count auxiliaries or attribute unrelated loads. The tool neither adjusts nor compares boundaries. Watts are electrical real power, not VA, PSU output/DC power, kWh or heat. All hash/power inputs and measurement accuracy remain unverified.

| Status precedence | J/TH result |
| --- | --- |
| Both readings null: missing_both | null |
| Hashrate null: missing_hashrate | null |
| Power null: missing_power | null |
| Both present, matched_interval false: unmatched_interval | null |
| Both zero: zero_both | null |
| Hashrate zero, power positive: zero_hashrate | null |
| Hashrate positive, power zero: zero_power | null |
| Both positive with declared matched interval: calculated | power_w/hashrate_th_s |

Missing-state precedence comes before unmatched/zero states; all fields still validate. Zero power with positive hashing is deliberately unavailable, not a claim of free hashing. No inferred idle state, hardware fault, health/ranking, profit, breakeven or savings follows from any status. Existing cgminer normalization still leaves missing power null; this separate tool does not automatically ingest or enrich firmware responses. No network calls, device writes, fleet aggregation, cross-time integration, clock/freshness/authenticity verification or equipment authorization. measurements_verified, interval_match_verified and device_access stay false. Input unchanged. CLI0 means valid bookkeeping, including unknown states; inspect status. CLI2 fixed private diagnostic/no partial JSON on invalid schema/read/UTF8/duplicate keys/numerics/over4MiB. API raises ValueError.

Six new analytical/synthetic/actual CLI0/2 methods and305 toolkit tests pass locally, plus17 harness checks. Publication/hosted/deployed receipts are separate in engineering-status. Primary sources read2026-12-17UTC: NIST https://www.nist.gov/glossary-term/34606 (watt=joule/second); https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-4-two-classes-si-units-and-si-prefixes (tera10^12); https://support.bitmain.com/hc/en-us/articles/24967960325785-T21-Specifications , updated2024-08-28 (hashrate TH/s, wall W/J/TH and typical-value/temperature variability). Vendor source is a terminology/counterexample reference, not this tool's performance model or copied dataset. No ratings, upstream prose/code/figures/paid standards/private telemetry redistributed. Original schema/code/fixtures MIT; upstream rights retained. No new dependency/license/workflow/shared harness change, API credential/rate limit or upstream measurement refresh. Read time does not establish data publication freshness.


## Offline Modbus TCP read-response envelope inspection

Run Python3.10+ from the repository, stdlib only, existing MIT license; API modbus_tcp.inspect(document):

```sh
python3 modbus_tcp.py tcp.json
python3 -m unittest discover -s tests -p test_modbus_tcp.py
```

Save this original synthetic tcp.json:

```json
{"transaction_id":1,"unit_id":255,"function":3,"quantity":1,"adu_hex":"000100000005ff03020001"}
```

Returns status normal, words[1], protocol_id0, length5, transaction_id1 and unit_id255. Root requires exactly the five fields shown. Transaction/unit are caller-declared request values, exact integers0..65535/0..255; bool/float/string reject. Function and quantity retain existing PDU contract: integer3/4 and1..125. adu_hex is9..259 bytes of contiguous ASCII hex pairs, either case; spaces, prefixes, odd lengths, Unicode hex and trailing newline reject. This is the03/04 response subset limit, not the general Modbus maximum ADU size. Input file UTF-8 JSON maximum4MiB; duplicate keys reject. No source mutation.

One already-extracted complete ADU is required, beginning at MBAP byte0. Multi-byte header fields are unsigned big endian. Protocol ID must be0. Header length must equal ALL bytes after its six-byte transaction/protocol/length prefix, including the unit byte and PDU. Extra/truncated/concatenated bytes reject. Declared transaction and unit must match the response exactly. This strict unit comparison is an explicit offline policy, including0/255, not a universal direct-TCP routing rule. The guide distinguishes direct TCP devices, where unit may be insignificant, from gateways; this tool makes no topology inference. No serial broadcast semantics or equipment address suitability is validated.

The extracted PDU passes through unchanged modbus_pdu.decode for function, byte-count, exact quantity and exception handling. Normal words remain unsigned16-bit high-byte-first; no signed/multiword/scaling/unit inference. Replace adu_hex with000100000003ff8302 for exception2, words null. Numeric exception codes0..255 remain reported bytes, including unknown/reserved values, not validated meanings. Both normal and exception inspection exit0; always inspect status. Invalid input/read/schema/envelope/PDU returns fixed stderr and CLI2 with no partial JSON; API raises ValueError.

Successful output adds mbap_structure_valid and request_fields_match true, indicating only these supplied structural/field comparisons. request_association_verified, authenticity_verified, device_access and transport_validated remain false. A matching transaction/unit cannot authenticate a connection, device, original request or capture. No socket/network access, dispatch/writes, packet capture, TCP stream reassembly, IP/port/session association, request encoder, starting address association, freshness/timing, CRC/LRC, TLS/certificate inspection, replay detection or commissioning/energization authorization. Capture framing and provenance must be established separately. Existing PDU/map/batch APIs unchanged; no automatic pipeline integration.

Six synthetic/analytical/actual CLI0/2 methods and299 toolkit tests pass locally, plus17 harness tests. Source/test byte and hosted/deployed receipts are separate in engineering-status. Primary source read2026-12-17UTC: https://www.modbus.org/docs/Modbus_Messaging_Implementation_Guide_V1_0b.pdf#page=32 , V1.0b October24,2006, sections3.1.3 and4.4.1.3, printed5-6/24/31-32. Official indexed page references opened after base URL retrieval failed. Header fields/length/endian and transaction pairing context are referenced; strict offline schema/unit policy and fixtures are original. Existing03/04 PDU provenance remains in its section. No paid standards, upstream PDF/prose/code/figures, firmware or private captures redistributed; original code/fixtures MIT, upstream rights remain upstream. No API credentials, rate limits or live upstream measurements; read time does not imply publication/measurement freshness or protocol conformance certification.


## Optional work-order elapsed-state seconds

Run Python3.12+ from this repository, stdlib only and existing MIT license:

```sh
python work_orders.py durations.json
python -m unittest discover -s tests -p test_work_order_durations.py
```

Save this synthetic durations.json:

```json
{"as_of":"2026-01-02T00:00:01Z","orders":[{"id":"WO_1","events":[{"state":"open","at":"2026-01-01T00:00:00Z","evidence":null}]}]}
```

The existing evaluate(document) API now accepts optional root as_of. When present, it must be an explicit real whole-second uppercase UTC YYYY-MM-DDTHH:MM:SSZ timestamp at or after EVERY order's latest event. Null, offsets, fractions, malformed dates, leap seconds and earlier horizons reject. No implicit current clock. Existing history/transition/evidence/size validation still applies. Omission preserves the previous output exactly; it does not infer durations. Explicit input adds root as_of and per-order state_seconds with all five states and exact integer seconds. The example gives open86401 and zero in all other states.

Each event enters its state. The interval to the next event belongs to that state; the final interval ends at as_of. Repeated in_progress/resolved intervals accumulate through rework. Closed-state time continues to as_of as residency AFTER closure, not repair work. Zero-length final intervals are allowed; event times remain strictly increasing. Each order's sum equals as_of minus its first event, regardless of other orders' starting times. Counts/state/closure references and deterministic sorting remain unchanged; input is not mutated. CLI0 reports valid bookkeeping, including unfinished orders; CLI2 gives the existing fixed private diagnostic/no partial JSON. No labor hours, business calendars, SLA/compliance, verified repair, evidence authenticity, clock synchronization, production dispatch or equipment authorization is inferred. Elapsed seconds follow Python's proleptic Gregorian, 86400-second-day model without leap-second accounting. Calendar bounds0001..9999; exact day/second arithmetic avoids floating conversion.

Six new analytical/synthetic/actual CLI0/2 methods pass;293 toolkit and17 harness tests passed locally. Primary technical source read2026-12-17UTC: https://docs.python.org/3.12/library/datetime.html#timedelta-objects . This supplies arithmetic/calendar semantics, not service-policy or field validation. Original algorithm/schema/fixtures under existing MIT; no upstream prose/code/figures redistributed, dependencies, credentials or API-rate limits. No upstream measurements or freshness claim. Prior duration exclusions in the history section apply to inputs without as_of; this section supersedes that narrower limitation.


## Offline service work-order histories

Run from a Python3.12+ repository checkout with no dependency installation:

~~~sh
python work_orders.py history.json
python -m unittest discover -s tests -p test_work_orders.py
~~~

A minimal runnable history.json:

~~~json
{"orders":[{"id":"WO_1","events":[{"state":"open","at":"2026-01-01T00:00:00Z","evidence":null}]}]}
~~~

CLI exits0 for any valid history, including unfinished work. Inspect all_closed and counts; this example returns open1/all_closed false. Invalid schema, transition, timestamp, evidence, read or UTF-8 input exits2 with fixed stderr and no partial JSON. Duplicate JSON fields reject. File input maximum4MiB. evaluate(document) also supports an in-memory document without changing it.

This original local policy requires an initial open event. Only these subsequent transitions are accepted:

| Current | Allowed next |
| --- | --- |
| open | assigned |
| assigned | in_progress |
| in_progress | resolved |
| resolved | in_progress or closed |
| closed | none |

Every order is exactly id/events. Every event is exactly state/at/evidence. IDs are unique ASCII letters/digits/underscore/hyphen,1..64 characters. Orders1..1000, events1..100 per order,10000 total. Supplied array order is authoritative; events are never silently sorted. Timestamps must be real calendar dates in exact uppercase UTC YYYY-MM-DDTHH:MM:SSZ form, whole seconds, year0001..9999, strictly increasing within each order. Equal or reversed times, offsets, fractional seconds, leap seconds and inferred timezones reject. This restricted format is a policy choice; clocks/freshness/authorship are unverified.

Evidence is null or trimmed nonblank text of1..2048 characters without ASCII controls/DEL. Each closed event requires its own non-null reference; earlier references cannot substitute. References remain opaque and are never opened. A resolved event may return to in_progress for rework; closed is terminal. No cancellation, pause, reassignment, reopening after closure, assignee identity, required work tasks, durations, parts, costs, signatures or repair acceptance are modeled. Output sorts orders by ID and reports state, event_count, last_at and closure_evidence_ref plus state counts/all_closed. The input retains the history. evidence_contents_verified, repair_verified and equipment_access remain false. Assignment is a label only. No dispatch, messages, billing, equipment access, energization approval or live integration.

Primary context read2026-12-17UTC: [Microsoft work-order lifecycle](https://learn.microsoft.com/en-us/dynamics365/field-service/work-order-status-booking-status), updated2026-08-10, distinguishes service completion and subsequent review. [Posting guidance](https://learn.microsoft.com/en-us/dynamics365/field-service/post-work-order-invoice) also separates completion and financial posting. These sources provide process counterexamples/context, not this tool's transition rules or a vendor compatibility claim. The original schema/algorithm/synthetic fixtures use the project MIT license. No upstream code, prose, datasets, private histories or paid standards redistributed. Upstream rights remain upstream. No API credentials, service limits or upstream measurements; fetch time does not establish source-data freshness. Six new behavioral/actual CLI methods and287 local product tests pass, plus17 harness checks.

## Generator fuel-limited critical-load runtime

Run python3 generator_runtime.py generator.json from this repository, Python3.10+ and standard library only, existing MIT license. API generator_runtime.runtime(document). Save this original synthetic generator.json:

```json
{"usable_fuel_l":60,"fuel_l_per_hour":10,"available_ac_kw":20,"critical_ac_kw":15,"parasitic_ac_kw":5,"target_hours":8}
```

Returns fuel_exhausted, served_hours6, unserved_hours2, used_fuel_l60, remaining_fuel_l0, served_critical_kwh90 and served_parasitic_kwh30. Target fuel requirement is80L. These values are synthetic, not equipment ratings or recommended consumption. All six fields are required, with no extras. Finite integer/float inputs only, never bool/string/null. usable_fuel_l and parasitic_ac_kw allow zero; others must be positive. Fuel is usable liters after caller exclusions/reserve, not tank nameplate capacity; no fuel chemistry, density, heating value or gallon conversion. fuel_l_per_hour is a caller-supplied constant consumption rate applicable to the DECLARED total load and conditions. Changing load does not automatically change the supplied rate; update it from independently established data. available_ac_kw is an explicit usable real-power limit at the same AC boundary as both loads, after caller-applied derating. No universal rating fraction or efficiency default. Parasitics are additional electrical demand; avoid double counting internal auxiliaries already reflected in available power or fuel data.

Total load=critical+parasitic. Fuel-only hours=usable fuel/rate, target fuel=rate*target hours. If total load exceeds available power, status power_limit, served hours0, all fuel retained and no partial service or idle burn simulated. Equality is feasible. Otherwise served hours=min(target hours,fuel-only hours); exact target equality returns target_met, shorter duration fuel_exhausted. With sufficient power but zero fuel, served hours0 and fuel_exhausted. Power infeasibility takes precedence if both constraints fail. Used fuel is the entire usable amount when exhausted, otherwise rate*target hours; remaining fuel subtracts that use. Served critical/parasitic kWh each equal their declared kW*served hours. Fuel-only hours and target fuel remain hypothetical diagnostics even for power_limit, not deliverable service. No idle operation is assumed after target completion. CLI0 means a valid scenario was calculated and can contain unmet service; inspect status. CLI2 gives a fixed diagnostic/no partial JSON on unreadable, non-UTF8, duplicate-key, schema, numeric-range or over4MiB input. Source input unchanged; API raises ValueError. Uses existing cooling finite/readiness JSON helpers unchanged. Ordinary binary floats, finite-result checks and selected underflow rejection; no certified error bounds or exact decimal arithmetic. Extreme inputs can reject despite a differently ordered representable calculation.

No fuel-curve fitting, varying loads, startup/warmup/cooldown, minimum load, refueling, degradation, maintenance outages, ambient effects, kVA/power factor, surge/motor starting, phase imbalance, transfer/backfeed/protection or emissions/permit/rating validation. No battery/solar hybrid dispatch or field runtime guarantee. fuel_rate_verified/ratings_verified/transfer_modeled/equipment_access remain false. No equipment/network calls, writes, credentials, service rate limits or upstream measurements. Existing battery/solar/curtailment APIs unchanged. Six new analytical/synthetic/actual CLI0/2 methods and281 product tests pass locally, including balances, target boundaries, power infeasibility with untouched fuel, zero fuel, rate scaling, schema/numerical failures, source immutability and fixed private-error exclusion. Hosted/deployed evidence is separate in engineering-status.

Primary context read2026-12-17UTC: [HOMER Pro3.16 Fuel Curve](https://homerenergy.com/products/pro/docs/latest/fuel_curve.html), consumption depends on output and can include idle consumption; [DOE FEMP equipment O&M summaries](https://www.energy.gov/cmei/femp/equipment-operations-and-maintenance-summaries), standby-generator and transfer-system boundaries, updated2026-10-07. These supply counterexamples/limitations only. The constant-rate formula and synthetic scenario are original, not HOMER or a vendor performance model. No upstream code/prose/tables/figures or equipment/private datasets copied or redistributed; technical links only, upstream rights retained. Original code covered by existing MIT; no dependency/license/workflow/shared-harness pin changes. Read date does not establish source publication or measurement freshness.

## Offline Modbus read response PDU inspection

Run python3 modbus_pdu.py response.json from this repository on Python3.10+; standard library only, existing MIT license. API modbus_pdu.decode(document). Save this original synthetic response.json:

```json
{"function":3,"quantity":3,"pdu_hex":"030600008001ffff"}
```

Returns status normal, words [0,32769,65535] and exception_code null. Root requires exactly function, quantity and pdu_hex. Function is exact integer3 or4; quantity exact integer1..125, never bool/float/string. Hex is contiguous ASCII byte pairs, uppercase/lowercase allowed,2..252 bytes; spaces, prefixes, odd length, Unicode hex and trailing newlines reject. Normal PDU function must equal the declared request function, byte count must equal2*quantity, total bytes exactly2+2*quantity. Each returned register is unsigned16-bit, high byte first. No signed/multi-register/unit/scaling inference. Existing modbus_decode/modbus_responses APIs remain separate and unchanged; no automatic pipeline integration.

A two-byte response with function+128 returns status exception, numeric exception_code0..255 and words null. Unknown/reserved codes, including0, are preserved as reported bytes, not certified valid protocol meanings. Change pdu_hex to8302 for a reported exception2 with function3. Exception and normal inspection both exit0 because valid inspection succeeded; callers MUST inspect status. No silent zero-word substitution. Wrong-function exceptions, trailing bytes, truncation, wrong byte counts and concatenated PDUs reject. This is not a request encoder or TCP/RTU/ASCII ADU parser. Supply only one already-extracted response PDU with independently established request association. No starting address, device/unit ID, MBAP/transaction, CRC/LRC, transport boundaries, timing, freshness, authenticity or physical mapping verification. A response PDU cannot independently establish which address/device produced the words. request_association_verified, authenticity_verified, device_access and transport_validated remain false. No polling, network/device writes, credentials, rate limits or live integration.

Input bytes are unchanged. UTF-8 JSON maximum4MiB; duplicate keys reject. CLI malformed/unreadable/non-UTF8/oversized/schema errors exit2 with a fixed diagnostic and no partial JSON; API raises ValueError. No hostile-resource guarantee. Reuses unchanged readiness JSON helpers. Six new synthetic/actual CLI methods and275 product/17 harness tests pass. Covers both functions,1/125-register boundaries, endian values, normal/exception distinctions, malformed/extra bytes, lexical/type checks and private-error exclusion. One first-run test incorrectly expected valid8302 to reject for function3; changed the wrong-function fixture to8402 and all275 passed. No implementation repair or live compatibility claim.

Primary source read2026-12-17UTC: [Modbus Application Protocol V1.1b3, April26,2012, sections6.3/6.4, pages15-16](https://www.modbus.org/docs/Modbus_Application_Protocol_V1_1b3.pdf#page=15). Direct URL retrieval failed; indexed official page references opened successfully. Source defines two-byte high-first registers, quantities and normal/exception envelopes. The broader numeric exception preservation is explicit original inspection policy, not protocol conformance. Technical facts referenced only; no PDF/prose/code/figures or private captures redistributed. Original MIT code/schema/fixtures; no dependency/license/workflow/shared-harness pin change. Documentation fetch time is not measurement/publication freshness.

## Offline spare-parts stock and reorder planner

Python3.10+, standard library only, existing project MIT license. From this repository run `python3 parts_stock.py parts.json`; API `parts_stock.plan(document)`. Save this original synthetic parts.json:

```json
{"items":[{"id":"synthetic_part","on_hand":10,"reserved":3,"on_order":2,"lead_time_demand":12,"safety_stock":4,"pack_size":5}]}
```

Returns available_now7, inventory_position9, target_position16, lead_time_demand_shortfall3, unrounded_reorder7, suggested_reorder10, pack_excess3 and projected_position_after_reorder19. No order is placed. Root requires exactly items, a list of1..10000 records. Each record has exactly the seven fields shown. Unique case-sensitive id is1..64 ASCII letters/digits/underscore/hyphen. Every quantity is an integer0..10^12 except pack_size1..10^12; bool, floats, strings, null and unknown fields reject. These are software bounds, not procurement limits. All quantities for an item use one caller-defined whole-unit stock unit. No fractional rates, units conversion, costing or aggregation across different items. If demand estimation is fractional, the caller must choose and document a whole-unit rounding convention before input.

on_hand means usable physical stock now, after caller exclusions for damaged/quarantined/noninterchangeable items. reserved means existing committed demand, including any uncovered commitments; it may exceed on_hand. on_order means incoming quantities the caller assumes will arrive within the planning horizon, not stock available now. lead_time_demand means additional expected horizon demand, EXCLUDING already reserved commitments to avoid double counting. safety_stock is an explicit desired remaining buffer; it is not predicted or statistically sized. pack_size is the supplier whole-unit order multiple. Input values, compatibility, stock counts, demand and arrival assumptions are unverified.

| Output/policy | Formula |
| --- | --- |
| Available now | max(0,on_hand-reserved) |
| Uncovered reservations now | max(0,reserved-on_hand) |
| Signed inventory position | on_hand+on_order-reserved |
| Target position | lead_time_demand+safety_stock |
| Horizon shortfall before new reorder | max(0,lead_time_demand-inventory_position) |
| Unrounded reorder | max(0,target_position-inventory_position) |
| Suggested reorder | ceil(unrounded_reorder/pack_size)*pack_size |
| Pack excess | suggested_reorder-unrounded_reorder |
| Projected position after reorder | inventory_position+suggested_reorder |

All arithmetic and ceiling use exact integers. At target or above, no reorder; below target, suggest enough whole packs to meet target. Signed position is NEVER clamped before calculating shortages or reorder. For on_hand1/reserved10/on_order2/demand3/safety2/pack1, position-7 yields reorder12. Clamping position to0 would understate it by7. Incoming stock may eliminate a horizon reorder while uncovered_reservations_now remains positive. The shortfall includes outstanding commitments when position is negative; it is not a count of only new demand. Projected position assumes both existing and suggested incoming quantities arrive, not a delivery promise. No within-horizon receipt/consumption ordering, dates, warehouse transfers, multi-location pooling, backorder aging, substitution, expiration/lot tracking, minimum orders beyond pack multiples, capacity/cash constraints, optimization, failure rates or service-level guarantee. No purchasing, ERP integration, dispatch or equipment operations. planning_only true, stock_verified/arrival_timing_verified/orders_placed false; equipment_authorization none.

Rows sort by id; input unchanged. CLI success0 emits JSON even when shortages exist; inspect the fields. Invalid/unreadable/non-UTF8/duplicate-key/schema/over4MiB input exits2 with fixed diagnostic and no partial JSON. API raises ValueError. Existing readiness identifier/JSON helpers reused unchanged; no dependencies, license or workflow pin changes. Six analytical/synthetic/actual CLI0/2 methods and269 product/17 harness tests passed locally. Tests cover over-reservation, on-order versus immediate availability, exact thresholds, pack boundaries, large integers, deterministic ordering, malformed data and private-error exclusion. No live stock/procurement validation.

Primary context read2026-12-17UTC: [Microsoft inventory on-hand list](https://learn.microsoft.com/en-us/dynamics365/supply-chain/inventory/inventory-on-hand-list), physical/reserved/expected distinctions; [safety stock fulfillment](https://learn.microsoft.com/en-us/dynamics365/supply-chain/master-planning/safety-stock-replenishment), buffers and procurement timing. Microsoft uses On order for outbound quantities and Ordered in total for incoming quantities, unlike this original schema's explicitly incoming on_order. No Dynamics field mapping or compatibility claim. These references supply terminology/counterexamples only; policy, formulas, code and fixtures are original, not the vendor planning engine. Technical links only, no upstream prose/code/tables/private inventory copied or redistributed. Existing MIT covers original code; source rights remain upstream. Public rendered text was readable despite generic authorization banners; no restricted access attempted. No service credentials/rate limits or measurement/publication freshness claim.

## Offline two-stream sensible mixing

Python3.10+, standard library only, existing project MIT license. From this repository run `python3 mixing.py mixing.json`. API: `mixing.mix(document)`. Save this original synthetic mixing.json:

```json
{"streams":[{"mass_kg_s":1,"cp_kj_kg_k":4,"temperature_c":20},{"mass_kg_s":3,"cp_kj_kg_k":4,"temperature_c":40}]}
```

Returns outlet_temperature_c35, total_mass_kg_s4, heat_capacity_rates_kw_k[4,12] and total_heat_capacity_rate_kw_k16. The cp4 values are synthetic, not fluid property recommendations. Root requires exactly streams, a list of exactly two objects each containing exactly mass_kg_s/cp_kj_kg_k/temperature_c. Finite int/float inputs only, no bool/string/null. Mass flow is nonnegative kg/s, not volume flow; cp is positive kJ/(kg K), not J/(kg K); inlet temperature is Celsius at least-273.15. Even inactive streams must satisfy all fields. Either stream may have zero mass flow; both zero reject as undefined mixing. No unit conversion, density default or implicit property lookup.

Define Ci=mi*cpi (kW/K). Total mass=m1+m2, Ctotal=C1+C2, Tout=(C1*T1+C2*T2)/Ctotal. Heat capacity rates are NOT heat duties in kW. Same constant cp gives mass-weighted mixing; different cp requires capacity-rate weighting. Equal masses at0C/100C with cp1/cp3 give75C, not50C. Input list order affects only per-stream rate order, not outlet. Positive total capacity bounds the mathematical outlet between active inlet temperatures. Celsius is valid because the common temperature offset cancels in this normalized balance.

Assumptions: steady, adiabatic, perfectly mixed single outlet; no shaft work, accumulation or significant kinetic/potential energy changes; no phase change, reaction, heat of mixing or composition-dependent nonadditive enthalpy. Each declared constant cp remains applicable from its inlet to the outlet; the outlet heat-capacity rate is assumed additive. These conditions and fluid compatibility, pressure, phase stability and actual properties are not verified. This is not a heat-exchanger model where streams stay separate, moist-air psychrometrics, mixing-valve sizing/control, transient model or safety/operational authorization. No equipment/network reads/writes, credentials, rate limits or live data.

Inputs first convert to finite binary floats. Fraction arithmetic on those binary values avoids intermediate weighted-product overflow. JSON output is rounded back to floats; unrepresentable nonfinite or nonzero-to-zero results reject. This is neither exact decimal measurement arithmetic nor uncertainty/physical validation. No hostile-resource sandbox guarantee. Input unchanged. Existing readiness JSON helper reused unchanged. Success0 emits JSON; unreadable/non-UTF8/duplicate-key/schema/numeric-range/over4MiB input exits2 with fixed diagnostic and no partial JSON; API raises ValueError. properties_verified remains false; equipment_authorization none.

Seven new analytical/synthetic/actual CLI0/2 methods and263 product/17 harness tests passed locally. Tests cover unequal cp and energy residuals, temperature bounds, zero/equal/boundary temperatures, zero-total rejection, input immutability, order/common-flow scaling, avoided intermediate overflow, output range and invalid data. No new dependency/license/workflow/shared-harness pin changes.

Primary context read2026-12-17UTC: [Introduction to Engineering Thermodynamics, section5.3.5 Mixing chambers](https://pressbooks.bccampus.ca/thermo1/chapter/5-5-application-of-the-mass-and-energy-conservation-equations-in-steady-flow-devices/). The original educational text supplies steady mass/enthalpy conservation and a constant-cp example. Its rendered symbolic example repeats one temperature subscript and some mass-flow labels show volume-density units; this implementation derives the stated kg/s and capacity-rate formula from conservation rather than copying those labels. The general unequal-cp model additionally assumes additive sensible enthalpy and no heat of mixing. Source carries CC BY-NC-SA4.0 with exceptions; no source code/prose/figures/tables/example datasets are redistributed or relicensed here. Only formula facts referenced; original MIT code/schema/synthetic fixtures. Read date does not establish source publication or measurement freshness.

## Offline motor synchronous speed and signed slip

Python3.10+, standard library only, existing project MIT license. From this repository run `python3 motor_speed.py motor.json`. API: `motor_speed.calculate(document)`. Save this original synthetic motor.json:

```json
{"frequency_hz":60,"poles":4,"rotor_rpm":1755}
```

Returns synchronous_rpm1800, slip_rpm45, slip_fraction0.025 and slip_percent2.5. Exact root fields are frequency_hz/poles/rotor_rpm; extra fields reject. Frequency is finite positive stator supply fundamental Hz, including a declared drive output fundamental, never PWM carrier or rotor-current frequency. Poles is an even integer2..1024 (original software bound, not an equipment limit). Rotor speed is finite signed rpm, positive in the rotating field's direction. Integers/floats accepted except bool; strings/null/nonfinite values reject. No unit guessing or conversion from angular speed. Zero supply frequency rejects because slip normalization would be undefined; zero rotor speed is valid.

Formula Ns=120*f/p, difference=Ns-Nr, slip=difference/Ns, percent=100*slip. Results are ordinary floating-point calculations; overflow, nonpositive computed Ns or nonfinite results reject, and extreme values can fail despite alternative representable arithmetic. No certified interval/uncertainty or rounding-error bound. Input unchanged. For60Hz/four poles, rotor1800 gives0%, rotor0 gives100%, rotor1890 gives-5%, rotor-1800 gives200%. Signs are retained, without classifying motoring/generation/braking, torque, efficiency or safety. Measured rpm, frequency, pole count and direction are caller assertions, not verified device data. Frequency alone does not establish actual shaft speed. Not a VFD setting recommendation, motor rating/thermal/mechanical suitability check or equipment authorization. No network/device calls, writes, credentials or service rate limits.

Success0 emits JSON; unreadable/non-UTF8/duplicate-key/invalid schema/numeric-range/over4MiB input exits2 with a fixed diagnostic and no partial JSON. API raises ValueError. Existing readiness JSON helper is reused unchanged; no dependencies added. Six analytical/synthetic/actual CLI methods and256 product tests plus17 harness passed locally. Tests include DOE example arithmetic, frequency/pole relationships, sign boundaries, input immutability, malformed data and numerical failures. No live or physical validation.

Primary sources read2026-12-17UTC: [DOE-HDBK-1011/4-92, June1992, Module12 printed pages5-6, PDFpages25-26](https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1011-92_VOL4.pdf), equations12-1/12-2; [Continuous Energy Improvement in Motor Driven Systems, printed4-5/PDF59](https://www.energy.gov/sites/default/files/2014/04/f15/amo_motors_guidebook_web.pdf), synchronous speed and supply frequency. The older handbook's frequency variable label mentions rotor current, inconsistent with its60Hz supply example; this tool uses stator supply frequency, corroborated by the guidebook. Signed extension is explicit algebra, not an operating-mode validation. Technical facts referenced only; no prose, figures, paid standards, tables, source code or private data copied. PDFs not redistributed; upstream and third-party rights remain with their sources. Original Python/fixtures covered by project MIT. URL folder dates do not establish document publication/measurement freshness.

## Commissioning deficiency closure bookkeeping

Run `python3 punch_list.py punch.json` from this repository on Python3.10+; standard library only, existing project MIT license. API: `punch_list.evaluate(document)`. Save this original synthetic punch.json:

```json
{"history":{"tasks":[{"id":"test","requires":[],"attempts":[{"revision":1,"status":"pass","evidence":["synthetic-record"],"accepted":true,"prerequisite_revisions":{}}]}]},"deficiencies":[{"id":"item","status":"closed","closure":{"task":"test","revision":1,"evidence":"synthetic-record"}}]}
```

This returns state closed_supported and CLI exit0. Change status to open and closure to null to retain an open item with exit1. A claimed closed item with closure null remains reported closed but derives closure_rejected with missing_closure. No claim or open item is silently removed or automatically closed.

Root fields must be exactly history and deficiencies. History uses the unchanged [retest revision schema](READINESS_HISTORY.md), including optional all-or-none chronology metadata and existing bounds/prerequisite validation. Deficiencies is a nonempty array of1..10000 objects with exactly id/status/closure. IDs are unique ASCII letters/digits/underscore/hyphen,1..64 characters. Status is exactly open or closed. An open item requires closure null. A closed item allows null or exactly task/revision/evidence. Task uses the same ID syntax; revision is an integer1..100, never boolean. Evidence is a trimmed nonblank string1..2048 characters without ASCII control characters. References are exact case-sensitive strings, never opened, fetched or authenticated. Multiple deficiencies may explicitly cite the same test/evidence; the tool does not establish that a test addresses each deficiency's engineering substance.

| Declared closure condition | Derived state/reason |
| --- | --- |
| Open with null closure | open |
| Closed with null closure | closure_rejected / missing_closure |
| Unknown task | closure_rejected / missing_task |
| Revision lower than task's current revision | closure_rejected / stale_revision |
| Revision higher than current revision | closure_rejected / unknown_revision |
| Current revision but effective retest is not pass | closure_rejected / retest_not_passed |
| Current revision but evidence absent from that attempt | closure_rejected / missing_evidence |
| Current effective pass with matching evidence | closed_supported |

Check presence, then revision equality, then current effective status and evidence. Only the final two reasons can occur together, in the listed order. There is no fallback to a superseded pass. Effective status reuses readiness_history, including accepted metadata, current prerequisite revision pins and transitive prerequisite status. Rejected closure claims retain their declared closure and reported_status. current_revision is supplied for a known linked task; otherwise null. Output sorts by deficiency ID, supplies state counts and all_deficiencies_closed only when every declared deficiency derives closed_supported. This is structural consistency of asserted metadata, not authenticated closure, review, acceptance, commissioning completeness or equipment authorization. Project-specific acceptance and level conventions remain external; no universal commissioning levels, waivers or protection settings are defined.

CLI0 means all declared deficiencies structurally supported;1 means a valid report has open or rejected items. Invalid/unreadable/duplicate-key/non-UTF8/over4MiB documents or invalid histories exit2 with no partial JSON and a fixed diagnostic. API validation failures raise ValueError. No network/device access or production writes, credential or rate-limit requirement. Declared references may contain private information; do not publish private input/output. Byte/record limits are not a hostile-resource sandbox.

Eight new synthetic/actual CLI0/1/2 methods cover historical failure followed by current pass, preserved open/rejected items, missing/stale/future links, current failure/unaccepted state, stale prerequisites, missing evidence, ordering/immutability and malformed-input/error privacy.250 product tests and17 harness tests passed locally. Existing readiness APIs, dependencies, licensing and workflow pins unchanged.

Primary process context read2026-12-17UTC: [WBDG commissioning documents](https://legacy.wbdg.org/building-commissioning/commissioning-documents), describing project-specific review/acceptance and issues/resolution documentation. Current [WBDG URL](https://www.wbdg.org/building-commissioning/commissioning-documents) returned no readable text during this check. Original schema, algorithm and synthetic examples implement a bounded bookkeeping convention, not a prescribed WBDG/ASHRAE procedure. No source prose, tables, paid standards or project records copied or redistributed. External materials retain their rights; link only. Documentation fetch time establishes no measurement freshness, field test result or source publication date.

## Offline cgminer POOLS telemetry

Run `python3 cgminer_pools.py pools.json` from this repository on Python3.10+ (stdlib, existing MIT); no package install. API `cgminer_pools.normalize(document)`. Save this original synthetic pools.json:

```json
{"id":1,"STATUS":[{"STATUS":"S","Code":7,"When":100}],"POOLS":[{"POOL":0,"Status":"Alive","Accepted":10,"Rejected":2,"Stale":1}]}
```

Output contains pool_index0, reported_status Alive, accepted_shares10, rejected_shares2 and stale_shares1. This is an offline direct-response subset, not a wire parser or vendor compatibility guarantee. Require root object, exact integer id1, exactly one STATUS object with STATUS S, integer Code7 and When integer0..2^63-1. POOLS must have1..4096 objects, each unique integer POOL0..2^31-1 and Status exactly Alive, Dead, Disabled, Rejecting or Unknown. Result sorts by pool_index. Indices are local to this response, not stable pool/device identities; no mapping across reconfiguration/removal is inferred. Error/no-pool Code8, empty lists, wrapped multi-command responses and unsupported status labels reject. Status success is only a reported command result.

Accepted/Rejected/Stale are optional reported share counts, each integer0..2^63-1 if present. Missing becomes null; explicit null, bool, float, string, negative or out-of-range rejects. Zero is retained. Counts are not difficulty-weighted work, probabilities, revenue or accepted-share rates. No reset epoch, duration, deltas, aggregation or hashrate is inferred. When is retained as source_request_time_unix_seconds, a source-reported request clock value, not measurement time or freshness proof. measurement_time remains null; freshness_verified, authenticity_verified and device_access are false. No polling, network/device calls, controls, credentials, endpoint access or live integration test.

Only the listed output fields are emitted. URL, User, Proxy, Stratum URL, passwords, worker identifiers, status Msg/Description and all unknown fields are discarded without inspection or normalization. This is an output allowlist, not proof that arbitrary retained numeric/status fields cannot encode sensitive information. Do not publish private captures or assume raw input files have been sanitized. CLI errors use a fixed diagnostic rather than echoing capture contents or JSON keys; argument-parser usage errors remain ordinary local CLI diagnostics. Inputs are not modified. CLI0 emits JSON; unreadable/invalid UTF8/JSON/schema/byte-limit errors exit2 with no partial JSON. JSON input maximum4MiB, duplicate keys reject, including ignored fields. API raises ValueError for supported validation failures. No total CPU/memory sandbox guarantee.

Six synthetic/actual CLI0/2 methods cover sorting, missing-versus-invalid counters, counter bounds, all statuses, envelope/index/duplicate/limit rejection, immutable input and private-field/error-output exclusion.242 product tests and17 harness pass. Existing SUMMARY/DEVS APIs unchanged. No live firmware compatibility, pool availability, hardware health, network latency, power/temperature or time authenticity claims.

Primary sources read2026-12-17UTC at upstream revision b8491c66e7e22f23a9edf095dd1337ee581e88bd, freshly resolved from master: [api.c poolstatus, status constants and MSG_POOL7](https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/api.c), [API-README](https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/API-README), [COPYING GPLv3](https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/COPYING). Source blobs12e6f073586ad8a17323af06d73bfa23946ea3c3/9cfcc8d78f8ebd2c3c519acb202d1c9fd8fcb0d4. Upstream fields/code7/status vocabulary provide interoperability facts. API-README prose example spells Pool, while actual JSON source emits POOL; this helper follows the pinned implementation. Original Python implementation/schema/fixtures use existing project MIT; no upstream C code, documentation prose, license text or datasets copied/vendored/relicensed. Technical references linked only. No new dependency/license/workflow pin changes. No service API credentials/rate limits apply to offline execution; documentation fetch date is not measurement freshness.

## Inverse cooling flow uncertainty

Run from this repository on Python3.10+; standard library only, existing MIT license. API: cooling_flow_uncertainty.estimate with keyword names matching flags using underscores. Existing cooling.py and forward cooling_uncertainty.py APIs are unchanged.

```sh
python3 cooling_flow_uncertainty.py --mode interval --heat-kw 400 --u-heat-kw 40 --density-kg-m3 1000 --u-density-kg-m3 100 --cp-kj-kg-k 4 --u-cp-kj-kg-k 0.4 --delta-t-k 10 --u-delta-t-k 1 --properties-note "Synthetic fluid"
```

Nominal flow is36m3/h. These are synthetic constant properties, not water-property recommendations. Replace --mode interval with --mode standard --independent for combined standard uncertainty7.2m3/h under a different interpretation of the same u inputs. Formula: flow=3600*heat/(density*cp*deltaT), with heat kW, density kg/m3, cp kJ/(kg K), positive temperature-difference magnitude K, output m3/h. Not L/s, mass flow or pump sizing. All four nominal inputs must be finite positive numbers; booleans/strings reject through API. Zero nominal heat is outside this uncertainty helper; use cooling.py for nominal zero heat. properties_note is required nonblank text up to2000 characters and records caller assertions without verifying them. Every u field is required, absolute in corresponding input units, finite and nonnegative, never a percentage.

Interval mode interprets u as symmetric half-widths and requires u < nominal for every input, including heat. Bounds touching zero reject. Lower flow uses low heat and high density/cp/deltaT; upper uses high heat and low denominators. These monotone positive-box endpoints bound the declared formula in real arithmetic, without independence. Floating outputs are endpoint estimates, not certified outward-rounded interval arithmetic. No probability is assigned. Standard mode requires explicit independent=True/API or --independent/CLI; interval mode requires False. Standard u means estimated standard deviation. First-order combined uncertainty is nominal flow*sqrt(sum((u_i/x_i)^2)); negative denominator sensitivities become squared variance terms. This is not a guaranteed plus/minus bound or expanded uncertainty. Independence is stronger than the uncorrelated condition sufficient to omit covariance. No covariance support, tolerance-to-standard conversion, distribution or confidence/coverage claim. Large relative standard uncertainties and denominators near zero can invalidate linearization; the tool does not validate that approximation.

Shared calibration errors, temperature-dependent fluid properties and correlated density/cp/deltaT can violate the assumed model. Supply deltaT uncertainty separately, accounting for sensor covariance. No latent heat, fluid verification, transient behavior, heat-exchanger/flow/pressure ratings, equipment suitability, controls or physical validation. Numerical intermediate overflow and observed zero underflow reject; fixed arithmetic order can reject extremes representable under another ordering. equipment_authorization remains none. No network or equipment operations, credentials, API rates or upstream data. Success0 emits JSON; invalid values/missing flags/arithmetic failures exit2 with stderr and no partial JSON. Input mappings unchanged. Seven new analytical/actual CLI0/2 methods cover16 interval corners, inverse consistency, denominator variance, zero uncertainties, semantics/domain/range failures and immutability;236 toolkit tests pass.

Primary metrology references read2026-12-17UTC: https://physics.nist.gov/cuu/Uncertainty/combination.html (products with powers and uncorrelated relative uncertainty) and https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty (TN1297,1994 edition, Appendix A first-order covariance law). These moving HTML references support propagation context, not endorsement or validation of this fluid model. Interval corner selection and strict positive schema are original. References linked only, no copied upstream prose/code/tables, private materials or new dependencies/licenses. No measurement/publication freshness claim for upstream data.

## Offline tank and irrigation water balance

Run `python3 water_balance.py water.json` from this repository on Python3.10+ (stdlib, existing MIT). API: `water_balance.simulate(document)`. Save this original synthetic water.json:

```json
{"capacity_l":100,"initial_l":20,"pump_l_s":2,"intervals":[{"seconds":10,"inflow_l":100,"demand_l":50},{"seconds":60,"inflow_l":0,"demand_l":100}]}
```

Interval1 adds100L to20L, spills20L above100L capacity, then serves20L under the2L/s*10s pump limit;80L remains. Interval2 serves80L of100L demand and leaves0L. Totals: inflow100L, demand150L, served100L, unmet50L, overflow20L. Initial20+inflow100 = final0+served100+spill20. Demand=served+unmet. These are volume accounting results, not crop-water requirements or pump-control instructions.

Root requires exactly capacity_l/initial_l/pump_l_s/intervals. Integers only, no bool/float/strings or extra unit labels. Volumes are whole litres, not gallons or cubic metres. capacity_l0..10^12, initial_l0..capacity, pump_l_s0..10^6 litres/second. intervals contains1..10000 array-ordered consecutive records, each exactly seconds1..86400, inflow_l0..10^12 and demand_l0..10^12. Inflow/demand are interval total volumes, NOT rates. seconds affects only pump maximum withdrawal=pump_l_s*seconds. No interpolation, wall clock, timestamps or automatic conversion. Software bounds are not equipment ratings.

Explicit policy fill_spill_then_withdraw: add entire inflow, spill=max(0,stored+inflow-capacity), available=min(capacity,stored+inflow), served=min(available,demand,pump limit), final=available-served. Spilled water is lost before withdrawal, with no recovery. This lumped sequence differs from simultaneous continuous inflow/withdrawal and may overstate overflow or understate service for some timing profiles. Shorter intervals change timing assumptions; no temporal convergence or field accuracy guarantee. Capacity0 spills all inflow and serves nothing, so it does not model a direct flow-through supply. Pump0 serves nothing. There is no reserve/dead storage beyond caller-adjusted usable capacity, leakage/evaporation, rainfall collection, soil/crop/ET model, source availability, water quality, pressure/head/energy, pump curve/minimum run time, restart, sensor validation or electrical integration. Caller volumes and pump capacity are assertions. No actuation, hardware/network reads/writes, credentials, rates or live source data.

Output schema_version1 includes per-interval initial/final storage, inflow/demand/served/unmet/overflow and pump_limit_l; totals and all_demand_served make shortages explicit. Integer per-step and cumulative water conservation checks run before output. Input unchanged. equipment_access/actuation/physical_validation flags false. CLI success0 emits JSON even with unmet demand or overflow; inspect the report. Malformed/schema/bounds/UTF8/read errors exit2 stderr with no partial JSON. Input4MiB and duplicate-key rejection apply. Eight new analytical/generated/actual CLI0/2 methods and229 local product tests pass, including200 deterministic generated conservation intervals, fill/spill ordering, zero pump/capacity, exact capacity, bounds/schema and immutability.

Primary context reviewed2026-12-17UTC: [USGS Circular1308 water-budget publication record,2007](https://www.usgs.gov/publications/water-budgets-foundations-effective-water-resources-and-environmental-management) describes inflow/outflow/storage accounting; [USBR Water Measurement Manual chapter13 section8](https://www.usbr.gov/tsc/techreferences/mands/wmm/chap13_08.html) discusses storage and flow accounting and physical measurement qualifications. USGS Publications Warehouse URL was unavailable; the official USGS record opened successfully. These support conservation context only. The integer schema/fill-spill timing/pump policy is original and not prescribed or validated by those agencies. References linked, no upstream code/prose/figures copied; original MIT code/fixtures, no dependency/license changes.


## Offline pump hydraulic and electrical power

Run `python3 pump_power.py power.json` from this repository on Python3.10+ (stdlib, existing MIT). API: `pump_power.calculate(document)`. Save this original synthetic power.json:

```json
{"flow_m3_s":0.01,"head_m":10,"density_kg_m3":1000,"gravity_m_s2":10,"pump_efficiency":0.5,"motor_efficiency":0.8,"drive_efficiency":0.5}
```

Synthetic gravity10m/s2 is deliberately rounded, not a default local value. Returns hydraulic1000W, shaft2000W, motor_input2500W, electrical_input5000W and pump/motor/drive losses1000/500/2500W, total4000W. All seven fields required, no extras. SI only: flow m3/s (not m3/h or L/s), head metres of pumped fluid (total pump head rise at the declared duty, not merely static elevation), density kg/m3, gravity m/s2. Numeric finite int/float only, no booleans/strings. Flow/head nonnegative; density/gravity positive; efficiencies fractions in(0,1], not percentages.

pump_efficiency means useful fluid power/pump shaft input, motor_efficiency shaft output/motor terminal input, drive_efficiency motor terminal input/drive supply input. Do not count combined pump-set efficiency as pump-only and then count motor/drive losses again. Efficiencies must apply to the same duty/speed/fluid/temperature;1 means an explicit idealization, not equipment defaults. For positive flow/head: hydraulic=density*gravity*flow*head; shaft=hydraulic/pump_efficiency; motor_input=shaft/motor_efficiency; electrical_input=motor_input/drive_efficiency. Adjacent differences are stage losses; total_loss=electrical_input-hydraulic. Outputs W, normalized inputs, schema_version1 and state estimated_positive_duty. Binary floats reject observed intermediate overflow or zero underflow; another operation order might represent a rejected extreme case. Small loss differences may round to zero. Losses are balance estimates, not heat-location predictions.

Zero flow OR zero head returns hydraulic_w0, state not_estimated_zero_hydraulic_duty and null shaft/motor/electrical/loss fields. Zero hydraulic output does not mean zero energized input; constant positive-efficiency inversion does not model shutoff/idle losses. Other inputs still validate. CLI exit0 JSON for both states, inspect state/nulls; schema/value/UTF8/read/arithmetic failures exit2 stderr with no partial JSON. Input4MiB, duplicate keys reject, input unchanged. equipment_access, operating_point_verified and equipment_suitability_verified remain false. Existing affinity/curve tools unchanged. No flow/head selection, system intersection, speed scaling, guaranteed savings, annual energy, tariff, parasitics/standby/cable/transformer losses, power factor/kVA, transient/inrush, cavitation/NPSH, compressibility, viscosity, motor cooling or equipment ratings validation. No operational authorization, network/device access, credentials, service rates or upstream measurements. Eight analytical/actual CLI0/2 methods and221 local product tests pass.

Primary KSB references read2026-12-17UTC: [power input](https://www.ksb.com/en-global/centrifugal-pump-lexicon/article/power-input-1117260), [pump efficiency](https://www.ksb.com/en-global/centrifugal-pump-lexicon/article/pump-efficiency-1116510), [affinity laws](https://www.ksb.com/en-global/centrifugal-pump-lexicon/article/pump-affinity-laws-1117584). Shaft/fluid boundaries, explicit zero-flow input and density/gravity/flow/head relation; no publication version/date shown. Motor/drive stages use caller-declared output/input ratios. References linked only, no upstream code/prose/figures or paid standards copied. Original MIT implementation/fixtures, no dependency/license changes or inherited manufacturer validation.


## Offline commissioning evidence-reference coverage

Run `python3 evidence_coverage.py coverage.json` from this repository (Python3.10+, stdlib, existing MIT). API: `evidence_coverage.evaluate(document)`. Save this original synthetic coverage.json:

```json
{"plan":{"tasks":[{"id":"test1","status":"fail","requires":[],"evidence":["e1"]}]},"bindings":[{"id":"e1","path":"test.txt","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}],"manifest":{"files":[{"path":"test.txt","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}]}}
```

This returns all_references_bound true and reference state declared_binding even though the task reports fail. Coverage never changes pass/fail/unknown or approves evidence. The repeated digest is synthetic metadata, not a file hash computed by this tool. No evidence files or URLs are opened, no bytes hashed, no filesystem existence inferred. byte_consistency_verified, evidence_accepted, evidence_authenticated, readiness_evaluated and equipment_access remain false. Existing readiness and manifest tools are unchanged; their separate outputs are not accepted as proof of authority.

Root requires exactly plan/bindings/manifest. plan is the existing readiness input with1..10000 tasks, at most100 evidence references/task and100000 prerequisite edges. Its schema/DAG is validated through the existing evaluator; derived readiness results are discarded. This coverage schema additionally requires evidence references to be ASCII IDs [A-Za-z0-9_-] of1..64 characters, not URLs or arbitrary readiness text. manifest is the original evidence_manifest input {files:[{path,sha256}]}, not its verification report, with1..1000 unique paths. Paths/digests use its existing narrow relative slash-path and64 lowercase hexadecimal contract. bindings allows0..1000 records, exactly id/path/sha256 each. IDs must be unique; two IDs for the same case-sensitive path reject as ambiguous, even with matching digests. This is a conservative original policy, not a universal evidence-model rule. The same evidence ID may be referenced by multiple tasks. Distinct path strings may still name aliases; this tool cannot discover those.

Per reference: no binding -> missing_binding; bound path absent from manifest -> missing_manifest_path; conflicting declared digests -> digest_conflict; otherwise declared_binding. Missing binding reports null path/digest. Empty task evidence yields missing_references and incomplete coverage, never a vacuous success. Otherwise task state is covered or incomplete. Tasks sort by id and references by id. Output includes unreferenced_bindings for audit; unused bindings and manifest entries do not block reference coverage. All entries still validate, including unused ones. Inputs retained without mutation. No required-evidence completeness beyond supplied lists, content validation, physical test verification, signatures, timestamps, acceptance, certification, energization permission or equipment/network access. No credentials, API rates or upstream data apply.

CLI exit0 means every task has nonempty declared coverage; exit1 emits a valid incomplete report; exit2 emits stderr/no partial JSON for malformed schema/DAG/IDs/paths/digests/UTF8/read errors. Input4MiB; duplicate JSON keys reject. Eight new synthetic/actual CLI0/1/2 methods and213 local product tests pass. Coverage may be complete for failed/unknown tasks and missing physical files; interpret the report literally.

Primary reference read2026-12-17UTC: [NIST FIPS180-4, August2015](https://csrc.nist.gov/pubs/fips/180-4/upd1/final), secure-hash digest context, including its revision-planning note. This tool compares declared digest strings only and makes no FIPS-validation claim. WBDG commissioning-documents page yielded no readable text; no newly verified process guidance claimed. Original join/schema/policies and MIT fixtures; no upstream code/prose/standards material copied or new dependency/license change. Technical sources linked only.


## Offline maintenance due dates

Run `python3 maintenance_due.py maintenance.json` from this repository on Python3.10+ (stdlib, existing MIT). API: `maintenance_due.evaluate(document)`. Save this original synthetic maintenance.json:

```json
{"as_of":"2024-03-01","tasks":[{"id":"filter","asset":"synthetic_pump","interval_days":1,"last_completed":"2024-02-29","evidence":"record1"}]}
```

Returns due_date2024-03-01, days_until_due0 and state due. Dates are caller-declared UTC calendar days, exactly YYYY-MM-DD, not timestamps or local-time conversions. The program never reads the current clock. Whole Gregorian days only, not elapsed hours, operating hours, monthly/yearly anniversaries, business days or daylight-saving scheduling. Root requires exactly as_of/tasks. tasks contains1..10000 records with exactly id/asset/interval_days/last_completed/evidence. id is globally unique; id/asset and nonnull evidence are ASCII reference identifiers1..64 characters under the existing identifier contract. interval_days is an integer1..36500, rejecting booleans/fractions/strings. last_completed and evidence each allow null. A future last_completed rejects even without evidence. If either completion date or evidence reference is missing, state is unknown and due_date/days_until_due are null; a reference alone never invents a date. Evidence references are opaque labels, never opened or authenticated.

With both supplied, due_date = last_completed + interval_days; days_until_due = due_date - as_of in whole days. Positive means scheduled, zero due, negative overdue. Date overflow rejects. Overdue dates remain anchored to the declared completion, without advancing missed cycles or creating future completions. Results sort by asset/id and retain inputs unchanged. Success exit0 can contain overdue/unknown, so inspect states; schema/date/read failure exits2 with stderr and no partial JSON. UTF-8 JSON maximum4MiB, duplicate keys reject. Bounds are software limits, not equipment guidance. Intervals and evidence validity require independent review. evidence_authenticated, interval_suitability_verified, equipment_access and work_orders_dispatched remain false. No maintenance interval recommendations, compliance/safety/readiness certification, calendar notifications, dispatch, equipment/network operations, credentials, live data or rate limits.

Seven synthetic/actual CLI0/2 methods and205 product tests passed locally: leap-day and due boundaries, missing evidence/date, deterministic immutable output/no catch-up, invalid/future/overflow dates, invalid intervals/ids/schema and CLI failures. Original MIT code/fixtures; no new dependencies or upstream code/prose copied. Primary technical reference read2026-12-17UTC: [Python3.12 date/timedelta documentation](https://docs.python.org/3.12/library/datetime.html#date-objects), date parsing/arithmetic and representable calendar bounds. The strict lexical schema, UTC-day convention and maintenance status policy are original. DOE O&M guide retrieval was unavailable; no new DOE guidance or equipment-interval claim is made. References linked only, existing project license unchanged.


## Offline Modbus batch-response extraction

Run `python3 modbus_responses.py response.json` from this repository on Python3.10+ (stdlib only, existing MIT). API: `modbus_responses.extract(document)`. Save this original synthetic response.json:

```json
{"plan":{"map":{"points":[{"id":"temperature","device":"synthetic","table":"input","address":0,"type":"s16","word_order":"single","scale":0.1,"offset":0,"unit":"degC"}]},"max_registers":125,"max_gap":0},"responses":[{"device":"synthetic","table":"input","address":0,"quantity":1,"words":[250]}]}
```

Returns temperature raw_value250/value25 degC, batch_count1 and schema_version1. Root exactly plan/responses. plan is the original map/max_registers/max_gap input to modbus_batches, not its output; batches are regenerated, so untrusted derived offsets cannot be injected. Responses are unordered, exactly one per generated batch. Each record requires exactly device/table/address/quantity/words; its four-field identity must match a unique planned batch. Address and quantity must be exact integers, not bool/float. Device/table strings are declared labels, not hardware identity, Unit IDs or routing. Quantity includes gap registers. Every returned word, including gaps, must be an integer0..65535, no bool/floats; exact quantity required. Missing/duplicate/extra/mismatched batches reject the whole document. Gap words validate then are omitted from point decoding. Points are extracted by regenerated offsets/widths and decoded using existing modbus_decode, preserving explicit word order, units and affine scaling. Nonfinite decoded/scaled results reject. Output points sort by declared device/table/address/id, independent of response order; inputs are not mutated.

UTF-8 JSON limit4MiB, existing point-count/span/policy bounds and duplicate-key rejection apply. Success exit0 JSON; input/read/schema/decode failure exit2 stderr with no partial JSON. Output device_access, mapping_verified, sample_authenticity_verified, sample_simultaneity_verified and gap_readability_verified remain false. Success proves declared structural consistency only. No PDU/ADU, byte-count/function/exception/CRC/MBAP/transaction parsing, raw bytes, network polling, device writes, retry, timestamps, response freshness, atomicity, authenticity or operational approval. Normal-response word arrays only; captured wire data needs separately verified framing and request association. Changing plan policies can change batch identities. Gap readability remains unverified. No live integration or upstream data; no API credentials/rate limits apply.

Seven new synthetic/actual CLI0/2 methods and198 local product tests passed. Covers gap extraction, multiword little order, signed scaling, nonfinite rejection, namespace separation, unordered responses, malformed identities/counts/words/schema/UTF8/duplicate keys and source immutability. Primary source re-read2026-12-16: [official Modbus Application Protocol V1.1b3 April26,2012](https://www.modbus.org/docs/Modbus_Application_Protocol_V1_1b3.pdf#page=15), sections6.3/6.4 pages15-16: normal register responses carry two bytes per requested register. Direct base retrieval failed; indexed official reference opened successfully. This is context for word counts, not wire-parser conformance. Original JSON identity/algorithm, MIT implementation and fixtures; references linked only, no upstream PDF/prose/code copied or dependency/license changes.


## Offline Modbus read-batch planning

Run `python3 modbus_batches.py plan.json` from this repository (Python3.10+, stdlib only, existing MIT). API: `modbus_batches.plan_reads(document)`. It proposes read spans only, with no request encoding, network/device access, unit-ID/routing inference or equipment writes. Create this original synthetic plan.json:

```json
{"map":{"points":[{"id":"a","device":"synthetic_pump","table":"input","address":0,"type":"s16","word_order":"single","scale":0.1,"offset":0,"unit":"degC"},{"id":"b","device":"synthetic_pump","table":"input","address":2,"type":"u32","word_order":"big","scale":1,"offset":0,"unit":"count"}]},"max_registers":125,"max_gap":1}
```

This produces one function4 batch at zero-based address0, quantity4, gap_registers1. Point offsets are0 and2 registers, with widths1 and2. Setting max_gap to0 yields two batches. Inputs/metadata are caller declarations, not authenticated maps or readings. No source file is written. CLI success exits0 with JSON; malformed schema/map/policy, duplicate JSON keys, invalid UTF-8 or read failures exit2 with stderr and no partial JSON.

The root requires exactly map, max_registers and max_gap. map uses the existing [point-map schema](MODBUS_MAP.md), with1..10000 nonoverlapping validated points and literal zero-based PDU addresses0..65535. No 30001/40001 reference-label conversion. max_registers is an explicit integer1..125; max_gap an explicit integer0..124. No bool, string or fractional policies. Input limit4MiB. A point wider than max_registers rejects the whole plan; no point is split. Device values are logical grouping labels, not verified hardware identities or Modbus Unit Identifiers. Existing map metadata, units, widths, word order and affine assertions are retained, not applied as decoding.

Points sort by device/table/address/id. A deterministic forward greedy pass appends a point to the latest batch only within the same device/table, when the gap from its previous end is at most max_gap and the resulting inclusive register span is at most max_registers. Otherwise a new batch starts at that point. No leading/trailing padding. quantity includes holes; gap_registers counts all undeclared registers inside that span, not just the largest gap. Each output point has request_offset_registers, relative to its batch start. Holding maps use function3 and input maps function4; tables/devices never combine. Original map validation rejects overlaps. Boundary address and whole-point width checks prevent span overflow.

Nonzero max_gap permits proposals that include undeclared addresses. A device may reject these spans or have vendor-specific read effects; readability and safe operational use must be established separately. device_access, mapping_verified and gap_readability_verified remain false. Even gap0 does not validate device block limits, firmware, data consistency or mapping. Caller limits may need to be smaller than protocol maxima. No polling, device discovery, retry/rate policy, scheduling, transport framing, response decode, atomic multi-register snapshot, optimality/latency guarantee or live validation. No API credentials, service rate limits or upstream-data refresh because runtime is offline.

Seven new synthetic/actual CLI0/2 methods and191 product tests passed locally. Tests cover gap0/1, widths/offsets,125/126-register boundaries, address65535, no point split, separate device/table/functions, deterministic immutable inputs, invalid policies/maps and CLI errors. These establish implementation behavior only.

Primary source reviewed2026-12-16: [Modbus Application Protocol V1.1b3, April26,2012](https://www.modbus.org/docs/Modbus_Application_Protocol_V1_1b3.pdf#page=15), sections6.3/6.4, printed pages15-16. Functions03/04 read contiguous register spans with zero-based PDU addressing and quantities1..125; device address support is separate. Direct base URL retrieval failed, but indexed official page15/16 references opened and supplied the relevant text. Algorithm/grouping/gap policies are original, not prescribed by the protocol. Reference linked only; no upstream PDF/text/code/figures redistributed, no new dependencies or license changes. Existing MIT project identity covers original implementation/fixtures.

## Optional solar/BESS discharge reserve

The solar_bess.py CLI below accepts optional reserve_wh on each interval. It is an integer DC stored-energy floor in0..capacity_wh within the already usable capacity, not nameplate SOC or an automatic equipment limit. Avoid counting the same excluded capacity twice. Omission means zero for that interval, without carrying a prior reserve forward. Legacy inputs and outputs remain unchanged; an explicitly supplied reserve adds reserve_wh and end-of-interval reserve_shortfall_wh to that row only.

Discharge is limited by max(0, stored-reserve_wh)*discharge_efficiency as well as unmet demand and AC power limits. The floor applies to all battery discharge, including critical loads: it can increase unserved critical energy. Critical demand still precedes mining within available solar/discharge. Starting below a raised reserve is allowed, with zero battery discharge and an explicit final shortfall max(0,reserve_wh-final_stored_wh). No stored energy is invented. Surplus solar charges under existing limits, after both current demands; the policy does not divert solar from mining to replenish reserve first. No simultaneous charge/discharge. Existing exact rational conservation checks remain.

Save the following as reserve.json and run `python3 solar_bess.py reserve.json` (Python3.10+, stdlib, existing MIT license):

```json
{"capacity_wh":1000,"initial_wh":1000,"charge_w":1000,"discharge_w":1000,"charge_efficiency_bp":8000,"discharge_efficiency_bp":5000,"intervals":[{"seconds":3600,"solar_w":0,"critical_w":300,"mining_w":300,"reserve_wh":400}]}
```

This yields300Wh served critical,0Wh served mining,300Wh unserved mining,400Wh final DC storage,300Wh conversion loss and0Wh reserve shortfall. Raising the floor to800Wh yields100Wh served critical and200Wh unserved critical. Invalid reserve values exit2 with stderr and no partial JSON; success exits0 even when loads or reserve are unmet, which must be assessed from output. This is a local balance policy, not predictive dispatch, reserve sizing, guaranteed critical continuity or physical SOC/ratings validation. No network calls, credentials, rate limits, source-data fetching or live control.

Six new analytical/validation/actual CLI0/2 methods pass;184 total product tests. Synthetic checks cover floor/losses, critical shortfall, starting below reserve/recharge, changing/omitted floors, zero/default compatibility, invalid values and source immutability. Primary SAM dispatch help re-read2026-12-16: https://samrepo.nlr.gov/help/battery_dispatch_fom.html describes minimum SOC as an energy dispatch constraint and distinguishes available from nominal capacity. This unversioned source supplies context only; this original Wh-based policy is not SAM or its forecast/optimization model. No upstream code/prose/figures copied, new dependency, license change or inherited validation. Earlier no-reserve formula below applies when reserve_wh is omitted.

## Offline evidence-file manifest verification

Run `python3 evidence_manifest.py manifest.json evidence-root` from this repository on Python3.10+ with POSIX descriptor-relative `os.open`, O_NOFOLLOW, O_DIRECTORY and O_NONBLOCK support. Stdlib only, existing MIT license; no installation beyond cloning the repository. Unsupported platforms fail explicitly. Importable API: `evidence_manifest.verify(document, root)`.

Create a trusted local directory evidence-root containing a.txt with exactly the three bytes abc (no newline), and this synthetic manifest.json:

```json
{"files":[{"path":"a.txt","sha256":"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"}]}
```

The result has schema_version1, sorted files, total bytes_read3, all_match true, and per-file state match, caller sha256, actual_sha256 and bytes_read3. Missing parent/file yields state missing with null actual_sha256/bytes_read. A different digest yields mismatch. Exit0 means all match; exit1 means a valid report contains missing/mismatch; exit2 means input, filesystem, platform, byte-budget or observed-mutation failure, with stderr and no partial JSON. A missing root is an error. Symlinks (even internal), directories, FIFOs and other nonregular evidence files reject rather than appear missing. Permission and other I/O errors abort the report.

The root requires exactly files, an array of1..1000 objects each containing exactly path and sha256. No extra fields or duplicate paths/JSON keys. Paths are case-sensitive relative slash-separated ASCII,1..1024 characters, at most16 components, each matching [A-Za-z0-9_][A-Za-z0-9_.-]{0,63}. No dot/dot-dot, empty, absolute, backslash, colon or space components. SHA-256 is exactly64 lowercase hexadecimal characters. All entries validate before opening the root or evidence. The UTF-8 JSON input is limited to4MiB. Evidence budgets are16MiB/file and64MiB cumulative, counting repeated hard-linked file bytes separately. Reads use chunks up to64KiB and may consume one extra sentinel byte to detect growth beyond a budget; no oversized result is emitted.

File descriptors anchor component traversal beneath the opened root, with no-follow on each evidence component. The root's final component also rejects symlinks; its ancestors are resolved by the operating system. The caller must trust the manifest, root ancestry and stable local filesystem. Hard links and mount points are allowed. This is not a hostile-filesystem sandbox or an atomic snapshot of the whole manifest. Concurrent directory renames/replacements, mounts or malicious writers are outside the contract. Per-file before/after inode/device/size/mtime/ctime and byte-count checks reject observed changes, but are not a proof against undetected mutation. Content is not written; filesystem access times may change. The manifest itself must be a trusted ordinary local file, not a device or pipe.

A digest match establishes only that read bytes match a caller-supplied digest. It does not authenticate the manifest, identity, timestamp, signature, evidence truth, acceptance or commissioning readiness. Explicit manifest_authenticated, evidence_truth_verified and equipment_access flags are false. There is no integration with readiness acceptance, certificate/energization approval, equipment/network access, credentials, rate limits or live upstream data.

Eight new synthetic/actual CLI methods pass;178 toolkit tests. Cases include a known SHA-256 vector, empty/binary/nested/missing/mismatch files, invalid schemas/paths, symlinks/FIFO/directory rejection, byte budgets, injected mutation, descriptor cleanup and CLI0/1/2. Linux tests establish this implementation contract, not general POSIX portability or field evidence validity.

Primary sources reviewed2026-12-16: Python3.12 documentation for https://docs.python.org/3.12/library/os.html#os.open (dir_fd/support and platform flags) and https://docs.python.org/3.12/library/hashlib.html (SHA-256 API); NIST FIPS180-4 August2015, https://csrc.nist.gov/pubs/fips/180-4/upd1/final (secure hash standard, with published revision-planning notice). These are technical references, not redistributed source material. This original MIT implementation uses no copied upstream code/prose/figures and adds no dependencies. It is not a claim of FIPS-validated implementation.

## Offline solar/BESS interval balance

Run `python3 solar_bess.py plan.json` from this repository (Python3.10+, stdlib only, existing MIT license). JSON success exits0; malformed input/read failures exit2 with stderr and no partial JSON. Input is read-only. No equipment/network calls, credentials or rate limits.

Create this original synthetic `plan.json`:

```json
{"capacity_wh":1000,"initial_wh":0,"charge_w":1000,"discharge_w":1000,"charge_efficiency_bp":8000,"discharge_efficiency_bp":5000,"intervals":[{"seconds":3600,"solar_w":1000,"critical_w":0,"mining_w":0},{"seconds":3600,"solar_w":0,"critical_w":300,"mining_w":300}]}
```

It stores800Wh in interval1. In interval2,400Wh reaches the AC bus:300Wh serves critical demand,100Wh serves mining,200Wh mining remains unserved, and final stored energy is0Wh. Total conversion loss is600Wh. Set capacity_wh and initial_wh to0 for solar-only operation; that does not establish continuous mining. Include every interval in the desired horizon, including nights. Array order defines contiguous intervals; no timestamps, interpolation or seasonal data fetched.

The root must contain exactly the seven fields shown. Integers only, with no booleans, fractional numbers or strings. capacity_wh is usable stored DC energy capacity in0..10^12Wh, after caller-applied reserve, age, temperature and SOC restrictions. initial_wh is within0..capacity_wh. charge_w/discharge_w are independent AC-side converter limits in0..10^9W, not battery DC ratings. Each efficiency is1..10000 basis points (8000 means0.8); supply separate one-way values, not round-trip efficiency. intervals contains1..10000 records, each with required seconds (1..86400), solar_w, critical_w, mining_w (each0..10^9) and optional reserve_wh as documented above. Input maximum4MiB; duplicate JSON keys reject. Bounds are software policy, not equipment suitability or a hostile-input sandbox.

Solar means constant available AC power at a shared bus, after PV inverter losses/clipping. Critical demand is served first, then mining. Both are divisible energy demands, so partial service is possible; this is not whole-miner switching, restart/hysteresis control or critical-load continuity proof. Include known parasitics in demand explicitly. The greedy policy serves current mining before reserving energy for future critical load; it is not predictive optimization. Grid/generator import/export are absent. Surplus charges the battery only after current demand, then is curtailed. No simultaneous charge/discharge.

For interval h=seconds/3600, AC discharge is min(unmet total demand, discharge_w*h, stored*discharge_efficiency). AC charge is min(solar surplus, charge_w*h, remaining capacity/charge_efficiency). Stored DC energy changes by charge*charge_efficiency minus discharge/discharge_efficiency. Reported conversion loss is charge*(1-charge_efficiency) + discharge*(1/discharge_efficiency-1). All output energy fields end in _wh. Per-interval initial/final stored energy, supplied/unserved demands, solar, charge/discharge and curtailed solar support auditing. The model checks exact rational energy conservation internally before serializing rounded float JSON values; external decimal sums may differ by roundoff. Assertions are developer checks, not equipment validation.

Six new analytical/validation/actual CLI methods pass;170 toolkit tests. No degradation, battery chemistry/DC power/C-rate/kVA/surge/transfer, thermal behavior, within-interval dynamics, plant ratings, solar forecasts, sizing optimization, prices/BOM, tariffs or field validation. No guarantee that equipment can deliver the calculated partial service.

Primary SAM help reviewed2026-12-16: https://samrepo.nlr.gov/help/battery_dispatch_fom.html (separate storage constraints/dispatch and conversion losses) and https://samrepo.nlr.gov/help/battery_storage_btm.html (AC/DC topology and performance boundaries). These unversioned pages supply context; this original greedy algorithm is not SAM and does not inherit its validation. No upstream code/prose/figures redistributed, no data download or new dependency/license changes. Existing MIT project identity covers original implementation and synthetic fixtures.

## Offline relay-event CSV timeline

See [declared-event timeline contract and runnable example](RELAY_TIMELINE.md). Sorts explicit UTC records, retains input ordinals and timestamp spellings, and flags duplicates without discarding records. Eleven synthetic/actual CLI methods; 164 product tests. Original CSV schema only, with no vendor-format, event-authenticity, causal-order or protection-setting claims.

Small offline engineering tools with explicit assumptions and reproducible checks. Python 3.10 or newer; standard library only. MIT licensed. No equipment control, API keys or network access at runtime.

## Commissioning prerequisite bookkeeping

See [offline validator and status contract](READINESS.md). Detects missing prerequisites and cycles, keeps reported results separate from evidence-gated derived states, and propagates blockers. No evidence authentication, certification or equipment authorization. Combined suite: 59 tests including actual CLI checks.

## BTC mining versus buying

See [matched-budget scenario model and sources](MINING_COMPARE.md). Uses equal starting capital and recurring external budgets, explicit operating costs, downtime, fees, assumed hashprice and BTC price paths. Stops on unfunded costs; no return forecasts. Mining comparison adds 11 tests, including actual CLI execution.

## Cooling heat-balance uncertainty

See [explicit interval and standard-uncertainty modes](COOLING_UNCERTAINTY.md). Nine new analytical/validation/CLI tests; 68 combined product tests. Independence must be asserted for standard mode; no coverage probability or safety approval is inferred.

## Cooling-loop heat and flow

See [cooling calculator usage, units and sources](COOLING.md). Computes sensible heat or required flow from explicit fluid density, heat capacity and temperature difference; no water-property defaults. The cooling and pump tools have 36 tests; mining comparison adds 11 more.

## Pump/system curve solver

See [bounded solver usage and technical sources](PUMP_CURVES.md) for static-head and speed-scaled curve intersections. The pump and affinity tools have 25 tests; cooling adds 11 more.

## Pump speed affinity calculator

From this directory:

```sh
python affinity.py --rpm-from 1800 --rpm-to 1440 --flow 100 --head 30 --shaft-kw 15
python -m unittest discover -s tests -v
```

The example returns 80 m3/h, 19.2 m head and 7.68 kW shaft power. These are corresponding-point estimates for a fixed impeller, unchanged fluid density and unchanged pump efficiency. They are not a prediction of the operating point in a particular system, nor a guaranteed energy saving.

For a speed ratio r = target rpm / baseline rpm:

- Corresponding flow: Q2 = Q1 * r.
- Corresponding head: H2 = H1 * r^2.
- Corresponding shaft power: P2 = P1 * r^3.

Use `--flow-unit` with `m3/h`, `L/s` or `US-gpm`; `--head-unit` with `m` or `ft`. Units are retained without conversion. Head means hydraulic head, not pressure. Power input must be pump shaft kW, not measured electrical kW. The CLI requires finite positive values and rejects invalid or numerically unrepresentable results.

Optional target motor and drive efficiencies are fractions, not percentages:

```sh
python affinity.py --rpm-from 1800 --rpm-to 1440 --flow 100 --head 30 --shaft-kw 15 --motor-efficiency 0.90 --drive-efficiency 0.96
```

This yields approximately 8.889 kW target electrical input under the stated efficiency assumptions. Both efficiencies are required together. No baseline electrical comparison or annual saving is inferred.

## Applicability

Actual operation requires intersecting the scaled pump curve with the system curve. Static head can prevent flow at reduced speed. Do not use the simple cube relation to claim actual VFD savings in such a system. Frequency alone does not establish shaft rpm. This tool does not assess minimum continuous flow, NPSH/cavitation, viscosity effects, motor cooling, mechanical limits, positive-displacement pumps or impeller trimming. Consult measured curves and manufacturer limits for actual engineering decisions.

The narrow purpose is a dependency-free CLI and importable function with explicit limitations. Comprehensive pump-system tools already exist, including DOE MEASUR; this does not replace them.

## Technical sources

Consulted 2026-12-09; sources are referenced, not redistributed:

- KSB, Pump affinity laws: https://www.ksb.com/en-global/centrifugal-pump-lexicon/article/pump-affinity-laws-1117584 . Density/efficiency assumptions, corresponding points and similarity limitations. No publication date shown on the retrieved page.
- DOE / Hydraulic Institute / Europump, Variable Speed Pumping: A Guide to Successful Applications, Executive Summary: https://www.energy.gov/sites/default/files/2014/05/f16/variable_speed_pumping.pdf . Printed pages 3-5 discuss speed scaling, pump/system intersections and static head. The URL folder date is not treated as a publication date. Provider rights remain applicable.
- DOE MEASUR: https://www.energy.gov/cmei/amo/measur-calculator-list-and-descriptions . Existing broader pump-curve and system-curve tools.

## Verification and development

Twelve offline tests cover the worked example, identity and inverse scaling, explicit efficiency handling, unit labels, invalid inputs, numerical overflow/underflow, warnings and real CLI execution. Passing these tests establishes implementation behavior, not physical validation on installed equipment. See AGENTS.md for engineering requirements and HANDOFF.md for state and backlog.


## Commissioning retest revisions

[READINESS_HISTORY.md](READINESS_HISTORY.md) documents readiness_history.py, an offline current/superseded attempt evaluator with explicit reported acceptance and prerequisite revision pins. Run `python3 readiness_history.py history.json` on the synthetic example. Changed prerequisite revisions invalidate downstream pass until a current retest references them. No historical pass fallback, evidence authentication, certification or equipment authorization. Existing snapshot readiness.py is unchanged. Nine new tests bring the product suite to 77.


## Offline load curtailment

[CURTAILMENT.md](CURTAILMENT.md) documents curtailment.py, a deterministic whole-load simulation with critical-demand reservation, priority/id selection, restart delay and start-margin hysteresis. Run `python3 curtailment.py plan.json` using its synthetic example. Critical supply deficits remain explicit; this is not live dispatch, physical validation or equipment authorization. Eight new behavior/CLI tests bring the product suite to 85.

## Offline Modbus register maps

[MODBUS_MAP.md](MODBUS_MAP.md) documents modbus_map.py, an offline layout validator for explicit zero-based register addresses, derived type widths, overlaps, word order and affine/unit metadata. Run `python3 modbus_map.py map.json` with its synthetic example. Eight new behavior/CLI tests bring the product suite to 93. No decoding, device access, vendor-map authentication or equipment authorization.

## Offline Modbus sample decoding

The [sample decoder contract](MODBUS_MAP.md#offline-sample-decoder) documents modbus_decode.py and a complete synthetic CLI example. Decode declared signed/unsigned 16/32-bit words or binary32 with explicit word order and affine scaling. Eight new tests bring the product suite to 101; no device polling, sample authentication or operational approval.

## Optional retest chronology

[Timestamp contract](READINESS_HISTORY.md#optional-asserted-chronology): readiness_history.py optionally checks complete UTC attempt timestamps, strictly increasing revision times and referenced prerequisite timing. Legacy histories report unknown chronology. Seven new synthetic/CLI tests bring the toolkit suite to 108. Declared consistency does not authenticate field times, acceptance or equipment readiness.

## Offline cgminer SUMMARY

[SUMMARY contract and synthetic example](CGMINER_SUMMARY.md) documents cgminer_summary.py. Run `python3 cgminer_summary.py response.json` to normalize average MHS to H/s, elapsed seconds and share counts. Power and temperature remain unavailable; GHS SUMMARY dialects are rejected. Nine new tests bring the toolkit suite to 117. No network access, firmware compatibility, freshness or health claims.

## Offline cgminer DEVS

[Device contract and synthetic example](CGMINER_DEVS.md): `python3 cgminer_devs.py response.json` preserves response-scoped ASC/PGA indices and reported status, converts average MHS to H/s and retains unverified raw temperature. Missing watts remain null. Six new tests bring the suite to 123. No polling, aggregation, hardware identity, health or temperature-unit inference.

## Offline fleet snapshot comparison

[Fleet comparison contract](FLEET_COMPARE.md): `python3 fleet_compare.py history.json` compares caller-declared identities, generations and counter epochs with strictly ordered UTC snapshots. Discontinuities yield null deltas, never guessed work. Seven new synthetic/CLI tests bring the suite to 130. No polling, automatic mapping or authenticated continuity.

## Offline waste-heat planning

[Heat-balance contract and seasonal example](WASTE_HEAT.md): `python3 waste_heat.py plan.json` separates source/recoverable/served/unused/unmet heat from mining and parasitic electricity. No seasonal transfer, temperature validation or guaranteed savings. Seven new analytical/CLI methods bring the toolkit suite to 137.

## AC current and capacity budget

See [single and balanced three-phase budget](AC_CAPACITY.md). Explicit RMS voltage reference, electrical input kW, power factor and caller-supplied usable current rating. No default derating or code-compliance claim. Eight analytical/CLI methods; 145 product tests.

## Battery-only critical-load runtime

See [constant-load battery runtime](BATTERY_RUNTIME.md). Explicit usable DC energy, one-way efficiency, inverter AC limit and critical/parasitic AC loads. Distinguishes power infeasibility from energy exhaustion; no guaranteed field runtime or control. Eight new analytical/CLI methods; 153 product tests.

## Explicit-factor pipe head loss

Run with Python3.12+, no new dependencies: save the synthetic document below as pipe.json, then run `python pipe_head_loss.py pipe.json`. API: `from pipe_head_loss import calculate`; pass the same dictionary. JSON success exits0; invalid/unreadable local input exits2 with a fixed diagnostic. Input remains unchanged. Maximum4MiB UTF-8, duplicate keys reject.

```json
{"internal_diameter_m":0.1,"length_m":10,"flow_m3_s":0.015707963267948967,"gravity_m_s2":10,"darcy_friction_factor":0.02,"minor_loss_coefficient":3}
```

Expected velocity approximately2m/s, major loss0.4m, minor loss0.6m, total1m. Exact six fields required. Diameter, gravity and Darcy factor positive; length, flow magnitude and summed K nonnegative; all finite numbers, booleans rejected. No unit defaults/conversions. Outputs meters of liquid head, not pressure.

Original SI balance: area=pi D^2/4, velocity=Q/area, major=f_D(L/D)v^2/(2g), minor=K v^2/(2g), total=major+minor. Use internal diameter. K must reference this same pipe velocity; do not sum coefficients referenced to different bore velocities without converting their basis. Fanning factors cannot be substituted directly for Darcy factors; the schema accepts only an explicitly named Darcy factor and cannot detect mislabeled numbers. Factors are caller assumptions at the specified flow. Holding them constant for scaling tests does not establish physical flow-regime validity. Zero flow returns zero losses without estimating a limiting friction factor. Zero length is allowed, retaining minor losses.

Steady single-phase incompressible full circular pipe only. No viscosity/Reynolds/roughness/factor lookup, compressibility, elevation head, pressure rating, pump/network operating point, NPSH margin or suitability inference. No equipment/network access. Coefficient/regime/suitability verification flags remain false. Positive binary intermediates that overflow or collapse to zero reject explicitly; some mathematically finite cases exceed this evaluation range. No certified rounding or hostile-input sandbox.

Primary ledger reviewed2026-12-18UTC: EPA EPANET2.2 network model, Pipes/Minor Losses, https://usepa.github.io/EPANET2.2/3_network_model.html (full-pipe head loss and common-velocity K basis); AFT Impulse10 Pressure Drop in Pipes, https://docs.aft.com/impulse10/Pressure_Drop_in_Pipes.html (explicit Darcy factors and distinct Fanning convention; site update2026-11-13, page publication date unknown). Formula image retrieval and USACE PDF retrieval unavailable; no copied equations images/tables/prose/code. Original implementation MIT; upstream rights retained, no redistribution permission inferred. No credentials, API quota, measurements or live validation.

### Declared series path

Run `python pipe_head_loss.py series.json --series` or call `calculate_series(document)`. The original single-pipe API/CLI remains unchanged. Example series.json:

```json
{"flow_m3_s":0.015707963267948967,"gravity_m_s2":10,"segments":[{"id":"a","internal_diameter_m":0.1,"length_m":10,"darcy_friction_factor":0.02,"minor_loss_coefficient":3},{"id":"b","internal_diameter_m":0.2,"length_m":10,"darcy_friction_factor":0.02,"minor_loss_coefficient":3}]}
```

Expected velocities approximately2 and0.5m/s; total major0.4125m, minor0.6375m, dissipative loss1.05m. Exactly flow/gravity/segments at root; exactly id/diameter/length/Darcy factor/K in each segment. Require1..1000 segments with unique case-sensitive ASCII ids1..64 characters from letters/digits/dot/underscore/hyphen. Segment order retained; duplicate ids reject, identical geometry with different ids is allowed. Per-segment normalized inputs and full single-pipe results retained. Shared flow magnitude/gravity validated once; no per-segment override. Zero flow is valid. Loss totals use compensated sums of nonnegative components and reject aggregate overflow. Binary rounding can make total differ slightly from adding separately rounded major/minor totals.

Assume one steady incompressible series path, no branches, withdrawals, leakage or fluid changes. Each K uses its own segment velocity. Diameter-change fitting losses are NOT inferred: supply appropriate coefficients on their correct velocity basis, without double counting. Sum is dissipative loss only, not static lift, pressure drop or endpoint velocity-head difference. No topology validation, system solution, factor lookup or equipment access. Original single-pipe applicability/numerical limits remain. CLI errors retain fixed private exit2; success0. Tests are synthetic, no field validation.

Primary ledger reviewed2026-12-18UTC: https://usepa.github.io/EPANET2.2/3_network_model.html Pipes/Minor Losses for full-pipe loss and velocity basis; https://usepa.github.io/EPANET2.2/12_analysis_algorithms.html equations12.1,12.3,12.4 for link losses and mass/energy conservation. Common flow and additive path losses are a restricted inference from conservation with no intermediate demand, not implementation of EPA's network solver. Original code MIT; no upstream code/prose/tables/figures copied, upstream rights retained. No credentials, rate limits, measurement timestamps or live adapter.

### Cooling correlation propagation

`cooling_uncertainty.py --mode standard --flow-delta-t-correlation 0.5 --properties-independent ...` supports one declared flow/delta-T correlation with density/cp independent of all other inputs. Use the full runnable example and applicability/source ledger in [COOLING_UNCERTAINTY.md](COOLING_UNCERTAINTY.md#optional-flowdelta-t-correlation). Existing interval/independent modes remain. No coverage claim or field correlation validation.


### Inverse cooling-flow correlation

The standard mode in cooling_flow_uncertainty.py accepts an explicitly supplied heat/delta-T correlation. Density and heat capacity must be asserted independent of each other and of both correlated inputs. Use Python 3.11+; no installation dependencies.


~~~sh
python cooling_flow_uncertainty.py --mode standard --heat-kw 400 --density-kg-m3 1000 --cp-kj-kg-k 4 --delta-t-k 10 --u-heat-kw 40 --u-density-kg-m3 0 --u-cp-kj-kg-k 0 --u-delta-t-k 1 --heat-delta-t-correlation 0.5 --properties-independent --properties-note 'Synthetic constants'
~~~

This synthetic case produces nominal flow 36 m3/h and first-order combined standard uncertainty 3.6 m3/h. For V = 3600 H/(rho cp dT), let a = uH/H and b = uT/dT. The relative variance is (uRho/rho)^2 + (uCp/cp)^2 + a^2 + b^2 - 2 r a b. The cross term is negative because heat and delta-T have opposite sensitivity signs in this quotient. Evaluation uses the nonnegative factorization (a-r b)^2 + b^2(1-r)(1+r), with hypot for the property components; no negative-variance clamp.

Correlation must be finite in [-1,1]. The API requires properties_independent=True with heat_delta_t_correlation; the CLI requires --properties-independent. Combining this with --independent, interval mode, or an absent coefficient is rejected. Existing independent and interval modes retain their schema and semantics. Overflow, lost nonzero input ratios and uncancelled underflow are rejected. Perfect positive correlation can cancel equal computed heat/temperature ratios at first order when property uncertainties are zero; this does not establish zero physical uncertainty. Higher-order effects, arbitrary covariance matrices, coverage probabilities, instrument validity and equipment authorization remain outside scope. Inputs and correlation are declarations, not verified measurements.

Verification: seven synthetic regression methods cover signed/perfect/near-perfect correlation, property contribution, API immutability, invalid assertions and numerical range, legacy behavior and actual CLI success/error exits. Four separate 60-digit Decimal references agreed within 2.9e-16 m3/h for selected ordinary cases; this is not a global accuracy bound.

Source ledger: [NIST uncertainty combination guidance](https://physics.nist.gov/cuu/Uncertainty/combination.html) was read during implementation. [NIST TN 1297 Appendix A](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty) supplies the general covariance propagation law; its equation was retrieved from the official indexed result, while direct full-page retrieval was unavailable. The quotient signs and factorization above are original derivations. Source material was cited, not redistributed; upstream rights are retained. No third-party code or dependencies were added. No live measurements, data service credentials, network adapter or rate-limit contract is involved.
