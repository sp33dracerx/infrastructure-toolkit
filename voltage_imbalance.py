"""Offline line-to-line RMS maximum-deviation metric. Original MIT; no controls."""
import argparse
import json
import math
import sys
from cooling import finite
from readiness import MAX_INPUT_BYTES, _unique_object


def calculate(document):
    keys = {'v_ab_v', 'v_bc_v', 'v_ca_v'}
    if not isinstance(document, dict) or set(document) != keys:
        raise ValueError('require exactly v_ab_v, v_bc_v and v_ca_v')
    voltages = {k: finite(document[k], k) for k in sorted(keys)}
    scale = max(voltages.values())
    normalized = [v/scale for v in voltages.values()]
    if any(v == 0 for v in normalized):
        raise ValueError('voltage ratio exceeds numerical range')
    # Normalize first so three large, finite inputs do not overflow their sum.
    mean = math.fsum(normalized)/3
    deviation = max(abs(v-mean) for v in normalized)
    average = scale*mean
    maximum = scale*deviation
    percent = 100*(deviation/mean)
    if not all(math.isfinite(v) for v in (average, maximum, percent)) or average <= 0 or (deviation > 0 and maximum == 0):
        raise ValueError('result exceeds numerical range')
    return dict(schema_version=1, metric='line_rms_max_deviation_from_average',
                inputs_v=voltages, average_v=average, max_deviation_v=maximum,
                max_deviation_percent=percent, negative_sequence_calculated=False,
                measurement_verified=False, physical_consistency_verified=False,
                equipment_access=False)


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
        parser.exit(2, 'error: invalid or unreadable voltage imbalance document\n')
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
