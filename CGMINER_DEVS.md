# Offline cgminer DEVS fixtures

Python 3.10+, standard library only. From the repository root run
`python3 cgminer_devs.py response.json`. Exit 0 prints normalized JSON; exit 2
rejects input without partial JSON. No network access or equipment writes.

Synthetic response.json:

```json
{"id":1,"STATUS":[{"STATUS":"S","Code":9,"When":1800000000}],"DEVS":[{"ASC":0,"Status":"Alive","Enabled":"Y","MHS av":1.25,"Temperature":0}]}
```

Contract: one successful Code 9 status and complete integer id=1; 1..4096 DEVS
objects. Each has exactly one ASC/PGA index (0..2^31-1); kind/index must be unique
within this response. These indices are not stable hardware identities. Driver
Name/ID and unknown fields are not echoed. GPU and GHS dialects are rejected.
Output is sorted by kind/index, with no totals or SUMMARY joining/double-counting.

MHS av multiplies by 1000000 to average H/s, finite/nonnegative with finite result.
Status must be Alive, Sick, Dead, NoStart, Initialising or Unknown; Enabled must be
Y/N. Labels are reported assertions, not derived health, alarms or authorization.
Temperature may be absent/null or a finite number, including zero/negative.
It is retained as temperature_reported with temperature_unit=null and semantics
unverified: generic API construction does not establish universal sensor location,
units or availability/sentinel meanings across drivers. No Celsius conversion,
thermal limits or zero-as-missing rule is inferred. power_w is always null.
When is preserved as nonnegative bounded source request Unix seconds, not verified
measurement time or freshness. No authentication, device access or vendor support
claim. Floating rounding/underflow remains possible.

CLI accepts at most 4 MiB UTF-8 JSON and rejects duplicate keys, booleans as numbers,
nonfinite selected fields, malformed structures and overflow. Unselected extension
fields are ignored. Byte/device caps are not a hostile-input CPU/memory sandbox.
normalize() expects an already decoded object; duplicate-key checks belong to CLI.

Primary source ledger, reviewed 2026-12-16 UTC, upstream revision
b8491c66e7e22f23a9edf095dd1337ee581e88bd, API 3.7:
- https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/api.c : devstatus, ascstatus, pgastatus, status2str, Code9, index and field construction.
- https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/API-README : framing/status/When; see CGMINER_SUMMARY.md for shared conventions.
- https://github.com/ckolivas/cgminer/blob/b8491c66e7e22f23a9edf095dd1337ee581e88bd/COPYING : upstream GPLv3. Only API facts used; no upstream code, prose or captures redistributed. Original implementation and synthetic fixtures use the project MIT license. No dependencies added, credentials or runtime rate limits.

Six new test methods cover conversion, raw/missing temperature, scoped identities,
status labels, malformed/ambiguous fields, bounds, immutability and real CLI 0/2.
No live integration was tested. Full test/CI and public hashes are recorded in the
engineering checkpoint. Next: extend existing fleet_compare.py with optional hardware-error deltas and
missing-counter unknowns, retaining explicit identity/epoch/time gates.

## Optional reported counters

Run `python3 cgminer_devs.py --include-counters response.json`, or call
`normalize(document, include_counters=True)`. The keyword must be a literal bool.
The default output remains unchanged, including ignoring unselected extensions.
Opt-in adds a `counters` object to every device:

```json
{"accepted_shares":0,"rejected_shares":12,"hardware_errors":null,"reset_epoch":null}
```

Accepted maps to accepted_shares, Rejected to rejected_shares, and Hardware Errors
to hardware_errors. Each present value must be an exact nonboolean integer in
0..2^63-1. This is an application validation bound, not a claimed device counter
width. Missing fields produce null; present null, fractions, strings, negatives
and out-of-bound integers reject the whole selected response with CLI exit2.
Zero is a reported count and remains zero. Counts are retained per response-scoped
ASC/PGA identity; sorting and source immutability remain unchanged.

These are reported cumulative counts over an unknown counting epoch. reset_epoch
is always null. Restart/reset/rollover behavior and physical identities are not
verified. Hardware errors are a separate count, not a subset of rejected shares.
Difficulty Accepted/Rejected and rate fields are not substituted. No totals,
percentages, interval deltas, share difficulty, health or lifetime counts are
inferred. STATUS.When remains request time, not counter epoch or measurement time.
No network, credentials, runtime rate limits or live hardware integration.

Source ledger reviewed 2026-12-18 UTC: upstream master still resolves to
b8491c66e7e22f23a9edf095dd1337ee581e88bd. API-README blob
9cfcc8d78f8ebd2c3c519acb202d1c9fd8fcb0d4 describes DEVS/ASC/PGA.
api.c blob12e6f073586ad8a17323af06d73bfa23946ea3c3 constructs distinct integer
Accepted, Rejected and Hardware Errors fields in ASC/PGA status. References above
are immutable at that revision. COPYING blob94a9ed024d3859793618152ea559a168bbcbb5e2
remains GPLv3. No upstream code, prose, device captures or paid standards copied;
only field facts inform original MIT implementation and synthetic fixtures. No
dependency, workflow, shared-harness pin or license changes.

Five new regression methods fail before implementation and pass afterward; they
exercise default compatibility, zero/missing/bounds/types, device scoping, input
immutability and actual CLI0/2. Full toolkit424, workbook83 and inventory39
tests pass locally. Harness and hosted evidence are recorded separately in the engineering
checkpoint. No vendor compatibility or live integration is established.
