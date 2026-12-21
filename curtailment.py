"""Offline whole-load curtailment simulation. No live dispatch or equipment writes."""
import argparse
import json
import sys
import readiness


def integer(value, name, low=0, high=10**9):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(name + ' must be a bounded integer')
    return value


def simulate(plan):
    if not isinstance(plan, dict) or set(plan) != {'step_seconds', 'restart_seconds', 'margin_w', 'loads', 'profile'}:
        raise ValueError('invalid plan fields')
    dt = integer(plan['step_seconds'], 'step_seconds', 1, 86400)
    delay = integer(plan['restart_seconds'], 'restart_seconds')
    margin = integer(plan['margin_w'], 'margin_w')
    loads, profile = plan['loads'], plan['profile']
    if not isinstance(loads, list) or not 1 <= len(loads) <= 1000:
        raise ValueError('loads must contain 1..1000 records')
    if not isinstance(profile, list) or not 1 <= len(profile) <= 10000 or len(loads)*len(profile) > 1000000:
        raise ValueError('invalid profile size or more than one million load steps')
    ids = set()
    for load in loads:
        if not isinstance(load, dict) or set(load) != {'id', 'power_w', 'priority'}:
            raise ValueError('invalid load fields')
        if not readiness._identifier(load['id']) or load['id'] in ids:
            raise ValueError('invalid or duplicate load id')
        ids.add(load['id'])
        integer(load['power_w'], 'power_w', 1)
        integer(load['priority'], 'priority')
    ordered = sorted(loads, key=lambda x: (x['priority'], x['id']))
    for sample in profile:
        if not isinstance(sample, dict) or set(sample) != {'cap_w', 'critical_w'}:
            raise ValueError('invalid profile sample fields')
        integer(sample['cap_w'], 'cap_w')
        integer(sample['critical_w'], 'critical_w')
    on = set()
    stopped = dict.fromkeys(ids, -delay)
    rows = []
    energy = 0
    for index, sample in enumerate(profile):
        now = index * dt
        remaining = max(0, sample['cap_w'] - sample['critical_w'])
        selected = set()
        for load in ordered:
            key, power = load['id'], load['power_w']
            allowed = power <= remaining if key in on else (
                now - stopped[key] >= delay and power + margin <= remaining)
            if allowed:
                selected.add(key)
                remaining -= power
        for key in on - selected:
            stopped[key] = now
        started, shed = sorted(selected - on), sorted(on - selected)
        on = selected
        flexible = sum(x['power_w'] for x in ordered if x['id'] in on)
        energy += flexible * dt
        rows.append({'time_seconds': now, 'cap_w': sample['cap_w'], 'critical_w': sample['critical_w'],
                     'flexible_w': flexible, 'modeled_demand_w': sample['critical_w'] + flexible,
                     'critical_deficit_w': max(0, sample['critical_w'] - sample['cap_w']),
                     'on': sorted(on), 'started': started, 'shed': shed})
    return {'steps': rows, 'flexible_energy_wh': energy / 3600,
            'critical_feasible': all(x['critical_deficit_w'] == 0 for x in rows),
            'equipment_writes': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan')
    args = parser.parse_args()
    try:
        with open(args.plan, 'rb') as stream:
            raw = stream.read(readiness.MAX_INPUT_BYTES + 1)
        if len(raw) > readiness.MAX_INPUT_BYTES:
            raise ValueError('plan exceeds 4 MiB')
        result = simulate(json.loads(raw.decode('utf-8'), object_pairs_hook=readiness._unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable curtailment plan\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['critical_feasible'] else 1


if __name__ == '__main__':
    sys.exit(main())
