"""Offline constant-load, constant-fuel-rate generator scenario. Original MIT."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def runtime(document):
    fields = ('usable_fuel_l', 'fuel_l_per_hour', 'available_ac_kw',
              'critical_ac_kw', 'parasitic_ac_kw', 'target_hours')
    if not isinstance(document, dict) or set(document) != set(fields):
        raise ValueError('expected exactly the documented fields')
    v = {k: finite(document[k], k, allow_zero=k in {'usable_fuel_l', 'parasitic_ac_kw'})
         for k in fields}
    load = v['critical_ac_kw'] + v['parasitic_ac_kw']
    fuel_hours = v['usable_fuel_l'] / v['fuel_l_per_hour']
    required = v['fuel_l_per_hour'] * v['target_hours']
    if (not all(math.isfinite(x) for x in (load, fuel_hours, required))
            or required == 0 or (v['usable_fuel_l'] > 0 and fuel_hours == 0)):
        raise ValueError('numerical range exceeded')
    power_ok = load <= v['available_ac_kw']
    hours = min(fuel_hours, v['target_hours']) if power_ok else 0.0
    used = (v['usable_fuel_l'] if fuel_hours <= v['target_hours'] else required) if power_ok else 0.0
    result = dict(total_ac_kw=load, fuel_only_hours=fuel_hours,
                  required_fuel_l_for_target=required, served_hours=hours,
                  unserved_hours=v['target_hours'] - hours, used_fuel_l=used,
                  remaining_fuel_l=max(0.0, v['usable_fuel_l'] - used),
                  served_critical_kwh=v['critical_ac_kw'] * hours,
                  served_parasitic_kwh=v['parasitic_ac_kw'] * hours)
    if not all(math.isfinite(x) for x in result.values()):
        raise ValueError('output range exceeded')
    return dict(schema_version=1, **v, **result, within_power_limit=power_ok,
                status='power_limit' if not power_ok else 'target_met' if hours == v['target_hours'] else 'fuel_exhausted',
                fuel_rate_verified=False, ratings_verified=False,
                transfer_modeled=False, equipment_access=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 JSON, maximum4MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result = runtime(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable generator scenario' + chr(10))
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
