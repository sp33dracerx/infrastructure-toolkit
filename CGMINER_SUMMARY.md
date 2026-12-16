# Offline cgminer SUMMARY normalizer

Python 3.10+; no additional dependencies. Run from the repository root:

```sh
python3 cgminer_summary.py response.json
python3 -m unittest discover -s tests -v
```

Synthetic response.json, with no device identity or connection information:

```json
{"STATUS":[{"STATUS":"S","Code":11,"When":1800000000}],"SUMMARY":[{"Elapsed":3600,"MHS av":1250000.25,"Accepted":123,"Rejected":4}],"id":1}
```

The resulting average rate is 1250000250000 H/s, elapsed runtime 3600 seconds,
123 accepted shares and 4 rejected shares. Inputs are assertions, not verified
measurements. The program opens only the supplied local file and prints JSON.
Exit 0 means normalization succeeded; exit 2 means invalid input or file error,
with no partial JSON. No discovery, polling, sockets, credentials or controls.

## Contract and assumptions

- One direct upstream response, exactly one STATUS object and one SUMMARY object.
  Require integer id=1; upstream id=0 indicates truncation. Multi-command wrappers,
  legacy delimited text and null-terminated wire frames are unsupported.
- Require status S and integer Code 11 (SUMMARY success). This establishes only
  the response's declared command result, not miner health or authenticity.
- MHS av is decimal megahashes per second; multiply by 1000000 for
  hashrate_average_hps. This is the reported lifetime average, not MHS 5s or
  another rolling window. Require a finite nonnegative JSON number and finite
  converted result. Floating-point rounding and very small number underflow are
  possible; this is not arbitrary-precision revenue accounting.
- Elapsed is upstream's rounded elapsed-seconds count, accepted as an integer
  from 0 through 2^53-1. Accepted and Rejected are counts, each 0 through 2^63-1.
  No difficulty weighting, interval deltas, rejection percentage, latency,
  hashrate aggregation or economic calculation is inferred.
- When is the source-reported request time in Unix seconds, an integer from 0
  through 2^63-1. Output source_request_time_unix_seconds preserves that assertion;
  measurement_time remains null and freshness_verified is false. No clock,
  source age, transport authentication or receipt time is verified.
- power_w and temperature_c are always null. Even similarly named extension
  fields are ignored because their meanings/aggregation are outside this dialect.
  Other unrecognized fields are ignored and not echoed. Input is not mutated.
- GHS av in SUMMARY is rejected even alongside MHS av. The reviewed upstream
  source uses GHS av in the separate LCD report. That does not establish a vendor
  SUMMARY contract. A future adapter needs its own primary documentation and tests.
- CLI input is at most 4 MiB of UTF-8 JSON; duplicate keys, missing required fields,
  booleans as numbers, negative values, invalid shapes and numerical overflow are
  rejected. This byte cap is not a hostile-input CPU/memory sandbox. The Python
  function assumes an already decoded object; duplicate-key detection belongs to
  the CLI parser.

## Source ledger and rights

Reviewed 2026-12-16 UTC at upstream revision
b8491c66e7e22f23a9edf095dd1337ee581e88bd (API version 3.7):

- [API-README](https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/API-README): JSON framing, success codes, When semantics, truncation marker and SUMMARY versus LCD commands.
- [api.c](https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/api.c): summary field construction, elapsed formatting, signed 64-bit counters, Code 11, and separate LCD GHS conversion.
- [COPYING](https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/COPYING): upstream GNU GPL version 3 text. No upstream implementation code, prose, captures or fixtures are redistributed here. API field facts inform this original MIT implementation and synthetic fixtures; the upstream license is not replaced.

Only public source reads were used. No API credentials, device reads or rate-limited
service integration is required at runtime. Upstream revision inspection is not a
claim of current firmware support or hardware testing. No vendor compatibility or
live protocol integration was tested.

## Verification and next scope

Nine new synthetic test methods cover units/counts/missing metrics, zero/bounds,
immutability, response/truncation shape, command status, required fields, numerical
errors, GHS ambiguity and real CLI exit 0/2 including duplicate keys, invalid UTF-8
and oversized input. All 117 toolkit tests and the separate 17 harness tests are
required before publication; hosted CI and public byte verification are recorded
in the engineering checkpoint. No live evidence is implied by offline tests.

Next candidate: normalize a documented independent ASIC API fixture into the same
explicit-unit model after licensing/schema research. Do not equate absent metrics
with zero or extend GHS conventions from a different command.
