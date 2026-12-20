#!/usr/bin/env python3
"""Check directed-test sensitivity using isolated deliberately broken copies."""
import argparse
import json
import os
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
MUTATIONS = {
    'owner-check': [('!am_same(g->owner, owner)', 'false')],
    'rights-escalation': [('(rights & ~source->rights)', 'false')],
    'one-pass-collection': [('pass < AM_GRANTS', 'pass < 1')],
    'unwiped-bytes': [('am_zero(o, sizeof(*o));', 'o->live = false; o->creator = (struct am_key){0, 0};')],
    'domain-wrap': [('d->generation != UINT32_MAX', 'true')],
    'grant-wrap': [('m->grants[i].generation != UINT32_MAX', 'true'), ('g->generation != UINT32_MAX', 'true')],
    'object-quota': [('am_objects_used(m, owner) >= d->object_limit', 'false')],
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    out = args.out.resolve()
    results = {}
    for name, edits in MUTATIONS.items():
        case = out/name
        case.mkdir()
        text = (HERE/'authority.h').read_text()
        for old, new in edits:
            assert text.count(old) == 1, (name, old)
            text = text.replace(old, new)
        (case/'authority.h').write_text(text)
        (case/'test_authority.c').write_bytes((HERE/'test_authority.c').read_bytes())
        binary = case/'test-authority'
        compile_result = subprocess.run(['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic',
                                         '-O1', str(case/'test_authority.c'), '-o', str(binary)],
                                        capture_output=True, timeout=60)
        (case/'compile.stdout').write_bytes(compile_result.stdout)
        (case/'compile.stderr').write_bytes(compile_result.stderr)
        assert compile_result.returncode == 0, (name, compile_result.stderr)
        result = subprocess.run([str(binary)], capture_output=True, timeout=60,
                                env=dict(os.environ, MallocNanoZone='0'))
        (case/'run.stdout').write_bytes(result.stdout)
        (case/'run.stderr').write_bytes(result.stderr)
        assert result.returncode != 0 and b'Assertion failed:' in result.stderr, (name, result.returncode, result.stderr)
        results[name] = {'rejected_by_assertion': True, 'returncode': result.returncode}
    payload = dict(result='PASS', scope='Seven directed sensitivity checks, not exhaustive mutation or independent review', cases=results)
    (out/'result.json').write_text(json.dumps(payload, indent=2)+'\n')
    print(json.dumps(payload, indent=2))


if __name__ == '__main__':
    main()
