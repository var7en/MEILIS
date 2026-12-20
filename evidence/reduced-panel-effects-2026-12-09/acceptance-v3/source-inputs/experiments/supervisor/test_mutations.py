#!/usr/bin/env python3
"""Eight targeted directed-test sensitivity checks, not independent review."""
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
        'stop-replenishes-budget': ('s->state = SM_STOPPED;\n    s->reason = SM_NONE;\n    return true;\n}\n\nstatic bool sm_recover',
                                   's->state = SM_STOPPED;\n    s->attempts = 0;\n    s->reason = SM_NONE;\n    return true;\n}\n\nstatic bool sm_recover'),
        'stale-crash-accepted': ('if (!s || !sm_active(s) || !am_same(s->domain, domain) ||\n        !am_domain_live(&m->ipc.authority, domain)) return false;',
                                 'if (!s || !sm_active(s) || !am_domain_live(&m->ipc.authority, s->domain)) return false;\n    (void)domain;'),
        'failure-leaks-domain': ('sm_release(m, s);\n    s->reason = reason;', '(void)m;\n    s->reason = reason;'),
        'late-watchdog': ('sm_active(s) && s->deadline <= now', 'sm_active(s) && s->deadline < now'),
        'any-live-controller': ('return am_same(controller, m->controller) && am_domain_live(&m->ipc.authority, controller);',
                               'return am_domain_live(&m->ipc.authority, controller);'),
        'early-retry': ('s->retry = m->ipc.now + s->delay;', 's->retry = m->ipc.now + s->delay - 1;'),
        'service-generation-wrap': ('s->state == SM_EMPTY && s->generation != UINT32_MAX', 's->state == SM_EMPTY'),
        'unchecked-deadline': ('if (s->ttl > UINT64_MAX - m->ipc.now) {', 'if (false) {'),
    }
    cases = {}
    for name, (old, new) in mutations.items():
        directory = args.out/name
        shutil.copytree(args.source, directory/'source')
        header = directory/'source/supervisor/supervisor.h'
        text = header.read_text()
        assert text.count(old) == 1, name
        header.write_text(text.replace(old, new))
        command = ['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O1', '-g',
                   str(directory/'source/supervisor/test_supervisor.c'), '-o', str(directory/'test-mutant')]
        compile_result = subprocess.run(command, capture_output=True, timeout=60)
        (directory/'compile.stdout').write_bytes(compile_result.stdout)
        (directory/'compile.stderr').write_bytes(compile_result.stderr)
        assert compile_result.returncode == 0 and not compile_result.stderr, name
        result = subprocess.run([str(directory/'test-mutant')], capture_output=True, env=os.environ, timeout=15)
        (directory/'run.stdout').write_bytes(result.stdout)
        (directory/'run.stderr').write_bytes(result.stderr)
        rejected = result.returncode != 0 and b'Assertion failed:' in result.stderr
        assert rejected, (name, result.returncode, result.stderr.decode(errors='replace'))
        cases[name] = dict(argv=command, compile_returncode=0, runtime_returncode=result.returncode, rejected_by_assertion=rejected)
    result = dict(result='PASS', cases=cases, limitation='8 selected mutations only; not independent review')
    (args.out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
