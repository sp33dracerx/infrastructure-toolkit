"""Offline hash/power energy intensity for one declared snapshot. Original MIT."""
import argparse
import json
import math
import sys
from readiness import MAX_INPUT_BYTES, _identifier, _unique_object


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


def calculate_fleet(document):
    """Ratio of paired sums over declared disjoint, same-interval AC readings."""
    keys = {'members', 'matched_interval', 'disjoint_power', 'power_boundary'}
    if not isinstance(document, dict) or set(document) != keys:
        raise ValueError('invalid fleet schema')
    matched, disjoint = document['matched_interval'], document['disjoint_power']
    boundary = document['power_boundary']
    if type(matched) is not bool or type(disjoint) is not bool or boundary not in ('miner_ac', 'site_ac'):
        raise ValueError('explicit interval, disjoint power and AC boundary required')
    members = document['members']
    if not isinstance(members, list) or not 1 <= len(members) <= 4096:
        raise ValueError('members must contain 1..4096 records')
    ids, excluded, hashes, powers = set(), [], [], []
    for row in members:
        if not isinstance(row, dict) or set(row) != {'id', 'hashrate_th_s', 'power_w'} or not _identifier(row['id']):
            raise ValueError('invalid fleet member')
        if row['id'] in ids:
            raise ValueError('duplicate member id')
        ids.add(row['id'])
        h, p = _reading(row['hashrate_th_s']), _reading(row['power_w'])
        if h is None or p is None:
            excluded.append(row['id'])
        else:
            hashes.append(h); powers.append(p)
    try:
        h = math.fsum(hashes) if hashes else None
        p = math.fsum(powers) if powers else None
    except OverflowError as exc:
        raise ValueError('unrepresentable fleet totals') from exc
    ratio = None
    if not matched:
        status = 'unmatched_interval'
    elif not disjoint:
        status = 'power_overlap_unknown'
    elif h is None:
        status = 'unavailable'
    elif h == 0 or p == 0:
        status = 'zero_both' if h == 0 and p == 0 else 'zero_hashrate' if h == 0 else 'zero_power'
    else:
        ratio = p / h
        if not math.isfinite(ratio) or ratio == 0:
            raise ValueError('unrepresentable positive fleet ratio')
        status = 'partial' if excluded else 'complete'
    return dict(schema_version=1, status=status, member_count=len(members), included_count=len(hashes),
                excluded_ids=sorted(excluded), coverage_complete=not excluded,
                hashrate_th_s=h, power_w=p, observed_joules_per_th=ratio,
                joules_per_th=ratio if not excluded else None,
                matched_interval=matched, disjoint_power=disjoint, power_boundary=boundary,
                measurements_verified=False, interval_match_verified=False,
                power_disjointness_verified=False, device_access=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 JSON, maximum4MiB')
    parser.add_argument('--fleet', action='store_true', help='roll up paired fleet readings with explicit coverage')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input limit')
        document = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object)
        result = calculate_fleet(document) if args.fleet else calculate(document)
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable efficiency snapshot\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
