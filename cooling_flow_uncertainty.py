"""Offline inverse sensible-heat flow uncertainty, explicit SI inputs. MIT."""
import argparse
import json
import math
from fractions import Fraction
from cooling import balance, finite

KEYS = ('heat_kw', 'density_kg_m3', 'cp_kj_kg_k', 'delta_t_k')


def estimate(*, mode, heat_kw, density_kg_m3, cp_kj_kg_k, delta_t_k,
             u_heat_kw, u_density_kg_m3, u_cp_kj_kg_k, u_delta_t_k,
             properties_note, independent=False, heat_delta_t_correlation=None,
             properties_independent=False):
    """Positive nominals; u means absolute half-width or standard uncertainty."""
    if mode not in ('interval', 'standard') or type(independent) is not bool:
        raise ValueError('choose interval or standard mode and boolean independence')
    if type(properties_independent) is not bool:
        raise ValueError('properties_independent must be boolean')
    correlated = heat_delta_t_correlation is not None
    if correlated:
        r = heat_delta_t_correlation
        if isinstance(r, bool) or not isinstance(r, (int, float)):
            raise ValueError('correlation must be a finite number in [-1,1]')
        try:
            r = float(r)
        except OverflowError:
            raise ValueError('correlation exceeds numerical range') from None
        if not math.isfinite(r) or not -1 <= r <= 1:
            raise ValueError('correlation must be a finite number in [-1,1]')
        if mode != 'standard' or independent or not properties_independent:
            raise ValueError('correlation requires standard mode, properties_independent=True and independent=False')
    elif properties_independent:
        raise ValueError('properties independence requires explicit correlation')
    if not correlated and (mode == 'standard') != independent:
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
        relative = math.hypot(*ratios)
        if correlated:
            a, b = ratios[0], ratios[3]
            residual = a-r*b
            exact_cancellation = False
            if r == 1 and math.isfinite(a) and math.isfinite(b):
                # Subtract exact ratios of the already-validated binary floats.
                difference = (Fraction(uncertainties[0])/Fraction(values[0])
                              - Fraction(uncertainties[3])/Fraction(values[3]))
                residual = float(difference)
                exact_cancellation = difference == 0
            # Quotient derivatives have opposite signs: a^2+b^2-2*r*a*b.
            relative = math.hypot(ratios[1], ratios[2], residual,
                                  b*math.sqrt((1-r)*(1+r)))
        if (correlated and relative == 0 and any(uncertainties) and
                not (r == 1 and exact_cancellation and not any(ratios[1:3]))):
            raise ValueError('correlated uncertainty underflows without exact cancellation')
        combined = nominal * relative
        if (not math.isfinite(combined)
                or any(u > 0 and r == 0 for u, r in zip(uncertainties, ratios))
                or ((relative > 0 if correlated else any(uncertainties)) and combined == 0)):
            raise ValueError('uncertainty calculation exceeds finite range or underflows')
        result.update(combined_standard_uncertainty_m3h=combined,
                      interpretation='first-order independent-input propagation; no coverage probability')
        if correlated:
            result.update(heat_delta_t_correlation=r, properties_independent=True,
                          interpretation='first-order heat/delta-T correlation; other input pairs asserted independent; no coverage probability')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('interval', 'standard'), required=True)
    parser.add_argument('--independent', action='store_true')
    parser.add_argument('--heat-delta-t-correlation', type=float)
    parser.add_argument('--properties-independent', action='store_true')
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
