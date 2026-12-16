# Offline AC current budget

Python3.10+ standard library, repository MIT license. Run from the repository root:


git-style installation: clone this repository and change into its root. Run python ac_capacity.py input.json. Run tests with python -m unittest discover -s tests -v.

Example input.json (all six fields required, no extra fields):

{"phases":1,"voltage_reference":"across_load","voltage_v":240,"real_power_kw":24,"power_factor":0.8,"usable_current_a":150}

This gives30kVA,125A line current and25A headroom. No default derating factor is applied. Usable current is an already determined input, not a breaker/nameplate rating interpreted by this tool. Capacity at the same input PF is28.8kW. An overload returns a negative current headroom and within_supplied_rating=false; a valid scenario still exits0. Invalid input exits2 with an error and no JSON. CLI input is bounded to4MiB UTF-8 JSON; duplicate keys are rejected.

## Contract and assumptions

phases is integer1 or3. For1, voltage_reference must be across_load: RMS voltage across that single load, whether phase-neutral or phase-phase. For3, it must be line_to_line: RMS line-line voltage and balanced three-phase total real electrical input power. Output current is line current, not delta winding current. Voltage and usable_current_a are finite positive numbers; real_power_kw is finite nonnegative and power_factor is in(0,1]. Booleans and numeric strings are rejected.

Assume steady sinusoidal voltage/current and a balanced load in three-phase mode. PF is displacement power factor under this assumption. The arithmetic uses S_kVA=P_kW/PF, I_A=1000*S_kVA/(f*V), and capacity_kW=f*V*usable_A*PF/1000, with f=1 or sqrt(3). Headroom is usable_A-I_A; utilization is I_A/usable_A. Finite calculations can round; exact float comparison determines the rating flag, without tolerance. Extreme nonfinite results and detected underflow are rejected. No motor efficiency conversion: supply electrical input, not shaft output.

No mixed-load aggregation, phase allocation, harmonic/neutral model, inrush, voltage drop, conductor/transformer sizing, protective-device selection, load diversity, thermal limits, continuous-load rule or jurisdiction/code edition is validated. No universal80% factor, installation approval or equipment access. The caller must establish usable ratings and applicability independently; all validation flags remain false.

## Technical provenance and rights

Reviewed2026-12-16: Schneider Electric Electrical Installation Guide, Definition of reactive power, revision oldid29597, page last edited2026-08-05. The Useful formulae/table distinguishes single-phase phase-neutral/phase-phase voltage and balanced three-phase line voltage/current; its sinusoidal assumption bounds this tool.

https://www.electrical-installation.org/enw/index.php?title=Definition_of_reactive_power&oldid=29597

Rights/disclaimer reviewed: https://www.electrical-installation.org/enwiki/Electrical_Installation_Guide:General_disclaimer . Upstream text is CC-BY-SA3.0, with media treated separately and no accuracy guarantee. Only technical facts/formulas inform this original implementation; no upstream text, code, figures or tables are redistributed. No upstream credential, data API, rate-limit contract or live measurement is involved. Tests use original synthetic values; this is offline arithmetic evidence only.
