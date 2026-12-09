"""Offline fixed-impeller centrifugal-pump corresponding-point estimates."""
import argparse
import json
import math

VERSION = '0.1.0'


def positive(value, name):
    if isinstance(value, bool):
        raise ValueError(f'{name} must be a finite positive number')
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f'{name} must be a finite positive number') from None
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f'{name} must be a finite positive number')
    return value


def estimate(*, rpm_from, rpm_to, flow, head, shaft_kw,
             flow_unit='m3/h', head_unit='m', motor_efficiency=None,
             drive_efficiency=None):
    """Scale corresponding points, not a fixed system's operating point.

    Power scaling assumes unchanged pump efficiency and fluid density.
    Efficiencies, when provided together, describe only the target motor/drive.
    """
    if flow_unit not in ('m3/h', 'L/s', 'US-gpm'):
        raise ValueError('flow_unit must be m3/h, L/s or US-gpm')
    if head_unit not in ('m', 'ft'):
        raise ValueError('head_unit must be m or ft')
    values = {k: positive(v, k) for k, v in dict(
        rpm_from=rpm_from, rpm_to=rpm_to, flow=flow,
        head=head, shaft_kw=shaft_kw).items()}
    if (motor_efficiency is None) != (drive_efficiency is None):
        raise ValueError('provide both motor_efficiency and drive_efficiency')
    efficiencies = None
    if motor_efficiency is not None:
        efficiencies = [positive(motor_efficiency, 'motor_efficiency'),
                        positive(drive_efficiency, 'drive_efficiency')]
        if any(e > 1 for e in efficiencies):
            raise ValueError('efficiencies must be fractions in (0, 1]')
    try:
        ratio = values['rpm_to'] / values['rpm_from']
        scaled = dict(flow=values['flow'] * ratio,
                      head=values['head'] * ratio ** 2,
                      shaft_kw=values['shaft_kw'] * ratio ** 3)
        electrical = (scaled['shaft_kw'] / efficiencies[0] / efficiencies[1]
                      if efficiencies else None)
    except (OverflowError, ZeroDivisionError):
        raise ValueError('input range exceeds finite calculation limits') from None
    computed = [ratio, *scaled.values()] + ([] if electrical is None else [electrical])
    if any(not math.isfinite(v) or v <= 0 for v in computed):
        raise ValueError('input range exceeds finite calculation limits')
    return {
        'version': VERSION,
        'model': 'fixed-impeller corresponding-point affinity estimate',
        'speed_ratio': ratio,
        'target': dict(scaled, rpm=values['rpm_to'], flow_unit=flow_unit,
                       head_unit=head_unit, electrical_input_kw=electrical),
        'assumptions': ['same impeller geometry and fluid density',
                        'unchanged pump efficiency at corresponding points'],
        'limitations': [
            'Not a prediction of the operating point on a fixed system curve.',
            'Static head, pump/system curves and efficiency changes require separate analysis.',
            'No electrical-energy savings or safe operating speed is established.',
            'Frequency alone does not establish actual shaft rpm.',
            'Check manufacturer limits, minimum flow, NPSH and motor cooling separately.'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('rpm-from', 'rpm-to', 'flow', 'head', 'shaft-kw'):
        parser.add_argument('--' + name, type=float, required=True)
    parser.add_argument('--flow-unit', choices=('m3/h', 'L/s', 'US-gpm'), default='m3/h')
    parser.add_argument('--head-unit', choices=('m', 'ft'), default='m')
    parser.add_argument('--motor-efficiency', type=float)
    parser.add_argument('--drive-efficiency', type=float)
    args = parser.parse_args()
    try:
        result = estimate(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
