## Optional expected-load power coverage

Added expected_load_ids to power_aggregate.py. Missing loads make full totals unavailable while preserving labelled included subtotals; zero supplied observations remain unknown. Omission retains legacy schema/output. Six tests cover64 independent signed-ledger cases, complete/missing/empty/zero distinctions, invalid universes and actual CLI0/2. Local579 product/17 harness and hosted CI pass. Reporting policy is original, not verified physical completeness. No new dependencies or equipment/network operations.

## Independent power-triangle acceptance

Added three regression methods covering 64 signed cases with a 100-digit Decimal reference, zero/unity/near-unity and numerical-range boundaries, immutable inputs and actual CLI success/private rejection. Run python3 -m unittest discover -s tests -p test_power_triangle_audit.py. All 573 product and 17 harness tests pass locally; hosted CI passed all 573 product tests and the CLI smoke. A temporary sign-bypass mutant was rejected. No production calculation defect demonstrated or API, dependency, license, workflow or equipment behavior change. Synthetic arithmetic acceptance is not physical validation. Existing technical sources retain their original provenance.

## Curtailment CLI input-error privacy

- Replaced raw known-input diagnostics with a fixed message; API validation and simulation unchanged.
- Added three methods covering504 elapsed-off state scenarios, priority permutation, energy and actual CLI0/1/2 privacy/immutability. One privacy method failed before correction;570 product/17 harness passed afterward.
- Temporary bypassed-delay mutant rejected; no new dependency/license/workflow or external-source claim.

## Independent water-balance acceptance

- Added three methods covering648 per-litre reference cases, outage/recovery, interval-boundary continuation and actual CLI0/2 with immutable inputs.
- Existing simulator unchanged; ignored-outage mutant rejected with217 fixture failures.
- All567 product/17 harness passed locally; no dependencies, license/workflow or new external-source claims.

## Independent mixing acceptance

- Added three methods covering128 independent energy-ledger fixtures, zero flow, order/scaling invariants and actual CLI0/2 with immutable inputs.
- Existing calculator unchanged; omitted-specific-heat mutant rejected with112 fixture failures.
- All564 product/17 harness tests passed locally; no dependency/license/workflow or new external-source claims.

## Independent exchanger acceptance

- Added three methods:24 high-precision terminal fixtures, LMTD limits/translation, UA scaling and actual CLI0/2 with immutable input.
- Existing implementation unchanged; wrong terminal-pairing mutant rejected by new suite.
- All561 product/17 harness passed locally; no dependency, license, workflow or external-source changes.

## Independent cooling balance acceptance

- Added four regression methods covering 144 exact-fixture heat/flow cases, property sensitivity, numerical-range rejection and actual CLI 0/2.
- Existing cooling implementation passed unchanged; temporary wrong unit-conversion divisor rejected.
- All 558 product and 17 harness tests passed locally; no dependency, workflow, license or external-source claim changes.

## Pump-power CLI input-error privacy

- Replaced raw known-input CLI diagnostics with a fixed message; API validation and power calculation unchanged.
- Added three methods covering128 stage/loss balances, efficiency endpoints, unknown zero-duty electrical power and actual CLI0/2 privacy/immutability. One privacy method failed before correction;554 product/17 harness passed afterward.
- Temporary multiplied-efficiency mutant rejected; no accounting defect, new dependency or new external claim.

## AC CLI input-error privacy

- Replaced raw known-input CLI diagnostics with a fixed message; API validation and calculations unchanged.
- Added three methods covering48 phase/voltage/PF/current cases, inverse capacity, voltage-reference rejection and actual CLI0/2 privacy/immutability. One privacy method failed before correction;551 product/17 harness passed afterward.
- Temporary omitted-three-phase-factor mutant rejected; no calculation defect, new dependency or new source claim.

## Battery CLI rejection privacy

