"""Exact-source task cleanup host checks; MMU/timer/User entry are mocks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--probe-baseline', action='store_true')
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parent.parent
    inputs = ['task.c', 'pages.c', 'early.h', 'task_defs.h', 'tests/test_task_cleanup.c', 'tests/test_task_cleanup.py']
    source = out/'source-inputs'
    for name in inputs:
        target = source/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root/name, target)
    fixture = out/'host-fixture'
    fixture.mkdir()
    for name in ['task.c', 'pages.c', 'task_defs.h']:
        shutil.copy2(source/name, fixture/name)
    header = (source/'early.h').read_text()
    for line in ['    EARLY_POOL_BASE = 0x40400000,\n', '    EARLY_POOL_END = EARLY_POOL_BASE + 4 * PAGE_SIZE,\n', '    EARLY_POOL_RESERVED = EARLY_POOL_BASE + PAGE_SIZE,\n']:
        assert header.count(line) == 1
        header = header.replace(line, '')
    assert header.count('    uint32_t base;') == 1
    header = header.replace('    uint32_t base;', '    uintptr_t base;')
    header = header.replace('enum {\n    RAM_BASE', '#define EARLY_POOL_BASE ((uintptr_t)UINT64_C(0x140400000))\n#define EARLY_POOL_END (EARLY_POOL_BASE + 4 * PAGE_SIZE)\n#define EARLY_POOL_RESERVED (EARLY_POOL_BASE + PAGE_SIZE)\n\nenum {\n    RAM_BASE', 1)
    (fixture/'early.h').write_text(header)
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:abort_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    commands = []

    def run(argv, label, sanitized=False):
        r = subprocess.run(list(map(str, argv)), capture_output=True, timeout=120, env=env if sanitized else None)
        (out/(label+'.stdout')).write_bytes(r.stdout)
        (out/(label+'.stderr')).write_bytes(r.stderr)
        commands.append(dict(argv=list(map(str, argv)), label=label, returncode=r.returncode, sanitized=sanitized))
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        return r

    assert run(['clang', '--version'], 'clang-version').returncode == 0
    flags = ['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O1', '-g', '-fno-omit-frame-pointer']
    binary = out/'test-task-cleanup'
    compiled = run(flags + ['-fsanitize=address,undefined', '-I', fixture, fixture/'pages.c', source/'tests/test_task_cleanup.c', '-o', binary], 'compile')
    assert compiled.returncode == 0, compiled.stderr.decode()
    first = run([binary], 'directed-1', True)
    assert first.returncode == 0 and b'TASK cleanup host PASS' in first.stdout and not first.stderr, (first.returncode, first.stderr.decode())
    repeat = run([binary], 'directed-2', True)
    assert repeat.returncode == 0 and repeat.stdout == first.stdout and not repeat.stderr
    probe = run([binary, 'inactive-step'], 'inactive-step', True)
    if args.probe_baseline:
        assert probe.returncode < 0, probe.returncode
        result = dict(result='BASELINE DEFECT REPRODUCED', directed='PASS', inactive_step_returncode=probe.returncode, source_hashes={n: sha(source/n) for n in inputs})
    else:
        assert probe.returncode == 0 and not probe.stderr and b'inactive step rejected' in probe.stdout
        original = (fixture/'task.c').read_text()
        edits = {
            'no-inactive-guard': ('    if (!task_launch_active())\n        return IMAGE_FAILED;\n', ''),
            'no-allocation-rollback': ('        pages_release(pool, LAUNCH_OWNER, code);', '        (void)code;'),
            'no-stack-release': ('pages_release(pool,LAUNCH_OWNER,launch_stack)', '(launch_stack != 0)'),
            'no-code-release': ('pages_release(pool,LAUNCH_OWNER,launch_page)', '(launch_page != 0)'),
            'context-not-wiped': ('launcher_context[i]=0;', 'launcher_context[i]=1;'),
            'stale-page-table': ('    task_pages[1] = 0;', '    task_pages[1] = 1;'),
            'budget-not-charged': ('        launch_budget -= interval;', '        launch_budget -= 0;'),
            'pause-not-retained': ('    if (status == TASK_PAUSED) {', '    if (status == UINT32_MAX) {'),
            'executable-stack': ('stack | L2_SMALL | L2_NORMAL_UNCACHED | L2_USER_RW | L2_XN', 'stack | L2_SMALL | L2_NORMAL_UNCACHED | L2_USER_RW'),
        }
        mutations = {}
        for name, (old, new) in edits.items():
            assert original.count(old) == 1, name
            case = out/'mutations'/name
            case.mkdir(parents=True)
            for n in ['early.h', 'task_defs.h']:
                shutil.copy2(fixture/n, case/n)
            (case/'task.c').write_text(original.replace(old, new))
            executable = case/'test-task-mutant'
            c = run(flags + ['-I', case, fixture/'pages.c', source/'tests/test_task_cleanup.c', '-o', executable], name+'-compile')
            assert c.returncode == 0, (name, c.stderr.decode())
            r = run([executable], name)
            assert r.returncode < 0 and b'Assertion' in r.stderr, (name, r.returncode, r.stderr.decode())
            mutations[name] = dict(compiled=True, runtime_returncode=r.returncode, assertion=True, sanitized=False)
        result = dict(result='PASS', source_hashes={n: sha(source/n) for n in inputs}, exact_task_c=sha(fixture/'task.c') == sha(source/'task.c'), exact_pages_c=sha(fixture/'pages.c') == sha(source/'pages.c'), host_header='Pool rebased to 0x140400000; range.base uintptr_t, not ARM ABI', sanitizers='ASan/UBSan; LSan disabled', repeat_identical=True, mutation_checks=mutations, scope='Mock MMU/timer/User entry, real task.c/pages.c; not ARM enforcement')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    (out/'hashes.json').write_text(json.dumps({str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
