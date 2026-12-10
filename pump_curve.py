"""Bounded piecewise-linear pump / quadratic-system intersection; SI units only."""
import argparse
import json
import math


def number(x, name, positive=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError(f'{name} must be a finite number')
    try:
        x = float(x)
    except OverflowError:
        raise ValueError(f'{name} is outside numerical range') from None
    if not math.isfinite(x) or x < 0 or (positive and x == 0):
        raise ValueError(f'{name} must be finite and nonnegative (positive for speed ratio)')
    return x


def solve(points, static_head_m, resistance, speed_ratio=1.0):
    """points = [[Q_m3h, H_m], ...]; resistance has units m/(m3/h)^2.

    Accept strictly increasing Q and strictly decreasing H only. Scale the
    supplied baseline curve by Q*r, H*r*r; never extrapolate beyond it.
    """
    static = number(static_head_m, 'static_head_m')
    k = number(resistance, 'resistance')
    r = number(speed_ratio, 'speed_ratio', positive=True)
    if not isinstance(points, (list, tuple)) or not 2 <= len(points) <= 10000:
        raise ValueError('provide 2..10000 curve points')
    curve = []
    for p in points:
        if not isinstance(p, (list, tuple)) or len(p) != 2:
            raise ValueError('each point must contain exactly [flow_m3h, head_m]')
        q, h = number(p[0], 'flow'), number(p[1], 'head')
        qs, hs = q * r, (h * r) * r
        if not math.isfinite(qs) or not math.isfinite(hs):
            raise ValueError('scaled curve exceeds numerical range')
        if (q > 0 and qs == 0) or (h > 0 and hs == 0):
            raise ValueError('scaled curve underflow')
        if curve and (qs <= curve[-1][0] or hs >= curve[-1][1]):
            raise ValueError('flow must strictly increase and head strictly decrease')
        curve.append((qs, hs))

    def system(q):
        value = static + (k * q) * q
        if not math.isfinite(value):
            raise ValueError('system head exceeds numerical range')
        return value

    result = {'model': 'piecewise-linear pump / static-plus-quadratic system',
              'flow_unit': 'm3/h', 'head_unit': 'm', 'speed_ratio': r,
              'flow_domain_m3h': [curve[0][0], curve[-1][0]],
              'limitations': ['Interpolation of supplied points only; no extrapolation.',
                  'No power, energy savings, NPSH or safe operating range is established.']}
    # With monotone curves the residual is strictly decreasing, so at most one root exists.
    residuals = [h - system(q) for q, h in curve]
    if residuals[0] < 0 or residuals[-1] > 0:
        return dict(result, status='no_intersection_in_domain', operating_point=None)
    for i in range(len(curve) - 1):
        if residuals[i] >= 0 and residuals[i+1] <= 0:
            qa, ha = curve[i]
            qb, hb = curve[i+1]
            lo, hi = qa, qb
            def pump(q):
                return ha + (hb - ha) * ((q - qa) / (qb - qa))
            if residuals[i] == 0:
                q = qa
            elif residuals[i+1] == 0:
                q = qb
            else:
                for _ in range(100):
                    q = lo + (hi - lo) / 2
                    if pump(q) > system(q):
                        lo = q
                    else:
                        hi = q
                q = lo + (hi - lo) / 2
            ph, sh = pump(q), system(q)
            if not math.isclose(ph, sh, rel_tol=1e-10, abs_tol=1e-12):
                raise ValueError('intersection cannot be resolved to head tolerance')
            return dict(result, status='zero_flow_boundary' if q == 0 else 'intersection',
                        operating_point={'flow_m3h': q, 'pump_head_m': ph,
                                         'system_head_m': sh, 'head_residual_m': ph-sh})
    raise ValueError('no resolvable bracket')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--points', required=True, help='JSON array of [flow_m3h, head_m] pairs')
    p.add_argument('--static-head-m', type=float, required=True)
    p.add_argument('--resistance', type=float, required=True, help='m/(m3/h)^2')
    p.add_argument('--speed-ratio', type=float, default=1.0)
    args = p.parse_args()
    try:
        result = solve(json.loads(args.points), args.static_head_m, args.resistance, args.speed_ratio)
    except (ValueError, TypeError, OverflowError, RecursionError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