- Replaced raw known-input CLI errors with a fixed diagnostic; API errors and accepted calculations remain unchanged.
- Added three methods covering192 analytical cases, split-horizon conservation and actual CLI0/2 privacy/immutability. One privacy method failed before correction; all548 product/17 harness passed afterward.
- Temporary omitted-parasitic power-limit mutant rejected; no accounting defect demonstrated or new dependencies/source claims.

## Independent generator accounting acceptance

- Added four regression methods covering192 fuel/power cases, conservation across split horizons, scaling and actual CLI0/2 privacy/immutability.
- Rejected two isolated temporary mutants; existing generator implementation passed unchanged.
- Local545 product and17 harness tests passed. No new dependencies, upstream claims or equipment access.

## Waste-heat CLI rejection privacy

- Replaced raw known-input CLI errors with a fixed diagnostic; API errors and accepted calculations unchanged.
- Added three methods covering216 analytical cases, temporal mismatch, electrical parasitics and actual CLI0/2 privacy/immutability. One privacy method failed before the correction; local541 product/17 harness passed afterward.
- No accounting defect demonstrated, dependencies changed or new upstream claim made.

## Independent punch-list closure acceptance

- Added four regression methods covering 1,152 acceptance combinations, transitive retests, chronology, open items, and CLI privacy and immutability.
- Verified rejection of two temporary mutants bypassing revision checks or prerequisite readiness. Existing implementation passed; production behavior is unchanged.
- Local verification: 538 product tests and 17 harness tests passed. No new dependencies or protocol/source claims.

## Optional maintenance due-soon window

- Add caller-defined due_soon_days with inclusive future-day classification, preserving due, overdue and unknown states.
- Preserve legacy output on omission; reject malformed windows and retain calendar overflow checks.
- Six analytical/calendar/actual CLI methods; 534 product and 17 harness tests pass locally. MIT, dependencies and runtime pins unchanged.

## Modbus CLI rejection privacy and independent audit

- Replace raw exception diagnostics in map/batch/response CLIs with fixed known-input errors; preserve API details, exit2/no JSON and accepted results.
- Add four independent boundary/coverage/actual CLI privacy methods;528 product and17 harness tests pass locally. No register or extraction calculation defect demonstrated.
- Existing MIT stdlib, dependencies, workflow pins and equipment scope unchanged.

## Fleet efficiency rollup

- Add calculate_fleet and optional --fleet mode with paired ratio-of-sums, explicit coverage and same-interval/disjoint-power assertions.
- Retain partial/unavailable/zero states and single-snapshot compatibility; no device or authenticity claims.
- Six analytical/validation/actual CLI methods;524 product and17 harness tests pass locally. MIT stdlib and runtime pins unchanged.

## Solar/BESS energy summary

- Add optional summarize(plan) and --summary CLI with validated accumulated Wh, exact integer duration and separate storage endpoints.
- Preserve default output; document aggregation of rounded interval floats, unverified physical assumptions and no device access.
- Six analytical/actual CLI methods;518 product and17 harness tests pass locally. Existing MIT/dependencies/workflow pins unchanged.

## Solar/BESS UTC interval continuity

- Add optional all-or-none whole-second UTC start timestamps with strict syntax/calendar limits and duration-based continuity rejection.
- Timestamped output adds start/exclusive-end values; omitted timestamps preserve existing output and arithmetic.
- Six synthetic/API/actual CLI methods bring local acceptance to512 product and17 harness tests. No measured-data freshness, leap-second adjustment or equipment access claim; dependencies/license/workflow pins unchanged.

## Evidence history CLI privacy and transitive audit

- Use a fixed known-input failure diagnostic instead of exposing caller paths or field names; retain CLI0/1/2, detailed API errors and readiness semantics.
- Add four transitive revision/acceptance and actual CLI privacy methods. No evidence-state or chronology defect demonstrated; no dependencies/workflows/equipment access changed.

## Solar CLI rejection privacy and balance audit

- Replace caller-controlled path/field exception details with a fixed diagnostic for known CLI input failures; preserve exit2, no JSON, API details and simulation behavior.
- Add four independent energy/reserve/bounds and actual CLI privacy methods. No accounting defect demonstrated; no model, dependency or workflow change.

