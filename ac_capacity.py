"""Offline sinusoidal AC current budget. Original MIT code."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def budget(document):
    fields = {"phases", "voltage_reference", "voltage_v", "real_power_kw", "power_factor", "usable_current_a"}
    if not isinstance(document, dict) or set(document) != fields:
        raise ValueError("document must contain exactly the documented fields")
    phases = document["phases"]
    if type(phases) is not int or phases not in (1, 3):
        raise ValueError("phases must be integer 1 or 3")
    reference = "across_load" if phases == 1 else "line_to_line"
    if document["voltage_reference"] != reference:
        raise ValueError("voltage_reference must be " + reference)
    voltage = finite(document["voltage_v"], "voltage_v")
    power = finite(document["real_power_kw"], "real_power_kw", allow_zero=True)
    pf = finite(document["power_factor"], "power_factor")
    rating = finite(document["usable_current_a"], "usable_current_a")
    if pf > 1:
        raise ValueError("power_factor must be in (0,1]")
    factor = 1 if phases == 1 else math.sqrt(3)
    va_per_amp = factor * voltage
    kva = power / pf
    current = (kva / va_per_amp) * 1000 if math.isfinite(va_per_amp) and va_per_amp > 0 else math.inf
    capacity_kw = (va_per_amp / 1000) * rating * pf
    utilization = current / rating
    results = {"apparent_power_kva": kva, "line_current_a": current,
               "usable_real_power_kw_at_input_pf": capacity_kw,
               "current_headroom_a": rating - current, "utilization_fraction": utilization}
    if not all(math.isfinite(x) for x in results.values()) or capacity_kw <= 0 or (power > 0 and (kva <= 0 or current <= 0 or utilization <= 0)):
        raise ValueError("result exceeds finite numerical range or underflows")
    return {"schema_version": 1, **document, **results, "within_supplied_rating": current <= rating,
            "rating_verified": False, "code_compliance_verified": False, "equipment_access": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="local UTF-8 JSON, maximum 4 MiB")
    args = parser.parse_args(argv)
    try:
        with open(args.document, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("document exceeds 4 MiB")
        result = budget(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "error: invalid or unreadable AC scenario\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
