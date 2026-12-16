# Engineering handoff

## Authoritative continuation, offline decoder, 2026-12-16 UTC

Published modbus_decode.py and tests/test_modbus_decode.py, with runnable documentation in MODBUS_MAP.md. Source/test blobs match tested bytes: 310b3a69ae4af9bc993765d2786ecb1f37fec70f and e4042e26e4422b2eee8c624abf89405cf7e92bae. All 101 toolkit tests and 17 shared harness tests passed locally. Eight new methods cover signed/unsigned known vectors, binary32, word order, affine results, bad/missing samples, nonfinite results, immutable deterministic output and real CLI exits 0/2. Documented CLI fixture independently returned raw 1.0 and scaled 8.0. Hosted CI passed at 7ccb2470302d2365cdf4f1c03680f2bd40946ed8, with 101 tests confirmed in logs: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49699036354 .

Graph: recover current heads/instructions/checkpoints -> official Python struct guidance -> complete-map/sample contract -> implement and test -> privacy/license review -> public byte comparison/CI -> deployed runtime inspection -> checkpoint/handoff. Existing source/test/license hashes matched the inspected tree. Original stdlib implementation, existing MIT, no new dependencies or permissions. The Python struct documentation was read 2026-12-16 UTC for explicit standard-size big-endian formats and IEEE binary32; references and limits are in MODBUS_MAP.md. Vendor representation, units, sample origin and simultaneity remain unverified. No live devices or network writes. Finite floating results can round/underflow; input bounds are not a hostile-resource sandbox.

Fresh deployed hourly reports were fetched at exact current heads. Toolkit run https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49699095736 passed actual product checks and remained partial solely for the separate missing threat-intel checkpoint. Excel run https://github.com/sp33dracerx/excel-copy/actions/runs/49699145192 passed isolated venv/install/product checks and published checked_no_change. Inventory run https://github.com/sp33dracerx/Scepscrap/actions/runs/49699200824 passed actual product checks and published checked_no_change. These runtime executions are separate from feature CI and do not refresh domain source data. All five owned repositories were non-archived; inspected latest CI succeeded. Assigned repositories had no open issues. Other owners' paths/checkpoints were not modified; harness pin remains 267e7a486c53603aa1c9cbd7271f7582d213281e.

Connector write capability returned 403 once, CLI unauthenticated, browser plugin unavailable. Authorized signed-in browser publication succeeded. No repeated denied writes or account changes. Lesson: reverse multiregister word order separately from within-register byte order; decoded values do not authenticate the declared map or acquisition timing.

Exact next bounded task: rotate to readiness-history optional chronological validation. Define explicit timezone-aware UTC attempt timestamps and monotonic revision chronology, retain unknown chronology for legacy histories without timestamps, and reject mixed/ambiguous/malformed timestamp histories using synthetic tests. Keep acceptance metadata distinct from field evidence authentication; no certification or energization approval. Workbook XML resource hardening remains a separate candidate. Earlier continuations below are historical.

## Authoritative continuation, Modbus map, 2026-12-16 UTC

Published modbus_map.py, tests/test_modbus_map.py and MODBUS_MAP.md. All 93 toolkit product tests, eight new synthetic/CLI methods and 17 shared harness tests passed locally. The new tests initially failed because the module was absent. Actual documented fixture CLI returned exit 0; invalid-input CLI cases returned exit 2 without partial JSON. Existing source/test/license bytes matched the inspected public tree before implementation. New source/test/doc blobs matched checked bytes: fa8f347a298d41a617ebc673437b8119f9129613, 200d1b872b8819c5bde9a1fcd9086d3334cf8315 and 6fe2eca2cff6a551392a14b1d869f2f7522f351d. Capability/docs CI passed at ba08401078c5962924ace08804ff9e9b48ec2d86: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49691228960 .

Graph completed: fresh instructions/owned heads/issues/CI -> official protocol sections -> explicit layout/schema acceptance -> synthetic tests/real CLI -> privacy/license and byte review -> browser publication -> public hashes and hosted CI. No open issues in the three assigned projects; inspected latest CI passed in all five coordinated repositories. The assigned runtime reports dated around 00:09 UTC passed product checks; toolkit remained partial only for the separate missing threat-intel checkpoint. Those are prior workflow executions, not new runs or new domain data. Other owners' paths were not modified. Shared harness pin remains 267e7a486c53603aa1c9cbd7271f7582d213281e.

