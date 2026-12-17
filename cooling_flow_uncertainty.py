"""Offline inverse sensible-heat flow uncertainty, explicit SI inputs. MIT."""
import argparse
import json
import math
from cooling import balance, finite

KEYS = ('heat_kw', 'density_kg_m3', 'cp_kj_kg_k', 'delta_t_k')


def estimate(*, mode, heat_kw, density_kg_m3, cp_kj_kg_k, delta_t_k,
             u_heat_kw, u_density_kg_m3, u_cp_kj_kg_k, u_delta_t_k,
             properties_note, independent=False):
    """Positive nominals; u means absolute half-width or standard uncertainty."""
    if mode not in ('interval', 'standard') or type(independent) is not bool:
        raise ValueError('choose interval or standard mode and boolean independence')
    if (mode == 'standard') != independent:
        raise ValueError('standard requires independent=True; interval requires False')
    values = [finite(x, k) for x, k in zip(
        (heat_kw, density_kg_m3, cp_kj_kg_k, delta_t_k), KEYS)]
    uncertainties = [finite(x, 'u_' + k, allow_zero=True) for x, k in zip(
        (u_heat_kw, u_density_kg_m3, u_cp_kj_kg_k, u_delta_t_k), KEYS)]

    def flow(xs):
        return balance(**dict(zip(KEYS, xs)), properties_note=properties_note)['flow_m3h']

    nominal = flow(values)
    result = {'mode': mode, 'flow_m3h': nominal,
              'inputs': dict(zip(KEYS, values)),
              'absolute_input_uncertainties': dict(zip(KEYS, uncertainties)),
              'properties_note': properties_note.strip(), 'equipment_authorization': 'none'}
    if mode == 'interval':
        if any(u >= x for x, u in zip(values, uncertainties)):
            raise ValueError('half-width must be smaller than every positive nominal')
        low = [x - u for x, u in zip(values, uncertainties)]
        high = [x + u for x, u in zip(values, uncertainties)]
        result.update(lower_flow_m3h=flow([low[0], *high[1:]]),
                      upper_flow_m3h=flow([high[0], *low[1:]]),
                      interpretation='positive-box endpoint estimates; no probability assigned')
    else:
        ratios = [u / x for x, u in zip(values, uncertainties)]
        combined = nominal * math.hypot(*ratios)
        if (not math.isfinite(combined)
                or any(u > 0 and r == 0 for u, r in zip(uncertainties, ratios))
                or (any(uncertainties) and combined == 0)):
            raise ValueError('uncertainty calculation exceeds finite range or underflows')
        result.update(combined_standard_uncertainty_m3h=combined,
                      interpretation='first-order independent-input propagation; no coverage probability')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('interval', 'standard'), required=True)
    parser.add_argument('--independent', action='store_true')
    parser.add_argument('--properties-note', required=True)
    for key in KEYS:
        parser.add_argument('--' + key.replace('_', '-'), required=True, type=float)
        parser.add_argument('--u-' + key.replace('_', '-'), required=True, type=float)
    try:
        result = estimate(**vars(parser.parse_args()))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
