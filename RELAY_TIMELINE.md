# Offline declared relay-event timeline

`relay_timeline.py` validates and sorts a local CSV using an original interchange schema. Python 3.10+, standard library only, covered by the project MIT license. Download this repository, then run from its root:

```sh
python3 relay_timeline.py events.csv
python3 -m unittest discover -s tests -v
```

Create `events.csv` with this synthetic example:

```csv
source,event,timestamp
relay_a,CONTACT_OPEN,2026-01-01T00:00:01.000002Z
relay_a,PICKUP,2026-01-01T00:00:01Z
relay_a,PICKUP,2026-01-01T00:00:01.000000+00:00
```

The result retains three records, reports one duplicate, and sorts PICKUP before CONTACT_OPEN with offsets 0, 0 and 2 microseconds. JSON goes to stdout. Valid input, including duplicates, exits 0. Invalid input or a read error exits 2 with stderr and no partial JSON. Input is read-only; no output files, network calls, device access or controls.

## Input contract

- UTF-8 without BOM; maximum 4 MiB and 1..10000 event records after the header. Empty records fail. The header must contain exactly `source,event,timestamp` in that order, without whitespace changes or extra columns.
- Comma-separated fields, double-quote quoting and doubled embedded quotes, using Python `csv.reader` with `strict=True`. LF and CRLF supported. This is a chosen dialect, not a claim to accept every CSV export or enforce every RFC rule. No dialect sniffing, trimming, locale conversion or spreadsheet formula evaluation.
- `source`: 1..64 ASCII letters, digits, underscore or hyphen; caller-declared, not a verified relay identity.
- `event`: 1..256 printable ASCII characters (codes 32..126), not only spaces. Commas/quotes require CSV quoting. Whitespace retained; controls, tabs and embedded newlines fail. Labels are opaque and case-sensitive; no electrical meaning inferred.
- `timestamp`: `YYYY-MM-DDTHH:MM:SS[.fraction]Z` or the same with `+00:00`. Optional fraction has 1..6 digits. Dates must exist in years 0001..9999. Local/naive times, nonzero/negative-zero offsets, leap seconds and sub-microsecond precision fail. No timezone or clock correction guessed.

Parser limits can reject a large malformed field before application validation. Byte/record limits do not provide a hostile-input CPU/RAM sandbox or guarantee nonblocking access to special files. Use a stable local regular file. Memory and JSON output can exceed input size.

## Ordering, duplicates and provenance

Records sort by parsed UTC instant, literal source, literal event, then one-based input record number. That number excludes the header and is a logical CSV record ordinal, not a physical line number. Equal-time sorting is only a reproducibility rule. It does not establish sequence within a clock tick, cause, trip timing, synchronization, clock accuracy or relay operation.

`timestamp` is normalized to six fractional digits and UTC. `input_timestamp` retains its parsed original spelling. `offset_microseconds` is an exact integer difference from the earliest declared timestamp, without floating-point epoch conversion. Source/event values are retained.

A duplicate has equal source, event and parsed instant, even if timestamp spellings differ. Every occurrence stays in `records`. `duplicate_of` is the earliest matching input record number, or null for the first. Repeated assertions might represent separate real events; the tool does not decide. `duplicate_count` counts occurrences beyond the first, not groups.

`input_sha256` identifies exact input bytes, including line endings and quoting. A hash is not a signature or proof of authenticity. Output explicitly reports unverified timestamps, source identity and causal order. No live integration, vendor event-format parser, COMTRADE, waveform analysis, protection-setting recommendation, fault diagnosis or commissioning approval.

## Sources, rights and verification

Primary documentation reviewed 2026-12-16:

- https://docs.python.org/3/library/csv.html : dialect/strict parsing, newline handling and logical records versus lines.
- https://docs.python.org/3/library/datetime.html#datetime.datetime.fromisoformat : date validation and aware datetime parsing. Broad ISO acceptance is narrowed by a lexical check; `Z` becomes `+00:00` before parsing for Python 3.10 compatibility.
- https://docs.python.org/3/license.html : Python license terms. These unversioned pages may change. No upstream code/prose, standards, vendor captures or datasets redistributed. Code/fixtures are original; no new packages, API credentials, rate limits or upstream runtime reads.

Eleven synthetic methods cover offsets, ties, duplicates, quoting, malformed/header/UTF-8 failures, dates/precision, limits, calendar extremes, input immutability and actual CLI 0/2. Offline software checks only; field clocks, identity, semantics and manufacturer compatibility remain unknown.
