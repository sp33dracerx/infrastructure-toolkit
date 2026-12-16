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
engineering checkpoint. Next: define timestamped offline fleet-snapshot comparison
with explicit counter-reset/device-identity rules before computing interval deltas.
