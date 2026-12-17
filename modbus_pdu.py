"""Offline Modbus03/04 response PDU inspection. Original MIT; no transport."""
import argparse
import json
import re
import sys
from readiness import MAX_INPUT_BYTES, _unique_object


def decode(document):
    """Match a declared read function/quantity to a single hex response PDU."""
    if not isinstance(document, dict) or set(document) != {'function', 'quantity', 'pdu_hex'}:
        raise ValueError('expected function, quantity and pdu_hex')
    function, quantity, encoded = (document[k] for k in ('function', 'quantity', 'pdu_hex'))
    if type(function) is not int or function not in (3, 4):
        raise ValueError('function must be integer3 or4')
    if type(quantity) is not int or not 1 <= quantity <= 125:
        raise ValueError('quantity must be integer1..125')
    if not isinstance(encoded, str) or not re.fullmatch(r'(?:[0-9A-Fa-f]{2}){2,252}', encoded):
        raise ValueError('PDU must be2..252 bytes of contiguous ASCII hex')
    raw = bytes.fromhex(encoded)
    result = dict(schema_version=1, function=function, quantity=quantity,
                  request_association_verified=False, authenticity_verified=False,
                  device_access=False, transport_validated=False)
    if raw[0] == function + 128:
        if len(raw) != 2:
            raise ValueError('exception PDU requires exactly two bytes')
        return dict(result, status='exception', exception_code=raw[1], words=None)
    if raw[0] != function or raw[1] != quantity * 2 or len(raw) != 2 + quantity * 2:
        raise ValueError('response function, byte count or length mismatch')
    words = [int.from_bytes(raw[i:i+2], 'big') for i in range(2, len(raw), 2)]
    return dict(result, status='normal', exception_code=None, words=words)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='UTF-8 JSON, maximum4MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result = decode(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable response document\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
