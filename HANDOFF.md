# Engineering handoff

## Verified state

0.1.0 implements an offline pump-speed corresponding-point calculator. Twelve tests passed locally on 2026-12-09, including real CLI execution and rejection of NaN. No live equipment or upstream adapter is involved. Standard library only, so no runtime dependency licenses to reconcile. README records technical sources and limitations. CI uses read-only repository permission and a pinned checkout action; remote execution must be verified separately.

## Task graph

Primary-source review -> model boundaries -> implementation -> meaningful tests -> privacy/license check -> publication -> remote readback and CI check.

Completed locally: source review, model, implementation, tests, documentation. Publication state must be checked from current remote head, not inferred from this file.

## Lessons

- Affinity scaling gives corresponding points, not the duty point on a fixed system curve with static head.
- Do not treat shaft kW as electrical kW or frequency as actual rpm.
- Reject nonfinite and numerically unrepresentable outputs rather than emitting invalid JSON.

## Backlog and next task

1. Verify remote files match tested bytes and check first CI run.
2. Add a separately tested pump/system-curve intersection solver with static head and documented curve validity bounds. Do not extrapolate beyond measured curve range.
3. Expand cooling-loop heat/flow calculations with explicit fluid properties.
4. Add mining-versus-buying scenarios with identical cash-flow budgets.

Maintain these in the shared toolkit when appropriate; leave ERCOT repositories to their own maintenance work. No private provenance, personal credits or operational controls belong here.
