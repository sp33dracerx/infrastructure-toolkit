"""Offline BACnet object-identifier bit-field arithmetic (MIT)."""
import argparse
import json
import re
import sys


def _integer(value, maximum):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError('invalid identifier field')
    return value


def encode(object_type, instance):
    """Pack raw 10-bit type and 22-bit instance, without semantic validation."""
    return (_integer(object_type, 1023) << 22) | _integer(instance, 4194303)


def decode(value):
    """Split a raw unsigned 32-bit identifier into numeric fields."""
    value = _integer(value, 4294967295)
    return {'object_type': value >> 22, 'instance': value & 4194303}


def _decimal(text):
    if not re.fullmatch(r'(0|[1-9][0-9]{0,9})', text):
        raise argparse.ArgumentTypeError('expected canonical unsigned decimal')
    return int(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode', required=True)
    pack = sub.add_parser('encode')
    pack.add_argument('object_type', type=_decimal)
    pack.add_argument('instance', type=_decimal)
    split = sub.add_parser('decode')
    split.add_argument('value', type=_decimal)
    args = parser.parse_args(argv)
    try:
        value = encode(args.object_type, args.instance) if args.mode == 'encode' else args.value
        fields = decode(value)
    except ValueError:
        print('error: invalid identifier field', file=sys.stderr)
        return 2
    print(json.dumps({'schema_version': 1, **fields, 'value': value,
                      'contents_hex': value.to_bytes(4, 'big').hex(),
                      'semantic_validation': False, 'network_access': False}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
