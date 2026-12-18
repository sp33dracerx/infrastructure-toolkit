"""Offline static-reservoir NPSH-available head balance. Original MIT; no controls."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def calculate(document):
    keys = {'surface_pressure_pa_abs', 'vapor_pressure_pa_abs', 'density_kg_m3',
            'gravity_m_s2', 'surface_elevation_m', 'suction_loss_m'}
    if not isinstance(document, dict) or set(document) != keys:
        raise ValueError('invalid static-reservoir NPSH schema')
    values = {k: finite(document[k], k, allow_zero=k in ('vapor_pressure_pa_abs', 'suction_loss_m'))
              for k in sorted(keys) if k != 'surface_elevation_m'}
    elevation = document['surface_elevation_m']
    if isinstance(elevation, bool) or not isinstance(elevation, (int, float)):
        raise ValueError('surface elevation must be signed finite meters')
    try:
        elevation = float(elevation)
    except OverflowError:
        raise ValueError('elevation exceeds numerical range') from None
    if not math.isfinite(elevation):
        raise ValueError('surface elevation must be signed finite meters')
    values['surface_elevation_m'] = elevation
    margin = values['surface_pressure_pa_abs']-values['vapor_pressure_pa_abs']
    head = (margin/values['density_kg_m3'])/values['gravity_m_s2']
    if not math.isfinite(head) or (margin != 0 and head == 0):
        raise ValueError('pressure head exceeds numerical range')
    try:
        available = math.fsum((head, elevation, -values['suction_loss_m']))
    except OverflowError:
        raise ValueError('head sum exceeds numerical range') from None
    if not math.isfinite(available):
        raise ValueError('head sum exceeds numerical range')
    return dict(schema_version=1, inputs=values, pressure_head_margin_m=head,
                npsha_m=available, model='static_supply_reservoir',
                npsh_required_known=False, pump_suitability_verified=False,
                properties_verified=False, equipment_access=False)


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
        parser.exit(2, 'error: invalid or unreadable NPSH document\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
