"""Offline deficiency closure bookkeeping, without evidence authentication."""
import argparse
import json
import sys

import readiness
import readiness_history


def evaluate(document):
    if not isinstance(document, dict) or set(document) != {'history', 'deficiencies'}:
        raise ValueError('expected history and deficiencies')
    history = readiness_history.evaluate(document['history'])
    tasks = {task['id']: task for task in document['history']['tasks']}
    effective = {task['id']: task['effective_status'] for task in history['tasks']}
    entries = document['deficiencies']
    if not isinstance(entries, list) or not 1 <= len(entries) <= 10000:
        raise ValueError('deficiencies must contain 1..10000 records')
    seen, rows = set(), []
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {'id', 'status', 'closure'}:
            raise ValueError('invalid deficiency fields')
        key, status, closure = entry['id'], entry['status'], entry['closure']
        if not readiness._identifier(key) or key in seen:
            raise ValueError('invalid or duplicate deficiency id')
        seen.add(key)
        if not isinstance(status, str) or status not in ('open', 'closed'):
            raise ValueError('invalid deficiency status')
        if status == 'open' and closure is not None:
            raise ValueError('open deficiency requires null closure')
        if closure is not None:
            if not isinstance(closure, dict) or set(closure) != {'task', 'revision', 'evidence'}:
                raise ValueError('invalid closure fields')
            if not readiness._identifier(closure['task']):
                raise ValueError('invalid closure task')
            if type(closure['revision']) is not int or not 1 <= closure['revision'] <= 100:
                raise ValueError('invalid closure revision')
            evidence = closure['evidence']
            if not isinstance(evidence, str) or not 1 <= len(evidence) <= 2048 or evidence != evidence.strip() or any(ord(c) < 32 or ord(c) == 127 for c in evidence):
                raise ValueError('invalid closure evidence reference')
        reasons, current_revision = [], None
        state = 'open'
        if status == 'closed':
            if closure is None:
                reasons.append('missing_closure')
            elif closure['task'] not in tasks:
                reasons.append('missing_task')
            else:
                task = tasks[closure['task']]
                current_revision = len(task['attempts'])
                if closure['revision'] != current_revision:
                    reasons.append('stale_revision' if closure['revision'] < current_revision else 'unknown_revision')
                else:
                    if effective[task['id']] != 'pass':
                        reasons.append('retest_not_passed')
                    if closure['evidence'] not in task['attempts'][-1]['evidence']:
                        reasons.append('missing_evidence')
            state = 'closure_rejected' if reasons else 'closed_supported'
        rows.append({'id': key, 'reported_status': status, 'state': state,
                     'closure': None if closure is None else dict(closure),
                     'current_revision': current_revision, 'reasons': reasons})
    rows.sort(key=lambda row: row['id'])
    counts = {state: sum(row['state'] == state for row in rows)
              for state in ('open', 'closed_supported', 'closure_rejected')}
    return {'deficiencies': rows, 'counts': counts,
            'all_deficiencies_closed': counts['closed_supported'] == len(rows),
            'evidence_contents_verified': False, 'acceptance_verified': False,
            'equipment_authorization': 'none'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document')
    args = parser.parse_args()
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(readiness.MAX_INPUT_BYTES + 1)
        if len(raw) > readiness.MAX_INPUT_BYTES:
            raise ValueError('input too large')
        result = evaluate(json.loads(raw.decode('utf-8'), object_pairs_hook=readiness._unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable punch-list document\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['all_deficiencies_closed'] else 1


if __name__ == '__main__':
    sys.exit(main())
