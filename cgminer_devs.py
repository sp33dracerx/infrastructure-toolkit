"""Offline upstream cgminer DEVS normalization. Original MIT code."""
import argparse
import json
import math
import sys
from cgminer_summary import _integer, _single
from readiness import MAX_INPUT_BYTES, _unique_object


def normalize(document, *, include_counters=False):
    """Normalize a fixture, optionally retaining reported counts with unknown epoch."""
    if type(include_counters) is not bool:
        raise ValueError("include_counters must be boolean")
    if not isinstance(document, dict) or type(document.get("id")) is not int or document["id"] != 1:
        raise ValueError("complete direct response id=1 required")
    status = _single(document, "STATUS")
    if status.get("STATUS") != "S" or type(status.get("Code")) is not int or status["Code"] != 9:
        raise ValueError("successful DEVS Code 9 required")
    when = _integer(status.get("When"), "When")
    devices = document.get("DEVS")
    if not isinstance(devices, list) or not 1 <= len(devices) <= 4096:
        raise ValueError("DEVS must contain 1..4096 devices")
    rows, seen = [], set()
    for device in devices:
        if not isinstance(device, dict):
            raise ValueError("device must be an object")
        kinds = [kind for kind in ("ASC", "PGA") if kind in device]
        if len(kinds) != 1 or "GPU" in device or "GHS av" in device:
            raise ValueError("exactly one ASC/PGA dialect required; GHS/GPU unsupported")
        kind = kinds[0]
        index = _integer(device[kind], kind, 2**31-1)
        key = (kind, index)
        if key in seen:
            raise ValueError("duplicate device kind/index")
        seen.add(key)
        state, enabled = device.get("Status"), device.get("Enabled")
        if state not in ("Alive", "Sick", "Dead", "NoStart", "Initialising", "Unknown") or enabled not in ("Y", "N"):
            raise ValueError("unsupported Status or Enabled label")
        rate = device.get("MHS av")
        try:
            valid = type(rate) in (int, float) and math.isfinite(rate) and rate >= 0
            hashes = rate * 1000000.0 if valid else float("nan")
            valid = valid and math.isfinite(hashes)
            temperature = device.get("Temperature")
            valid_temp = temperature is None or (type(temperature) in (int, float) and math.isfinite(temperature))
        except OverflowError:
            valid = valid_temp = False
        if not valid or not valid_temp:
            raise ValueError("invalid rate/temperature or numerical overflow")
        rows.append({"kind": kind, "index": index, "reported_status": state,
                     "reported_enabled": enabled == "Y", "hashrate_average_hps": hashes,
                     "temperature_reported": temperature, "temperature_unit": None,
                     "temperature_semantics_verified": False, "power_w": None})
        if include_counters:
            rows[-1]["counters"] = {
                name: _integer(device[field], field) if field in device else None
                for field, name in (("Accepted", "accepted_shares"),
                                    ("Rejected", "rejected_shares"),
                                    ("Hardware Errors", "hardware_errors"))}
            rows[-1]["counters"]["reset_epoch"] = None
    return {"schema_version": 1, "dialect": "cgminer-devs-mhs",
            "devices": sorted(rows, key=lambda row: (row["kind"], row["index"])),
            "source_request_time_unix_seconds": when, "freshness_verified": False,
            "authenticity_verified": False, "device_access": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", help="local UTF-8 JSON, at most 4 MiB")
    parser.add_argument("--include-counters", action="store_true",
                        help="include reported per-device counts; missing values/reset epoch unknown")
    args = parser.parse_args(argv)
    try:
        with open(args.response, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("response exceeds 4 MiB")
        result = normalize(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object),
                           include_counters=args.include_counters)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, "error: " + str(exc) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
