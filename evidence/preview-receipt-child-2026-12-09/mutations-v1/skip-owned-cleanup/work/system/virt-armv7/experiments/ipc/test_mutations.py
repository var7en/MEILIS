#!/usr/bin/env python3
"""Directed-test sensitivity, not exhaustive mutation analysis or independent review."""
import argparse
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess


def main():
    assert __debug__
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    mutations = {
        'receive-owner': ('!am_same(m->endpoints[endpoint.slot - 1].owner, service)) return false;\n    unsigned selected',
                          'false) return false;\n    unsigned selected'),
        'reverse-fifo': ('r->sequence < m->requests[selected].sequence', 'r->sequence > m->requests[selected].sequence'),
        'retained-request': ('am_zero(r->request, sizeof(r->request));', '(void)0;'),
        'deferred-revoke': ('if (!am_revoke(&m->authority, owner, grant)) return false;\n    im_reconcile(m);',
                            'if (!am_revoke(&m->authority, owner, grant)) return false;'),
        'late-expiry': ('else if (r->deadline <= m->now)', 'else if (r->deadline < m->now)'),
        'sender-quota': ('im_sender_used(m, sender) >= IM_SENDER_LIMIT', 'false'),
        'request-wrap': ('r->state == IM_FREE && r->generation != UINT32_MAX', 'r->state == IM_FREE'),
        'duplicate-reply': ('r->state != IM_INFLIGHT || !am_same(r->endpoint, endpoint)',
                            '!am_same(r->endpoint, endpoint)'),
    }
    cases = {}
    for name, (old, new) in mutations.items():
        directory = args.out/name
        shutil.copytree(args.source, directory/'source')
        header = directory/'source/ipc/ipc.h'
        text = header.read_text()
        assert text.count(old) == 1, name
        header.write_text(text.replace(old, new))
        command = ['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O1', '-g',
                   str(directory/'source/ipc/test_ipc.c'), '-o', str(directory/'test-mutant')]
        compile_result = subprocess.run(command, capture_output=True)
        (directory/'compile.stdout').write_bytes(compile_result.stdout)
        (directory/'compile.stderr').write_bytes(compile_result.stderr)
        assert compile_result.returncode == 0 and not compile_result.stderr, name
        result = subprocess.run([str(directory/'test-mutant')], capture_output=True, env=os.environ)
        (directory/'run.stdout').write_bytes(result.stdout)
        (directory/'run.stderr').write_bytes(result.stderr)
        rejected = result.returncode != 0 and b'Assertion failed:' in result.stderr
        assert rejected, (name, result.returncode, result.stderr.decode(errors='replace'))
        cases[name] = dict(compile_returncode=0, runtime_returncode=result.returncode, rejected_by_assertion=rejected)
    result = dict(result='PASS', cases=cases, limitation='8 targeted mutations only; not independent review')
    (args.out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
