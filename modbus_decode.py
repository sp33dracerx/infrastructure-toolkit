"""Offline declared register-value decoding, never device access. MIT."""
import argparse
import json
import math
import struct
import sys

from modbus_map import validate
from readiness import MAX_INPUT_BYTES, _identifier, _unique_object

FORMATS = {"u16": "H", "s16": "h", "u32": "I", "s32": "i", "f32": "f"}


def decode(document):
    """Decode one complete synthetic/captured sample per declared point.

    Words are unsigned 16-bit integers in ascending register-address order.
    Reject the whole input if any point, sample or result is invalid.
    """
    if not isinstance(document, dict) or set(document) != {"map", "samples"}:
        raise ValueError("document must contain exactly map and samples")
    points = validate(document["map"])["points"]
    samples = document["samples"]
    if not isinstance(samples, list) or len(samples) != len(points):
        raise ValueError("samples must contain exactly one record per point")
    by_id = {}
    widths = {p["id"]: p["width_registers"] for p in points}
    for sample in samples:
        if not isinstance(sample, dict) or set(sample) != {"id", "words"}:
            raise ValueError("sample fields must be id and words")
        key = sample["id"]
        if not _identifier(key) or key not in widths or key in by_id:
            raise ValueError("unknown, invalid or duplicate sample id")
        words = sample["words"]
        if not isinstance(words, list) or len(words) != widths[key]:
            raise ValueError("word count does not match point width")
        if any(type(w) is not int or not 0 <= w <= 65535 for w in words):
            raise ValueError("words must be unsigned 16-bit integers, no booleans")
        by_id[key] = words
    rows = []
    for point in points:
        words = by_id[point["id"]]
        ordered = list(reversed(words)) if point["word_order"] == "little" else words
        raw = struct.unpack(">" + FORMATS[point["type"]],
                            b"".join(w.to_bytes(2, "big") for w in ordered))[0]
        try:
            value = raw * point["scale"] + point["offset"]
            finite = math.isfinite(raw) and math.isfinite(value)
        except OverflowError:
            finite = False
        if not finite:
            raise ValueError("nonfinite raw or scaled value: " + point["id"])
        rows.append(dict(point, words=list(words), raw_value=raw, value=value))
    return {"points": rows, "device_access": False, "mapping_verified": False,
            "sample_authenticity_verified": False, "sample_simultaneity_verified": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="UTF-8 JSON map and samples, maximum 4 MiB")
    args = parser.parse_args(argv)
    try:
        with open(args.document, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("document exceeds 4 MiB")
        result = decode(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, "error: " + str(exc) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
