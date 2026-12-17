"""Offline single Modbus TCP03/04 response envelope inspector. Original MIT."""
import argparse
import json
import re
import sys
from modbus_pdu import decode
from readiness import MAX_INPUT_BYTES, _unique_object


def inspect(document):
    """Check one supplied ADU against declared request fields, without network access."""
    keys = {'transaction_id', 'unit_id', 'function', 'quantity', 'adu_hex'}
    if not isinstance(document, dict) or set(document) != keys:
        raise ValueError('expected transaction_id, unit_id, function, quantity, adu_hex')
    tid, uid = document['transaction_id'], document['unit_id']
    if type(tid) is not int or not 0 <= tid <= 65535:
        raise ValueError('transaction_id must be integer0..65535')
    if type(uid) is not int or not 0 <= uid <= 255:
        raise ValueError('unit_id must be integer0..255')
    encoded = document['adu_hex']
    if not isinstance(encoded, str) or not re.fullmatch(r'(?:[0-9A-Fa-f]{2}){9,259}', encoded):
        raise ValueError('read response ADU must be9..259 bytes of contiguous ASCII hex')
    raw = bytes.fromhex(encoded)
    transaction = int.from_bytes(raw[0:2], 'big')
    protocol = int.from_bytes(raw[2:4], 'big')
    length = int.from_bytes(raw[4:6], 'big')
    if protocol != 0 or length != len(raw) - 6:
        raise ValueError('protocol or MBAP length mismatch')
    if transaction != tid or raw[6] != uid:
        raise ValueError('declared transaction or unit mismatch')
    result = decode(dict(function=document['function'], quantity=document['quantity'],
                         pdu_hex=raw[7:].hex()))
    return dict(result, transaction_id=transaction, protocol_id=protocol, length=length,
                unit_id=raw[6], mbap_structure_valid=True, request_fields_match=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 JSON, maximum4MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result = inspect(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable TCP response document\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