## Mining financing payoff residual correction

- Settle principal explicitly when the computed debt payment equals the full payoff amount, preventing false post-maturity debt and budget failures.
- Add four independent loan-ledger/API/CLI regressions; preserve partial debt, funding checks, payment amounts and model assumptions. No epsilon forgiveness or settlement-accounting claim.

## Independent sampled profile acceptance

- Add a rational prefix-integral oracle over 4,374 synthetic profiles, boundary/elapsed-time checks and a real CLI fixture.
- Verify that temporary late-depletion and shifted-start mutations reject. No runtime defect demonstrated or production calculation changed.

## Thermal buffer independent acceptance audit

- Add four independent energy/runtime, equivalent-mass, extreme-range and actual CLI acceptance checks.
- No calculation defect demonstrated; runtime implementation and external dependencies remain unchanged.

## Forward cooling cancellation correction

- Preserve nonzero forward standard-uncertainty residuals at perfect flow/delta-T anticorrelation using exact ratios of validated binary inputs.
- Add four independent derivative/API/CLI regression methods and correct one decimal-intended exact-zero fixture.
- Preserve genuine cancellation, property terms, explicit range failures and existing schemas. Original MIT; no external dependencies or equipment operations.

## Inverse-flow correlated cancellation

- Correct false zero standard uncertainty at correlation+1 when unequal heat/delta-T relative uncertainties round to the same float. Subtract exact ratios of validated binary inputs before rounding the residual.
- Add four independent analytical/Decimal/actual CLI methods; preserve true cancellation, property contributions and explicit numerical range failures. No new external dependency or coverage/physical-validation claim.

## Maintenance runtime diagnostics

- Replace raw maintenance CLI runtime exception text with one fixed diagnostic, preserving exit2/no JSON and existing API/report/status policies.
- Add four synthetic/actual CLI audit methods covering rework duration conservation, horizons, missing evidence/date combinations and private immutable runtime rejection. No history/status policy defect demonstrated by these bounded cases.

## 0.65.0

- Add offline SNMP point inventory with canonical numeric OIDs, device-scoped duplicate checks, explicit unit labels and numeric ordering.
- Six methods cover strict bounds/schema, copied output, immutable inputs and real CLI0/2. No device/network/MIB/unit correctness claims.

## 0.64.0

- Add original offline canonical numeric SNMP OID validator with explicit SMIv2 arc bounds, root-dependent second arc checks and fixed runtime rejection text.
- Six synthetic/actual CLI test methods cover numeric and text boundaries, strict input types, 1000 seeded round trips and exits0/2. No MIB assignment, BER, network or device compatibility claim.

## 0.63.0

- Add original offline BACnet point-inventory schema validation, device-scoped duplicate detection, explicit unit labels and deterministic packed identifiers using existing bacnet_oid.
- Add six synthetic/actual CLI methods covering boundaries, strict JSON/types/labels, scoped uniqueness and immutable inputs; no network/semantic/unit correctness claim.

## 0.62.0

- Add offline BACnet object-identifier numeric encode/decode CLI with strict types/ranges and four contents octets.
- Add six behavioral test methods covering published example, boundaries, single-bit positions, 1000 seeded round trips and CLI exits0/2. No network or semantic device validation.

## 0.61.0

- Add optional explicit expected-node universes to offline hourly-price coverage.
- Report entirely absent nodes and header-only gaps without fabricated prices; reject undeclared rows and invalid universes.
- Add six regression methods with actual CLI success/rejection checks. Defaults and dependencies remain unchanged.

# Changelog

## 0.60.0

- Add optional inclusive UTC price windows and per-observed-node missing-hour counts with strict paired endpoints, bounded size and outside-window rejection.
- Preserve default output; five new regression methods cover boundaries, gaps, order, leap-year cap and actual CLI0/2. No full market coverage or timestamp-authenticity claim.

