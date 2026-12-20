"""Offline declared Modbus batch words, never protocol transport. Original MIT."""
import argparse
import json
import sys

from modbus_batches import plan_reads
from modbus_decode import decode
from readiness import MAX_INPUT_BYTES, _unique_object

IDENTITY = ('device', 'table', 'address', 'quantity')


def extract(document):
    """Regenerate a plan, match complete batch words, then decode whole points."""
    if not isinstance(document, dict) or set(document) != {'plan', 'responses'}:
        raise ValueError('document requires exactly plan and responses')
    batches = plan_reads(document['plan'])['batches']
    responses = document['responses']
    if not isinstance(responses, list) or len(responses) != len(batches):
        raise ValueError('responses must contain exactly one record per planned batch')
    expected = {tuple(b[k] for k in IDENTITY): b for b in batches}
    received = {}
    for row in responses:
        if not isinstance(row, dict) or set(row) != set(IDENTITY) | {'words'}:
            raise ValueError('response fields must be device, table, address, quantity and words')
        if (not isinstance(row['device'], str) or not isinstance(row['table'], str)
                or type(row['address']) is not int or type(row['quantity']) is not int):
            raise ValueError('response identity has invalid types')
        key = tuple(row[k] for k in IDENTITY)
        if key not in expected or key in received:
            raise ValueError('unknown or duplicate batch identity')
        words = row['words']
        if not isinstance(words, list) or len(words) != row['quantity']:
            raise ValueError('returned word count must equal planned quantity including gaps')
        if any(type(w) is not int or not 0 <= w <= 65535 for w in words):
            raise ValueError('every word must be an unsigned 16-bit integer, no booleans')
        received[key] = words
    samples = []
    for batch in batches:
        words = received[tuple(batch[k] for k in IDENTITY)]
        for point in batch['points']:
            start = point['request_offset_registers']
            samples.append(dict(id=point['id'], words=words[start:start+point['width_registers']]))
    result = decode(dict(map=document['plan']['map'], samples=samples))
    return dict(result, schema_version=1, batch_count=len(batches),
                batch_identity_convention='declared_device_table_zero_based_address_quantity',
                gap_readability_verified=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='UTF-8 JSON plan and responses, maximum 4 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('document exceeds 4 MiB')
        result = extract(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable Modbus responses\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
