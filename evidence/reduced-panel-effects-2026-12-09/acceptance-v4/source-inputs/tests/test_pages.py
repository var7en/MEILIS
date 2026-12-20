"""Exact-source host acceptance for the private early-page allocator."""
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
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parent.parent
    inputs = ['pages.c', 'early.h', 'tests/test_pages.c', 'tests/test_pages.py']
    source = out/'source-inputs'
    for name in inputs:
        dest = source/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root/name, dest)
    fixture = out/'host-fixture'
    fixture.mkdir()
    shutil.copy2(source/'pages.c', fixture/'pages.c')
    header = (source/'early.h').read_text()
    for line in ['    EARLY_POOL_BASE = 0x40400000,\n',
                 '    EARLY_POOL_END = EARLY_POOL_BASE + 4 * PAGE_SIZE,\n',
                 '    EARLY_POOL_RESERVED = EARLY_POOL_BASE + PAGE_SIZE,\n']:
        assert header.count(line) == 1
        header = header.replace(line, '')
    assert header.count('    uint32_t base;') == 1
    header = header.replace('    uint32_t base;', '    uintptr_t base;')
    header = header.replace('enum {\n    RAM_BASE', '#define EARLY_POOL_BASE ((uintptr_t)UINT64_C(0x140400000))\n#define EARLY_POOL_END (EARLY_POOL_BASE + 4 * PAGE_SIZE)\n#define EARLY_POOL_RESERVED (EARLY_POOL_BASE + PAGE_SIZE)\n\nenum {\n    RAM_BASE', 1)
    (fixture/'early.h').write_text(header)
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:abort_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    commands = []

    def run(argv, name, sanitized=False):
        result = subprocess.run(list(map(str, argv)), capture_output=True, timeout=120,
                                env=env if sanitized else None)
        (out/(name+'.stdout')).write_bytes(result.stdout)
        (out/(name+'.stderr')).write_bytes(result.stderr)
        commands.append(dict(argv=list(map(str, argv)), name=name, returncode=result.returncode,
                             sanitized=sanitized))
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        return result

    assert run(['clang', '--version'], 'clang-version').returncode == 0
    flags = ['clang', '-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic', '-O1', '-g', '-fno-omit-frame-pointer']
    binary = out/'test-pages'
    assert run(flags + ['-fsanitize=address,undefined', '-I', fixture, fixture/'pages.c', source/'tests/test_pages.c', '-o', binary], 'compile').returncode == 0
    first = run([binary], 'directed-corpus-1', True)
    assert first.returncode == 0 and b'EARLY PAGES host PASS' in first.stdout and not first.stderr
    second = run([binary], 'directed-corpus-2', True)
    assert second.returncode == 0 and first.stdout == second.stdout and not second.stderr
    original = (source/'pages.c').read_text()
    release_start = original.index('bool pages_release(')
    release_end = original.index('\nbool pages_self_check(', release_start)
    release = original[release_start:release_end]
    wipe = '    for (unsigned word = 0; word < PAGE_SIZE / sizeof(*data); ++word)\n        data[word] = 0;'
    edits = {
        'no-release-wipe': (wipe, '    (void)data;'),
        'first-word-only': ('word < PAGE_SIZE / sizeof(*data)', 'word < 1'),
        'last-word-left': ('word < PAGE_SIZE / sizeof(*data)', 'word + 1 < PAGE_SIZE / sizeof(*data)'),
        'wrong-owner-accepted': (' || pool->owner[index] != owner', ''),
        'reserved-owner-accepted': ('(pool->reserved_mask & (1u << index)) || ', ''),
        'no-range-check': (' || base < EARLY_POOL_BASE || base >= EARLY_POOL_END', ''),
        'unaligned-release': (' || base % PAGE_SIZE', ''),
        'owner-not-cleared': ('    pool->owner[index] = 0;', '    pool->owner[index] = owner;'),
    }
    mutations = {}
    for name, (old, new) in edits.items():
        assert release.count(old) == 1, name
        case = out/'mutations'/name
        case.mkdir(parents=True)
        mutant = case/'pages.c'
        shutil.copy2(fixture/'early.h', case/'early.h')
        mutant.write_text(original[:release_start] + release.replace(old, new) + original[release_end:])
        executable = case/'test-pages-mutant'
        compiled = run(flags + ['-I', fixture, mutant, source/'tests/test_pages.c', '-o', executable], 'mutant-'+name+'-compile')
        assert compiled.returncode == 0, name
        result = run([executable], 'mutant-'+name)
        assert result.returncode < 0, (name, result.returncode)
        mutations[name] = dict(compile_returncode=compiled.returncode, runtime_returncode=result.returncode,
                               rejected=True, assertion=b'Assertion' in result.stderr or b'assertion' in result.stderr,
                               sanitized=False)
    result = dict(result='PASS', source_hashes={name: sha(source/name) for name in inputs},
                  exact_pages_c=sha(fixture/'pages.c') == sha(source/'pages.c'),
                  host_header='Pool rebased to 0x140400000; range.base widened to uintptr_t; NOT original ARM boot-record ABI',
                  reservation_masks=16, all_misaligned_offsets=4095,
                  transitions_per_seed=100000, seeds=2, repeat=True, c_executions=400000,
                  mutation_checks=mutations, sanitizers='ASan/UBSan', leak_sanitizer='DISABLED unsupported',
                  mapping='hint-only private mmap; no MAP_FIXED; adjacent and reserved canaries',
                  limitations='Exact pages.c with host-only header adaptation; original ARM addresses/boot-record ABI require separate QEMU acceptance; trusted serialized fixture, not security enforcement or physical erasure')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    (out/'hashes.json').write_text(json.dumps({str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