## 0.59.0

- Add original offline UTC hourly-price CSV validator with exact fixed-point USD/MWh, strict schema and scoped duplicate checks, bounded input and summary-only output.
- Six synthetic methods cover negative/zero prices, order, grammar, malformed input and actual CLI0/2. MISO format, live access and redistribution permission remain unverified; no upstream datasets bundled.

## 0.58.0

- Add optional positive-integer maximum elapsed microseconds policy to offline fleet comparison, preserving default behavior and output schema.
- Four new regression methods cover equality/excess, exact UTC arithmetic, strict bounds, source immutability and actual CLI0/2. No verified freshness or equipment integration claim.

## 0.57.0

- Add opt-in hardware-error deltas to offline fleet comparison with distinct missing/decrease states, strict integers and unchanged default output.
- Preserve declared identity/epoch/time and share-counter gates; six new regression methods cover boundaries, discontinuities and actual CLI0/2.

## 0.56.0

- Add optional offline per-device Accepted, Rejected and Hardware Errors counts with strict integer bounds, explicit missing/reset unknowns and unchanged default schema.
- Add five synthetic regression methods including actual CLI success/rejection, scoped identities and input immutability. No device/network access or interval-rate inference.

## 0.55.0

- Add declared heat/delta-T correlation to inverse-flow standard uncertainty with explicit independent property assertions and quotient sensitivity signs.
- Preserve existing independent/interval behavior; add seven synthetic regression methods and actual CLI checks covering cancellation, conflicts and numerical range.


## 0.54.0

- Add explicit optional flow/delta-T correlation to standard cooling uncertainty with independent-property assertion, strict coefficient bounds and nonnegative factorized propagation.
- Retain prior interval/independent modes; add seven analytical/semantics/range/actual CLI regression methods. No coverage or measurement-validation claim.

## 0.53.0

- Extend pipe head loss with explicit series-segment API/CLI mode, per-segment velocities and coefficients, strict identifiers/count bounds and compensated loss totals.
- Add seven analytical/validation/overflow/actual CLI regression methods; existing single-pipe behavior retained.

## 0.52.0

- Add offline explicit-Darcy circular pipe head-loss calculator with SI inputs, separate major/minor losses, strict validation and private CLI errors.
- Add six analytical/scaling/zero/range/actual CLI regression methods; no factor lookup, network or equipment access.

## 0.51.0

Add original offline static-reservoir NPSH-available head calculator with absolute-pressure SI schema, signed elevation/results and explicit liquid/gravity/loss assumptions. Six analytical/signed/validation/range/actual CLI methods bring toolkit to392 tests;17 harness pass. No fluid lookup, NPSH-required/margin/suitability inference or equipment access. Existing APIs, MIT stdlib/dependencies/workflows/pins unchanged.

## 0.50.0

Add original offline mechanical shaft-power/rpm to torque calculator with SI units, strict finite input schema and fixed private-error JSON CLI. Six analytical/scaling/zero/range/actual CLI methods bring toolkit to386 tests;17 harness tests pass. Keep electrical input, starting torque, efficiency and motor/drive suitability explicitly unverified. Existing APIs, MIT stdlib/dependencies/workflows/pins unchanged; no equipment writes.

## 0.49.0

Add original offline line-to-line RMS voltage maximum-deviation calculator, strict finite-positive schema, explicit volts/percent audit values and private-error JSON CLI. Six analytical/actual CLI methods bring toolkit to380 tests;17 harness pass. Normalize before summation to avoid balanced-input overflow; reject unsupported finite-resolution cases. No negative-sequence calculation, motor derating, threshold or equipment-setting recommendation. Existing APIs, MIT stdlib/dependencies/workflows/pins unchanged.

## 0.48.0

Add optional strict per-interval pump_available to offline water balance. Unavailable intervals serve zero while inflow/spill/storage/unmet accounting continues; omitted input preserves legacy output exactly. Explicit flags are echoed and pump_limit_l reports effective capacity. Six analytical/actual CLI methods bring toolkit to374 tests, plus17 harness checks. No physical flow/control or reliability claims, new dependencies, license or runtime-pin changes.

