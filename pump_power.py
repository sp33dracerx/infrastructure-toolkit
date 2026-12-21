"""Offline positive-duty pump power balance, original MIT code."""
import argparse
import json
import math
import sys
from readiness import MAX_INPUT_BYTES, _unique_object

FIELDS = {'flow_m3_s', 'head_m', 'density_kg_m3', 'gravity_m_s2',
          'pump_efficiency', 'motor_efficiency', 'drive_efficiency'}


def calculate(document):
    if not isinstance(document, dict) or set(document) != FIELDS:
        raise ValueError('input requires exactly ' + ', '.join(sorted(FIELDS)))
    values = {}
    for key, raw in document.items():
        if type(raw) not in (int, float):
            raise ValueError('all inputs must be numeric, no booleans')
        try:
            value = float(raw)
        except OverflowError as exc:
            raise ValueError('input outside finite numeric range') from exc
        if not math.isfinite(value) or value < 0:
            raise ValueError('inputs must be finite and nonnegative')
        if key not in ('flow_m3_s', 'head_m') and value == 0:
            raise ValueError('density, gravity and efficiencies must be positive')
        if key.endswith('_efficiency') and value > 1:
            raise ValueError('efficiencies must be fractions in (0,1]')
        values[key] = value
    result = dict(schema_version=1, inputs=values, hydraulic_w=0.0, shaft_w=None,
                  motor_input_w=None, electrical_input_w=None, pump_loss_w=None,
                  motor_loss_w=None, drive_loss_w=None, total_loss_w=None,
                  state='not_estimated_zero_hydraulic_duty', equipment_access=False,
                  operating_point_verified=False, equipment_suitability_verified=False)
    if values['flow_m3_s'] == 0 or values['head_m'] == 0:
        return result
    power = values['density_kg_m3']
    for factor in ('gravity_m_s2', 'flow_m3_s', 'head_m'):
        power *= values[factor]
        if not math.isfinite(power) or power <= 0:
            raise ValueError('hydraulic arithmetic overflow or underflow')
    stages = [power]
    for key in ('pump_efficiency', 'motor_efficiency', 'drive_efficiency'):
        power /= values[key]
        if not math.isfinite(power) or power <= 0:
            raise ValueError('power arithmetic overflow or underflow')
        stages.append(power)
    hydraulic, shaft, motor, electrical = stages
    return dict(result, state='estimated_positive_duty', hydraulic_w=hydraulic, shaft_w=shaft,
                motor_input_w=motor, electrical_input_w=electrical,
                pump_loss_w=shaft-hydraulic, motor_loss_w=motor-shaft,
                drive_loss_w=electrical-motor, total_loss_w=electrical-hydraulic)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='UTF-8 JSON SI inputs, maximum 4 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('document exceeds 4 MiB')
        result = calculate(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable pump-power document\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
