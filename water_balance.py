"""Offline fill-spill-withdraw tank accounting, original MIT. No actuation."""
import argparse
import json
import sys
from readiness import MAX_INPUT_BYTES, _unique_object


def _integer(value, lower, upper, name):
    if type(value) is not int or not lower <= value <= upper:
        raise ValueError(name + ' must be an integer in ' + str(lower) + '..' + str(upper))
    return value


def simulate(document):
    if not isinstance(document, dict) or set(document) != {'capacity_l', 'initial_l', 'pump_l_s', 'intervals'}:
        raise ValueError('document requires exactly capacity_l, initial_l, pump_l_s and intervals')
    capacity = _integer(document['capacity_l'], 0, 10**12, 'capacity_l')
    stored = _integer(document['initial_l'], 0, capacity, 'initial_l')
    pump = _integer(document['pump_l_s'], 0, 10**6, 'pump_l_s')
    intervals = document['intervals']
    if not isinstance(intervals, list) or not 1 <= len(intervals) <= 10000:
        raise ValueError('intervals must contain 1..10000 records')
    rows = []
    totals = dict(inflow_l=0, demand_l=0, served_l=0, unmet_l=0, overflow_l=0)
    for ordinal, row in enumerate(intervals):
        fields = {'seconds', 'inflow_l', 'demand_l'}
        if not isinstance(row, dict) or set(row) not in (fields, fields | {'pump_available'}):
            raise ValueError('interval requires seconds, inflow_l, demand_l and optional pump_available')
        seconds = _integer(row['seconds'], 1, 86400, 'seconds')
        inflow = _integer(row['inflow_l'], 0, 10**12, 'inflow_l')
        demand = _integer(row['demand_l'], 0, 10**12, 'demand_l')
        pump_available = row.get('pump_available', True)
        if type(pump_available) is not bool:
            raise ValueError('pump_available must be a boolean')
        pump_limit = pump*seconds if pump_available else 0
        initial = stored
        overflow = max(0, stored+inflow-capacity)
        available = min(capacity, stored+inflow)
        served = min(available, demand, pump_limit)
        stored = available-served
        values = dict(inflow_l=inflow, demand_l=demand, served_l=served,
                      unmet_l=demand-served, overflow_l=overflow)
        if initial+inflow != stored+served+overflow or not 0 <= stored <= capacity:
            raise ValueError('internal water conservation failure')
        rows.append(dict(values, index=ordinal, seconds=seconds, initial_l=initial,
                         final_l=stored, pump_limit_l=pump_limit))
        if 'pump_available' in row:
            rows[-1]['pump_available'] = pump_available
        for key in totals:
            totals[key] += values[key]
    if document['initial_l']+totals['inflow_l'] != stored+totals['served_l']+totals['overflow_l']:
        raise ValueError('internal cumulative conservation failure')
    return dict(schema_version=1, policy='fill_spill_then_withdraw', capacity_l=capacity,
                initial_l=document['initial_l'], pump_l_s=pump, final_l=stored,
                intervals=rows, totals=totals, all_demand_served=totals['unmet_l']==0,
                equipment_access=False, actuation=False, physical_validation=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='UTF-8 JSON, maximum 4 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('document exceeds 4 MiB')
        result = simulate(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable water balance document\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
