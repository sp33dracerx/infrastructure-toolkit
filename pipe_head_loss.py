"""Offline full circular pipe loss with caller-declared Darcy factor. Original MIT."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def _positive_result(value):
    if not math.isfinite(value) or value <= 0:
        raise ValueError('positive intermediate exceeds numerical range')
    return value


def calculate(document):
    keys = {'internal_diameter_m', 'length_m', 'flow_m3_s', 'gravity_m_s2',
            'darcy_friction_factor', 'minor_loss_coefficient'}
    if not isinstance(document, dict) or set(document) != keys:
        raise ValueError('invalid explicit-Darcy pipe-loss schema')
    v = {k: finite(document[k], k, allow_zero=k in
                   ('length_m', 'flow_m3_s', 'minor_loss_coefficient')) for k in sorted(keys)}
    velocity = major = minor = 0.0
    if v['flow_m3_s'] > 0:
        # Reject lost nonzero intermediates instead of reporting false zero losses.
        speed_ratio = _positive_result(v['flow_m3_s']/v['internal_diameter_m'])
        velocity = _positive_result(_positive_result(speed_ratio/v['internal_diameter_m'])*(4/math.pi))
        velocity_head = _positive_result(_positive_result(velocity/2)*velocity)
        velocity_head = _positive_result(velocity_head/v['gravity_m_s2'])
        if v['length_m'] > 0:
            ratio = _positive_result(v['length_m']/v['internal_diameter_m'])
            major = _positive_result(_positive_result(v['darcy_friction_factor']*ratio)*velocity_head)
        if v['minor_loss_coefficient'] > 0:
            minor = _positive_result(v['minor_loss_coefficient']*velocity_head)
    total = major+minor
    if not math.isfinite(total):
        raise ValueError('total loss exceeds numerical range')
    return dict(schema_version=1, inputs=v, velocity_m_s=velocity, major_loss_m=major,
                minor_loss_m=minor, total_loss_m=total, friction_convention='Darcy',
                coefficients_verified=False, flow_regime_verified=False,
                pump_suitability_verified=False, equipment_access=False)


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
        parser.exit(2, 'error: invalid or unreadable pipe-loss document\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
