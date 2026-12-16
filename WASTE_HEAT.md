# Offline waste-heat planning balance

Python 3.10+, standard library only. Run `python3 waste_heat.py plan.json` from
this repository. Exit 0 prints JSON; exit 2 rejects invalid input with no partial
JSON. No live measurements, equipment controls or dispatch.

Synthetic plan.json:

```json
{"intervals":[{"id":"winter","hours":1000,"mining_kw":100,"heat_fraction":0.9,"recovery_fraction":0.8,"demand_kw":50,"parasitic_kw":5},{"id":"summer","hours":1000,"mining_kw":100,"heat_fraction":0.9,"recovery_fraction":0.8,"demand_kw":0,"parasitic_kw":5}]}
```

Each interval assumes constant average powers and coincident demand. mining_kw is
miner electrical input only; heat_fraction is the fraction represented as source
heat within the chosen boundary; recovery_fraction is the assumed deliverable
fraction of that source at a temperature usable by the consumer. No defaults.
Both fractions are dimensionless [0,1] assertions, not validated efficiencies.

For each row: source=mining_kw*heat_fraction; potential=source*recovery_fraction;
served=min(potential,demand_kw). Multiplying kW by hours yields kWh. Outputs retain
source heat, recoverable potential, served heat, unused recoverable heat,
unrecovered source heat and unmet demand. Thermal bookkeeping is source=served+
unused recoverable+unrecovered source; demand=served+unmet. Fractions exclude the
miner electricity outside the defined source boundary, not an inferred savings.

mining_kwh and parasitic_kwh are electrical quantities. Their sum is
 total_electric_kwh. Parasitics are the supplied pump/fan/auxiliary consumption
throughout the interval, even with zero demand or mining. They are neither
subtracted from thermal kWh nor counted as recovered heat. No automatic off logic,
heat-pump COP, backup heater, cooling savings or net financial savings is inferred.

The example serves 50000 kWh in winter and zero in summer; summer has 72000 kWh
unused recoverable heat. No transfer/storage between intervals: a summer surplus
cannot serve a winter deficit. Rows may represent hours or seasonal buckets; the
caller supplies mutually exclusive durations and coherent average loads. At most
8784 rows and 8784 total hours, with positive hours. This limit accommodates a leap
year but does not infer a calendar, annual weather, chronology or full-year coverage.

Schema is exactly intervals, containing unique 1..64 ASCII identifier ids and all
six numerical fields shown. Nonnegative finite powers, positive hours and bounded
fractions are required; booleans, unknown/missing fields and nonfinite/overflowing
results are rejected. CLI accepts at most 4 MiB UTF-8 JSON, rejects duplicate keys,
and does not mutate inputs. Float rounding/underflow remains possible; this is not
certified interval arithmetic or a hostile-input resource sandbox.

Applicability: an energy-quantity scenario only. Temperature grade, approach
limits, heat exchanger capacity, flow/pressure, fouling, transport distance,
seasonal availability, redundancy, parasitic performance and off-taker demand
require independent engineering evidence. temperature_suitability_verified and
savings_verified remain false. No guaranteed heat delivery, safety approval,
ERE/PUE metric, plant design or emission reduction claim.

Primary context reviewed 2026-12-16 UTC: DOE FEMP, Best Practices Guide for
Energy-Efficient Data Center Design, revised July 2024, section7.1 printed page28
(PDF page37): https://www.energy.gov/sites/default/files/2024-07/best-practice-guide-data-center-design.pdf
The guide highlights suitable heat consumers, usable temperatures and backup heat
rejection. It does not prescribe this original calculation or validate input
fractions. No guide prose, graphics or source code redistributed; provider rights
remain applicable. Original MIT code/synthetic scenarios, no new dependencies,
credentials, data feeds or rate limits. No live integration or field validation.

Seven new analytical/validation/CLI methods cover balances, seasonal mismatch,
zero/fraction limits, missing claims, immutability, malformed inputs, aggregate
limits and numerical overflow. Public bytes and hosted CI are separate evidence
gates recorded in the engineering checkpoint.
