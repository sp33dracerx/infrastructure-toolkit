"""Offline canonical dotted-decimal SMIv2 OID validation (MIT)."""
import argparse
import json
import re
import sys


MAX_ARCS = 128
MAX_ARC = 4294967295
# Root is one digit; remaining 127 arcs have at most ten digits each.
MAX_TEXT = 1 + 127 * 11
_ARC = re.compile(r'(0|[1-9][0-9]{0,9})')


def parse_oid(text):
    """Return numeric arcs; reject noncanonical syntax and SMIv2 bounds.

    Validity here establishes numeric structure only, never an assignment,
    MIB definition, instance, access permission or device compatibility.
    """
    if type(text) is not str or not 3 <= len(text) <= MAX_TEXT:
        raise ValueError('invalid numeric OID')
    parts = text.split('.')
    if not 2 <= len(parts) <= MAX_ARCS:
        raise ValueError('invalid numeric OID')
    if any(_ARC.fullmatch(part) is None for part in parts):
        raise ValueError('invalid numeric OID')
    arcs = tuple(int(part) for part in parts)
    if any(arc > MAX_ARC for arc in arcs):
        raise ValueError('invalid numeric OID')
    if arcs[0] > 2 or (arcs[0] < 2 and arcs[1] > 39):
        raise ValueError('invalid numeric OID')
    return arcs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('oid', help='canonical numeric OID, for example 1.3.6.1')
    args = parser.parse_args(argv)
    try:
        arcs = parse_oid(args.oid)
    except ValueError:
        print('error: invalid numeric OID', file=sys.stderr)
        return 2
    print(json.dumps({'schema_version': 1, 'oid': args.oid, 'arcs': arcs,
                      'arc_count': len(arcs), 'assignment_verified': False,
                      'network_access': False}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
