"""Offline hash/power energy intensity for one declared snapshot. Original MIT."""
import argparse
import json
import math
import sys
from readiness import MAX_INPUT_BYTES, _unique_object


def _reading(value):
    if value is None:
        return None
    if type(value) not in (int, float):
        raise ValueError('reading must be a number or null')
    try:
        result = float(value)
    except (OverflowError, ValueError):
        raise ValueError('unrepresentable reading') from None
    if not math.isfinite(result) or result < 0:
        raise ValueError('reading must be finite and nonnegative')
    return result


def calculate(document):
    """Return W/(TH/s) = J/TH only for declared matched, positive readings."""
    keys = {'hashrate_th_s', 'power_w', 'matched_interval', 'power_boundary'}
    if not isinstance(document, dict) or set(document) != keys:
        raise ValueError('invalid snapshot schema')
    h, p = _reading(document['hashrate_th_s']), _reading(document['power_w'])
    matched, boundary = document['matched_interval'], document['power_boundary']
    if type(matched) is not bool or not isinstance(boundary, str) or boundary not in ('miner_ac', 'site_ac'):
        raise ValueError('explicit interval assertion and AC boundary required')
    ratio = None
    if h is None or p is None:
        status = 'missing_both' if h is None and p is None else 'missing_hashrate' if h is None else 'missing_power'
    elif not matched:
        status = 'unmatched_interval'
    elif h == 0 or p == 0:
        status = 'zero_both' if h == 0 and p == 0 else 'zero_hashrate' if h == 0 else 'zero_power'
    else:
        ratio = p / h
        if not math.isfinite(ratio) or ratio == 0:
            raise ValueError('unrepresentable positive ratio')
        status = 'calculated'
    return dict(schema_version=1, status=status, joules_per_th=ratio,
                hashrate_th_s=h, power_w=p, matched_interval=matched, power_boundary=boundary,
                measurements_verified=False, interval_match_verified=False, device_access=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 JSON, maximum4MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result = calculate(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable efficiency snapshot\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
