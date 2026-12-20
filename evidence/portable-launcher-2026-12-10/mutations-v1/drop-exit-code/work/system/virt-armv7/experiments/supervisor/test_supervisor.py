#!/usr/bin/env python3
"""Control-plane policy oracle composed with the frozen event/list IPC oracle."""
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
MAX64 = (1 << 64) - 1
EMPTY, STOPPED, STARTING, RUNNING, BACKOFF, FAILED = range(6)
NONE, CRASH, WATCHDOG, RESOURCE, CLOCK = range(5)
sys.dont_write_bytecode = True


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Oracle:
    def __init__(self, ipc_class, authority_class):
        self.ipc = ipc_class(authority_class)
        self.services = [[0, None] for _ in range(4)]
        self.controller = self.resource(0, ZERO, ZERO, ZERO, 16, 32)

    def resource(self, op, a=ZERO, b=ZERO, c=ZERO, x=0, y=0, z=0):
        fields = self.ipc.step(op, a, b, c, x, y, z, 0).split()
        return tuple(map(int, fields[1:3])) if fields[0] == '1' else ZERO

    def lookup(self, key):
        return self.ipc.lookup(self.services, key)

    def release(self, s):
        if s['domain'] != ZERO:
            assert self.ipc.step(10, s['domain'], ZERO, ZERO, 0, 0, 0, 0).startswith('1 ')
        s.update(domain=ZERO, root=ZERO, endpoint=ZERO, deadline=0, retry=0)

    def failed(self, s, reason):
        self.release(s)
        s.update(state=FAILED, reason=reason)
        if s['attempts'] < s['limit']:
            retry = self.ipc.now + s['delay']
            if retry <= MAX64:
                s.update(state=BACKOFF, retry=retry)
            else:
                s['reason'] = CLOCK

    def attempt(self, s):
        s.update(attempts=s['attempts']+1, retry=0, reason=NONE)
        deadline = self.ipc.now + s['ttl']
        if deadline > MAX64:
            s.update(state=FAILED, reason=CLOCK)
            return
        domain = self.resource(0, x=16, y=32)
        root = self.resource(1, domain, x=7) if domain != ZERO else ZERO
        endpoint = self.resource(3, domain, root, x=4) if root != ZERO else ZERO
        s.update(domain=domain, root=root, endpoint=endpoint)
        if endpoint == ZERO:
            self.failed(s, RESOURCE)
        else:
            s.update(state=STARTING, deadline=deadline)

    def step(self, op, a, b, x, y, z):
        ok, key = False, ZERO
        control = a == self.controller
        s = self.lookup(a if op in (2, 3, 4) else b)
        if op == 0:
            index = self.ipc.a.free(self.services)
            if control and 1 <= x <= 4 and y and z and index is not None:
                key = self.ipc.a.insert(self.services, index, dict(state=STOPPED, attempts=0,
                    limit=x, reason=NONE, delay=y, ttl=z, deadline=0, retry=0,
                    domain=ZERO, root=ZERO, endpoint=ZERO))
                ok = True
        elif op == 1:
            if control and s is not None and s['state'] == STOPPED and s['attempts'] < s['limit']:
                self.attempt(s)
                ok = True
        elif op in (2, 3):
            if (s is not None and s['state'] == (STARTING if op == 2 else RUNNING)
                    and b == s['domain'] and self.ipc.now+s['ttl'] <= MAX64):
                s.update(state=RUNNING, deadline=self.ipc.now+s['ttl'])
                ok = True
        elif op == 4:
            if s is not None and s['state'] in (STARTING, RUNNING) and b == s['domain']:
                self.failed(s, CRASH)
                ok = True
        elif op == 5:
            if control and s is not None and s['state'] in (STARTING, RUNNING, BACKOFF):
                self.release(s)
                s.update(state=STOPPED, reason=NONE)
                ok = True
        elif op == 6:
            if control and s is not None and s['state'] in (STOPPED, FAILED):
                s.update(state=STOPPED, reason=NONE, attempts=0)
                ok = True
        elif op == 7:
            if control and s is not None:
                self.release(s)
                self.services[b[0]-1][1] = None
                ok = True
        elif op == 8:
            if control and x >= self.ipc.now:
                self.ipc.step(12, ZERO, ZERO, ZERO, x, 0, 0, 0)
                for _, record in self.services:
                    if record is not None and record['state'] in (STARTING, RUNNING) and record['deadline'] <= x:
                        self.failed(record, WATCHDOG)
                due = [record for _, record in self.services
                       if record is not None and record['state'] == BACKOFF and record['retry'] <= x]
                for record in due:
                    self.attempt(record)
                ok = True
        return f'{int(ok)} {key[0]} {key[1]}\n'

    def snapshot(self):
        parts = [self.ipc.snapshot().rstrip('\n'), 'C,'+','.join(map(str, self.controller))]
        for gen, s in self.services:
            values = [gen] + ([s[k] for k in ('state', 'attempts', 'limit', 'reason', 'delay', 'ttl', 'deadline', 'retry')]
                            + [v for k in ('domain', 'root', 'endpoint') for v in s[k]] if s else [0]*14)
            parts.append('V'+','.join(map(str, values)))
        return ' '.join(parts)+'\n'


