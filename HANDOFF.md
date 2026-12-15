# Engineering handoff

## Current continuation, 2026-12-15

Cooling measurement uncertainty is complete. cooling_uncertainty.py, tests/test_cooling_uncertainty.py and COOLING_UNCERTAINTY.md publish a positive-input heat-only extension of cooling.py. Interval mode evaluates positive input-box corners; standard mode requires an explicit independence assertion and uses first-order relative RSS. No covariance, coverage probability, inverse-flow uncertainty, physical validation or operational approval is implemented. NIST primary sources, units, applicability, source review date and rights notes are in COOLING_UNCERTAINTY.md. No dependencies added; existing MIT license applies.

All 68 product tests and 13 harness tests passed locally. Actual interval and standard CLI execution matched analytical cases; missing independence was rejected. Published source/test/documentation Git blobs match checked local bytes. GitHub CI passed at test commit 6888f158e25d801814d581b48f25eea175c5d04c: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49599337189 . Later documentation runs have separate evidence. Current publication hashes, inspected revision and check state are in .agent/engineering-status.json; prior sections below are historical checkpoints.

Graph: recover instructions/current heads -> primary metrology guidance -> explicit mode/unit contract -> analytical tests and CLI -> privacy/license review -> public byte comparison and CI. Completed for this bounded calculator. A test initially expected finite arithmetic to overflow; the input was corrected to an actual capacity-product overflow. Do not classify representable large results as failures solely because they are large. Floating-point endpoint estimates are not certified interval arithmetic; standard uncertainty is not a tolerance bound.

Exact next bounded task: implement the original offline HTML certificate-link inventory in Scepscrap, using synthetic fixtures, URL resolution, explicit host/scheme rules, a runnable CLI and license. No live fetches or SCEP enrollment claims. This rotates coverage to an audited legacy gap. Toolkit candidates remain commissioning retest/evidence revision tracking and cooling temperature-difference covariance after clear contracts; financial and telemetry backlogs below remain candidates. Shared runtime remains pinned at e3355f187accbe4a8279dc26b7b28221a5ebe706; no workflow changes are needed for new toolkit tests. Do not touch other owners' domain files.

## Verified state, 2026-12-14

Published readiness.py, tests/test_readiness.py and READINESS.md. Offline prerequisite DAG/evidence bookkeeping with explicit reported pass/fail/unknown states and derived blocked state. Reported failure remains visible even with unresolved prerequisites; a pass requires evidence references and all declared prerequisites deriving pass. References are metadata only, never opened or authenticated. Missing prerequisites, cycles, duplicates and invalid schemas fail explicitly. Iterative graph traversal handles deep chains. This is neither certification nor permission for testing, energization or equipment operation.

All 59 offline tests passed, including twelve new tests and actual CLI exit/error checks. The saved patch reapplied cleanly to inspected base be19cfe3da11c1eac753fd43c06145422489bba6. Published source/test/documentation blob hashes matched checked local bytes exactly. GitHub CI passed at test commit 7719f6e4a19f88604d93602259a20a58d85c5dfb: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49324181308 . Later documentation commits have separate runs; consult verification_2026-12-14.json for the source ledger and verification scope. Existing 47 tests remain passing. No runtime dependency added; existing MIT license applies.

## Task graph and acceptance

Fresh head/instructions -> recover tested patch -> confirm status/schema contract -> full tests and CLI -> privacy/license review -> publication -> remote blobs and CI. Completed for bounded validator. Acceptance cases cover absent evidence, transitive blocking, retained failures, disconnected cycles, missing IDs, duplicates, bounds, a 1500-task chain, deterministic output and malformed CLI input. No live integration or physical commissioning validation performed.

## Research and limitations

GSA September 2020 Commissioning Guide printed pages 23-24 and WBDG commissioning-document guidance were read for project-specific prerequisite and documentation context. URLs, review date, rights notes and applicability are in READINESS.md; no paid standards, source tables or project records redistributed. The algorithm/schema are original conventions, not mandated commissioning standards. No universal level numbering is assumed.

Evidence presence establishes neither authenticity nor currency, chronology, review or acceptance. The snapshot has no retest history, timestamps, hashes, signatures or waivers. Declared graph completeness is an assumption; all declared tasks passing does not establish engineering completeness or approval.

## Access and coordination

Connector write remained HTTP 403 and CLI had no login. Authorized signed-in browser publishing recovered and succeeded; do not loop denied writes or alter account/commit identity. Prior blocked patch is superseded by this public capability.

Read-only coordination check: ERCOT MCP head 15167a5fdc49d9349953837f7b9842358a1c370e; queue head 0c354a1f0507be804a5888c595a96d29d70a3a1b. Leave ERCOT maintenance with its existing owner. No edits made there.

## Next task and prioritized backlog

1. Next bounded capability: cooling measurement uncertainty. Define explicit input uncertainty semantics and distinguish conservative interval bounds from independent standard-uncertainty propagation. Use primary metrology guidance, analytical acceptance cases and the existing explicit-property heat/flow tool; no hidden independence assumptions.
2. Commissioning retest/evidence revision tracking after a clear state-transition and evidence-validity contract.
3. Mining financing/timing or DOGE/merged-mining contracts; taxes, major replacements and several fees remain unimplemented.
4. Synthetic multi-vendor telemetry normalization after public API and licensing review.

Other candidates: solar/storage dispatch, critical-load curtailment, waste heat, irrigation simulation, capacity planning, backup runtime, industrial point maps, relay/recloser evidence timelines, OT evidence, service operations, reproducible remote stacks and mobile/off-grid planning. Candidates are not implementation claims.

## Lessons

- Missing evidence/dependencies must not become a pass; unresolved prerequisites must not hide reported failure.
- Recover and publish tested unfinished work before starting unrelated features.
- Local tests, published-byte checks and hosted CI are separate evidence gates.
