"""Offline declared evidence-reference coverage, never evidence acceptance. MIT."""
import argparse
import json
import sys
from evidence_manifest import _entries
from readiness import evaluate as validate_plan, _identifier, _unique_object, MAX_INPUT_BYTES


def evaluate(document):
    if not isinstance(document, dict) or set(document) != {'plan', 'bindings', 'manifest'}:
        raise ValueError('document requires exactly plan, bindings and manifest')
    validate_plan(document['plan'])
    manifest = {r['path']: r['sha256'] for r in _entries(document['manifest'])}
    bindings = document['bindings']
    if not isinstance(bindings, list) or len(bindings) > 1000:
        raise ValueError('bindings must be a list of at most 1000 records')
    by_id, paths = {}, set()
    for row in bindings:
        if not isinstance(row, dict) or set(row) != {'id', 'path', 'sha256'}:
            raise ValueError('binding requires exactly id, path and sha256')
        if not _identifier(row['id']) or row['id'] in by_id:
            raise ValueError('invalid or duplicate binding id')
        _entries({'files': [dict(path=row['path'], sha256=row['sha256'])]})
        if row['path'] in paths:
            raise ValueError('multiple evidence ids for the same path are ambiguous')
        paths.add(row['path'])
        by_id[row['id']] = row
    rows, used = [], set()
    for task in sorted(document['plan']['tasks'], key=lambda t: t['id']):
        references = []
        for key in sorted(task['evidence']):
            if not _identifier(key):
                raise ValueError('coverage requires ASCII evidence ids of 1..64 characters')
            used.add(key)
            binding = by_id.get(key)
            state = ('missing_binding' if binding is None else
                     'missing_manifest_path' if binding['path'] not in manifest else
                     'digest_conflict' if manifest[binding['path']] != binding['sha256'] else
                     'declared_binding')
            references.append(dict(id=key, state=state,
                                   path=None if binding is None else binding['path'],
                                   sha256=None if binding is None else binding['sha256']))
        covered = bool(references) and all(r['state'] == 'declared_binding' for r in references)
        rows.append(dict(id=task['id'], references=references, coverage_complete=covered,
                         state='covered' if covered else 'missing_references' if not references else 'incomplete'))
    return dict(schema_version=1, tasks=rows, all_references_bound=all(r['coverage_complete'] for r in rows),
                unreferenced_bindings=sorted(set(by_id)-used), byte_consistency_verified=False,
                evidence_accepted=False, evidence_authenticated=False, readiness_evaluated=False,
                equipment_access=False)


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
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, 'error: ' + str(exc) + '\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['all_references_bound'] else 1


if __name__ == '__main__':
    sys.exit(main())
