#!/usr/bin/env python3
"""Independent graph oracle + sanitized C run. Always requires a fresh output path."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess

HERE = Path(__file__).resolve().parent
ZERO = (0, 0)


class Oracle:
    def __init__(self):
        self.domains = [[0, None] for _ in range(8)]
        self.objects = [[0, None] for _ in range(16)]
        self.grants = [[0, None] for _ in range(32)]

    @staticmethod
    def lookup(table, key):
        slot, generation = key
        if 1 <= slot <= len(table) and generation and table[slot-1][0] == generation:
            return table[slot-1][1]
        return None

    @staticmethod
    def free(table):
        return next((i for i, (gen, item) in enumerate(table) if item is None and gen < 0xffffffff), None)

    @staticmethod
    def insert(table, index, item):
        table[index][0] += 1
        table[index][1] = item
        return index+1, table[index][0]

    def live(self, table):
        return [(i+1, gen) for i, (gen, item) in enumerate(table) if item is not None]

    def access(self, owner, handle, rights):
        g = self.lookup(self.grants, handle)
        if (self.lookup(self.domains, owner) is None or g is None or g['owner'] != owner
                or rights & g['rights'] != rights):
            return None
        return g

    def grants_used(self, owner):
        return sum(item is not None and item['owner'] == owner for _, item in self.grants)

    def revoke_set(self, doomed):
        # Breadth-first descendants, rather than the C fixed-pass collection.
        pending = list(doomed)
        while pending:
            parent = pending.pop()
            for i, (gen, item) in enumerate(self.grants):
                key = (i+1, gen)
                if item is not None and item['parent'] == parent and key not in doomed:
                    doomed.add(key)
                    pending.append(key)
        for slot, gen in doomed:
            assert self.grants[slot-1][0] == gen
            self.grants[slot-1][1] = None
        referenced = {g['object'] for _, g in self.grants if g is not None}
        for i, (gen, item) in enumerate(self.objects):
            if item is not None and (i+1, gen) not in referenced:
                self.objects[i][1] = None

    def snapshot(self):
        parts = ['S']
        for gen, d in self.domains:
            parts.append(f'D{gen},{int(d is not None)},{d[0] if d is not None else 0},{d[1] if d is not None else 0}')
        for gen, o in self.objects:
            creator = o['creator'] if o is not None else ZERO
            data = o['bytes'] if o is not None else bytes(256)
            parts.append(f'O{gen},{int(o is not None)},{creator[0]},{creator[1]}:{data.hex()}')
        for gen, g in self.grants:
            values = (gen, int(g is not None), g['rights'] if g is not None else 0,
                      *(g['owner'] if g is not None else ZERO),
                      *(g['object'] if g is not None else ZERO),
                      *(g['parent'] if g is not None else ZERO))
            parts.append('G' + ','.join(map(str, values)))
        return ' '.join(parts) + '\n'

    def step(self, op, a, h, b, arg, offset):
        result, ok, value = ZERO, False, 0xd3
        if op == 0:
            index = self.free(self.domains)
            if 1 <= arg <= 16 and 1 <= offset <= 32 and index is not None:
                result = self.insert(self.domains, index, (arg, offset))
                ok = True
        elif op == 1:
            d = self.lookup(self.domains, a)
            oi, gi = self.free(self.objects), self.free(self.grants)
            used = sum(o is not None and o['creator'] == a for _, o in self.objects)
            if (d is not None and 1 <= arg <= 7 and used < d[0] and self.grants_used(a) < d[1]
                    and oi is not None and gi is not None):
                obj = self.insert(self.objects, oi, {'creator': a, 'bytes': bytearray(256)})
                result = self.insert(self.grants, gi, {'owner': a, 'object': obj, 'parent': ZERO, 'rights': arg})
                ok = True
        elif op == 2:
            g, d, index = self.access(a, h, 4), self.lookup(self.domains, b), self.free(self.grants)
            if (g is not None and d is not None and arg > 0 and not arg & ~g['rights']
                    and self.grants_used(b) < d[1] and index is not None):
                result = self.insert(self.grants, index, {'owner': b, 'object': g['object'], 'parent': h, 'rights': arg})
                ok = True
        elif op == 3:
            if self.access(a, h, 0) is not None:
                self.revoke_set({h})
                ok = True
        elif op == 4:
            if self.lookup(self.domains, a) is not None:
                doomed = {key for key in self.live(self.grants) if self.lookup(self.grants, key)['owner'] == a}
                self.revoke_set(doomed)
                self.domains[a[0]-1][1] = None
                ok = True
        elif op in (5, 6):
            g = self.access(a, h, 1 if op == 5 else 2)
            if g is not None and offset < 256:
                data = self.lookup(self.objects, g['object'])['bytes']
                if op == 5:
                    value = data[offset]
                else:
                    data[offset] = arg & 255
                ok = True
        masks = [sum(1 << i for i, (_, v) in enumerate(table) if v is not None)
                 for table in [self.domains, self.objects, self.grants]]
        return (int(ok), *result, value, *masks)


def generate(path, expected, seed, count):
    rng, oracle = random.Random(seed), Oracle()
    past_domains, past_grants = [ZERO], [ZERO]
    outcomes = {str(i): {'pass': 0, 'deny': 0} for i in range(7)}

    def choose(table, past):
        live = oracle.live(table)
        if live and rng.random() < .85:
            return rng.choice(live)
        return rng.choice(past) if rng.random() < .8 else (rng.choice([0,1,9,17,33,0xffffffff]), rng.randrange(10))

    with path.open('w') as inputs, expected.open('w') as outputs:
        for _ in range(count):
            op = rng.choices(range(7), [8, 19, 20, 10, 5, 18, 20])[0]
            a = choose(oracle.domains, past_domains)
            b = choose(oracle.domains, past_domains)
            h = choose(oracle.grants, past_grants)
            g = oracle.lookup(oracle.grants, h)
            if g is not None and rng.random() < .85:
                a = g['owner']
            arg = rng.randrange(16)
            offset = rng.randrange(256) if rng.random() < .8 else rng.choice([256,257,0xffffffff])
            if op == 0:
                arg, offset = rng.choice([0,1,2,4,16,17]), rng.choice([0,1,2,4,8,32,33])
            elif op == 1:
                arg = rng.choice([1,2,3,4,5,6,7,7,7,0,8,0xffffffff])
            elif op == 2 and g is not None and rng.random() < .7:
                arg = rng.choice([r for r in range(1, 8) if not r & ~g['rights']])
            elif op == 6:
                arg = rng.randrange(256)
            result = oracle.step(op, a, h, b, arg, offset)
            inputs.write(' '.join(map(str, (op,*a,*h,*b,arg,offset)))+'\n')
            outputs.write(' '.join(map(str, result))+'\n')
            if (_ + 1) % 257 == 0:
                outputs.write(oracle.snapshot())
            outcomes[str(op)]['pass' if result[0] else 'deny'] += 1
            if result[0] and op == 0:
                past_domains.append(tuple(result[1:3]))
            if result[0] and op in (1,2):
                past_grants.append(tuple(result[1:3]))
        outputs.write(oracle.snapshot())
    assert all(v['pass'] > 0 and v['deny'] > 0 for v in outcomes.values()), outcomes
    return outcomes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--transitions', type=int, default=100000)
    args = parser.parse_args()
    assert args.transitions >= 1000
    args.out.mkdir(parents=True, exist_ok=False)
    out = args.out.resolve()
    inputs_dir = out/'source-inputs'
    inputs_dir.mkdir()
    source_hashes = {}
    for name in ['authority.h', 'test_authority.c', 'test_authority.py', 'compile_probe.c', 'test_mutations.py']:
        data = (HERE/name).read_bytes()
        (inputs_dir/name).write_bytes(data)
        source_hashes[name] = hashlib.sha256(data).hexdigest()
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:abort_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')

    def run(command, name):
        p = subprocess.run(list(map(str, command)), capture_output=True, env=env, timeout=180)
        (out/(name+'.stdout')).write_bytes(p.stdout)
        (out/(name+'.stderr')).write_bytes(p.stderr)
        assert p.returncode == 0, (name, p.returncode, p.stderr.decode(errors='replace')[-4000:])
        return p.stdout

    run(['clang', '--version'], 'clang-version')
    run([os.sys.executable, '--version'], 'python-version')
    binary = out/'test-authority'
    run(['clang','-std=c11','-Wall','-Wextra','-Werror','-pedantic','-g','-O1',
         '-fsanitize=address,undefined','-fno-omit-frame-pointer',HERE/'test_authority.c','-o',binary], 'compile')
    run([binary], 'directed')
    metrics = {}
    for seed in [0x4d45494c, 0x5245564f]:
        name = f'corpus-{seed}'
        inputs, expected = out/(name+'.txt'), out/(name+'.expected')
        metrics[name] = generate(inputs, expected, seed, args.transitions)
        actual = run([binary, inputs], name)
        assert actual == expected.read_bytes(), name+' oracle mismatch'
        repeated = run([binary, inputs], name+'-repeat')
        assert actual == repeated, name+' repeat mismatch'
    run(['clang','--target=armv7-none-eabi','-mcpu=cortex-a15','-marm','-std=c11',
         '-ffreestanding','-fno-builtin','-Wall','-Wextra','-Werror','-pedantic','-O2',
         '-c',HERE/'compile_probe.c','-o',out/'authority-armv7.o'], 'armv7-compile')
    run([os.sys.executable, HERE/'test_mutations.py', '--out', out/'mutations'], 'mutations')
    result = dict(result='PASS',transitions_per_seed=args.transitions,seeds=metrics,
                  source_hashes=source_hashes, semantic_snapshots_per_seed=args.transitions // 257 + 1,
                  mutation_checks=7, leak_sanitizer='DISABLED: unsupported by host ASan; fixed arrays, no allocation in model',
                  repeat=True,host='Clang ASan/UBSan; directed and Python graph oracle',
                  armv7='freestanding compile ONLY; not linked or booted',
                  limitations='Private model, trusted caller memory/identity, serialized only; no security enforcement/kernel integration/public ABI')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.is_file()}
    (out/'hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
