# Bounded pump/system curve solver

Added 2026-12-10. Python 3.10+, standard library only. Existing MIT license applies. Run from the repository root:

```sh
python pump_curve.py --points '[[0,50],[100,30],[200,0]]' --static-head-m 10 --resistance .002
python -m unittest discover -s tests -v
```

Synthetic example: the intersection is 100 m3/h at 30 m. The system is H = static_head_m + resistance * Q^2, with Q in m3/h and resistance in m/(m3/h)^2. Supply points from a documented pump curve; interpolation is linear between adjacent supplied points. Flow must strictly increase and head strictly decrease. Flat or rising curves, reverse-flow cases and multiple intersections are outside this model and rejected.

Optional `--speed-ratio .8` scales baseline point flow by .8 and head by .8 squared. Static head and system resistance stay fixed. The same example with 40 m static head then returns `no_intersection_in_domain`, because the scaled maximum head is 32 m. Scaling assumes fixed geometry and applicable affinity-law similarity conditions.

The solver never extrapolates. A missing intersection means only that none was found inside the supplied (possibly speed-scaled) domain. It does not establish a condition outside that range. A root at zero flow is labelled `zero_flow_boundary`; it is not an acceptable operating recommendation. Every result carries its domain and limitations. No power, savings, NPSH or safe operating envelope is inferred. Numerical range failures are explicit errors.

Thirteen added tests cover analytical examples, interior and endpoint roots, static-head behavior, scaled domains, no extrapolation, invalid/nonmonotone curves, numerical range failures and actual CLI execution. Combined suite: 25 tests. These are offline numerical checks, not validation on installed equipment.

## Technical source ledger

Consulted 2026-12-10: DOE / Hydraulic Institute / Europump, Variable Speed Pumping: A Guide to Successful Applications, Executive Summary, printed pages 1 and 3-5:
https://www.energy.gov/sites/default/files/2014/05/f16/variable_speed_pumping.pdf

Supports static-plus-friction system modeling, curve intersections and speed-scaling limitations. URL folder date is not treated as a publication date. Original implementation and synthetic test points; source text/figures are not bundled. Provider rights remain applicable. The monotonic piecewise-linear interpolation, SI-only input contract and numerical method are implementation choices, not a claim that the source prescribes them.

## Changelog

0.2.0 addition: bounded pump/system intersection API (`solve`) and JSON CLI. Existing affinity API remains unchanged. CI's existing unittest discovery includes the new tests and their CLI smoke test.
