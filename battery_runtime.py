"""Offline constant-load battery planning balance. Original MIT code."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def runtime(document):
    fields = ("usable_dc_kwh", "discharge_efficiency", "inverter_ac_kw", "critical_ac_kw", "parasitic_ac_kw", "target_hours")
    if not isinstance(document, dict) or set(document) != set(fields):
        raise ValueError("document must contain exactly the documented fields")
    v = {k: finite(document[k], k, allow_zero=k in {"usable_dc_kwh", "parasitic_ac_kw"}) for k in fields}
    eta = v["discharge_efficiency"]
    if eta > 1:
        raise ValueError("discharge_efficiency must be in (0,1]")
    energy = v["usable_dc_kwh"]
    load = v["critical_ac_kw"] + v["parasitic_ac_kw"]
    dc_kw = load / eta
    ac_energy = energy * eta
    energy_hours = ac_energy / load
    required_dc = dc_kw * v["target_hours"]
    derived = (load, dc_kw, ac_energy, energy_hours, required_dc)
    if not all(math.isfinite(x) for x in derived) or required_dc <= 0 or (energy > 0 and (ac_energy == 0 or energy_hours == 0)):
        raise ValueError("result exceeds finite numerical range or underflows")
    power_ok = load <= v["inverter_ac_kw"]
    hours = min(v["target_hours"], energy_hours) if power_ok else 0.0
    used_dc = (energy if energy_hours <= v["target_hours"] else required_dc) if power_ok else 0.0
    status = "inverter_limit" if not power_ok else "target_met" if hours == v["target_hours"] else "energy_exhausted"
    result = {"total_ac_kw": load, "required_dc_kw": dc_kw, "available_ac_kwh": ac_energy,
              "energy_only_hours": energy_hours, "required_dc_kwh_for_target": required_dc,
              "served_hours": hours, "unserved_hours": v["target_hours"] - hours,
              "used_dc_kwh": used_dc, "remaining_dc_kwh": max(0.0, energy - used_dc),
              "served_critical_kwh": v["critical_ac_kw"] * hours,
              "served_parasitic_kwh": v["parasitic_ac_kw"] * hours}
    if not all(math.isfinite(x) for x in result.values()):
        raise ValueError("output exceeds finite numerical range")
    return {"schema_version": 1, **v, **result, "status": status, "within_inverter_limit": power_ok,
            "ratings_verified": False, "equipment_access": False, "transfer_modeled": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="local UTF-8 JSON, maximum 4 MiB")
    args = parser.parse_args(argv)
    try:
        with open(args.document, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("document exceeds 4 MiB")
        result = runtime(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "error: invalid or unreadable battery scenario\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
