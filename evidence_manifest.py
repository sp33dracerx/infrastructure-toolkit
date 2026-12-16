"""Offline file bytes versus a caller SHA-256 manifest. Original MIT code."""
import argparse
from contextlib import ExitStack
import hashlib
import json
import os
import re
import stat
import sys
from readiness import MAX_INPUT_BYTES, _unique_object

MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024


def _entries(document):
    if not isinstance(document, dict) or set(document) != {'files'}:
        raise ValueError('manifest must contain exactly files')
    files = document['files']
    if not isinstance(files, list) or not 1 <= len(files) <= 1000:
        raise ValueError('files must contain 1..1000 entries')
    seen = set()
    for item in files:
        if not isinstance(item, dict) or set(item) != {'path', 'sha256'}:
            raise ValueError('each entry requires exactly path and sha256')
        path, digest = item['path'], item['sha256']
        if not isinstance(path, str) or not 1 <= len(path) <= 1024:
            raise ValueError('invalid relative path')
        parts = path.split('/')
        if len(parts) > 16 or any(p in ('.', '..') or re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}', p) is None for p in parts):
            raise ValueError('unsupported relative path components')
        if path in seen or not isinstance(digest, str) or re.fullmatch(r'[0-9a-f]{64}', digest) is None:
            raise ValueError('duplicate path or invalid lowercase SHA-256')
        seen.add(path)
    return sorted(files, key=lambda item: item['path'])


def _digest(root_fd, path, remaining):
    with ExitStack() as stack:
        directory = root_fd
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        try:
            parts = path.split('/')
            for part in parts[:-1]:
                directory = os.open(part, flags | os.O_DIRECTORY, dir_fd=directory)
                stack.callback(os.close, directory)
            descriptor = os.open(parts[-1], flags, dir_fd=directory)
            stack.callback(os.close, descriptor)
        except FileNotFoundError:
            return None, None
        before = os.fstat(descriptor)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('evidence must be a regular file')
        if before.st_size > min(MAX_FILE_BYTES, remaining):
            raise ValueError('evidence byte budget exceeded')
        count = 0
        digest = hashlib.sha256()
        while True:
            data = os.read(descriptor, min(65536, MAX_FILE_BYTES-count+1, remaining-count+1))
            if not data:
                break
            count += len(data)
            if count > MAX_FILE_BYTES or count > remaining:
                raise ValueError('evidence byte budget exceeded')
            digest.update(data)
        after = os.fstat(descriptor)
        fields = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
        if count != before.st_size or any(getattr(before, key) != getattr(after, key) for key in fields):
            raise ValueError('evidence changed during read')
        return digest.hexdigest(), count


def verify(document, root):
    entries = _entries(document)
    if os.name != 'posix' or os.open not in os.supports_dir_fd or not all(hasattr(os, key) for key in ('O_NOFOLLOW', 'O_NONBLOCK', 'O_DIRECTORY')):
        raise ValueError('POSIX descriptor-relative no-follow support required')
    rows, total = [], 0
    with ExitStack() as stack:
        root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_NONBLOCK)
        stack.callback(os.close, root_fd)
        for item in entries:
            actual, size = _digest(root_fd, item['path'], MAX_TOTAL_BYTES-total)
            total += size or 0
            state = 'missing' if actual is None else 'match' if actual == item['sha256'] else 'mismatch'
            rows.append({**item, 'actual_sha256': actual, 'bytes_read': size, 'state': state})
    return {'schema_version': 1, 'files': rows, 'bytes_read': total,
            'all_match': all(row['state'] == 'match' for row in rows),
            'manifest_authenticated': False, 'evidence_truth_verified': False, 'equipment_access': False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', help='UTF-8 JSON, maximum 4 MiB')
    parser.add_argument('root', help='trusted local evidence directory')
    args = parser.parse_args(argv)
    try:
        with open(args.manifest, 'rb') as stream:
            raw = stream.read(MAX_INPUT_BYTES+1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError('manifest exceeds 4 MiB')
        result = verify(json.loads(raw.decode('utf-8'), object_pairs_hook=_unique_object), args.root)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, 'error: ' + str(exc) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['all_match'] else 1


if __name__ == '__main__':
    sys.exit(main())
