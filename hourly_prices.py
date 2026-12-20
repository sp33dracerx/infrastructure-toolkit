"""Validate an original offline hourly-price CSV schema. MIT; no network access."""
import argparse
import csv
import datetime as dt
from decimal import Decimal
import io
import json
import re
import sys
from readiness import MAX_INPUT_BYTES


def validate(text):
    if not isinstance(text, str) or len(text) > MAX_INPUT_BYTES:
        raise ValueError('CSV text required within 4 MiB')
    try:
        if len(text.encode('utf-8')) > MAX_INPUT_BYTES:
            raise ValueError('CSV exceeds 4 MiB')
        reader = csv.reader(io.StringIO(text, newline=''), strict=True)
        if next(reader, None) != ['interval_end_utc', 'node', 'price_usd_per_mwh']:
            raise ValueError('unsupported CSV header')
        seen, nodes, times, prices = set(), set(), set(), []
        for row in reader:
            if len(row) != 3 or len(seen) >= 100000:
                raise ValueError('invalid row width or row limit')
            stamp, node, price = row
            if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00Z', stamp) is None:
                raise ValueError('invalid UTC hour-ending timestamp')
            dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))
            if re.fullmatch(r'[A-Za-z0-9_.-]{1,64}', node) is None:
                raise ValueError('invalid node identifier')
            if re.fullmatch(r'-?(0|[1-9][0-9]{0,8})(\.[0-9]{1,6})?', price) is None:
                raise ValueError('invalid fixed-point price')
            key = (stamp, node)
            if key in seen:
                raise ValueError('duplicate node and interval')
            seen.add(key)
            nodes.add(node)
            times.add(stamp)
            prices.append(Decimal(price))
        if not seen:
            raise ValueError('at least one price row required')
        return {'schema_version': 1, 'rows': len(seen), 'nodes': len(nodes),
                'intervals': len(times), 'first_interval_end_utc': min(times),
                'last_interval_end_utc': max(times),
                'price_min_usd_per_mwh': format(min(prices) or Decimal(0), '.6f'),
                'price_max_usd_per_mwh': format(max(prices) or Decimal(0), '.6f'),
                'coverage_verified': False, 'source_authenticity_verified': False,
                'freshness_verified': False, 'network_access': False}
    except (csv.Error, UnicodeError, ValueError) as exc:
        raise ValueError('invalid hourly-price CSV') from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 CSV, maximum 4 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input too large')
        result = validate(raw.decode('utf-8'))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid hourly-price input\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
