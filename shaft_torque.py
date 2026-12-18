"""Offline steady shaft-power/torque magnitude balance. Original MIT; no controls."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def calculate(document):
    if not isinstance(document, dict) or set(document) != {'shaft_kw', 'rpm'}:
        raise ValueError('require exactly shaft_kw and rpm')
    power = finite(document['shaft_kw'], 'shaft_kw', allow_zero=True)
    speed = finite(document['rpm'], 'rpm')
    angular = speed*(math.tau/60)
    # Divide before converting kW to W to avoid avoidable intermediate overflow.
    torque = (power/speed)*(60000/math.tau)
    if not math.isfinite(angular) or angular <= 0 or not math.isfinite(torque) or (power > 0 and torque <= 0):
        raise ValueError('result exceeds numerical range')
    return dict(schema_version=1, shaft_kw=power, rpm=speed,
                angular_speed_rad_s=angular, torque_nm=torque,
                electrical_input_inferred=False, starting_torque_calculated=False,
                measurement_verified=False, equipment_access=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 JSON, maximum4MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result = calculate(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable shaft torque document\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
