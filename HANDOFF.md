# Engineering handoff

## Verified state, 2026-12-10

Added pump_curve.py: bounded piecewise-linear pump/system intersection with SI inputs, static head, quadratic system resistance and optional affinity scaling of the supplied curve. Flow must strictly increase and head strictly decrease. No extrapolation. Zero-flow boundaries are explicitly labelled. Existing affinity.py behavior is unchanged. See PUMP_CURVES.md for usage, source ledger and changelog.

All 25 tests passed locally, including 13 new analytical, domain, validation, range and actual CLI checks. Published source/test blobs match locally tested files. GitHub CI passed at code/documentation commit f6b959f9486dfe1861df24e9d073ebbebcfb4b5b: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/48579884319 . Later documentation-only commits may have separate CI runs. No installed-equipment validation was performed.

## Task graph

Current remote head and instructions -> source/model review -> bounded solver -> synthetic analytical and CLI tests -> privacy/license inspection -> publication -> blob readback and CI. All steps completed for the solver.

## Lessons and limitations

- A corresponding affinity point is not a fixed-system operating point. Static head remains fixed when speed changes.
- No intersection inside a supplied range does not prove anything outside that range. Never extrapolate silently.
- Strictly descending pump head and nondecreasing system head give at most one intersection; flat/rising curves and multiple roots are excluded.
- Interpolation is an explicit modeling choice. Actual engineering requires adequate manufacturer/measured data and minimum-flow/NPSH/mechanical limits.
- Connector writes still return 403; authorized browser publishing worked. Do not repeatedly retry failed write access.

## Next task and backlog

Next bounded capability: cooling-loop heat/flow calculator using explicit fluid density and heat capacity, with SI units, documented source assumptions and no implicit water properties for glycol or immersion fluids. Define analytical acceptance cases before coding.

Then add mining-versus-buying cash-flow scenarios and commissioning readiness tools. Maintain this shared toolkit; ERCOT maintenance belongs in its existing repositories. Keep all public content free of personal credits, private idea origins and customer/employer information. Existing MIT license remains applicable; no new dependencies.
