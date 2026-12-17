"""Offline work-order history validation under an explicit local policy. Original MIT."""
import argparse
from datetime import datetime
import json
import re
import sys
from readiness import MAX_INPUT_BYTES, _identifier, _unique_object

TRANSITIONS = {'open': {'assigned'}, 'assigned': {'in_progress'},
               'in_progress': {'resolved'}, 'resolved': {'in_progress', 'closed'},
               'closed': set()}
UTC_SECONDS = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z')


def evaluate(document):
    """Validate supplied event order and return current states without opening evidence."""
    if not isinstance(document, dict) or set(document) not in ({'orders'}, {'orders', 'as_of'}):
        raise ValueError('expected orders and optional as_of')
    def timestamp(stamp):
        if not isinstance(stamp, str) or UTC_SECONDS.fullmatch(stamp) is None:
            raise ValueError('expected UTC timestamp to whole seconds')
        return datetime.strptime(stamp, '%Y-%m-%dT%H:%M:%SZ')

    horizon = timestamp(document['as_of']) if 'as_of' in document else None
    orders = document['orders']
    if not isinstance(orders, list) or not 1 <= len(orders) <= 1000:
        raise ValueError('expected 1..1000 orders')
    rows, seen, total = [], set(), 0
    counts = dict.fromkeys(TRANSITIONS, 0)
    for order in orders:
        if not isinstance(order, dict) or set(order) != {'id', 'events'}:
            raise ValueError('invalid order schema')
        key = order['id']
        if not _identifier(key) or key in seen:
            raise ValueError('invalid or duplicate order id')
        seen.add(key)
        events = order['events']
        if not isinstance(events, list) or not 1 <= len(events) <= 100:
            raise ValueError('expected 1..100 events per order')
        total += len(events)
        if total > 10000:
            raise ValueError('more than 10000 total events')
        previous, previous_time = None, None
        durations = dict.fromkeys(TRANSITIONS, 0)
        for event in events:
            if not isinstance(event, dict) or set(event) != {'state', 'at', 'evidence'}:
                raise ValueError('invalid event schema')
            state, stamp, evidence = event['state'], event['at'], event['evidence']
            if not isinstance(state, str) or state not in TRANSITIONS:
                raise ValueError('invalid state')
            if ((previous is None and state != 'open')
                    or (previous is not None and state not in TRANSITIONS[previous])):
                raise ValueError('invalid state transition')
            moment = timestamp(stamp)
            if previous_time is not None and moment <= previous_time:
                raise ValueError('event times must strictly increase')
            if evidence is not None and not (isinstance(evidence, str)
                    and 1 <= len(evidence) <= 2048 and evidence.strip() == evidence
                    and not any(ord(c) < 32 or ord(c) == 127 for c in evidence)):
                raise ValueError('invalid evidence reference')
            if state == 'closed' and evidence is None:
                raise ValueError('closure requires its own evidence reference')
            if horizon is not None and previous_time is not None:
                delta = moment - previous_time
                durations[previous] += delta.days * 86400 + delta.seconds
            previous, previous_time = state, moment
        counts[previous] += 1
        rows.append(dict(id=key, state=previous, event_count=len(events),
                         last_at=events[-1]['at'],
                         closure_evidence_ref=events[-1]['evidence'] if previous == 'closed' else None))
        if horizon is not None:
            if horizon < previous_time:
                raise ValueError('as_of precedes latest event')
            delta = horizon - previous_time
            durations[previous] += delta.days * 86400 + delta.seconds
            rows[-1]['state_seconds'] = durations
    result = dict(schema_version=1, orders=sorted(rows, key=lambda row: row['id']),
                counts=counts, all_closed=counts['closed'] == len(orders),
                evidence_contents_verified=False, repair_verified=False, equipment_access=False)
    if horizon is not None:
        result['as_of'] = document['as_of']
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('document', help='local UTF-8 JSON, maximum4MiB')
    args = parser.parse_args(argv)
    try:
        with open(args.document, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('input limit')
        result = evaluate(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, 'error: invalid or unreadable work-order history' + chr(10))
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
