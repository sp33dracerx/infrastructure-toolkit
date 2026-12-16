# Offline retest and evidence revisions

readiness_history.py extends readiness.py without changing its snapshot schema. Python 3.10+ standard library; existing MIT license. Run from a clone or download with both modules present. No install, credentials, network access or API rate limits.

Save this synthetic input as history.json:

```json
{"tasks":[{"id":"record","requires":[],"attempts":[{"revision":1,"status":"fail","accepted":true,"evidence":["synthetic-first"],"prerequisite_revisions":{}},{"revision":2,"status":"pass","accepted":true,"evidence":["synthetic-retest"],"prerequisite_revisions":{}}]}]}
```

```sh
python3 readiness_history.py history.json
python3 -m unittest discover -s tests -v
```

The example exits 0, selects revision 2 and lists revision 1 as superseded. Exit 1 means valid incomplete/failed bookkeeping; exit 2 means invalid JSON/schema/graph or file failure. API: readiness_history.evaluate(plan), raising ValueError for invalid input. Input is not mutated; evidence references are never opened.

## Exact contract

The top level contains exactly tasks. Each task contains exactly id, requires and attempts. IDs, dependency DAG and evidence-string rules follow READINESS.md. Requires lists task IDs and is static across the supplied history. Each task has 1..100 ordered attempts with contiguous integer revision numbers starting at 1. Booleans are not revision integers. Every attempt requires revision, status, evidence, accepted and prerequisite_revisions, with optional performed_at governed below. Status is pass/fail/unknown; accepted is a boolean assertion supplied by the caller. prerequisite_revisions maps every immediate prerequisite ID to one existing positive revision of that task. No extra/missing references or future/nonexistent revision numbers are permitted. All historical result fields are validated, including superseded attempts.

Only the latest attempt is current. Never fall back to an older passing or accepted attempt. A current pass is usable only when accepted is true, evidence is present, prerequisite revision references match each prerequisite's latest revision, and those prerequisites themselves derive pass. A changed prerequisite therefore invalidates a downstream pass until a new current attempt references the current revisions. An unaccepted or stale current non-failure is reduced to unknown before snapshot graph evaluation. A reported fail remains fail even when unaccepted/stale or blocked by prerequisites. Full reported status is retained in the revisions output. Snapshot effective statuses/reasons may reflect the reduced result; inspect both outputs.

Output lists current_revision, superseded_revisions, reported_status, accepted and stale_prerequisite_revisions per task, plus existing snapshot output. References are ordinal revision metadata, not evidence hashes or authenticated document versions. Order defines revision succession; optional declared chronology is checked as described below. Changes to dependency topology, signatures, reviewer identity, waivers, append-only storage and tamper detection are unimplemented. A caller can rewrite the input; this is an offline snapshot evaluator, not an audit database. Bounds: 10000 tasks, 100 attempts/task, existing 100000-edge limit, 4 MiB CLI input and 100 evidence references/attempt. Large API inputs are caller-managed.

No certification, professional acceptance verification, evidence authentication, field test or equipment/energization authorization. acceptance_verified and evidence_contents_verified remain false; equipment_authorization is none. A historical failure may be superseded by a new reported pass, but the tool does not establish that physical deficiencies were repaired. Project-specific authorities must define acceptance and retention rules; no universal commissioning level numbering assumed.

## Source ledger and verification

Primary context reviewed 2026-12-15: https://legacy.wbdg.org/building-commissioning/commissioning-documents , documentation process and contents sections. It describes project-specific document review, acceptance and retention. The revision schema and conservative invalidation rules here are original software conventions, not prescribed standards. Linked source read only; no source text, tables, paid standards or project records redistributed. A GSA guide retrieval was unavailable this run and is not claimed as newly verified evidence. Prior snapshot source history remains in READINESS.md.

Nine new synthetic tests cover current pass, immutability, no fallback, stale-prerequisite invalidation and recovery, unaccepted results, retained failures, missing evidence, invalid histories/references, cycles, deterministic ordering and actual CLI exits 0/1/2. Combined 77 product tests passed locally. Public source/test blob verification and hosted CI are recorded in the engineering checkpoint. No new runtime dependency or licensing conflict. Keep private evidence and plans outside public repositories.

## Optional asserted chronology

Add performed_at to every attempt in the entire plan, or omit it everywhere. Legacy histories keep the same readiness interpretation and report chronology.status as unknown. Timestamped histories report asserted_consistent only when all chronology checks pass. chronology.timestamps_verified remains false in both modes. This is an additive output field; snapshot readiness.py is unchanged.

Accepted timestamp syntax is YYYY-MM-DDTHH:MM:SS with optional 1..6 fractional-second digits, followed by Z or +00:00. Dates/times must be valid Gregorian values. Non-UTC offsets, -00:00, naive dates, alternate separators, leap seconds, excess precision, null/numeric values and mixed timestamp presence are rejected. Within each task, timestamps must strictly increase with ordinal revision; equal instants expressed with different syntax are still equal and rejected. Every referenced prerequisite revision, including references in superseded attempts, must have a time no later than its dependent attempt. Equal times across dependencies are allowed; the metadata does not establish finer event ordering.

For a runnable timestamped example, add performed_at: 2026-01-01T00:00:00Z to revision 1 in the JSON above and performed_at: 2026-01-01T00:00:01Z to revision 2, using quoted JSON field names and values. Run the same CLI. It exits 0 and reports asserted_consistent. Deleting only one timestamp exits 2 with no partial JSON. Chronology is an additional input-consistency check; it does not override stale pins, evidence or accepted flags. Future dates are not checked against a wall clock, and no freshness claim is made. Timestamps describe the caller's asserted attempt time, not acceptance/review time.

Seven additional synthetic/CLI methods cover legacy unknown, equivalent UTC representations, microsecond boundaries, strict revision order, prerequisite timing in historical attempts, malformed/mixed input, deterministic immutable output and actual CLI success/error. The toolkit suite now has 108 product tests. All evidence and time assertions remain unauthenticated; no certification or equipment authorization follows from consistency.

Primary implementation reference reviewed 2026-12-16 UTC: [Python datetime documentation](https://docs.python.org/3/library/datetime.html#datetime.datetime.fromisoformat), aware/naive objects, fromisoformat and comparisons. Python accepts broader ISO forms; the narrower lexical contract above is an original policy enforced before parsing. No documentation publication date is inferred. Source linked for technical facts, not redistributed; original standard-library code under existing MIT with no new dependencies. No upstream operational data, credentials or rate limits apply.
