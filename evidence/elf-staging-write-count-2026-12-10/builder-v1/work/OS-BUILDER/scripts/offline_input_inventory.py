"""Read-only inventory of the existing Builder runtime input list, not a package verifier."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

INDEX = 'OS-BUILDER/src-tauri/build.rs'
RUNTIME = 'system/virt-armv7'
MAX_FILES = 128
MAX_FILE = 8 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
MAX_METADATA = 128 * 1024
INDEX_SHAPE_SHA256 = '7b0a55cc55209872f87b2307b13ce3e650ac826c127025ff1ac21dc8d91756db'
LABELS = dict(schema=1, kind='builder-runtime-input-inventory',
              index=INDEX, runtime=RUNTIME,
              profile='declared ARMv7 source list only',
              authenticity='not-verified', compatibility='not-tested', licensing='not-assessed')


def checked_path(name):
    if (type(name) is not str or len(name) > 240 or
            not re.fullmatch(r'[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*', name) or
            any(p in ('.', '..') for p in name.split('/'))):
        raise ValueError('Invalid relative input path')
    return name


class Tree:
    def __init__(self, root):
        for flag in ('O_NOFOLLOW', 'O_DIRECTORY', 'O_NONBLOCK'):
            if not hasattr(os, flag):
                raise ValueError('This local reader requires POSIX no-follow directory opens')
        self.fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)

    def __enter__(self):
        return self

    def __exit__(self, *unused):
        os.close(self.fd)

    def read(self, name, limit):
        parts = checked_path(name).split('/')
        parent = os.dup(self.fd)
        fd = None
        try:
            for part in parts[:-1]:
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
                os.close(parent)
                parent = child
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
                raise ValueError('Input must be a regular non-hardlinked file: '+name)
            if before.st_size > limit:
                raise ValueError('Input exceeds byte limit: '+name)
            blocks = []
            length = 0
            while True:
                block = os.read(fd, min(65536, limit + 1 - length))
                if not block:
                    break
                blocks.append(block)
                length += len(block)
                if length > limit:
                    raise ValueError('Input grew beyond byte limit: '+name)
            after = os.fstat(fd)
            fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
            if length != before.st_size or any(getattr(before, f) != getattr(after, f) for f in fields):
                raise ValueError('Input changed while reading: '+name)
            return b''.join(blocks)
        finally:
            if fd is not None:
                os.close(fd)
            os.close(parent)


def paths_from_index(data):
    text = data.decode('utf-8', errors='strict')
    matches = list(re.finditer(r'\blet\s+files\s*=\s*\[', text))
    if len(matches) != 1:
        raise ValueError('Expected one literal build.rs files list')
    remainder = text[matches[0].end():]
    end = remainder.find('];')
    if end < 0:
        raise ValueError('Unterminated files list')
    body = remainder[:end]
    shape = text[:matches[0].end()] + remainder[end:]
    if hashlib.sha256(shape.encode('utf-8')).hexdigest() != INDEX_SHAPE_SHA256:
        raise ValueError('Unknown build.rs generator shape; review required')
    if not re.fullmatch(r'\s*(?:"[A-Za-z0-9_./-]+"\s*,\s*)+', body):
        raise ValueError('Unsupported build.rs files grammar; review required')
    paths = re.findall(r'"([^"]+)"', body)
    if not 1 <= len(paths) <= MAX_FILES:
        raise ValueError('Invalid input count')
    seen = set()
    for name in paths:
        checked_path(name)
        if name.casefold() in seen:
            raise ValueError('Duplicate or case-colliding input path')
        seen.add(name.casefold())
    return paths


def record(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def snapshot(root):
    with Tree(root) as tree:
        index = tree.read(INDEX, MAX_METADATA)
        paths = paths_from_index(index)
        entries = {}
        total = 0
        for name in sorted(paths):
            data = tree.read(RUNTIME+'/'+name, MAX_FILE)
            total += len(data)
            if total > MAX_TOTAL:
                raise ValueError('Runtime inputs exceed total byte limit')
            entries[name] = record(data)
        if index != tree.read(INDEX, MAX_METADATA):
            raise ValueError('Input index changed during inventory')
    return dict(LABELS, index_record=record(index), entries=entries)


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError('Duplicate JSON key')
        value[key] = item
    return value


def valid_record(value, limit):
    return (type(value) is dict and set(value) == {'bytes', 'sha256'} and
            type(value['bytes']) is int and 0 <= value['bytes'] <= limit and
            type(value['sha256']) is str and re.fullmatch(r'[a-f0-9]{64}', value['sha256']))


def decode_snapshot(data):
    if len(data) > MAX_METADATA:
        raise ValueError('Snapshot exceeds byte limit')
    value = json.loads(data.decode('utf-8'), object_pairs_hook=unique_object)
    if (type(value) is not dict or set(value) != set(LABELS) | {'index_record', 'entries'} or
            any(type(value[k]) is not type(v) or value[k] != v for k, v in LABELS.items()) or
            not valid_record(value['index_record'], MAX_METADATA)):
        raise ValueError('Unknown snapshot schema or claims')
    entries = value['entries']
    if type(entries) is not dict or not 1 <= len(entries) <= MAX_FILES:
        raise ValueError('Invalid snapshot input count')
    seen = set()
    total = 0
    for name, item in entries.items():
        checked_path(name)
        if name.casefold() in seen or not valid_record(item, MAX_FILE):
            raise ValueError('Invalid snapshot record')
        seen.add(name.casefold())
        total += item['bytes']
    if total > MAX_TOTAL:
        raise ValueError('Snapshot inputs exceed total byte limit')
    return value


def check(root, baseline, digest):
    if type(digest) is not str or not re.fullmatch(r'[a-f0-9]{64}', digest):
        raise ValueError('Explicit lowercase local baseline SHA-256 required')
    path = Path(os.path.abspath(baseline))
    with Tree(path.parent) as tree:
        data = tree.read(path.name, MAX_METADATA)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Local baseline SHA-256 mismatch')
    expected = decode_snapshot(data)
    actual = snapshot(root)
    names = sorted(set(expected['entries']) | set(actual['entries']))
    different = [name for name in names if expected['entries'].get(name) != actual['entries'].get(name)]
    equal = expected == actual
    return dict(result='MATCH' if equal else 'MISMATCH', baseline_sha256=digest,
                index_changed=expected['index_record'] != actual['index_record'],
                different_inputs=different, authenticity='not-verified', compatibility='not-tested')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True, help='Explicit trusted, quiescent MEILIS source root')
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('snapshot')
    compare = actions.add_parser('check')
    compare.add_argument('--baseline', type=Path, required=True)
    compare.add_argument('--baseline-sha256', required=True, help='Local byte pin, not a signature or trust root')
    args = parser.parse_args(argv)
    try:
        result = snapshot(args.root) if args.action == 'snapshot' else check(args.root, args.baseline, args.baseline_sha256)
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps(dict(result='REJECTED', reason=str(error)), sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return 1 if result.get('result') == 'MISMATCH' else 0


if __name__ == '__main__':
    sys.exit(main())
