"""Offline single-phase sensible-heat balance with explicit fluid properties."""
import argparse
import json
import math


def finite(value, name, allow_zero=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f'{name} must be a finite number')
    try:
        value = float(value)
    except OverflowError:
        raise ValueError(f'{name} exceeds numerical range') from None
    if not math.isfinite(value) or value < 0 or (value == 0 and not allow_zero):
        raise ValueError(f'{name} must be finite and positive (zero allowed for heat/flow)')
    return value


def balance(*, density_kg_m3, cp_kj_kg_k, delta_t_k, properties_note,
            flow_m3h=None, heat_kw=None):
    """Solve P = rho * Vdot * cp * deltaT; supply exactly one of flow or heat.

    delta_t_k is a positive magnitude, not an absolute temperature. Properties
    must describe the actual fluid, concentration and temperature interval.
    """
    rho = finite(density_kg_m3, 'density_kg_m3')
    cp = finite(cp_kj_kg_k, 'cp_kj_kg_k')
    dt = finite(delta_t_k, 'delta_t_k')
    if not isinstance(properties_note, str) or not properties_note.strip() or len(properties_note) > 2000:
        raise ValueError('properties_note must be nonempty text up to 2000 characters')
    if (flow_m3h is None) == (heat_kw is None):
        raise ValueError('provide exactly one of flow_m3h or heat_kw')
    capacity = cp * dt
    if not math.isfinite(capacity) or capacity <= 0:
        raise ValueError('heat-capacity product exceeds numerical range')
    if flow_m3h is not None:
        flow = finite(flow_m3h, 'flow_m3h', allow_zero=True)
        mass = (flow / 3600) * rho
        heat = mass * capacity
        nonzero = flow > 0
    else:
        heat = finite(heat_kw, 'heat_kw', allow_zero=True)
        mass = heat / capacity
        flow = (mass / rho) * 3600
        nonzero = heat > 0
    if any(not math.isfinite(x) or x < 0 or (nonzero and x == 0) for x in (flow, mass, heat)):
        raise ValueError('result exceeds finite calculation range or underflows')
    return {
        'model': 'steady single-phase sensible-heat balance',
        'heat_kw': heat, 'flow_m3h': flow, 'mass_flow_kg_s': mass,
        'density_kg_m3': rho, 'cp_kj_kg_k': cp, 'delta_t_k': dt,
        'properties_note': properties_note.strip(),
        'limitations': [
            'User-supplied properties are recorded, not verified by this tool.',
            'Assumes representative constant properties and steady single-phase flow.',
            'No latent heat, equipment capacity, pressure drop or safe operating envelope is established.',
            'Fluid temperatures, composition and property validity must be checked separately.'],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('density-kg-m3', 'cp-kj-kg-k', 'delta-t-k'):
        p.add_argument('--' + name, required=True, type=float)
    p.add_argument('--properties-note', required=True)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--flow-m3h', type=float)
    group.add_argument('--heat-kw', type=float)
    try:
        result = balance(**vars(p.parse_args()))
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
