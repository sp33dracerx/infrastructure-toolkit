"""Offline sensible heat uncertainty with explicit SI inputs and semantics. MIT."""
import argparse
import json
import math
from cooling import balance, finite


KEYS = ('density_kg_m3', 'cp_kj_kg_k', 'flow_m3h', 'delta_t_k')


def estimate(*, mode, density_kg_m3, cp_kj_kg_k, flow_m3h, delta_t_k,
             u_density_kg_m3, u_cp_kj_kg_k, u_flow_m3h, u_delta_t_k,
             properties_note, independent=False):
    """Uncertainties are absolute half-widths or standard deviations, never percent."""
    if mode not in ('interval', 'standard') or type(independent) is not bool:
        raise ValueError('choose interval or standard mode and a boolean independence assertion')
    if (mode == 'standard') != independent:
        raise ValueError('standard mode requires independent=True; interval mode requires False')
    values = [finite(x, k) for x, k in zip(
        (density_kg_m3, cp_kj_kg_k, flow_m3h, delta_t_k), KEYS)]
    uncertainties = [finite(x, 'u_' + k, allow_zero=True) for x, k in zip(
        (u_density_kg_m3, u_cp_kj_kg_k, u_flow_m3h, u_delta_t_k), KEYS)]

    def heat(xs):
        return balance(**dict(zip(KEYS, xs)), properties_note=properties_note)['heat_kw']

    nominal = heat(values)
    result = {'mode': mode, 'heat_kw': nominal, 'properties_note': properties_note.strip(),
              'inputs': dict(zip(KEYS, values)),
              'absolute_input_uncertainties': dict(zip(KEYS, uncertainties)),
              'equipment_authorization': 'none'}
    if mode == 'interval':
        if any(u >= x for x, u in zip(values, uncertainties)):
            raise ValueError('interval half-widths must be smaller than each positive nominal input')
        result.update(lower_heat_kw=heat([x - u for x, u in zip(values, uncertainties)]),
                      upper_heat_kw=heat([x + u for x, u in zip(values, uncertainties)]),
                      interpretation='endpoint estimates over a positive input box; no probability assigned')
    else:
        ratios = [u / x for x, u in zip(values, uncertainties)]
        combined = nominal * math.hypot(*ratios)
        if (not math.isfinite(combined) or any(u > 0 and r == 0 for u, r in zip(uncertainties, ratios))
                or (any(uncertainties) and combined == 0)):
            raise ValueError('uncertainty calculation exceeds finite range or underflows')
        result.update(combined_standard_uncertainty_kw=combined,
                      interpretation='first-order propagation with asserted independent inputs; no coverage probability')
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
