"""Offline maintenance date bookkeeping, no dispatch. Original MIT."""
import argparse
from datetime import date, timedelta
import json
import re
import sys

from readiness import MAX_INPUT_BYTES, _identifier, _unique_object


def _day(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
        raise ValueError('dates must be YYYY-MM-DD UTC calendar dates')
    return date.fromisoformat(value)


def evaluate(document):
    if not isinstance(document, dict) or not {'as_of', 'tasks'} <= set(document) <= {'as_of', 'tasks', 'due_soon_days'}:
        raise ValueError('document requires as_of and tasks, with optional due_soon_days')
    horizon = document.get('due_soon_days')
    if 'due_soon_days' in document and (type(horizon) is not int or not 0 <= horizon <= 36500):
        raise ValueError('due_soon_days must be an integer in 0..36500')
    today = _day(document['as_of'])
    tasks = document['tasks']
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= 10000:
        raise ValueError('tasks must contain 1..10000 records')
    seen, rows = set(), []
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {'id', 'asset', 'interval_days', 'last_completed', 'evidence'}:
            raise ValueError('task fields must be id, asset, interval_days, last_completed and evidence')
        if not _identifier(task['id']) or task['id'] in seen or not _identifier(task['asset']):
            raise ValueError('task id must be unique; id and asset must be ASCII identifiers')
        seen.add(task['id'])
        interval = task['interval_days']
        if type(interval) is not int or not 1 <= interval <= 36500:
            raise ValueError('interval_days must be an integer in 1..36500')
        evidence = task['evidence']
        if evidence is not None and not _identifier(evidence):
            raise ValueError('evidence must be null or an ASCII reference identifier')
        completed = None if task['last_completed'] is None else _day(task['last_completed'])
        if completed is not None and completed > today:
            raise ValueError('completion cannot be later than as_of')
        due = None
        days = None
        state = 'unknown'
        if completed is not None and evidence is not None:
            try:
                due = completed + timedelta(days=interval)
            except OverflowError as exc:
                raise ValueError('due date outside supported calendar') from exc
            days = (due-today).days
            state = 'scheduled' if days > 0 else 'due' if days == 0 else 'overdue'
            if horizon is not None and 0 < days <= horizon:
                state = 'due_soon'
        rows.append(dict(task, due_date=None if due is None else due.isoformat(),
                         days_until_due=days, state=state))
    rows.sort(key=lambda r: (r['asset'], r['id']))
    result = dict(schema_version=1, as_of=document['as_of'], date_basis='UTC_calendar_day',
                tasks=rows, evidence_authenticated=False, interval_suitability_verified=False,
                equipment_access=False, work_orders_dispatched=False)
    if horizon is not None:
        result['due_soon_days'] = horizon
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='UTF-8 JSON, maximum 4 MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('document exceeds 4 MiB')
        result = evaluate(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable maintenance plan\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
