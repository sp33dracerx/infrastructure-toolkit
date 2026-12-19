"""Compare two offline declared fleet snapshots. Original MIT code."""
import argparse
import datetime as dt
import json
import re
import sys
from cgminer_summary import _integer
from readiness import MAX_INPUT_BYTES, _identifier, _unique_object


def _snapshot(value, include_hardware_errors=False):
    if not isinstance(value, dict) or set(value) != {"observed_at", "devices"}:
        raise ValueError("snapshot fields must be observed_at and devices")
    stamp = value["observed_at"]
    pattern = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?(Z|\+00:00)"
    if not isinstance(stamp, str) or re.fullmatch(pattern, stamp) is None:
        raise ValueError("observed_at must be full UTC timestamp, at most six fractional digits")
    instant = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    devices = value["devices"]
    if not isinstance(devices, list) or len(devices) > 4096:
        raise ValueError("devices must be a list of at most 4096 entries")
    indexed = {}
    for row in devices:
        required = {"id", "generation", "counter_epoch", "accepted", "rejected"}
        allowed = required | ({"hardware_errors"} if include_hardware_errors else set())
        if not isinstance(row, dict) or not required <= set(row) <= allowed:
            raise ValueError("invalid device fields")
        if not all(_identifier(row[key]) for key in ("id", "generation", "counter_epoch")):
            raise ValueError("identity declarations must be 1..64 ASCII identifier characters")
        if row["id"] in indexed:
            raise ValueError("duplicate device id")
        for key in ("accepted", "rejected"):
            _integer(row[key], key)
        if include_hardware_errors and row.get("hardware_errors") is not None:
            _integer(row["hardware_errors"], "hardware_errors")
        indexed[row["id"]] = row
    return instant, indexed


def compare(document, *, include_hardware_errors=False, maximum_elapsed_microseconds=None):
    if type(include_hardware_errors) is not bool:
        raise ValueError("include_hardware_errors must be boolean")
    if maximum_elapsed_microseconds is not None:
        _integer(maximum_elapsed_microseconds, "maximum_elapsed_microseconds")
        if maximum_elapsed_microseconds == 0:
            raise ValueError("maximum_elapsed_microseconds must be positive")
    if not isinstance(document, dict) or set(document) != {"before", "after"}:
        raise ValueError("document fields must be before and after")
    start, before = _snapshot(document["before"], include_hardware_errors)
    end, after = _snapshot(document["after"], include_hardware_errors)
    delta = end - start
    elapsed_us = (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
    if elapsed_us <= 0:
        raise ValueError("after must be strictly later than before")
    if maximum_elapsed_microseconds is not None and elapsed_us > maximum_elapsed_microseconds:
        raise ValueError("snapshot interval exceeds maximum_elapsed_microseconds")
    rows = []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if old is None:
            state = "added"
        elif new is None:
            state = "absent_after"
        elif old["generation"] != new["generation"]:
            state = "replaced"
        elif old["counter_epoch"] != new["counter_epoch"]:
            state = "declared_reset"
        elif any(new[k] < old[k] for k in ("accepted", "rejected")):
            state = "counter_decreased"
        else:
            state = "compared"
        rows.append({"id": key, "state": state,
                     "accepted_delta": new["accepted"] - old["accepted"] if state == "compared" else None,
                     "rejected_delta": new["rejected"] - old["rejected"] if state == "compared" else None})
        if include_hardware_errors:
            hardware_state, hardware_delta = state, None
            if state == "compared":
                previous, current = old.get("hardware_errors"), new.get("hardware_errors")
                if previous is None or current is None:
                    hardware_state = "unknown"
                elif current < previous:
                    hardware_state = "counter_decreased"
                else:
                    hardware_delta = current - previous
            rows[-1].update(hardware_errors_state=hardware_state,
                            hardware_errors_delta=hardware_delta)
    return {"schema_version": 1, "elapsed_microseconds": elapsed_us, "devices": rows,
            "identity_verified": False, "timestamps_verified": False,
            "counter_continuity_verified": False, "device_access": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="local UTF-8 JSON, maximum 4 MiB")
    parser.add_argument("--include-hardware-errors", action="store_true",
                        help="compare optional declared hardware counts with explicit unknowns")
    parser.add_argument("--maximum-elapsed-microseconds", type=int, default=None,
                        help="optional positive integer interval limit, at most 2^63-1")
    args = parser.parse_args(argv)
    try:
        with open(args.document, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("document exceeds 4 MiB")
        result = compare(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object),
                         include_hardware_errors=args.include_hardware_errors,
                         maximum_elapsed_microseconds=args.maximum_elapsed_microseconds)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, "error: " + str(exc) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
