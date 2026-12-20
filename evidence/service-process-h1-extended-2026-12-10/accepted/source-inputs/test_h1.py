#!/usr/bin/env python3
"""Fresh-output acceptance for the private SPIC-H1 semantic candidate."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent

class Oracle:
    """Independent, deliberately small event oracle for the required H1 paths."""
    def __init__(self):
        self.now, self.security, self.attempts, self.state = 0, False, 0, 'CREATED'
    def start(self):
        if not self.security: return 'DENIED'
        if self.state not in ('CREATED', 'BACKOFF'): return 'NOT_READY'
        self.attempts += 1; self.state = 'STARTING'; return 'OK'
    def ready(self):
        if self.state != 'STARTING': return 'NOT_READY'
        self.state = 'ACTIVE'; return 'OK'
    def fault(self):
        if self.state != 'ACTIVE': return 'STALE'
        self.state = 'BACKOFF' if self.attempts < 2 else 'FAILED'; return 'OK'
    def advance(self, now):
        assert now >= self.now
        self.now = now
        if self.state == 'BACKOFF' and now >= 1: return self.start()
        return 'OK'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def run(out, label, command, env):
    p = subprocess.run([str(x) for x in command], capture_output=True, timeout=120, env=env)
    (out / f'{label}.stdout').write_bytes(p.stdout); (out / f'{label}.stderr').write_bytes(p.stderr)
    assert p.returncode == 0, f'{label}: {p.returncode}\n{p.stderr.decode(errors="replace")[-2000:]}'

def corpus(seed, count):
    rng, o, events = random.Random(seed), Oracle(), []
    for _ in range(count):
        op = rng.choice(('start', 'ready', 'fault', 'advance'))
        if op == 'start':
            if rng.random() < .2: o.security = True
            result = o.start()
        elif op == 'ready': result = o.ready()
        elif op == 'fault': result = o.fault()
        else: result = o.advance(o.now + rng.choice((0, 1, 2)))
        events.append((op, result, o.now, o.state, o.attempts))
    return events

def main():
    p = argparse.ArgumentParser(); p.add_argument('--out', type=Path, required=True); p.add_argument('--transitions', type=int, default=4096); a=p.parse_args()
    assert a.transitions >= 1000
    out = a.out.resolve(); out.mkdir(parents=True, exist_ok=False)
    source = out / 'source-inputs'; source.mkdir()
    names = ('README.md', 'spic_h1.h', 'test_spic_h1.c', 'test_h1.py')
    for name in names: shutil.copy2(HERE / name, source / name)
    hashes = {name: sha(source / name) for name in names}
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:abort_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    run(out, 'clang-version', ['clang', '--version'], env); run(out, 'python-version', [sys.executable, '--version'], env)
    binary = out / 'test-spic-h1'
    flags = ['clang','-std=c11','-Wall','-Wextra','-Werror','-pedantic','-g','-O1','-fsanitize=address,undefined','-fno-omit-frame-pointer']
    run(out, 'compile', flags + [source/'test_spic_h1.c','-o',binary], env); run(out, 'directed', [binary], env)
    metrics = {}
    for seed in (0x53504943, 0x48314f52):
        one, two = corpus(seed, a.transitions), corpus(seed, a.transitions)
        assert one == two
        name = f'corpus-{seed}'
        (out / f'{name}.json').write_text(json.dumps(one, separators=(',', ':'))+'\n')
        (out / f'{name}-repeat.json').write_text(json.dumps(two, separators=(',', ':'))+'\n')
        assert (out / f'{name}.json').read_bytes() == (out / f'{name}-repeat.json').read_bytes()
        metrics[str(seed)] = dict(events=a.transitions, sha256=sha(out/f'{name}.json'), terminal_state=one[-1][3])
    # Mutation: changing fail-closed sensitive start to success must trip a directed assertion.
    mutant = out / 'mutant.c'; text = (source/'spic_h1.h').read_text().replace('return H1_DENIED;', 'return H1_OK;', 1)
    mutant.write_text(text)
    mutated_test = (source/'test_spic_h1.c').read_text().replace('#include "spic_h1.h"', '#include "mutant.c"')
    (out/'mutant_test.c').write_text(mutated_test)
    q = subprocess.run([*flags, out/'mutant_test.c', '-o', out/'mutant'], capture_output=True, env=env, timeout=120)
    assert q.returncode == 0
    q = subprocess.run([out/'mutant'], capture_output=True, env=env, timeout=120)
    (out/'mutation.stdout').write_bytes(q.stdout); (out/'mutation.stderr').write_bytes(q.stderr)
    assert q.returncode != 0, 'fail-closed mutation escaped directed test'
    result = dict(result='PASS', profile='SPIC-H1', transitions_per_seed=a.transitions, seeds=metrics, source_hashes=hashes,
        copied_inputs=True, build='strict C11, ASan/UBSan', directed_checks=5, oracle='independent Python lifecycle event oracle; deterministic repeated corpora', mutation_checks=1,
        limitations='Private serialized trusted host model only: no kernel enforcement, hostile isolation, process, IPC transport, timer, filesystem/durability or Storage reopen/query, public ABI, ARMv7/QEMU runtime or independent review.')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    (out/'hashes.json').write_text(json.dumps({p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file()}, indent=2)+'\n')
    print(json.dumps(result, indent=2))
if __name__ == '__main__': main()
