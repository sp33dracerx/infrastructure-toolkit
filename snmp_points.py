"""Offline caller-declared SNMP point inventory, never device authorization. MIT."""
import argparse
import json
import re
import sys
from snmp_oid import parse_oid

MAX_BYTES = 1024 * 1024
MAX_POINTS = 4096


def evaluate(plan):
    if type(plan) is not dict or set(plan) != {'points'}:
        raise ValueError('inventory requires exactly points')
    points = plan['points']
    if type(points) is not list or not 1 <= len(points) <= MAX_POINTS:
        raise ValueError('points requires 1..4096 records')
    rows, seen, devices = [], set(), set()
    for p in points:
        if type(p) is not dict or set(p) != {'device', 'oid', 'unit'}:
            raise ValueError('unsupported point fields')
        device, unit = p['device'], p['unit']
        if type(device) is not str or not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}', device):
            raise ValueError('invalid device label')
        if (type(unit) is not str or not 1 <= len(unit) <= 64 or unit.strip() != unit
                or any(ord(c) < 32 or ord(c) > 126 for c in unit)):
            raise ValueError('invalid unit label')
        oid = parse_oid(p['oid'])
        key = (device, oid)
        if key in seen:
            raise ValueError('duplicate object within declared device')
        seen.add(key)
        devices.add(device)
        rows.append(dict(p))
    return {'schema_version': 1, 'points': sorted(rows, key=lambda p: (p['device'], parse_oid(p['oid']))),
            'device_count': len(devices), 'units_verified': False,
            'semantic_validation': False, 'network_access': False}


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def _constant(value):
    raise ValueError('nonstandard JSON constant')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_file', help='local UTF-8 JSON, at most 1 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.input_file, 'rb') as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError('input too large')
        result = evaluate(json.loads(raw.decode('utf-8'), object_pairs_hook=_pairs,
                                     parse_constant=_constant))
    except (OSError, ValueError, RecursionError):
        print('error: invalid or unreadable point inventory', file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
