"""Offline upstream cgminer POOLS normalization. Original MIT code."""
import argparse
import json
import sys
from cgminer_summary import _integer, _single
from readiness import MAX_INPUT_BYTES, _unique_object

COUNTERS = {'Accepted': 'accepted_shares', 'Rejected': 'rejected_shares',
            'Stale': 'stale_shares'}


def normalize(document):
    """Return an allowlisted snapshot, never connection or worker identifiers."""
    if not isinstance(document, dict) or type(document.get('id')) is not int or document['id'] != 1:
        raise ValueError('complete direct response id=1 required')
    status = _single(document, 'STATUS')
    if status.get('STATUS') != 'S' or type(status.get('Code')) is not int or status['Code'] != 7:
        raise ValueError('successful POOLS Code 7 required')
    when = _integer(status.get('When'), 'When')
    pools = document.get('POOLS')
    if not isinstance(pools, list) or not 1 <= len(pools) <= 4096:
        raise ValueError('POOLS must contain 1..4096 records')
    rows, seen = [], set()
    for pool in pools:
        if not isinstance(pool, dict):
            raise ValueError('pool must be an object')
        index = _integer(pool.get('POOL'), 'POOL', 2**31-1)
        state = pool.get('Status')
        if not isinstance(state, str) or state not in ('Alive', 'Dead', 'Disabled', 'Rejecting', 'Unknown'):
            raise ValueError('unsupported pool Status')
        if index in seen:
            raise ValueError('duplicate pool index')
        seen.add(index)
        row = {'pool_index': index, 'reported_status': state}
        for field, output in COUNTERS.items():
            row[output] = _integer(pool[field], field) if field in pool else None
        rows.append(row)
    return {'schema_version': 1, 'dialect': 'cgminer-pools',
            'pools': sorted(rows, key=lambda row: row['pool_index']),
            'source_request_time_unix_seconds': when, 'measurement_time': None,
            'freshness_verified': False, 'authenticity_verified': False,
            'device_access': False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('response', help='local UTF-8 JSON, at most 4 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.response, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('response exceeds byte limit')
        result = normalize(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        # Error details and JSON keys can contain private capture data.
        parser.exit(2, 'error: invalid or unreadable local POOLS response\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