## 0.47.1

Replace water_balance CLI raw exception details with fixed private rejection text. Six actual CLI regression methods cover malformed/unreadable/duplicate/oversized inputs, exact byte boundary and unchanged valid output;368 product/17 harness tests pass. Simulation, schema, API diagnostics, input immutability, MIT license, dependencies and runtime pins unchanged. No equipment writes or new source-data freshness.

## 0.47.0

Add optional cash-paid upfront_fee_usd to equipment-financed BTC comparison. Initial owner capital includes the fee equally on both paths; debt principal, interest and installment schedules remain unchanged. Six analytical/actual CLI methods bring toolkit to362 tests;17 harness tests pass. Omitted-fee and unfinanced behavior preserved. Explicit audit fields, finite-resolution checks and primary-source assumptions documented. No APR, capitalized fees, live quotes or transactions; MIT stdlib and runtime pins unchanged.

## 0.46.1

Harden mining_compare CLI with a4MiB UTF-8 read bound, duplicate-object-key rejection and fixed private input/file errors. Six actual CLI regression methods bring toolkit to356 tests;17 harness tests pass. Valid financed/unfinanced output is byte-identical to API serialization; financial calculation unchanged. Original MIT helper reuse; no dependencies/workflows/permissions added. Bounds do not establish hostile-input resource isolation.

## 0.46.0

Extend mining_compare with optional fixed-rate end-period equipment financing, matched owner down-payment/period budgets, explicit debt service and terminal debt-adjusted equity. Eight analytical/synthetic/actual CLI methods bring toolkit to350 tests;17 harness tests pass. Existing unfinanced example output matches the prior implementation exactly. No loan fees, tax, lending suitability, market forecast or transaction claims. Original MIT/stdlib; no dependencies/workflows added.

## 0.45.0

Add offline fixed-step thermal-buffer duty-profile evaluator, with cumulative requests, covered/uncovered energy, retained deficits and explicit first-depletion interval bounds. Six analytical/synthetic/actual CLI methods bring toolkit to342 tests;17 harness tests pass. Zero-duty/boundary/empty-storage and finite-resolution cases are explicit. No recharge, heat-loss, discharge-power validation or equipment access. MIT/stdlib, no dependency or workflow changes.

## 0.44.0

Add offline constant-property sensible thermal-buffer energy/runtime model with explicit volume, density, heat capacity, temperature window, usable fraction and thermal duty. Six analytical/synthetic/actual CLI methods bring toolkit to336 tests;17 harness tests pass. Strict schema, numerical limits and private errors; no heat-loss, phase-change, discharge-rate or equipment validation. Original MIT/stdlib, no dependency/workflow changes.

## 0.43.0

Add offline common-reference sinusoidal import-load aggregation with signed reactive totals, combined apparent magnitude and separate scalar-sum diagnostic. Six analytical/synthetic/actual CLI methods;330 toolkit and17 harness tests pass. Explicit assumptions, strict schemas and finite-result checks; no device, measurement or equipment-capacity verification. Original MIT/stdlib; existing APIs, dependencies and workflows unchanged.

## 0.42.0

Add offline sinusoidal load power triangle with explicit displacement PF, leading/lagging convention, zero-load unknown angle and stable near-unity Q. Six analytical/synthetic/actual CLI methods;324 toolkit/17 harness tests pass. No harmonic/measurement/protection/capacity or equipment access claim. Original MIT/std lib; existing APIs/dependencies/workflows unchanged.

## 0.41.0

Add offline independent hot/cold sensible duties, signed residual and explicit inclusive absolute tolerance with zero-flow/zero-temperature-change states. Six analytical/synthetic/actual CLI methods;318 toolkit and17 harness tests pass. No field/uncertainty verification, phase change, UA inference or equipment access. Original MIT/std lib; existing APIs/dependencies/workflows unchanged.