def generate(path, expected, seed, count, ipc_class, authority_class):
    rng, oracle = random.Random(seed), Oracle(ipc_class, authority_class)
    history, domains = [ZERO], [ZERO]
    outcomes = {str(i): dict(pass_=0, deny=0) for i in range(9)}
    with path.open('w') as inputs, expected.open('w') as outputs:
        for step in range(count):
            op = rng.choices(range(9), [9, 12, 12, 10, 8, 5, 5, 4, 17])[0]
            live = oracle.ipc.live(oracle.services)
            candidates = [k for k in live if oracle.lookup(k)['state'] in
                {1: (STOPPED,), 2: (STARTING,), 3: (RUNNING,), 4: (STARTING, RUNNING),
                 5: (STARTING, RUNNING, BACKOFF), 6: (STOPPED, FAILED)}.get(op, range(6))]
            service = rng.choice(candidates) if candidates and rng.random() < .85 else rng.choice(history)
            s = oracle.lookup(service)
            controller = oracle.controller if rng.random() < .92 else rng.choice([ZERO, (1, 2), (2, 1), (9, 0)])
            a, b = controller, service
            x, y, z = 0, 0, 0
            if op == 0:
                x = rng.choice([0, 1, 2, 3, 4, 4, 5])
                y, z = rng.choice([0, 1, 5, 11]), rng.choice([0, 1, 7, 20, 50])
            elif op in (2, 3, 4):
                a = service
                b = s['domain'] if s is not None and rng.random() < .9 else rng.choice(domains)
            elif op == 8:
                x = max(0, oracle.ipc.now + rng.choice([-1, 0, 1, 4, 10, 20, 1000]))
            result = oracle.step(op, a, b, x, y, z)
            inputs.write(' '.join(map(str, (op, *a, *b, x, y, z)))+'\n')
            outputs.write(result)
            fields = result.split()
            ok = fields[0] == '1'
            outcomes[str(op)]['pass_' if ok else 'deny'] += 1
            if ok and op == 0:
                history.append(tuple(map(int, fields[1:3])))
            domains.extend(record['domain'] for _, record in oracle.services
                           if record is not None and record['domain'] != ZERO and record['domain'] not in domains[-8:])
            if (step+1) % 257 == 0:
                outputs.write(oracle.snapshot())
        outputs.write(oracle.snapshot())
    assert all(v['pass_'] and v['deny'] for v in outcomes.values()), outcomes
    return outcomes


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert __debug__
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--transitions', type=int, default=100000)
    args = parser.parse_args()
    assert args.transitions >= 10000
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = out/'source-inputs'
    for directory, names in [('supervisor', ['supervisor.h', 'test_supervisor.c', 'test_supervisor.py', 'test_mutations.py', 'compile_probe.c']),
                             ('ipc', ['ipc.h', 'test_ipc.py', 'compile_probe.c']),
                             ('authority', ['authority.h', 'test_authority.py'])]:
        (source/directory).mkdir(parents=True)
        for name in names:
            shutil.copy2(HERE.parent/directory/name, source/directory/name)
    source_hashes = {str(p.relative_to(source)): sha(p) for p in sorted(source.rglob('*')) if p.is_file()}
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:abort_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    commands = {}

    def run(label, command, input_path=None):
        commands[label] = dict(argv=command, stdin=str(input_path) if input_path else None)
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        with (out/(label+'.stdout')).open('wb') as stdout, (out/(label+'.stderr')).open('wb') as stderr:
            if input_path:
                with input_path.open('rb') as stdin:
                    result = subprocess.run(command, stdin=stdin, stdout=stdout, stderr=stderr, env=env, timeout=120)
            else:
                result = subprocess.run(command, stdout=stdout, stderr=stderr, env=env, timeout=120)
        assert result.returncode == 0, (label, result.returncode)
        assert not (out/(label+'.stderr')).read_bytes(), label

    run('clang-version', ['clang', '--version'])
    run('python-version', [sys.executable, '--version'])
    flags = ['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O1', '-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer']
    run('compile', flags+[str(source/'supervisor/test_supervisor.c'), '-o', str(out/'test-supervisor')])
    run('directed', [str(out/'test-supervisor')])
    run('armv7-compile', ['clang', '--target=armv7a-none-eabi', '-mcpu=cortex-a9', '-marm', '-ffreestanding', '-fno-builtin',
        '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-Os', '-c', str(source/'supervisor/compile_probe.c'), '-o', str(out/'probe.o')])
    authority_class = load(source/'authority/test_authority.py', 'authority_oracle').Oracle
    ipc_class = load(source/'ipc/test_ipc.py', 'ipc_oracle').Oracle
    outcomes = {}
    for seed in [0x53555031, 0x53555032]:
        name = f'corpus-{seed}'
        corpus_path, expected = out/(name+'.in'), out/(name+'.expected')
        outcomes[name] = generate(corpus_path, expected, seed, args.transitions, ipc_class, authority_class)
        for suffix in ['', '-repeat']:
            run(name+suffix, [str(out/'test-supervisor'), 'corpus'], corpus_path)
            assert (out/(name+suffix+'.stdout')).read_bytes() == expected.read_bytes(), name+suffix
    run('mutation-checks', [sys.executable, str(source/'supervisor/test_mutations.py'), '--source', str(source), '--out', str(out/'mutations')])
    result = dict(result='PASS', transitions_per_seed=args.transitions, seeds=outcomes, repeat=True,
                  snapshots_per_seed=args.transitions//257+1, mutation_checks=8, source_hashes=source_hashes,
                  host='Clang strict C11 ASan/UBSan directed resource/IPC composition plus Python control-plane oracle',
                  random_scope='Supervisor control plane only, no randomized client messages/resource pressure',
                  leak_sanitizer='DISABLED: unsupported on host', armv7='freestanding compile ONLY, no link/boot/runtime',
                  limitations='Trusted serialized host policy model, no service launch/processes/kernel enforcement/public ABI')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    hashes = {str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}
    (out/'hashes.json').write_text(json.dumps(hashes, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
