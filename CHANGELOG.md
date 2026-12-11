# Changelog

## 0.3.0 - 2026-12-11

- Add explicit-property sensible cooling heat/flow CLI and API.
- Require density, heat capacity, delta-T and property documentation; no fluid defaults.
- Eleven new analytical, validation, numerical-range and real CLI tests; 36 combined tests.
- Record source unit cross-checks and applicability limits in COOLING.md.

## 0.2.0 - 2026-12-10

- Add bounded pump/system curve intersection solver and thirteen tests.
- Preserve static head during speed scaling and prohibit extrapolation; see PUMP_CURVES.md.

## 0.1.0 - 2026-12-09

- Fixed-impeller centrifugal-pump corresponding-point CLI and Python API.
- Explicit shaft/electrical power distinction, optional target efficiencies and unit labels.
- Finite-positive validation, range failure handling, source notes and operating limitations.
- Twelve offline tests, including real CLI execution.