## 0.40.0

- Add offline ideal parallel/counterflow terminal-temperature LMTD and required UA calculation with explicit Celsius/kW units, positive local approaches and equal/near-equal limiting behavior.
- Seven analytical/synthetic/actual CLI methods;312 toolkit and17 harness tests pass. No flow/enthalpy balance, correction-factor, physical sizing, measurement verification or equipment access claim. Original MIT/std lib; existing APIs/dependencies/actions unchanged.

## 0.39.0

- Add offline single-snapshot mining J/TH calculation with explicit AC boundary and matched-interval assertion. Missing/unmatched/zero readings remain distinct unavailable states.
- Six new analytical/actual CLI methods;305 toolkit and17 harness tests pass. No polling, aggregation, physical verification or savings claim.

## 0.38.0

- Add offline single Modbus TCP03/04 response ADU inspection with strict MBAP protocol/length and declared transaction/unit checks. Reuse existing PDU validation; no network or authenticated association.
- Six new synthetic/actual CLI methods;299 toolkit and17 harness tests pass.

## 0.37.0

- Add optional explicit as_of UTC work-order state duration bookkeeping, accumulating rework and closed residency without labor/SLA claims. Legacy output preserved on omission.
- Six new analytical/actual CLI methods;293 product and17 harness tests pass.

## 0.36.0

Original offline service work-order history validator: five explicit states, strictly increasing whole-second UTC events, bounded histories and closure-specific evidence reference. Rework allowed before terminal closure; no repair/authorship verification, dispatch, messages or equipment access. Six synthetic/actual CLI methods bring the toolkit to287 product tests.

## 0.35.0

Add offline generator fuel-limited critical-load runtime with explicit usable fuel, load-specific constant consumption, AC power limit and parasitics. Separate power infeasibility from fuel exhaustion, retain fuel on refusal, report target/served/unserved durations. Six analytical/synthetic/actual CLI methods;281 product tests. No inferred fuel curve, dispatch, transfer or equipment authorization. Original MIT, unchanged dependencies/APIs.

## 0.34.0

Add offline Modbus03/04 response PDU inspection with explicit request function/quantity, exact byte-count/length checks and numeric exception preservation. Six synthetic/actual CLI methods;275 product/17 harness tests. No ADU/CRC/network/device or request-authenticity claims. Existing dependencies/licenses/APIs unchanged.

## 0.33.0

Add offline whole-unit spare-parts planning with retained reservation shortfalls, signed inventory position and deterministic pack-multiple reorder suggestions. Six analytical/actual CLI methods;269 product tests. No purchasing, forecasting or delivery guarantee.

## 0.32.0

Add offline two-stream sensible mixing with explicit mass flows, constant heat capacities and Celsius temperatures. Seven analytical/actual CLI methods;263 product tests. No fluid compatibility, phase/property validation or equipment controls.

## 0.31.0

Add offline motor synchronous-speed and signed-slip calculator with explicit supply Hz, even pole count and signed rotor rpm. Six analytical/actual CLI methods;256 product tests. No drive-setting, efficiency or equipment-suitability validation.

## 0.30.0

Add offline deficiency closure bookkeeping linked to current retest revisions and evidence references. Preserve open items and rejected claims, including stale revisions and unresolved prerequisites. Eight synthetic/actual CLI methods;250 product tests. No authenticated closure or equipment authorization.

## 0.29.0

Add offline cgminer POOLS normalization with response-local indices, reported status and optional share counters. Explicit missing values and output allowlist omit connection/worker fields. Six synthetic/actual CLI methods;242 product tests. No polling or identity/freshness/health claim.

## 0.28.0

Add offline inverse-flow cooling uncertainty helper with positive-box interval endpoints, explicit independent first-order standard propagation and seven analytical/actual CLI methods. Existing forward APIs unchanged;236 product tests pass. No physical-validation or coverage-probability claim.

## 0.27.0

