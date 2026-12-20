"""Offline Modbus register-map layout checks; no device access. MIT."""
import argparse
import json
import math
import sys

from readiness import MAX_INPUT_BYTES, _identifier, _unique_object

WIDTHS = {"u16": 1, "s16": 1, "u32": 2, "s32": 2, "f32": 2}
FIELDS = {"id", "device", "table", "address", "type", "word_order", "scale", "offset", "unit"}


def _finite(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def validate(plan):
    """Return sorted declared layout, or reject the entire map on any error.

    Type, word order, unit and affine scale are assertions, not device validation.
    Addresses are literal zero-based PDU offsets, never reference-number labels.
    """
    if not isinstance(plan, dict) or set(plan) != {"points"}:
        raise ValueError("map must contain exactly points")
    points = plan["points"]
    if not isinstance(points, list) or not 1 <= len(points) <= 10000:
        raise ValueError("points must be a list of 1..10000 records")
    ids = set()
    rows = []
    for point in points:
        if not isinstance(point, dict) or set(point) != FIELDS:
            raise ValueError("point fields must be " + ", ".join(sorted(FIELDS)))
        key = point["id"]
        if not _identifier(key) or key in ids:
            raise ValueError("invalid or duplicate point id")
        ids.add(key)
        if not _identifier(point["device"]):
            raise ValueError("device must be an ASCII identifier of 1..64 characters")
        table = point["table"]
        if not isinstance(table, str) or table not in ("holding", "input"):
            raise ValueError("table must be holding or input")
        kind = point["type"]
        if not isinstance(kind, str) or kind not in WIDTHS:
            raise ValueError("type must be u16, s16, u32, s32 or f32")
        width = WIDTHS[kind]
        address = point["address"]
        if type(address) is not int or not 0 <= address <= 65536-width:
            raise ValueError("address/span must fit zero-based registers 0..65535")
        order = point["word_order"]
        if not isinstance(order, str) or order not in (("single",) if width == 1 else ("big", "little")):
            raise ValueError("word_order must be single for 16-bit, big or little for 32-bit")
        if not _finite(point["scale"]) or point["scale"] == 0 or not _finite(point["offset"]):
            raise ValueError("scale must be finite and nonzero; offset must be finite")
        unit = point["unit"]
        if not (isinstance(unit, str) and 1 <= len(unit) <= 64 and unit.strip() == unit
                and all(c.isprintable() for c in unit)):
            raise ValueError("unit must be 1..64 printable characters without surrounding whitespace")
        rows.append(dict(point, width_registers=width, end_address=address+width-1,
                         read_function=3 if table == "holding" else 4))
    rows.sort(key=lambda row: (row["device"], row["table"], row["address"], row["id"]))
    previous = None
    for row in rows:
        if (previous is not None and (row["device"], row["table"]) ==
                (previous["device"], previous["table"]) and row["address"] <= previous["end_address"]):
            raise ValueError("overlapping points: " + previous["id"] + ", " + row["id"])
        previous = row
    return {"points": rows, "address_convention": "zero_based_pdu_register",
            "device_access": False, "mapping_verified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", help="UTF-8 JSON map file (maximum 4 MiB)")
    args = parser.parse_args(argv)
    try:
        with open(args.map, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("map exceeds 4 MiB")
        plan = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
        result = validate(plan)
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "error: invalid or unreadable Modbus map\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
