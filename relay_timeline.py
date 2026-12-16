"""Offline declared relay-event CSV timelines. Original MIT code; no device access."""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
from readiness import MAX_INPUT_BYTES, _identifier

MAX_RECORDS = 10000
HEADER = ["source", "event", "timestamp"]
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?(Z|\+00:00)\Z")


def normalize(raw):
    """Retain all input records; duplicate means equal source, event and UTC instant."""
    if not isinstance(raw, bytes) or len(raw) > MAX_INPUT_BYTES:
        raise ValueError("input must be bytes, at most 4 MiB")
    reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    rows = []
    seen = {}
    try:
        if next(reader, None) != HEADER:
            raise ValueError("header must be exactly source,event,timestamp")
        for number, fields in enumerate(reader, 1):
            if number > MAX_RECORDS:
                raise ValueError("input exceeds 10000 event records")
            if len(fields) != 3:
                raise ValueError("record %d must have three fields" % number)
            source, event, stamp = fields
            if not _identifier(source):
                raise ValueError("record %d source must be 1..64 ASCII identifier characters" % number)
            if not 1 <= len(event) <= 256 or any(not 32 <= ord(c) <= 126 for c in event) or event.isspace():
                raise ValueError("record %d event must be 1..256 printable ASCII characters, not only spaces" % number)
            if UTC.fullmatch(stamp) is None:
                raise ValueError("record %d timestamp requires full UTC syntax, at most six fractional digits" % number)
            instant = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            key = (instant, source, event)
            duplicate = seen.get(key)
            seen.setdefault(key, number)
            rows.append((instant, {"source": source, "event": event,
                                  "timestamp": instant.isoformat(timespec="microseconds").replace("+00:00", "Z"),
                                  "input_timestamp": stamp, "input_record": number,
                                  "duplicate_of": duplicate}))
    except csv.Error as exc:
        raise ValueError("invalid CSV: " + str(exc)) from exc
    if not rows:
        raise ValueError("at least one event record is required")
    rows.sort(key=lambda pair: (pair[0], pair[1]["source"], pair[1]["event"], pair[1]["input_record"]))
    start = rows[0][0]
    for instant, row in rows:
        delta = instant - start
        row["offset_microseconds"] = (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
    return {"schema_version": 1, "input_sha256": hashlib.sha256(raw).hexdigest(),
            "record_count": len(rows), "duplicate_count": len(rows) - len(seen),
            "records": [row for _, row in rows], "timestamps_verified": False,
            "source_identity_verified": False, "causal_order_verified": False,
            "device_access": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="local UTF-8 CSV, maximum 4 MiB")
    args = parser.parse_args(argv)
    try:
        with open(args.document, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        result = normalize(raw)
    except (OSError, ValueError) as exc:
        parser.exit(2, "error: " + str(exc) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
