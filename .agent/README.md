# Hourly repository operations

Two cooperating execution layers are deployed. Scheduled engineering agents perform research, domain data maintenance, code improvements, verification and publication. GitHub Actions independently executes the bounded Python verification harness and publishes operational state in every registered repository. The deterministic harness does not generate software fixes or threat research.

## Ownership and schedule

| Engineering agent | Minute each hour, America/Chicago | Owned work |
| --- | --- | --- |
| Infrastructure Toolsmith | 05 | infrastructure-toolkit, excel-copy, Scepscrap; excludes threat-intel paths |
| ERCOT Toolsmith | 25 | ercot-mcp and ercot-queue-explorer |
| Chinese Threat Intel | 45 | infrastructure-toolkit/threat-intel/ and .agent/threat-intel-status.json |

| Repository | GitHub Actions minute each hour | Domain status files under .agent/ |
| --- | --- | --- |
| infrastructure-toolkit | 11 | engineering-status.json, threat-intel-status.json |
| ercot-mcp | 13 | ercot-status.json |
| ercot-queue-explorer | 17 | ercot-status.json |
| excel-copy | 19 | engineering-status.json |
| Scepscrap | 23 | engineering-status.json |

The workflows also run when their workflow file changes and support manual dispatch. Workflow concurrency serializes runs within each repository. Domain agents own separate paths and checkpoints; use fresh heads and narrow SHA-checked changes rather than concurrent shared checkpoints. Re-discover authenticated-user ownership before adding repositories; collaborator access alone is insufficient.

## Runtime and publishing contract

Every consumer pins harness commit 267e7a486c53603aa1c9cbd7271f7582d213281e. Original harness code is covered by the repository MIT license. Workflows pin the existing actions/checkout revision, retain no checkout credentials and use the built-in repository-scoped GITHUB_TOKEN with contents:write only. Product subprocesses do not receive GITHUB_TOKEN or GH_TOKEN. There is no cross-repository personal access token and no paid model service in the Actions runtime.

The runtime checks its own 17 rejection cases before product checks. The toolkit runs its Python suite; ERCOT MCP runs Python tests and protocol smoke; Queue Explorer runs Python tests and its Node rendering regression. Scepscrap executes its offline inventory suite with an empty-suite rejection gate. Excel-copy creates a fresh temporary virtual environment, installs its pinned requirements and executes a nonempty product suite; failed installation or product checks cannot pass. Its workflow skips the old global dependency install. A successful workflow establishes execution and report publication; inspect the report to determine actual product/domain status.

Only .agent/runtime-status.json is writable by the runtime publisher. It contains the actual inspected revision, UTC checked time, check exit codes, domain checkpoint age, prior passing revision, failure counter, workflow evidence link and next task. Writes use the current content blob SHA. A conflict or uncertain write is not blindly replayed. A subsequent GET at the returned commit must match the proposed bytes. The workflow log records VERIFIED_PUBLICATION and the actual commit URL. The report cannot contain a self-referential verification receipt; its publish graph node directs readers to that log.

Domain agents must publish their own JSON objects with checked_at as timezone-aware ISO 8601 UTC, status as checked_no_change, changed_verified, partial or blocked, inspected_revision, real checks/evidence, source times where relevant, unresolved gaps and next_task. A checked timestamp is not a measurement or source publication time. Missing, invalid, future-dated or older-than-two-hour domain checkpoints prevent a healthy runtime status. A domain status of partial or blocked remains visible. Domain files must not overwrite runtime-status.json.

Use bounded Harness + Loop + Graph + Learning execution: recover state, define an observable acceptance check, execute at most three substantive nodes with at most two repair attempts per failed node, verify independently, publish passing work, verify remote content, then save evidence and one exact next task. Preserve accepted work and revise the approach after repeated failure. Source-data/code commits require meaningful changes; heartbeat-only changes belong in .agent/. No fabricated releases or freshness claims.

Threat intelligence must retain original Chinese titles, primary source links, dates, concise original English summaries, attribution uncertainty and defensive actions. Keep a deduplication index and dated briefs under threat-intel/. Do not copy full copyrighted reports or publish private context. Do not execute malware, deploy exploits or operate live equipment. Changes belong in relevant repositories rather than copying every report to every project.

## Verified rollout, 2026-12-15

Published harness and tests matched tested local bytes exactly. All 11 harness tests and the existing 59 toolkit tests passed locally. Initial GitHub runs succeeded and published runtime-status.json in all five repositories:

- Toolkit: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/49566373585
- ERCOT MCP: https://github.com/sp33dracerx/ercot-mcp/actions/runs/49566726474
- Queue Explorer: https://github.com/sp33dracerx/ercot-queue-explorer/actions/runs/49566893442
- Excel copy: https://github.com/sp33dracerx/excel-copy/actions/runs/49567027761
- Certificate example: https://github.com/sp33dracerx/Scepscrap/actions/runs/49567142298

All initial reports correctly show partial: new domain checkpoint files have not yet been produced by their next scheduled engineering runs. Product checks passed in the three established tool repositories. The two legacy examples explicitly lack behavioral validation. Successful Actions publishing is verified; a later scheduled engineering run recovering and publishing its new domain checkpoint is still pending. No new source freshness or threat collection is claimed by this rollout.

