"""Offline interval waste-heat planning balance. Original MIT code."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _identifier, _unique_object


def plan(document):
    if not isinstance(document, dict) or set(document) != {"intervals"}:
        raise ValueError("document must contain only intervals")
    intervals = document["intervals"]
    if not isinstance(intervals, list) or not 1 <= len(intervals) <= 8784:
        raise ValueError("intervals must contain 1..8784 rows")
    rows, seen = [], set()
    for row in intervals:
        if not isinstance(row, dict) or set(row) != {"id", "hours", "mining_kw", "heat_fraction", "recovery_fraction", "demand_kw", "parasitic_kw"}:
            raise ValueError("invalid interval fields")
        key = row["id"]
        if not _identifier(key) or key in seen:
            raise ValueError("invalid or duplicate interval id")
        seen.add(key)
        values = {k: finite(v, k, allow_zero=k != "hours") for k, v in row.items() if k != "id"}
        if any(values[k] > 1 for k in ("heat_fraction", "recovery_fraction")):
            raise ValueError("fractions must be in [0,1]")
        hours = values["hours"]
        source = values["mining_kw"] * values["heat_fraction"]
        potential = source * values["recovery_fraction"]
        served = min(potential, values["demand_kw"])
        energy = {"mining_kwh": values["mining_kw"] * hours,
                  "parasitic_kwh": values["parasitic_kw"] * hours,
                  "source_heat_kwh": source * hours,
                  "recoverable_heat_kwh": potential * hours,
                  "served_heat_kwh": served * hours,
                  "unused_recoverable_kwh": (potential - served) * hours,
                  "unrecovered_source_kwh": (source - potential) * hours,
                  "unmet_heat_kwh": (values["demand_kw"] - served) * hours}
        if not all(math.isfinite(v) for v in energy.values()):
            raise ValueError("energy exceeds finite numerical range")
        rows.append({"id": key, "hours": hours, **energy})
    try:
        hours = math.fsum(r["hours"] for r in rows)
        totals = {k: math.fsum(r[k] for r in rows) for k in energy}
        totals["total_electric_kwh"] = totals["mining_kwh"] + totals["parasitic_kwh"]
    except OverflowError:
        raise ValueError("aggregate exceeds finite numerical range") from None
    if hours > 8784 or not all(math.isfinite(v) for v in totals.values()):
        raise ValueError("aggregate hours exceed 8784 or totals are nonfinite")
    return {"schema_version": 1, "hours": hours, "intervals": rows, "totals": totals,
            "temperature_suitability_verified": False, "equipment_access": False,
            "heat_storage_modeled": False, "savings_verified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="local UTF-8 JSON, maximum 4 MiB")
    args = parser.parse_args(argv)
    try:
        with open(args.document, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("document exceeds 4 MiB")
        result = plan(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "error: invalid or unreadable waste-heat document\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