- Add offline tank/irrigation volume balance with explicit fill-spill-withdraw ordering, pump limits and unmet demand. Eight new analytical/generated/CLI methods,229 product tests; no actuation or physical-delivery guarantee.

## 0.26.0

- Add offline pump hydraulic/shaft/electrical power and stage-loss estimates with explicit SI inputs/efficiencies. Zero hydraulic duty leaves input power unestimated. Eight new analytical/CLI methods,221 product tests; no operating-point or savings claims.

## 0.25.0

- Add offline commissioning evidence-reference coverage, explicit missing/conflicting bindings and ambiguity rejection. Eight new synthetic/CLI methods,213 product tests; declared coverage does not validate file bytes or evidence acceptance.

## 0.24.0

- Add offline maintenance due-date bookkeeping with explicit UTC calendar days, missing-evidence unknown states and strict validation. Seven new synthetic/CLI methods,205 product tests; no interval recommendations or dispatch.

## 0.23.0

- Add offline Modbus batch word validation and point extraction with exact declared identity/count checks and existing decoder reuse. Seven new synthetic/CLI methods,198 product tests; no wire framing or device access.

## 0.22.0

Offline Modbus read-batch planning over the validated point map with explicit span/gap policies, separate device/table groups, whole-point preservation, offsets and undeclared-gap counts. Seven synthetic/actual CLI methods;191 product tests. No device access, gap readability, routing, response or operational safety validation.

## 0.21.0

Optional per-interval DC reserve_wh for solar/BESS balance, constraining all battery discharge with explicit end-of-interval reserve shortfalls. Legacy omitted-reserve behavior/output unchanged; no forecast, reserve sizing, critical continuity or equipment-control claim. Six new analytical/actual CLI methods;184 product tests.

## 0.20.0

Offline evidence-file SHA-256 manifest comparison with strict bounded relative paths, descriptor-relative no-follow reads, regular-file/byte-budget checks and deterministic match/missing/mismatch states. Eight synthetic/actual CLI methods;178 product tests. Requires supported POSIX and trusted stable local files. Digest equality does not authenticate evidence or authorize equipment.

## 0.19.0

Offline AC-bus solar/BESS interval balance with explicit usable DC capacity, separate one-way efficiencies and AC charge/discharge limits. Critical demand precedes divisible mining demand, with explicit shortfalls, curtailment and conversion losses. Exact internal rational conservation; rounded JSON. Six new analytical/CLI methods;170 product tests. No forecasts, whole-miner control or field continuity guarantee.

## 0.18.0

Offline declared relay-event CSV normalization with strict fields/UTC syntax, deterministic ordering, exact microsecond offsets, retained duplicate occurrences and input-byte digest. Eleven synthetic/actual CLI methods; 164 product tests. No vendor parser, equipment access, authenticated timing or protection-setting recommendations.

## 0.17.0

Offline battery-only fixed-load runtime with explicit usable DC energy, one-way conversion efficiency, inverter AC limit and critical/parasitic AC demand. Explicit inverter_limit, energy_exhausted and target_met states, no partial-power service or field guarantee. Eight analytical/CLI methods; 153 product tests.

## 0.16.0

Offline sinusoidal single/balanced three-phase AC current budget with explicit voltage reference, apparent power, caller-supplied usable current and signed headroom. No automatic derating, equipment sizing or code-compliance claim. Eight analytical/CLI methods; 145 product tests.

## 0.15.0

Offline interval waste-heat balance with explicit source/recovery fractions, coincident demand, unused/unmet heat and separately accounted parasitic electricity. No inter-interval storage, temperature validation or savings claim. Seven analytical/CLI methods; 137 product tests.

## 0.14.0

Offline two-snapshot comparison with declared identity/generation/counter epochs, exact microsecond timing and explicit reset/replacement/absence states. Deltas only for compatible nondecreasing declared counters. Seven synthetic/CLI methods; 130 toolkit tests. No polling or continuity authentication.

## 0.13.0

