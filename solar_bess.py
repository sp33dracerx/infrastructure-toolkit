"""Offline AC-bus interval balance. Original MIT code; no equipment dispatch."""
import argparse
from datetime import datetime, timedelta, timezone
from fractions import Fraction as F
import json
import math
import re
import sys
from readiness import MAX_INPUT_BYTES, _unique_object


def integer(value, name, maximum, minimum=0):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(name + " must be an integer within documented bounds")
    return value


def utc_start(value):
    """Parse the bounded whole-second UTC subset used by this model."""
    if not isinstance(value, str) or len(value) != 20 or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        raise ValueError("start_utc must use YYYY-MM-DDTHH:MM:SSZ")
    return datetime.fromisoformat(value[:-1]).replace(tzinfo=timezone.utc)


def simulate(plan):
    fields = {"capacity_wh", "initial_wh", "charge_w", "discharge_w", "charge_efficiency_bp", "discharge_efficiency_bp", "intervals"}
    if not isinstance(plan, dict) or set(plan) != fields:
        raise ValueError("plan must contain exactly the documented fields")
    cap = integer(plan["capacity_wh"], "capacity_wh", 10**12)
    stored = F(integer(plan["initial_wh"], "initial_wh", cap))
    charge_w = integer(plan["charge_w"], "charge_w", 10**9)
    discharge_w = integer(plan["discharge_w"], "discharge_w", 10**9)
    ec = F(integer(plan["charge_efficiency_bp"], "charge_efficiency_bp", 10000, 1), 10000)
    ed = F(integer(plan["discharge_efficiency_bp"], "discharge_efficiency_bp", 10000, 1), 10000)
    intervals = plan["intervals"]
    if not isinstance(intervals, list) or not 1 <= len(intervals) <= 10000:
        raise ValueError("intervals must contain 1..10000 records")
    rows = []
    timestamped = isinstance(intervals[0], dict) and "start_utc" in intervals[0]
    previous_end = None
    for index, item in enumerate(intervals, 1):
        required = {"seconds", "solar_w", "critical_w", "mining_w"}
        if not isinstance(item, dict) or not required <= set(item) <= required | {"reserve_wh", "start_utc"}:
            raise ValueError("invalid interval fields")
        if ("start_utc" in item) != timestamped:
            raise ValueError("start_utc must be present in every interval or omitted in all")
        reserve = integer(item.get("reserve_wh", 0), "reserve_wh", cap)
        seconds = integer(item["seconds"], "seconds", 86400, 1)
        timing = {}
        if timestamped:
            start = utc_start(item["start_utc"])
            if previous_end is not None and start != previous_end:
                raise ValueError("interval start must equal the preceding interval end")
            try:
                previous_end = start + timedelta(seconds=seconds)
            except OverflowError as exc:
                raise ValueError("interval end exceeds supported calendar range") from exc
            timing = {"start_utc": item["start_utc"],
                      "end_utc": previous_end.isoformat(timespec="seconds").replace("+00:00", "Z")}
        hours = F(seconds, 3600)
        solar, critical, mining = [F(integer(item[k], k, 10**9)) * hours for k in ("solar_w", "critical_w", "mining_w")]
        before = stored
        discharge = min(max(F(0), critical + mining - solar), discharge_w * hours, max(F(0), stored - reserve) * ed)
        available = solar + discharge
        served_critical = min(critical, available)
        served_mining = min(mining, available - served_critical)
        surplus = max(F(0), solar - critical - mining)
        charge = min(surplus, charge_w * hours, (cap - stored) / ec)
        stored += charge * ec - discharge / ed
        values = {"solar_wh": solar, "critical_wh": critical, "mining_wh": mining,
                  "served_critical_wh": served_critical, "served_mining_wh": served_mining,
                  "unserved_critical_wh": critical - served_critical, "unserved_mining_wh": mining - served_mining,
                  "charge_ac_wh": charge, "discharge_ac_wh": discharge, "curtailed_solar_wh": surplus - charge,
                  "conversion_loss_wh": charge * (1 - ec) + discharge * (1 / ed - 1),
                  "initial_stored_wh": before, "final_stored_wh": stored}
        if "reserve_wh" in item:
            values.update(reserve_wh=F(reserve), reserve_shortfall_wh=max(F(0), reserve - stored))
        # Exact rational checks precede rounded JSON output.
        assert 0 <= stored <= cap and not (charge and discharge)
        assert solar + discharge == served_critical + served_mining + charge + surplus - charge
        assert before + solar == stored + served_critical + served_mining + surplus - charge + values["conversion_loss_wh"]
        rows.append({"interval": index, **{k: float(v) for k, v in values.items()}, **timing})
    return {"schema_version": 1, "intervals": rows, "final_stored_wh": float(stored),
            "equipment_access": False, "ratings_verified": False, "whole_miner_switching": False}


def summarize(plan):
    """Aggregate validated rounded interval energies; storage values are endpoints."""
    result = simulate(plan)
    rows = result["intervals"]
    energy_fields = ("solar_wh", "critical_wh", "mining_wh", "served_critical_wh",
                     "served_mining_wh", "unserved_critical_wh", "unserved_mining_wh",
                     "charge_ac_wh", "discharge_ac_wh", "curtailed_solar_wh", "conversion_loss_wh")
    return {"schema_version": 1, "interval_count": len(rows),
            "total_seconds": sum(item["seconds"] for item in plan["intervals"]),
            **{key: math.fsum(row[key] for row in rows) for key in energy_fields},
            "initial_stored_wh": rows[0]["initial_stored_wh"],
            "final_stored_wh": rows[-1]["final_stored_wh"],
            "equipment_access": False, "ratings_verified": False, "whole_miner_switching": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="UTF-8 JSON, at most 4 MiB")
    parser.add_argument("--summary", action="store_true", help="report aggregate interval energies and storage endpoints")
    args = parser.parse_args(argv)
    try:
        with open(args.document, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("input exceeds 4 MiB")
        plan = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
        result = summarize(plan) if args.summary else simulate(plan)
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "error: invalid or unreadable solar/BESS plan\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
