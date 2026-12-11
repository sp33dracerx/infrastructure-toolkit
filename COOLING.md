# Cooling-loop sensible heat and flow

Python 3.10+, standard library only; existing MIT license applies. No network or equipment writes.

```sh
python cooling.py --density-kg-m3 1000 --cp-kj-kg-k 4 --delta-t-k 5 --properties-note 'Synthetic example, not a fluid specification' --flow-m3h 3.6
python cooling.py --density-kg-m3 1000 --cp-kj-kg-k 4 --delta-t-k 5 --properties-note 'Synthetic example, not a fluid specification' --heat-kw 20
python -m unittest discover -s tests -v
```

Both examples describe 1 kg/s, 3.6 m3/h and 20 kW. The numbers are synthetic analytical examples, not recommended properties for any named fluid.

## Model and units

P_kW = mass_flow_kg_s * cp_kJ_kg_K * deltaT_K.
Mass flow = density_kg_m3 * volume_flow_m3h / 3600.

Supply exactly one of heat_kw or flow_m3h. The Python API is `cooling.balance`, with the same named inputs and a required properties_note. Density, specific heat and delta-T must be positive; heat and flow may be zero. Output repeats all inputs, units in field names, the property note and limitations. Negative values, NaN/infinity, missing/conflicting inputs and unrepresentable numerical ranges fail explicitly.

Delta-T is a positive temperature-difference magnitude. A difference of 5 K equals a difference of 5 degrees Celsius; neither is an absolute temperature. cp is kJ/(kg*K), not J/(kg*K). Output heat is kW, not energy in kWh. Input volume flow is m3/h, not L/s or US gallons/minute. No automatic conversions are guessed.

## Applicability

This is a steady, single-phase sensible-heat balance with representative constant properties. Obtain properties for the actual fluid, concentration, pressure and temperature interval from an applicable source; record its URL/document revision and conditions in properties_note. No fluid-property database, water default or verification of user-supplied properties is included. Glycol blends and immersion fluids must not inherit water properties. For significant property variation, use an enthalpy-based model instead. Phase change, transient storage, heat losses, viscosity/pressure drop, heat-exchanger approach temperatures, equipment performance and operating limits are outside scope. A computed load is not a verified chiller/CDU/heat-exchanger capacity. Zero load/flow is an arithmetic boundary, not an operating recommendation.

## Technical source ledger

Consulted 2026-12-11; no publication dates shown on retrieved pages:

- Alfa Laval, Plate heat exchanger calculation method: https://www.alfalaval.com/microsites/gphe/tools/calculation-method/ . Sensible-heat balance, mass flow, temperature differences and separate equipment design constraints.
- Eaton, How to measure your heat load: https://www.eaton.com/no/no-no/products/thermal-management-solutions/measurement-limits/measuring-your-heat-load.html . Measurement context and conversion between volume and mass flow using density. The retrieved page mixes W with kg/s and J/g-K; that combination needs a factor of 1000. This implementation uses kJ/(kg*K) and reports kW, verified independently by dimensions and analytical tests.

Sources are references only. Text, images, fluid-property tables and datasets are not redistributed. Provider rights remain applicable. The API and validation contract are original implementation choices.

## Verification and changelog

0.3.0 addition (2026-12-11): heat-from-flow and flow-from-heat CLI/API, explicit properties and units, and eleven added tests. Combined suite: 36 tests, including actual CLI execution. Offline numerical tests do not establish installed-equipment performance. No runtime dependencies were added.
