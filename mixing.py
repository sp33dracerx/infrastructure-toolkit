"""Offline two-stream constant-property sensible mixing balance."""
import argparse
from fractions import Fraction
import json
import math
import sys
import readiness


def mix(document):
    if not isinstance(document, dict) or set(document) != {'streams'}:
        raise ValueError('expected streams')
    streams = document['streams']
    if not isinstance(streams, list) or len(streams) != 2:
        raise ValueError('exactly two streams required')
    mass, capacity, temperature = [], [], []
    for stream in streams:
        if not isinstance(stream, dict) or set(stream) != {'mass_kg_s', 'cp_kj_kg_k', 'temperature_c'}:
            raise ValueError('invalid stream fields')
        values = []
        for key in ('mass_kg_s', 'cp_kj_kg_k', 'temperature_c'):
            value = stream[key]
            if type(value) not in (int, float):
                raise ValueError('numeric input required')
            try:
                value = float(value)
            except OverflowError:
                raise ValueError('numeric range exceeded') from None
            if not math.isfinite(value):
                raise ValueError('finite input required')
            values.append(value)
        m, cp, t = values
        if m < 0 or cp <= 0 or t < -273.15:
            raise ValueError('invalid flow, heat capacity or Celsius temperature')
        mass.append(Fraction(m))
        capacity.append(Fraction(m) * Fraction(cp))
        temperature.append(Fraction(t))
    total_capacity = sum(capacity)
    if total_capacity == 0:
        raise ValueError('positive total heat-capacity rate required')
    outlet = sum(c * t for c, t in zip(capacity, temperature)) / total_capacity
    # Exact arithmetic on the validated binary floats avoids intermediate overflow.
    def output(value):
        try:
            result = float(value)
        except OverflowError:
            raise ValueError('result outside numeric range') from None
        if not math.isfinite(result) or (value != 0 and result == 0):
            raise ValueError('result outside numeric range')
        return result
    return {'outlet_temperature_c': output(outlet),
            'total_mass_kg_s': output(sum(mass)),
            'heat_capacity_rates_kw_k': [output(c) for c in capacity],
            'total_heat_capacity_rate_kw_k': output(total_capacity),
            'properties_verified': False, 'equipment_authorization': 'none'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    args = parser.parse_args()
    try:
        with open(args.input, 'rb') as stream:
            raw = stream.read(readiness.MAX_INPUT_BYTES + 1)
        if len(raw) > readiness.MAX_INPUT_BYTES:
            raise ValueError('input too large')
        result = mix(json.loads(raw.decode('utf-8'), object_pairs_hook=readiness._unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable mixing input\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
