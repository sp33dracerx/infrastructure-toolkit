# Offline commissioning prerequisite validator

`readiness.py` checks a declared prerequisite graph and derives conservative bookkeeping statuses from reported results and evidence references. Python 3.10+ standard library only; covered by the repository MIT license. Run from the downloaded/cloned repository. No installation or credentials required.

This tool does not perform commissioning, inspect evidence contents, certify compliance or authorize testing, energization or equipment operation. A complete declared graph may still omit necessary requirements. An evidence reference is only a nonempty label, not proof of quality, currency, authenticity, review or acceptance.

## Input and runnable example

Save this entirely synthetic plan as `plan.json`:

```json
{
  "tasks": [
    {"id": "installation_record", "status": "pass", "requires": [], "evidence": ["synthetic-installation-record"]},
    {"id": "controls_record", "status": "unknown", "requires": ["installation_record"], "evidence": []},
    {"id": "integrated_record", "status": "pass", "requires": ["controls_record"], "evidence": ["synthetic-integrated-record"]}
  ]
}
```

```sh
python3 readiness.py plan.json
python3 -m unittest discover -s tests -v
```

The example exits 1 and prints JSON: installation_record passes, controls_record is unknown, integrated_record is blocked despite its reported pass. Counts are one pass, one unknown, one blocked, zero fail. Output preserves `reported_status` separately from `effective_status`, includes immediate `blocked_by` IDs, evidence references and reason codes. Follow those IDs to trace transitive blockers. `all_declared_tasks_pass` is false; `equipment_authorization` is always `none` and `evidence_contents_verified` is always false.

Exactly one top-level field, `tasks`, is required. Each record has exactly `id`, `status`, `requires`, `evidence`. Status must be lowercase `pass`, `fail` or `unknown`. IDs use 1..64 ASCII letters, digits, underscores or hyphens. Requires is a list of other IDs. Evidence is a list of up to 100 unique strings, each 1..2048 characters, without leading/trailing whitespace or ASCII control characters. Blank references, duplicate IDs/edges/evidence, self dependencies, unknown fields and missing prerequisites are errors. The graph must be acyclic. No partial report is produced for invalid graphs.

Limits: 1..10000 tasks, at most 100000 prerequisite edges. CLI accepts UTF-8 JSON files up to 4 MiB and rejects duplicate JSON object keys. File and parse failures produce a concise stderr error with exit 2. Exit 0 means all declared tasks derive pass; exit 1 means valid input with incomplete or failed bookkeeping. Consumers must inspect JSON, rather than interpreting exit 0 as operational permission. The Python API is `readiness.evaluate(plan)` and raises `ValueError` for invalid input. Evaluation does not mutate input or open/fetch evidence references.

## Status contract

Apply rules in this order:

1. A reported fail remains fail even with unresolved prerequisites or absent evidence. Preserve known negative information.
2. Otherwise, any prerequisite whose effective status is not pass makes the task blocked.
3. Otherwise, reported pass plus at least one evidence reference derives pass.
4. Otherwise, derive unknown. Evidence alone never converts an unknown result to pass.

`prerequisites_satisfied` means only that all declared immediate prerequisites derive pass. Root tasks have no declared prerequisites, so this is true even when their own result is unknown or fail. Reasons separately identify missing evidence, reported unknown/fail and unresolved prerequisites. Task output uses a topological order, choosing the lexicographically smallest currently available ID; blockers/evidence are sorted. Output is independent of input record or dependency order. Traversal is iterative, supporting deep chains without recursive graph calls.

These rules are original project conventions, not a standards compliance engine. Project-specific authorities must define acceptance criteria, scope, reviewers, tests, retests and turnover requirements. No universal commissioning level numbering is assumed; any L1-L5 or other convention needs its own project definition. The current schema holds one reported snapshot, without history, timestamps, evidence hashes, signatures, waivers, exceptions or retest tracking. It cannot determine whether evidence was produced after prerequisites completed or remains current.

## Source ledger and applicability

Primary sources reviewed 2026-12-13:

- [GSA Building Commissioning Guide, September 2020, printed pages 23-24](https://www.gsa.gov/cdnstatic/GSA_Commissioning%20Guide_Sept_2020_Final_0.pdf): describes test procedures with project-specific prerequisites, acceptance criteria, observations and documentation responsibilities. This provides process context; it does not prescribe this JSON schema or status algorithm.
- [WBDG Commissioning Documents: Process, Contents, and Acceptance](https://legacy.wbdg.org/building-commissioning/commissioning-documents): discusses readiness checklists, test reports and issue/resolution records. Document review and acceptance follow project requirements. This tool tracks references only, not the professional review described there.

Public documents were read for context and linked; no source text, tables, paid standards, project templates or datasets are redistributed. Public access does not grant redistribution rights. Original implementation and synthetic fixtures; no third-party code or runtime dependencies added. No upstream API, rate limit, authentication, live integration or network access is involved. Input IDs/references may contain sensitive information: use neutral synthetic fixtures for public examples and keep private plans and evidence outside the repository.
