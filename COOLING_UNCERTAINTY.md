# Cooling heat-balance uncertainty

`cooling_uncertainty.py` extends the explicit-property model in [COOLING.md](COOLING.md). Python 3.10+ standard library only; run from this repository, with no package installation. Original code uses the existing MIT license. No network requests, credentials or equipment writes.

For positive inputs, heat P in kW = density [kg/m3] * cp [kJ/(kg K)] * flow [m3/h] / 3600 * delta-T [K]. Supply properties for the actual fluid, concentration and temperature interval through `--properties-note`. Values in examples are synthetic, not a water-property recommendation.

Choose a mode explicitly. Every `--u-*` argument is an absolute uncertainty in the same units as its corresponding input, never a percentage. All four are required, including explicit zero entries.

- `interval`: input u is a symmetric half-width. Each u must be nonnegative and smaller than its positive nominal input. The tool evaluates the positive lower and upper input corners. The model is monotonic, so these are endpoint bounds in real arithmetic for this declared input box, even without assuming independence. Floating-point outputs are estimates, not certified outward-rounded interval arithmetic. No probability is assigned.
- `standard`: input u is a standard uncertainty, expressed as a standard deviation. Requires `--independent`, an explicit user assertion. The first-order combined value is P * sqrt(sum((u_i/x_i)^2)). Independence is stronger than the uncorrelated-input condition sufficient for omitting covariance terms. Covariances are not supported. The tool does not establish independence, convert tolerance limits to standard deviations, compute expanded uncertainty, or assign a confidence/coverage probability.

```sh
python3 cooling_uncertainty.py --mode interval --density-kg-m3 1000 --u-density-kg-m3 0 --cp-kj-kg-k 4 --u-cp-kj-kg-k 0 --flow-m3h 36 --u-flow-m3h 3.6 --delta-t-k 10 --u-delta-t-k 0 --properties-note "Synthetic constant properties"
```

This yields nominal 400 kW and endpoint estimates 360 and 440 kW. Replace `--mode interval` with `--mode standard --independent` to obtain 40 kW combined standard uncertainty for the same numbers, with a different input interpretation. The standard result is not a guaranteed plus/minus bound. The API is `estimate(...)` in cooling_uncertainty, with keyword names matching CLI flags using underscores. It does not mutate supplied data. Valid CLI calculations exit 0; invalid inputs exit 2 with stderr diagnostics. JSON is emitted only on success. Run `python3 -m unittest discover -s tests -v` for analytical, semantics, range and actual CLI checks.

## Applicability and counterexamples

This is a steady, single-phase sensible-heat model. Nominal inputs and interval endpoints must stay positive. Zero nominal flow and bounds touching zero are outside this helper's domain; use cooling.py for a nominal zero-flow balance. Density, cp and temperature measurements often share errors; asserting independence without evidence can understate uncertainty. For a temperature difference obtained from two sensors, determine its uncertainty (including covariance and calibration effects) separately. Property correlations with temperature/composition, omitted systematic effects and nonlinearity are not inferred. Large relative standard uncertainties can invalidate a first-order approximation; this tool does not validate linearization. No heat-exchanger capacity, safety envelope, energy savings, compliance or operational approval is established.

## Technical source ledger

Reviewed 2026-12-15:

- NIST, [Combining uncertainty components](https://physics.nist.gov/cuu/Uncertainty/combination.html): first-order propagation and the relative-uncertainty rule for products with uncorrelated inputs. Coverage claims require extra assumptions and are not implemented here.
- NIST TN 1297 (1994 edition), [Appendix A, equations A-3 and A-7](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-appendix-law-propagation-uncertainty): covariance belongs in the general propagation law; a rectangular half-width is not already a standard deviation. HTML page reports update 2025-09-11; source edition and page-update date are distinct.

Interval corner evaluation is an original calculation from positivity and monotonicity, not a claimed NIST interval procedure. Sources were read and linked, without copying source text, tables or datasets. No third-party code/dependencies were introduced. Public access alone is not redistribution permission. There is no upstream API, rate limit, dataset fetch, measured-fluid validation or live integration evidence.
