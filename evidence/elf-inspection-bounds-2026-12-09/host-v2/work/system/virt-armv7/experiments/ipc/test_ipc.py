#!/usr/bin/env python3
"""Bounded event/list IPC oracle and strict sanitized C acceptance, fresh outputs only."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ZERO = (0, 0)
MAX32 = 0xffffffff
FREE, QUEUED, INFLIGHT, REPLIED, CANCELLED, TIMEOUT, REVOKED, GONE = range(8)


def load_authority(path):
    spec = importlib.util.spec_from_file_location('authority_oracle', path)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module.Oracle


class Oracle:
    def __init__(self, authority_class):
        self.a = authority_class()
        self.endpoints = [[0, None] for _ in range(4)]
        self.requests = [[0, None] for _ in range(16)]
        self.now = 0

    def lookup(self, table, key):
        return self.a.lookup(table, key)

    def live(self, table):
        return self.a.live(table)

    def active(self, r):
        return r is not None and r['state'] in (QUEUED, INFLIGHT, REPLIED)

    def finish(self, key, state):
        r = self.lookup(self.requests, key)
        e = self.lookup(self.endpoints, r['endpoint'])
        if e is not None and key in e['queue']:
            e['queue'].remove(key)
        self.requests[key[0]-1][1] = dict(sender=r['sender'], state=state)

    def reconcile(self):
        for i, (_, e) in enumerate(self.endpoints):
            if e is not None and self.a.access(e['owner'], e['root'], 7) is None:
                self.endpoints[i][1] = None
        for key in self.live(self.requests):
            r = self.lookup(self.requests, key)
            if self.lookup(self.a.domains, r['sender']) is None:
                if self.active(r):
                    self.finish(key, CANCELLED)
                self.requests[key[0]-1][1] = None
            elif self.active(r):
                if self.lookup(self.endpoints, r['endpoint']) is None:
                    self.finish(key, GONE)
                elif self.a.access(r['sender'], r['grant'], 2) is None:
                    self.finish(key, REVOKED)
                elif r['deadline'] <= self.now:
                    self.finish(key, TIMEOUT)

    def step(self, op, a, b, c, x, y, z, step):
        ok, key, sender, state, size, output = False, ZERO, ZERO, 0, 0, '-'
        data = bytes((i*17+step) & 255 for i in range(64))
        if op in (0, 1, 2):
            result = self.a.step(op, a, b, c, x, y)
            ok, key = bool(result[0]), tuple(result[1:3])
        elif op == 3:
            g = self.a.access(a, b, 7)
            index = self.a.free(self.endpoints)
            if (g is not None and g['parent'] == ZERO and 1 <= x <= 16 and index is not None
                    and not any(e is not None and e['root'] == b for _, e in self.endpoints)):
                key = self.a.insert(self.endpoints, index, dict(owner=a, root=b, limit=x, seq=0, queue=[]))
                ok = True
        elif op == 4:
            g = self.a.access(a, b, 2)
            e = self.lookup(self.endpoints, c)
            index = self.a.free(self.requests)
            used = sum(r is not None and r['sender'] == a for _, r in self.requests)
            credits = sum(self.active(r) and r['endpoint'] == c for _, r in self.requests)
            root = self.lookup(self.a.grants, e['root']) if e is not None else None
            if (g is not None and e is not None and z == 1 and x <= 64 and y > self.now
                    and used < 4 and credits < e['limit'] and index is not None
                    and e['seq'] < 0xffffffffffffffff and g['object'] == root['object']):
                e['seq'] += 1
                key = self.a.insert(self.requests, index, dict(sender=a, endpoint=c, grant=b,
                    deadline=y, seq=e['seq'], state=QUEUED, request=data[:x], reply=b''))
                e['queue'].append(key)
                ok = True
        elif op == 5:
            e = self.lookup(self.endpoints, b)
            if e is not None and e['owner'] == a and e['queue']:
                key = e['queue'].pop(0)
                r = self.lookup(self.requests, key)
                assert r['state'] == QUEUED
                sender, size = r['sender'], len(r['request'])
                output = r['request'].ljust(64, b'\0').hex()
                r['request'], r['state'] = b'', INFLIGHT
                ok = True
        elif op == 6:
            e, r = self.lookup(self.endpoints, b), self.lookup(self.requests, c)
            if (e is not None and e['owner'] == a and r is not None and r['state'] == INFLIGHT
                    and r['endpoint'] == b and x <= 64):
                r['reply'], r['state'] = data[:x], REPLIED
                ok = True
        elif op in (7, 8):
            r = self.lookup(self.requests, b)
            if r is not None and r['sender'] == a:
                if op == 7 and self.active(r):
                    self.finish(b, CANCELLED)
                    ok = True
                elif op == 8 and r['state'] >= REPLIED:
                    state, reply = r['state'], r.get('reply', b'')
                    size, output = len(reply), reply.ljust(64, b'\0').hex()
                    self.requests[b[0]-1][1] = None
                    ok = True
        elif op == 9:
            e = self.lookup(self.endpoints, b)
            if e is not None and e['owner'] == a:
                self.endpoints[b[0]-1][1] = None
                self.reconcile()
                ok = True
        elif op in (10, 11):
            result = self.a.step(4 if op == 10 else 3, a, b, c, 0, 0)
            ok = bool(result[0])
            if ok:
                self.reconcile()
        elif op == 12:
            if x >= self.now:
                self.now = x
                self.reconcile()
                ok = True
        return f'{int(ok)} {key[0]} {key[1]} {sender[0]} {sender[1]} {state} {size} {output}\n'

    def snapshot(self):
        parts = ['S', str(self.now), self.a.snapshot().strip()[2:]]
        for gen, e in self.endpoints:
            values = (gen, int(e is not None), e['limit'] if e else 0,
                      *(e['owner'] if e else ZERO), *(e['root'] if e else ZERO), e['seq'] if e else 0)
            parts.append('E' + ','.join(map(str, values)))
        for gen, r in self.requests:
            active = self.active(r)
            request = r['request'] if active else b''
            reply = r['reply'] if active else b''
            values = (gen, r['state'] if r else FREE, len(request), len(reply),
                      *(r['sender'] if r else ZERO), *(r['endpoint'] if active else ZERO),
                      *(r['grant'] if active else ZERO), r['seq'] if active else 0, r['deadline'] if active else 0)
            parts.append('R' + ','.join(map(str, values)) + ':' + request.ljust(64, b'\0').hex()
                         + ':' + reply.ljust(64, b'\0').hex())
        return ' '.join(parts) + '\n'


def generate(path, expected, seed, count, authority_class):
    rng, oracle = random.Random(seed), Oracle(authority_class)
    history = {kind: [ZERO] for kind in ['d', 'g', 'e', 'r']}
    outcomes = {str(i): dict(pass_=0, deny=0) for i in range(13)}
    weights = [3, 4, 10, 4, 25, 12, 12, 5, 10, 2, 1, 2, 4]

    def choose(table, kind):
        live = oracle.live(table)
        if live and rng.random() < .88:
            return rng.choice(live)
        if rng.random() < .8:
            return rng.choice(history[kind])
        return rng.choice([0, 1, 5, 9, 17, 33, MAX32]), rng.randrange(10)

    with path.open('w') as inputs, expected.open('w') as outputs:
        for step in range(count):
            op = rng.choices(range(13), weights)[0]
            a = choose(oracle.a.domains, 'd')
            b = choose(oracle.a.grants, 'g')
            c = ZERO
            x, y, z = 0, 0, 0
            if op == 0:
                x, y = rng.choice([0, 1, 4, 16, 16, 16, 17]), rng.choice([0, 4, 16, 32, 32, 32, 33])
            elif op == 1:
                x = rng.choice([0, 1, 2, 3, 7, 7, 7, 7, 8, MAX32])
            elif op == 2:
                c = choose(oracle.a.domains, 'd')
                g = oracle.lookup(oracle.a.grants, b)
                if g is not None and rng.random() < .9:
                    a = g['owner']
                    x = rng.choice([1, 2, 2, 6, 7])
                else:
                    x = rng.choice([0, 1, 2, 7, 8])
            elif op == 3:
                roots = [k for k in oracle.live(oracle.a.grants)
                         if (g := oracle.lookup(oracle.a.grants, k))['parent'] == ZERO and g['rights'] == 7]
                if roots and rng.random() < .85:
                    b = rng.choice(roots)
                    a = oracle.lookup(oracle.a.grants, b)['owner']
                x = rng.choice([0, 1, 2, 4, 8, 16, 16, 17])
            elif op == 4:
                c = choose(oracle.endpoints, 'e')
                e = oracle.lookup(oracle.endpoints, c)
                if e is not None:
                    root = oracle.lookup(oracle.a.grants, e['root'])
                    candidates = [k for k in oracle.live(oracle.a.grants)
                                  if (g := oracle.lookup(oracle.a.grants, k))['object'] == root['object'] and g['rights'] & 2]
                    if candidates and rng.random() < .9:
                        b = rng.choice(candidates)
                        a = oracle.lookup(oracle.a.grants, b)['owner']
                x = rng.choice([0, 1, 7, 31, 63, 64, 64, 65, MAX32])
                y = oracle.now + rng.choice([0, 1, 8, 50, 100, 1000])
                z = rng.choice([0, 1, 1, 1, 1, 2])
            elif op in (5, 9):
                b = choose(oracle.endpoints, 'e')
                e = oracle.lookup(oracle.endpoints, b)
                if e is not None and rng.random() < .9:
                    a = e['owner']
            elif op == 6:
                candidates = [k for k in oracle.live(oracle.requests)
                              if oracle.lookup(oracle.requests, k)['state'] == INFLIGHT]
                c = rng.choice(candidates) if candidates and rng.random() < .9 else choose(oracle.requests, 'r')
                r = oracle.lookup(oracle.requests, c)
                b = r['endpoint'] if oracle.active(r) else choose(oracle.endpoints, 'e')
                e = oracle.lookup(oracle.endpoints, b)
                if e is not None and rng.random() < .9:
                    a = e['owner']
                x = rng.choice([0, 1, 7, 32, 64, 64, 65, MAX32])
            elif op in (7, 8):
                candidates = [k for k in oracle.live(oracle.requests) if op == 7 or oracle.lookup(oracle.requests, k)['state'] >= REPLIED]
                b = rng.choice(candidates) if candidates and rng.random() < .85 else choose(oracle.requests, 'r')
                r = oracle.lookup(oracle.requests, b)
                if r is not None and rng.random() < .9:
                    a = r['sender']
            elif op == 11:
                g = oracle.lookup(oracle.a.grants, b)
                if g is not None and rng.random() < .9:
                    a = g['owner']
            elif op == 12:
                x = max(0, oracle.now + rng.choice([-1, 0, 1, 2, 8, 50]))
            result = oracle.step(op, a, b, c, x, y, z, step)
            inputs.write(' '.join(map(str, (op, *a, *b, *c, x, y, z)))+'\n')
            outputs.write(result)
            fields = result.split()
            ok = fields[0] == '1'
            outcomes[str(op)]['pass_' if ok else 'deny'] += 1
            if ok and op in (0, 1, 2, 3, 4):
                history[{0:'d', 1:'g', 2:'g', 3:'e', 4:'r'}[op]].append(tuple(map(int, fields[1:3])))
            if (step+1) % 257 == 0:
                outputs.write(oracle.snapshot())
        outputs.write(oracle.snapshot())
    assert all(v['pass_'] and v['deny'] for v in outcomes.values()), outcomes
    return outcomes


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert __debug__, 'Python -O disables required test assertions'
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--transitions', type=int, default=100000)
    args = parser.parse_args()
    assert args.transitions >= 10000
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = out/'source-inputs'
    for directory, names in [('ipc', ['ipc.h', 'test_ipc.c', 'test_ipc.py', 'test_mutations.py', 'compile_probe.c']),
                             ('authority', ['authority.h', 'test_authority.py'])]:
        (source/directory).mkdir(parents=True)
        for name in names:
            shutil.copy2(HERE.parent/directory/name, source/directory/name)
    source_hashes = {str(p.relative_to(source)): sha(p) for p in sorted(source.rglob('*')) if p.is_file()}
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:abort_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')

    def run(label, command, input_path=None):
        with (out/(label+'.stdout')).open('wb') as stdout, (out/(label+'.stderr')).open('wb') as stderr:
            if input_path:
                with input_path.open('rb') as stdin:
                    result = subprocess.run(command, stdin=stdin, stdout=stdout, stderr=stderr, env=env)
            else:
                result = subprocess.run(command, stdout=stdout, stderr=stderr, env=env)
        assert result.returncode == 0, (label, result.returncode)
        assert not (out/(label+'.stderr')).read_bytes(), label

    run('clang-version', ['clang', '--version'])
    run('python-version', [sys.executable, '--version'])
    flags = ['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O1', '-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer']
    run('compile', flags+[str(source/'ipc/test_ipc.c'), '-o', str(out/'test-ipc')])
    run('directed', [str(out/'test-ipc')])
    run('armv7-compile', ['clang', '--target=armv7a-none-eabi', '-mcpu=cortex-a9', '-marm', '-ffreestanding', '-fno-builtin',
        '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-Os', '-c', str(source/'ipc/compile_probe.c'), '-o', str(out/'probe.o')])
    authority_class = load_authority(source/'authority/test_authority.py')
    outcomes = {}
    for seed in [0x49504331, 0x49504332]:
        name = f'corpus-{seed}'
        corpus_path, expected = out/(name+'.in'), out/(name+'.expected')
        outcomes[name] = generate(corpus_path, expected, seed, args.transitions, authority_class)
        for suffix in ['', '-repeat']:
            run(name+suffix, [str(out/'test-ipc'), 'corpus'], corpus_path)
            assert (out/(name+suffix+'.stdout')).read_bytes() == expected.read_bytes(), name+suffix
    run('mutation-checks', [sys.executable, str(source/'ipc/test_mutations.py'), '--source', str(source), '--out', str(out/'mutations')])
    result = dict(result='PASS', transitions_per_seed=args.transitions, seeds=outcomes, repeat=True,
                  snapshots_per_seed=args.transitions//257+1, mutation_checks=8, source_hashes=source_hashes,
                  host='Clang strict C11 ASan/UBSan, directed and Python event/list oracle',
                  leak_sanitizer='DISABLED: unsupported on host', armv7='freestanding compile ONLY, no link/boot/runtime',
                  limitations='Private trusted serialized host-only composition, no kernel/process/security enforcement/public ABI')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    hashes = {str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}
    (out/'hashes.json').write_text(json.dumps(hashes, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
