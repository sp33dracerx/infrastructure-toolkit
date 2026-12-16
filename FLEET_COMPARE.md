# Offline fleet snapshot comparison

Python 3.10+, standard library only. Run `python3 fleet_compare.py history.json`
from the repository root. Exit 0 prints comparison JSON; exit 2 rejects invalid
input without partial JSON. No device/network reads, discovery or dispatch.

Synthetic history.json:

```json
{"before":{"observed_at":"2026-01-01T00:00:00Z","devices":[{"id":"miner_01","generation":"hardware_1","counter_epoch":"boot_1","accepted":10,"rejected":2}]},"after":{"observed_at":"2026-01-02T00:00:00.000001+00:00","devices":[{"id":"miner_01","generation":"hardware_1","counter_epoch":"boot_1","accepted":25,"rejected":3}]}}
```

This yields 86400000001 elapsed microseconds, 15 accepted and 1 rejected delta.
These are declared counts, not difficulty-weighted work, hash rate or revenue.

Schema is exact: before/after each contain observed_at and devices. Each device
has id, generation, counter_epoch, accepted and rejected only. The first three
are caller-declared identifiers using 1..64 ASCII letters/digits/underscore/hyphen.
Counters are nonnegative JSON integers through 2^63-1; booleans are rejected.
Each snapshot permits 0..4096 devices with unique ids. Identity must be supplied
from an independently established mapping; cgminer ASC/PGA indices are not stable
hardware identity. Existing API normalizers are not automatically joined here.

observed_at requires UTC YYYY-MM-DDTHH:MM:SS[.ffffff]Z or +00:00, at most six
fractional digits. After must be strictly later by parsed instant. The interval
uses integer days/seconds/microseconds, avoiding float rounding and day truncation.
No leap-second support, future-date check, clock synchronization, collection-time
accuracy or sample simultaneity is verified. Timestamps are assertions.

Each union id appears once, sorted by id. State precedence is added, absent_after,
replaced (generation changed), declared_reset (counter_epoch changed),
counter_decreased (either counter fell), then compared. Only compared has deltas;
all other states have both deltas null. Zero delta is valid. Absence is not proof
of equipment failure/offline state. Replacement/reset classifications are declared
bookkeeping, not detected/authenticated physical events. Silent resets/wraps that
recover above prior counts are undetectable; unchanged epoch is an assumption of
continuity. Never repair a decreased counter by treating its new value as delta.

No fleet totals, per-second rates, automatic identity mapping, arbitrary histories,
merge-mining/revenue calculations or alerts. Caller must supply compatible counter
semantics across snapshots. Identity/timestamps/counter continuity remain explicitly
unverified. Input is not mutated. CLI caps UTF-8 JSON at 4 MiB and rejects duplicate
keys; this is not a hostile-input resource sandbox. Function callers provide an
already decoded object, so duplicate-key rejection belongs to the CLI.

Primary source: https://docs.python.org/3/library/datetime.html , reviewed
2026-12-16 UTC. Aware datetime parsing/comparison and timedelta integer components
inform the timing calculation; strict UTC syntax and state rules are original
project conventions. No vendor/API or upstream protocol claim is made. No source
prose/code or real captures copied. Original MIT implementation/synthetic fixtures;
no new dependencies, credentials, API terms or rate limits at runtime.

Seven new synthetic methods test exact intervals, deltas/discontinuities, additions,
absence, deterministic order, empty snapshots, bounds, invalid timestamps/schema,
immutability and actual CLI0/2. Published hashes/hosted CI are recorded separately
in the engineering checkpoint. No live integration or physical validation.
