# Offline import-load power aggregation

Python 3.10+; standard library only. Run from this repository so the existing power_triangle.py and readiness.py modules are available. Original code and synthetic fixtures use the repository MIT license.

Save this synthetic example as loads.json:

```json
{
  "common_reference": true,
  "sinusoidal": true,
  "loads": [
    {"id": "lag", "real_kw": 80, "displacement_pf": 0.8, "reactive_direction": "lagging"},
    {"id": "lead", "real_kw": 80, "displacement_pf": 0.8, "reactive_direction": "leading"}
  ]
}
```

```sh
python power_aggregate.py loads.json
python -m unittest discover -s tests
```

Result: real_kw=160, reactive_kvar=0, apparent_kva=160, scalar_sum_kva=200, displacement_pf_model=1 and net_reactive_direction=unity. This is a calculation under asserted conditions, not a measured cancellation or capacity rating. The API is aggregate(document) in power_aggregate.py and does not mutate its input.

## Contract and calculation

Declare both common_reference and sinusoidal as literal JSON true. Common reference means compatible simultaneous load powers at one electrical boundary, with matching voltage/frequency and phase conventions. Single-phase loads must use the same phase reference; compatible balanced three-phase totals can use a shared balanced system reference. Do not use this scalar model to infer arbitrary phase imbalance, neutral current or wiring topology.

The root object must contain exactly common_reference, sinusoidal and loads. Supply 1 to 1000 loads, each with exactly id, real_kw, displacement_pf and reactive_direction. IDs are unique ASCII letters, digits, underscore or hyphen, 1 to 64 characters. Real power is a finite nonnegative number in kW, PF a finite number in (0,1], and direction exactly leading or lagging. Boolean numeric values are rejected. Export/negative real power and pure reactive/PF-zero loads are unsupported. A zero-real-power load contributes zero P, Q and S regardless of its positive declared PF.

Each load uses the existing power_triangle calculation: S=P/PF in kVA and Q with magnitude sqrt(S squared minus P squared) in kvar. Lagging Q is positive, leading Q negative; unity PF yields zero Q. Aggregate P and signed Q separately, then compute S=hypot(P,Q) and modeled displacement PF=P/S. All-zero aggregation has null PF and direction zero. Nonzero Q sets leading/lagging direction; exactly zero Q sets unity. There is no rounding threshold that treats a small nonzero Q as zero.

Rows are sorted by ID before math.fsum summation for deterministic permutation-independent output. scalar_sum_kva preserves the sum of individual S magnitudes as a separate diagnostic. It equals aggregate S only in appropriate same-angle cases. An installed-load scalar sum can serve a different estimation purpose and must not be silently replaced by a cancellation scenario.

The CLI reads only a local UTF-8 JSON file, up to 4 MiB. Duplicate keys, extra fields, malformed JSON, invalid assertions/numbers and nonfinite aggregate results fail with exit 2, fixed error text and no JSON output. Success exits 0. No files are written. Bounds are application limits, not a hostile-input sandbox. Finite floating calculations can round or underflow; fsum can reject intermediate overflow and scalar-sum overflow is rejected even if signed Q might cancel. Results are floating estimates, not certified interval arithmetic.

measurement_verified, assumptions_verified and equipment_access are always false. Assertions do not establish simultaneous acquisition, load availability, device sign conventions, true power factor with harmonics, transformer/PDU/circuit headroom, voltage drop, demand/diversity factors, protection coordination or engineering approval. No readings, network connections, control writes or field integration occur.

## Technical source ledger

Primary technical sources read 2026-12-18 UTC:

- Continental Control Systems, Electrical Measurement Math: https://ctlsys.com/support/electrical_measurement_math/ . Supports separate real/reactive addition and combined apparent magnitude. Source publication time unknown.
- Schneider Electric Electrical Installation Guide, Installed apparent power (kVA): https://www.electrical-installation.org/enwiki/Installed_apparent_power_(kVA) . Rendered revision oldid 29655, last edited 2026-08-05 08:50. Distinguishes arithmetic installed-load estimates from actual combined apparent power when PF differs. Such estimates do not validate a declared cancellation scenario.
- Schneider Electric PM5500 manual HRB1684301-18, Power factor: https://productinfo.se.com/pm5500/595e2aa946e0fb0001f715da/PM5500%20user%20manual/English/PM5500SeriesUserManualv02_0000044889.ditamap/$/C_Measurements_PowerFactor_0000034253 . Distinguishes fundamental displacement PF from true PF including harmonics. Source publication time unknown.

These sources provide formula/applicability context; the input schema, algorithm and tests are original. Upstream rights remain with their publishers. No source code, tables or source prose is redistributed. No API credentials, rate limits or upstream measurement/publication freshness are relevant to this local calculator; retrieval time is not a measurement timestamp. Vendor or site applicability remains unverified.
