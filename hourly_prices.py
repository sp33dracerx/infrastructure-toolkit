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


def _hour(stamp):
    if not isinstance(stamp, str) or re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00Z', stamp) is None:
        raise ValueError('invalid UTC hourly timestamp')
    return dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))


def validate(text, *, window_start=None, window_end=None, expected_nodes=None):
    if not isinstance(text, str) or len(text) > MAX_INPUT_BYTES:
        raise ValueError('CSV text required within 4 MiB')
    try:
        expected, counts = None, {}
        if window_start is not None or window_end is not None:
            start, end = _hour(window_start), _hour(window_end)
            delta = end - start
            expected = delta.days * 24 + delta.seconds // 3600 + 1
            if not 1 <= expected <= 8784:
                raise ValueError('window must contain 1..8784 inclusive hourly endpoints')
        declared = None
        if expected_nodes is not None:
            if expected is None or not isinstance(expected_nodes, list) or not 1 <= len(expected_nodes) <= 4096:
                raise ValueError('expected nodes require a window and list of 1..4096 identifiers')
            if any(not isinstance(node, str) or re.fullmatch(r'[A-Za-z0-9_.-]{1,64}', node) is None for node in expected_nodes):
                raise ValueError('invalid expected node identifier')
            declared = set(expected_nodes)
            if len(declared) != len(expected_nodes):
                raise ValueError('duplicate expected node')
            counts = dict.fromkeys(declared, 0)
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
            instant = _hour(stamp)
            if expected is not None and not start <= instant <= end:
                raise ValueError('row outside declared window')
            if re.fullmatch(r'[A-Za-z0-9_.-]{1,64}', node) is None:
                raise ValueError('invalid node identifier')
            if declared is not None and node not in declared:
                raise ValueError('unexpected node')
            if re.fullmatch(r'-?(0|[1-9][0-9]{0,8})(\.[0-9]{1,6})?', price) is None:
                raise ValueError('invalid fixed-point price')
            key = (stamp, node)
            if key in seen:
                raise ValueError('duplicate node and interval')
            seen.add(key)
            nodes.add(node)
            times.add(stamp)
            prices.append(Decimal(price))
            if expected is not None:
                counts[node] = counts.get(node, 0) + 1
        if not seen and declared is None:
            raise ValueError('at least one price row required')
        result = {'schema_version': 1, 'rows': len(seen), 'nodes': len(nodes),
                'intervals': len(times), 'first_interval_end_utc': min(times) if times else None,
                'last_interval_end_utc': max(times) if times else None,
                'price_min_usd_per_mwh': format(min(prices) or Decimal(0), '.6f') if prices else None,
                'price_max_usd_per_mwh': format(max(prices) or Decimal(0), '.6f') if prices else None,
                'coverage_verified': False, 'source_authenticity_verified': False,
                'freshness_verified': False, 'network_access': False}
        if expected is not None:
            result['window'] = {'start_utc': window_start, 'end_utc': window_end,
                                'expected_hours_per_observed_node': expected,
                                'nodes': [{'node': node, 'observed_hours': count,
                                           'missing_hours': expected - count}
                                          for node, count in sorted(counts.items())]}
            if declared is not None:
                result['window']['expected_nodes_declared'] = True
        return result
    except (csv.Error, UnicodeError, ValueError) as exc:
        raise ValueError('invalid hourly-price CSV') from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 CSV, maximum 4 MiB')
    parser.add_argument('--window-start', help='inclusive UTC hour-ending endpoint; requires --window-end')
    parser.add_argument('--window-end', help='inclusive UTC hour-ending endpoint; requires --window-start')
    parser.add_argument('--expected-node', action='append', help='repeat for each declared node; requires a window')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input too large')
        result = validate(raw.decode('utf-8'), window_start=args.window_start, window_end=args.window_end,
                          expected_nodes=args.expected_node)
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid hourly-price input\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