Offline cgminer DEVS fixture normalization with response-scoped ASC/PGA indices, reported status/enabled labels, explicit MHS conversion and unverified raw temperature. Unknown power remains unavailable; no health, aggregation or vendor claims. Six new synthetic/CLI methods; 123 toolkit tests.

## 0.12.0

Offline upstream cgminer SUMMARY normalization with explicit MHS-to-H/s conversion, elapsed seconds, accepted/rejected counts and unavailable power/temperature. Rejects ambiguous GHS dialects, malformed or truncated responses and numerical errors. Nine new synthetic/CLI tests; no live device access or compatibility claims.

## 0.11.0

Optional retest performed_at timestamps with strict UTC syntax, monotonic revision times and referenced-prerequisite chronology. Legacy histories retain readiness behavior with unknown chronology; additive chronology output remains unauthenticated. Seven new synthetic/CLI tests; no operational authorization.

## 0.10.0

Offline register-value decoding through the validated point map: signed/unsigned 16/32-bit integers, binary32, explicit word order and finite affine results. Eight new synthetic/CLI tests; no polling, device writes or sample authenticity claims.

## 0.9.0

Offline Modbus point-map layout validation with zero-based addresses, derived 16/32-bit spans, overlap rejection, explicit word order and finite affine/unit metadata. Eight synthetic/CLI tests; no device access, byte decoding or manufacturer-map verification.

## 0.8.0

Offline whole-load curtailment simulation with integer watts, explicit critical shortfalls, priority ordering, restart delay and start-margin hysteresis. Eight synthetic/CLI tests; no live dispatch or equipment writes.

## 0.7.0

Offline retest/evidence revision bookkeeping with latest-only evaluation, current prerequisite revision pins, explicit reported acceptance and superseded revision output. Nine new synthetic/CLI tests; original snapshot API unchanged. No evidence authentication or operational authorization.

## 0.6.0 - 2026-12-15

- Add positive-input sensible-heat uncertainty CLI/API with explicit interval and standard modes.
- Require absolute input uncertainties, documented properties and an independence assertion for first-order standard propagation.
- Nine analytical, semantics, invalid-input, numerical-range and real CLI tests; 68 product tests total.
- Document NIST primary sources and unsupported covariance, coverage and physical validation.

## 0.5.0 - 2026-12-14

- Add offline commissioning prerequisite/evidence JSON validator and CLI.
- Detect missing references, cycles and invalid input; preserve reported failures and propagate unresolved prerequisites.
- Twelve new behavioral, validation, graph-bound and real CLI checks; 59 combined tests.
- Document original status conventions, synthetic example, primary sources and no-authorization scope.

## 0.4.0 - 2026-12-12

- Add BTC mining versus buying JSON CLI/API with matched initial and recurring external budgets.
- Model running/idle power, fees, uptime, period price/hashprice assumptions and explicit net salvage.
- Reject unfunded operating costs; retain BTC rather than assume sales or reinvestment.
- Eleven new analytical, validation and real CLI tests; 47 combined tests.
- Document unimplemented financing, taxes and DOGE/merged mining in MINING_COMPARE.md.

## 0.3.0 - 2026-12-11

- Add explicit-property sensible cooling heat/flow CLI and API.
- Require density, heat capacity, delta-T and property documentation; no fluid defaults.
- Eleven new analytical, validation, numerical-range and real CLI tests; 36 combined tests.
- Record source unit cross-checks and applicability limits in COOLING.md.

## 0.2.0 - 2026-12-10

- Add bounded pump/system curve intersection solver and thirteen tests.
- Preserve static head during speed scaling and prohibit extrapolation; see PUMP_CURVES.md.

## 0.1.0 - 2026-12-09

- Fixed-impeller centrifugal-pump corresponding-point CLI and Python API.
- Explicit shaft/electrical power distinction, optional target efficiencies and unit labels.
- Finite-positive validation, range failure handling, source notes and operating limitations.
- Twelve offline tests, including real CLI execution.
