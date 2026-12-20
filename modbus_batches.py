"""Offline Modbus read-span planning over declared maps. Original MIT code."""
import argparse
import json
import sys
from modbus_map import validate
from readiness import MAX_INPUT_BYTES, _unique_object


def plan_reads(document):
    if not isinstance(document, dict) or set(document) != {'map', 'max_registers', 'max_gap'}:
        raise ValueError('plan requires exactly map, max_registers and max_gap')
    maximum, gap = document['max_registers'], document['max_gap']
    if type(maximum) is not int or not 1 <= maximum <= 125:
        raise ValueError('max_registers must be an integer in 1..125')
    if type(gap) is not int or not 0 <= gap <= 124:
        raise ValueError('max_gap must be an integer in 0..124')
    points = validate(document['map'])['points']
    if any(p['width_registers'] > maximum for p in points):
        raise ValueError('a point exceeds max_registers; points are never split')
    batches = []
    for point in points:
        current = batches[-1] if batches else None
        if (current is None or (current['device'], current['table']) != (point['device'], point['table'])
                or point['address'] - (current['address'] + current['quantity']) > gap
                or point['end_address'] - current['address'] + 1 > maximum):
            current = dict(device=point['device'], table=point['table'], read_function=point['read_function'],
                           address=point['address'], quantity=0, gap_registers=0, points=[])
            batches.append(current)
        current['quantity'] = point['end_address'] - current['address'] + 1
        current['points'].append(dict(point, request_offset_registers=point['address']-current['address']))
        current['gap_registers'] = current['quantity'] - sum(p['width_registers'] for p in current['points'])
    return dict(schema_version=1, batches=batches, max_registers=maximum, max_gap=gap,
                address_convention='zero_based_pdu_register', device_access=False, mapping_verified=False,
                gap_readability_verified=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='UTF-8 JSON, maximum 4 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('plan exceeds 4 MiB')
        result = plan_reads(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable Modbus batch plan\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
