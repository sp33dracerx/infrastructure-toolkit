# Engineering handoff

## Verified state, 2026-12-11

Added cooling.py and eleven tests: steady single-phase sensible heat from flow or flow from heat. Density (kg/m3), heat capacity (kJ/kg/K), positive delta-T magnitude (K) and a property-source/conditions note are explicit. Volume flow is m3/h; heat is kW. No water/fluid defaults, property database, external calls or equipment controls. See COOLING.md for usage, applicability, source ledger and 0.3.0 changelog. Existing affinity and bounded pump-curve APIs remain unchanged.

Combined 36 tests passed locally, including actual CLI execution and failure cases. Published cooling source, tests and documentation matched locally checked Git blobs byte for byte. GitHub CI passed at 617ff78e10ccb8b575c8b0bd1e2674e1deab1b63: https://github.com/sp33dracerx/infrastructure-toolkit/actions/runs/48820247688 . Subsequent documentation commits may have separate CI runs. No installed-equipment performance validation was performed.

## Task graph

Current head/instructions -> manufacturer-source review -> dimensional/analytical acceptance cases -> implementation -> full suite and CLI -> privacy/license inspection -> publication -> remote blob and CI verification. Completed for cooling calculator. No runtime dependencies added; existing MIT license applies.

## Lessons and limits

- Source unit labels can be inconsistent. Independently verify dimensions; kg/s times kJ/kg/K times K gives kW.
- Fluid properties depend on actual composition and conditions. Record them explicitly; never apply water properties implicitly to glycol or immersion fluids.
- Heat balance alone does not establish equipment capacity, pressure drop, latent heat, transient behavior or safe operating limits.
- Earlier pump tools remain corresponding-point or bounded interpolation models; never extrapolate or infer guaranteed savings.
- Connector writes returned 403; authorized browser publication worked. Avoid repeated failed access attempts.

## Next task and backlog

Next bounded capability: mining-versus-buying cash-flow scenario calculator. First define a common budget and timing convention, explicit capex, opex, fees, uptime and scenario hashprice/coin-price inputs. Use synthetic deterministic acceptance cases and label all forecasts as assumptions. Do not fetch personal holdings or imply guaranteed returns.

Then commissioning readiness tracking and cooling measurement uncertainty. Keep this shared toolkit as engineering home and leave ERCOT maintenance to the existing repositories. Keep public material free of personal credits and private origins.
