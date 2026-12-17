"""Offline whole-unit spare-parts planning, without purchasing or dispatch."""
import argparse
import json
import sys
import readiness


def plan(document):
    if not isinstance(document, dict) or set(document) != {'items'}:
        raise ValueError('expected items')
    items = document['items']
    if not isinstance(items, list) or not 1 <= len(items) <= 10000:
        raise ValueError('items must contain 1..10000 records')
    fields = {'on_hand', 'reserved', 'on_order', 'lead_time_demand', 'safety_stock', 'pack_size'}
    seen, rows = set(), []
    for item in items:
        if not isinstance(item, dict) or set(item) != fields | {'id'}:
            raise ValueError('invalid item fields')
        key = item['id']
        if not readiness._identifier(key) or key in seen:
            raise ValueError('invalid or duplicate item id')
        seen.add(key)
        for field in fields:
            value = item[field]
            minimum = 1 if field == 'pack_size' else 0
            if type(value) is not int or not minimum <= value <= 10**12:
                raise ValueError('invalid whole-unit quantity')
        available = item['on_hand'] - item['reserved']
        position = available + item['on_order']
        target = item['lead_time_demand'] + item['safety_stock']
        need = max(0, target - position)
        pack = item['pack_size']
        suggested = ((need + pack - 1) // pack) * pack
        rows.append({'id': key, 'available_now': max(0, available),
                     'uncovered_reservations_now': max(0, -available),
                     'inventory_position': position, 'target_position': target,
                     'lead_time_demand_shortfall': max(0, item['lead_time_demand'] - position),
                     'unrounded_reorder': need, 'suggested_reorder': suggested,
                     'pack_excess': suggested - need,
                     'projected_position_after_reorder': position + suggested})
    rows.sort(key=lambda row: row['id'])
    return {'items': rows, 'planning_only': True, 'stock_verified': False,
            'arrival_timing_verified': False, 'orders_placed': False,
            'equipment_authorization': 'none'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    args = parser.parse_args()
    try:
        with open(args.input, 'rb') as stream:
            raw = stream.read(readiness.MAX_INPUT_BYTES + 1)
        if len(raw) > readiness.MAX_INPUT_BYTES:
            raise ValueError('input too large')
        result = plan(json.loads(raw.decode('utf-8'), object_pairs_hook=readiness._unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable parts-stock input\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
