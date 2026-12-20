"""Offline retest revision bookkeeping. No evidence authentication or authorization."""
import argparse
import datetime as dt
import json
import re
import sys
import readiness


def _chronology(tasks):
    """Check asserted timestamps only after the revision/reference schema passes."""
    attempts = [a for task in tasks for a in task['attempts']]
    count = sum('performed_at' in a for a in attempts)
    if count == 0:
        return {'status': 'unknown', 'timestamps_verified': False}
    if count != len(attempts):
        raise ValueError('performed_at must appear on every attempt or none')
    pattern = r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?(Z|\+00:00)'
    times = {}
    for task in tasks:
        previous = None
        for attempt in task['attempts']:
            value = attempt['performed_at']
            if not isinstance(value, str) or re.fullmatch(pattern, value) is None:
                raise ValueError('performed_at must be UTC YYYY-MM-DDTHH:MM:SS[.ffffff]Z or +00:00')
            stamp = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
            if previous is not None and stamp <= previous:
                raise ValueError('attempt timestamps must strictly increase with revision')
            times[(task['id'], attempt['revision'])] = stamp
            previous = stamp
    for task in tasks:
        for attempt in task['attempts']:
            for dependency, revision in attempt['prerequisite_revisions'].items():
                if times[(dependency, revision)] > times[(task['id'], attempt['revision'])]:
                    raise ValueError('referenced prerequisite revision is later than dependent attempt')
    return {'status': 'asserted_consistent', 'timestamps_verified': False}


def evaluate(plan):
    if not isinstance(plan, dict) or set(plan) != {'tasks'}:
        raise ValueError('plan must contain exactly tasks')
    tasks = plan['tasks']
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= readiness.MAX_TASKS:
        raise ValueError('tasks must contain 1..10000 records')
    latest = {}
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {'id', 'requires', 'attempts'}:
            raise ValueError('task fields must be id, requires, attempts')
        key = task['id']
        if not readiness._identifier(key) or key in latest:
            raise ValueError('invalid or duplicate task id')
        attempts = task['attempts']
        if not isinstance(attempts, list) or not 1 <= len(attempts) <= 100:
            raise ValueError('attempts must contain 1..100 revisions')
        latest[key] = len(attempts)
    snapshots, revisions = [], []
    for task in tasks:
        key, requires = task['id'], task['requires']
        if not isinstance(requires, list) or not all(readiness._identifier(x) for x in requires):
            raise ValueError('requires must be a list of ids')
        if len(set(requires)) != len(requires) or key in requires:
            raise ValueError('duplicate or self prerequisite')
        for number, attempt in enumerate(task['attempts'], 1):
            if not isinstance(attempt, dict) or set(attempt) - {'performed_at'} != {'revision', 'status', 'evidence', 'accepted', 'prerequisite_revisions'}:
                raise ValueError('invalid attempt fields')
            if type(attempt['revision']) is not int or attempt['revision'] != number:
                raise ValueError('revisions must be contiguous starting at 1')
            if type(attempt['accepted']) is not bool:
                raise ValueError('accepted must be boolean')
            refs = attempt['prerequisite_revisions']
            if not isinstance(refs, dict) or set(refs) != set(requires):
                raise ValueError('prerequisite revisions must match requires')
            for dependency, revision in refs.items():
                if dependency not in latest or type(revision) is not int or not 1 <= revision <= latest[dependency]:
                    raise ValueError('missing prerequisite or invalid revision reference')
            readiness.evaluate({'tasks': [{'id': key, 'requires': [], 'status': attempt['status'], 'evidence': attempt['evidence']}]})
        current = task['attempts'][-1]
        stale = sorted(x for x in requires if current['prerequisite_revisions'][x] != latest[x])
        usable = current['accepted'] and not stale
        status = current['status'] if usable or current['status'] == 'fail' else 'unknown'
        snapshots.append({'id': key, 'requires': requires, 'status': status,
                          'evidence': current['evidence'] if usable else []})
        revisions.append({'id': key, 'current_revision': latest[key],
                          'superseded_revisions': list(range(1, latest[key])),
                          'reported_status': current['status'], 'accepted': current['accepted'],
                          'stale_prerequisite_revisions': stale})
    result = readiness.evaluate({'tasks': snapshots})
    result['revisions'] = sorted(revisions, key=lambda x: x['id'])
    result['acceptance_verified'] = False
    result['chronology'] = _chronology(tasks)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan')
    args = parser.parse_args()
    try:
        with open(args.plan, 'rb') as stream:
            raw = stream.read(readiness.MAX_INPUT_BYTES + 1)
        if len(raw) > readiness.MAX_INPUT_BYTES:
            raise ValueError('plan exceeds 4 MiB')
        result = evaluate(json.loads(raw.decode('utf-8'), object_pairs_hook=readiness._unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable readiness history\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['all_declared_tasks_pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
