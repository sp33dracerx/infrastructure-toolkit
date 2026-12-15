# Offline critical-load curtailment simulator

curtailment.py models fixed-power flexible loads under a sampled site cap, reserving critical demand first. Python 3.10+ standard library, existing MIT license; run with readiness.py present. No network, credentials, API rate limits, live dispatch or equipment writes.

Save this synthetic example as plan.json:

```json
{"step_seconds":60,"restart_seconds":120,"margin_w":100,"loads":[{"id":"a","power_w":300,"priority":0},{"id":"b","power_w":300,"priority":1}],"profile":[{"cap_w":800,"critical_w":100},{"cap_w":400,"critical_w":100},{"cap_w":800,"critical_w":100},{"cap_w":800,"critical_w":100}]}
```

```sh
python3 curtailment.py plan.json
python3 -m unittest discover -s tests -v
```

The example selects [a,b], [a], [a], [a,b] and models 30 Wh of flexible energy. Exit 0 means every sample has sufficient cap for declared critical demand, even if every flexible load is off. Exit 1 means at least one critical deficit; exit 2 means invalid input/file failure. API curtailment.simulate(plan) raises ValueError for invalid input and does not mutate it. JSON duplicate fields are rejected.

## Deterministic policy and units

All power inputs are integer watts, not kW. All numbers are strict nonboolean integers in 0..1000000000, except power_w is positive and step_seconds is 1..86400. Exactly the fields in the example are allowed. IDs follow readiness.py ASCII identifier rules and must be unique. Smaller priority values rank first; equal priorities use lexicographic ID order. Limits: 1..1000 loads, 1..10000 profile samples, at most one million load/sample combinations and 4 MiB CLI JSON.

Each profile value applies for the entire interval beginning at index*step_seconds. All loads start off but already satisfy the initial restart delay. At each interval boundary, reserve critical_w and scan flexible loads in priority order. A previously running load is selected if its power fits remaining capacity. An off load additionally needs elapsed off-time at least restart_seconds and remaining capacity at least power_w+margin_w. Each selection subtracts its power from remaining capacity. Prior running loads not selected are shed immediately and their off-time starts at this boundary. A zero restart delay permits restarting at the next interval, not a second transition within one interval. Delay not divisible by timestep rounds eligibility to the next sampled boundary.

The restart margin supplies a simple hysteresis band: an on load may stay on below the headroom needed to start it. No minimum runtime is enforced. Priority selection is greedy, not an optimizer or guaranteed maximum utilization. A high-priority off load may be ineligible while a lower-priority on load remains selected; once eligible, priority scanning may displace that running lower-priority load.

Critical demand is never shed by the model. If critical_w exceeds cap_w, all flexible loads are off and critical_deficit_w reports the shortfall. modeled_demand_w retains critical demand, so it can exceed cap. This represents an infeasible requirement, not delivered power or a claim that critical loads are actually supplied. At feasible samples flexible power never exceeds cap_w-critical_w. Energy is the rectangular sum of flexible watts*step_seconds/3600 in Wh, not a tariff saving, demand-charge model or revenue forecast.

## Applicability and source ledger

Original synthetic planning policy, not validated site controls or an ISO dispatch rule. No intra-step dynamics, inrush, ramp rates, thermal limits, communications delay, protection coordination, minimum uptime, power-factor/voltage constraints, equipment cycling wear, backup supply, economics or physical validation. Declared criticality, cap and power are scenario assumptions. Do not use the output to operate equipment. Treat sub-step cap violations as unknown.

Primary process context reviewed 2026-12-15: https://www.energy.gov/cmei/femp/federal-demand-flexibility , demand flexibility basics and load reduction sections. DOE describes reducing non-essential load and distinguishes load shift from reduction. It does not prescribe this priority/delay/hysteresis algorithm or certify this simulator. Source read and linked; no source text, figures, datasets or code redistributed. No upstream data refresh claimed; no third-party dependency added.

Eight new synthetic tests cover priority, restart boundary, running/start hysteresis, explicit critical shortfall, deterministic tie order, immutability, zero-delay behavior, invalid types/schema, cap invariants and actual CLI exits 0/1/2. Combined product suite: 85 tests passed locally. Public-byte and hosted-CI evidence lives in .agent/engineering-status.json.