The GitHub connector's mutations returned HTTP 403. An existing signed-in browser successfully published the source/workflows. Git CLI had no authenticated write access. GitHub Actions independently published its reports with its own GITHUB_TOKEN. Never treat repository permission metadata alone as verified connector write access.

GitHub schedules can be delayed or dropped under load, and public-repository schedules can be disabled after inactivity. These are hourly execution requests, not exact-time delivery guarantees. Do not weaken branch rules if publication is denied. Stop repeated access failures, preserve tested patches and record the blocker.

Primary operational references reviewed 2026-12-15:

- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- https://docs.github.com/en/actions/tutorials/authenticate-with-github_token

## Continuation

Preserve existing domain backlogs in HANDOFF.md and MAINTENANCE.md. First queued task for each engineering owner is to recover its authoritative domain state and publish its assigned status file(s), with actual checks, evidence and source times. Acceptance: the public file matches verified output; the next runtime run consumes it and distinguishes fresh/partial/blocked status correctly. Then resume the existing domain backlog. For legacy examples, plan a runnable implementation and meaningful test contract before declaring product correctness.

When changing the harness, test the shared code, publish it, update each consumer's pinned revision, and verify consumer execution. Existing consumers deliberately do not follow main automatically. Never rewrite Git history, force push, expose private records or claim a local test proves remote deployment.

## Checkpoint validation repair, 2026-12-15

Shared harness revision e3355f187accbe4a8279dc26b7b28221a5ebe706 rejects non-object checkpoints, non-string timestamps/statuses, missing timezones and non-UTC offsets without crashing. Two new regression methods cover malformed JSON value types and exact freshness boundaries, including valid Z timestamps. They failed on the previous implementation (five crashes and one incorrect acceptance) and pass after the repair. All 13 harness tests and 59 toolkit tests passed locally; published harness/test blobs matched checked bytes. No new dependencies, credentials, permissions or domain-data fetches. Purely local validation repair required no external research; prior operational references above remain applicable.

All five consumer workflows were deliberately pinned to the checked revision after publication. This includes only workflow infrastructure in the ERCOT repositories, with no edits to their domain checkpoints. Each consumer executes the pinned rejection suite before behavior checks and publishes runtime state. Check .agent/engineering-status.json for deployment evidence and current engineering handoff. Legacy examples remain partial until executable implementations and behavior contracts exist.

Next toolkit capability: resume cooling measurement uncertainty with explicit interval versus standard-uncertainty semantics, primary metrology guidance and analytical acceptance cases. The legacy next tasks remain in their own engineering-status.json files. Preserve domain evidence and independently verify deployed status rather than inferring correctness from a successful workflow.

## Scepscrap behavior registration, 2026-12-15

Shared revision 183a5548be3ff19f653e51836e722d5423067700 executes Scepscrap's discovered unittest suite and returns a failed check when the suite contains zero cases, including when a test-looking file exists. Two real-subprocess regressions failed before registration and pass afterward. All 15 harness tests and 68 toolkit tests passed locally. Source and test blobs matched checked local bytes. No dependencies or credential/permission changes were added. This local runtime registration required no new external claims or source-data research.

All five consumers were pinned deliberately after source verification. Scepscrap's deployed run https://github.com/sp33dracerx/Scepscrap/actions/runs/49623420627 executed product behavior checks successfully and published runtime state. See current domain checkpoints for the complete deployment ledger; prior rollout paragraphs above are historical. Certificate contents, trust and SCEP enrollment remain outside the inventory scope. Excel-copy remains partial until an original executable implementation and tests are verified.

Next exact engineering task: define and implement a non-destructive values-only workbook-copy CLI in excel-copy, with separate output, synthetic workbook fixtures, failure handling, compatible dependency/license review and actual CLI verification. Keep unrelated toolkit backlogs and other agents' domain files intact.


## Workbook behavior registration, 2026-12-15

Shared revision 267e7a486c53603aa1c9cbd7271f7582d213281e runs excel-copy in a fresh temporary virtual environment. Two new regression methods exercise real empty, failing and passing suites plus dependency-install failure. They failed before registration and all 17 harness plus 68 toolkit tests passed afterward. Actual eight-test workbook behavior and CLI checks passed in a fresh local environment. Shared source/test blobs matched checked bytes; no new shared dependency or permission changes. Existing product dependency/license references are in excel-copy README. This local runtime change required no new external claims.

All five workflow pins matched deliberate narrow changes. Deployed workbook run https://github.com/sp33dracerx/excel-copy/actions/runs/49648388292 published passing environment, dependency and product checks. Its initial overall partial result reflected the prior engineering checkpoint, not product failure. Other owners' domain checkpoints remain untouched and any separate domain gaps remain explicit. See engineering-status.json for the deployment ledger and fresh checkpoint. Earlier sections are historical.

Next exact substantive task: define and implement offline commissioning retest/evidence revision bookkeeping with synthetic history and explicit superseded/current states; prerequisite pass must use only current accepted evidence. Establish a bounded state-transition contract and tests before implementation. No implied certification, field evidence authentication or energization approval.