Primary source: Modbus Application Protocol Specification V1.1b3, April 26, 2012, sections 4.2–4.4 and 6.3–6.4, read 2026-12-16 UTC. Source URL, rights notes and assumptions are in MODBUS_MAP.md. Within-register wire-byte order does not establish vendor multiregister representation. This original schema validates declared layout only; signed/float types, word order, scale, units and device identity remain unverified assertions. No byte decoding, dimensional conversion, device/network access or operational authorization. Standard library only, existing MIT license, no dependency changes. Input limits are not a hostile-resource sandbox.

Connector write returned HTTP 403 once; browser plugin was unavailable, authorized signed-in browser publication succeeded. No permission or account changes. Lesson: separate protocol addressing facts from application-map assertions; a valid integer 40001 remains literal PDU offset 40001 and cannot safely be guessed to mean offset zero.

Exact next bounded task: offline register-value decoder built on the validated map, with explicit u16/s16/u32/s32/binary32 word-order semantics, finite affine results and synthetic known-byte vectors. Define malformed/missing-value rejection and no partial output before implementation; research official Python struct representation guidance. No device reads/writes or vendor compatibility claims. Workbook XML resource hardening, commissioning chronology and broader domain rotation remain candidates. Earlier continuations below are historical.

## Authoritative continuation, curtailment, 2026-12-15

Published curtailment.py, CURTAILMENT.md and eight synthetic/CLI tests. All 85 product tests passed. Published source/test blobs matched checked bytes: 061449a5c1ef5bd9cdb8af29f15f1336f64bf227 and 04a2263fdcbfe689832b72f20a80257a8cb01489. Hosted CI passed at 309150cc2a544df1e6464cc978f9ec801932319a: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49670299896 . Later metadata has separate CI evidence.

Graph completed: current instructions/heads -> DOE primary process context -> deterministic sampled policy and explicit infeasible-critical-load contract -> tests/actual CLI -> MIT/privacy review -> byte comparison and hosted CI. Integer watts, fixed interval seconds, priority/id greedy selection, start margin and elapsed-off restart delay. Critical demand never shed by model; shortages remain explicit and do not imply delivered supply. No live dispatch, production writes, field validation, tariffs, thermal/inrush/ramp modeling or minimum runtime. New module reuses readiness JSON/ID utilities; no new dependency. Shared runtime pin unchanged at 267e7a486c53603aa1c9cbd7271f7582d213281e.

Exact next bounded task: rotate to excel-copy explicit range and strict worksheet-dimension validation. Use synthetic underreported-dimension and malformed-range fixtures, preserve source immutability and no-clobber output, and define rejection versus explicit-range behavior before implementation. No template fidelity or COM claims. Prior commissioning and simulator improvement candidates remain backlog, not implementation claims. Earlier continuation sections below are historical.

## Authoritative continuation, retest history, 2026-12-15

Published readiness_history.py, nine synthetic tests and READINESS_HISTORY.md. All 77 product tests and actual CLI exits 0/1/2 passed. Source/test blobs matched checked bytes: 9824aadd75755fdb4737e6de54dd17d4111c2706 and e198203def0f27625b9c8c290d0b31cab751dd67. Hosted CI passed at b1b8f74afb0043a7492b3ba14dbf39abb226de05: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49660113187 . Current engineering checkpoint records additional check evidence.

Graph completed: fresh heads/instructions -> WBDG primary process context -> explicit ordinal revision and acceptance contract -> new tests/CLI -> privacy/license review -> public byte verification and CI. Standard library only; existing MIT applies. Snapshot readiness.py remains unchanged. Latest attempt only; stale prerequisite revision pins invalidate downstream pass; no fallback to historical pass. Reported failures remain visible. Acceptance is asserted metadata, never authenticated. No timestamps, signatures, waivers, topology revisions, physical test validation or energization approval. Source retrieval limitations and exact schema are documented.

Exact next bounded task: rotate to an offline critical-load curtailment simulator with explicit site power cap, preserved critical loads, mining priority, hysteresis and restart delays. First define a deterministic time-step and infeasible-critical-load contract, then test synthetic profiles. No production dispatch or controls. Commissioning chronology and evidence hash verification remain separate candidates. Shared runtime pin remains 267e7a486c53603aa1c9cbd7271f7582d213281e; no harness rollout required for toolkit tests. Do not modify other owners' checkpoints. Earlier continuation sections below are historical and superseded by this section.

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
