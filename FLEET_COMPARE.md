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

## Optional hardware-error comparison

Run `python3 fleet_compare.py --include-hardware-errors history.json`, or call
`compare(document, include_hardware_errors=True)`. The option requires a bool.
Default schemas/output stay unchanged and reject hardware_errors as an extra key.
Opt-in permits hardware_errors on each device: absent/null means unknown; present
values must be exact nonboolean integers in0..2^63-1. Accepted/rejected remain required.
For the synthetic example above, adding hardware_errors:2 before and5 after yields
hardware_errors_delta:3 and hardware_errors_state:compared. Without either count,
the hardware delta is null and its state unknown.

Existing state gates take precedence: added, absent_after, replaced, declared_reset
or share counter_decreased prevent hardware deltas. With those gates satisfied,
a missing/null hardware count gives unknown, a decrease gives counter_decreased,
and otherwise subtraction yields a nonnegative delta, including zero. A hardware
decrease does not erase independently comparable accepted/rejected deltas. No wrap
repair, automatic epoch/identity binding, percentage, rate or physical-event claim.
Silent resets that recover above prior counts remain undetectable.

This is an original local bookkeeping extension, not a protocol/API change.
Prior datetime primary reference above remains applicable; no new external claims
require source research. Prior cgminer field facts are in CGMINER_DEVS.md; this
input is caller-declared and is not automatically joined to that normalizer.
Original MIT implementation and synthetic fixtures; no dependencies/license changes.
No upstream captures, proprietary materials, credentials, runtime API limits or
equipment integration. Six regressions failed before and pass afterward; local
430 product and17 harness checks pass, including actual CLI0/2 and source immutability.
Published bytes and hosted/runtime evidence are recorded in engineering-status.json.

## Optional interval limit

Run `python3 fleet_compare.py --maximum-elapsed-microseconds 86400000001 history.json`
for the synthetic fixture above. Its exact interval equals that limit and passes;
86400000000 rejects with exit2 and no partial JSON. API keyword
maximum_elapsed_microseconds=None preserves the unbounded default; an explicit
limit must be an exact nonboolean int in1..2^63-1. CLI uses argparse integer
conversion; fractions and nonnumeric text reject. Zero/negative/overflow bounds
reject. Existing positive chronological order is still mandatory.

Limit applies to the parsed integer UTC observation difference across the whole
snapshot pair, including empty/discontinuous fleets and optional hardware mode.
Equality passes; only a greater interval rejects. Input and output schema stay
unchanged. The bound is caller policy, not an inferred sample age, collection
frequency, freshness, synchronized clock or verified measurement interval.
No current-time lookup, rates, equipment/network access or vendor claim.

Four synthetic methods failed before implementation and pass afterward, including
actual CLI0/2, one-microsecond/exact boundary, multi-day UTC arithmetic, invalid
bounds, default/hardware interaction and input immutability. Local434 product
and17 harness pass. Prior datetime reference remains applicable; this local
policy introduces no new external claim or source-data refresh. Original MIT,
standard library; no copied third-party implementation or dependency/license changes.
Hosted and deployed evidence are separate in the engineering checkpoint.
