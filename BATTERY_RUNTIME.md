# Offline battery-only runtime

Python 3.10+ standard library; original code under the repository MIT license. Clone this repository and run from its root:

```sh
python battery_runtime.py input.json
python -m unittest discover -s tests -v
```

Example input.json:

```json
{"usable_dc_kwh":20,"discharge_efficiency":0.9,"inverter_ac_kw":5,"critical_ac_kw":4,"parasitic_ac_kw":1,"target_hours":4}
```

The example serves 3.6 hours: 14.4 kWh critical AC energy plus 3.6 kWh parasitic AC energy, consuming 20 kWh DC. Status is energy_exhausted with 0.4 unserved hours. A 4.99 kW inverter limit yields inverter_limit and zero served hours even with abundant energy. This all-or-nothing fixed-load model does not shed loads or serve a reduced fraction.

All six fields are required; extra fields, duplicate JSON keys, booleans, numeric strings and nonfinite values are rejected. Usable energy and parasitic power may be zero; the other inputs must be positive. discharge_efficiency is in (0,1]. CLI accepts at most 4 MiB UTF-8 JSON. Valid scenarios, including infeasible ones, exit 0 with a status; invalid input exits 2 without JSON.

## Energy boundary

usable_dc_kwh is energy available at the declared DC boundary for this discharge, already adjusted by the caller for reserve, initial state of charge, age, temperature and operating restrictions. It is not automatically nameplate capacity. discharge_efficiency is a fixed one-way DC-boundary-to-AC-load-bus conversion factor, not round-trip efficiency. Include each loss once. No chemistry or efficiency defaults are provided.

Both constant AC loads are battery supplied while serving the scenario. Parasitics are downstream of conversion, included in inverter demand and energy use. No DC idle loss or continuing parasitic consumption after load service stops is modeled.

The model computes total_ac_kw = critical_ac_kw + parasitic_ac_kw; required_dc_kw = total_ac_kw / efficiency; available_ac_kwh = usable_dc_kwh * efficiency; energy_only_hours = available_ac_kwh / total_ac_kw. The energy-only duration ignores inverter feasibility. If the total exceeds inverter_ac_kw, service is zero. Otherwise served_hours is the lesser of target_hours and energy_only_hours. It reports used/remaining DC energy and served critical/parasitic AC energy. target_met applies only within the supplied power limit. Finite floating arithmetic can round; boundary comparisons have no tolerance. Detected overflow and duration/energy underflow fail explicitly.

Inverter output and usable energy are caller assertions, not validated ratings. Battery DC power/C-rate limits, kVA/PF, phase balance, surge/inrush, voltage/cutoff behavior, self-discharge, thermal/aging dynamics, black start, transfer/islanding, charging, generation, grid interconnection, electrical compliance and production control are unimplemented. No guaranteed backup runtime or equipment approval.

## Primary-source ledger

Reviewed 2026-12-16: SAM help, Battery Storage: Behind the Meter, Battery Bank Sizing / Computed Properties / Power Converters. Retrieved unversioned page: https://samrepo.nlr.gov/help/battery_storage_btm.html . It distinguishes nominal/usable capacity and DC/AC power, describes duration as energy divided by power, and documents one-way conversion efficiency. This simplified balance does not implement or reproduce SAM's electrochemical, dispatch or thermal models.

Upstream documentation and media retain their rights. Only technical facts inform original code and synthetic fixtures; no upstream text, code, tables or figures are redistributed. No API, credentials, rate-limit contract or live battery data is used. A PNNL reference returned a maintenance page and supplies no verified claim here. Verification is offline arithmetic and CLI behavior only.
