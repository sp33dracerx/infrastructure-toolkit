"""Offline synchronous speed and signed slip; no equipment suitability validation."""
import argparse
import json
import math
import sys
import readiness


def calculate(document):
    if not isinstance(document, dict) or set(document) != {'frequency_hz', 'poles', 'rotor_rpm'}:
        raise ValueError('expected frequency_hz, poles, rotor_rpm')
    poles = document['poles']
    if type(poles) is not int or not 2 <= poles <= 1024 or poles % 2:
        raise ValueError('poles must be an even integer 2..1024')
    values = []
    for key in ('frequency_hz', 'rotor_rpm'):
        value = document[key]
        if type(value) not in (int, float):
            raise ValueError('numeric inputs required')
        try:
            value = float(value)
        except OverflowError:
            raise ValueError('numeric range exceeded') from None
        if not math.isfinite(value):
            raise ValueError('finite inputs required')
        values.append(value)
    frequency, rotor = values
    if frequency <= 0:
        raise ValueError('frequency_hz must be positive')
    synchronous = frequency * (120.0 / poles)
    if not math.isfinite(synchronous) or synchronous <= 0:
        raise ValueError('synchronous speed outside numeric range')
    difference = synchronous - rotor
    slip = difference / synchronous
    percent = 100.0 * slip
    if not all(math.isfinite(x) for x in (difference, slip, percent)):
        raise ValueError('result outside numeric range')
    return {'synchronous_rpm': synchronous, 'rotor_rpm': rotor,
            'slip_rpm': difference, 'slip_fraction': slip, 'slip_percent': percent,
            'frequency_hz': frequency, 'poles': poles,
            'direction_convention': 'positive rotor speed follows positive rotating field',
            'equipment_validated': False, 'equipment_authorization': 'none'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    args = parser.parse_args()
    try:
        with open(args.input, 'rb') as stream:
            raw = stream.read(readiness.MAX_INPUT_BYTES + 1)
        if len(raw) > readiness.MAX_INPUT_BYTES:
            raise ValueError('input too large')
        result = calculate(json.loads(raw.decode('utf-8'), object_pairs_hook=readiness._unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable motor-speed input\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
