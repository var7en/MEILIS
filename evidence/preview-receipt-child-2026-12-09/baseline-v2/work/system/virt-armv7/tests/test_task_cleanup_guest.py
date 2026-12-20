"""Original-header ARM task cleanup checks, with mocked execution boundaries."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    root = Path(__file__).resolve().parent.parent
    source = out/'source-inputs'
    names = ['task.c', 'pages.c', 'early.h', 'task_defs.h', 'tests/test_task_cleanup.c', 'tests/test_task_cleanup_guest.py']
    names += ['experiments/ipc/'+n for n in ['guest_support.c', 'guest_support.h', 'guest_start.S', 'guest.ld']]
    for name in names:
        target = source/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root/name, target)
    commands = []

    def run(label, argv, expected=0):
        argv = list(map(str, argv))
        try:
            r = subprocess.run(argv, capture_output=True, timeout=120)
        except subprocess.TimeoutExpired as e:
            (out/(label+'.stdout')).write_bytes(e.stdout or b'')
            (out/(label+'.stderr')).write_bytes(e.stderr or b'')
            raise
        (out/(label+'.stdout')).write_bytes(r.stdout)
        (out/(label+'.stderr')).write_bytes(r.stderr)
        commands.append(dict(label=label, argv=argv, returncode=r.returncode))
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        assert r.returncode == expected and not r.stderr, (label, r.returncode, r.stderr.decode(errors='replace'))
        return r.stdout

    clang = run('find-clang', ['xcrun', '--find', 'clang']).decode().strip()
    sysroot = Path(run('rust-sysroot', [Path.home()/'.cargo/bin/rustc', '--print', 'sysroot']).decode().strip())
    linker = sysroot/'lib/rustlib/aarch64-apple-darwin/bin/rust-lld'
    qemu = shutil.which('qemu-system-arm')
    assert qemu
    run('clang-version', [clang, '--version'])
    run('linker-version', [linker, '-flavor', 'gnu', '--version'])
    run('qemu-version', [qemu, '--version'])

    def build(label):
        directory = out/label
        directory.mkdir()
        objects = []
        for name in ['tests/test_task_cleanup.c', 'pages.c', 'experiments/ipc/guest_support.c', 'experiments/ipc/guest_start.S']:
            obj = directory/(Path(name).name+'.o')
            flags = [clang, '--target=armv7-none-eabi', '-mcpu=cortex-a15', '-marm', '-mfloat-abi=soft', '-DTASK_CLEANUP_GUEST', '-ffreestanding', '-fno-builtin', '-fno-stack-protector', '-O2', '-fno-unwind-tables', '-fno-asynchronous-unwind-tables', '-mno-unaligned-access', '-I', source]
            if name.endswith('.c'):
                flags += ['-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic']
            run(label+'-compile-'+Path(name).name, flags+['-c', source/name, '-o', obj])
            objects.append(obj)
        elf = directory/'task-cleanup.elf'
        run(label+'-link', [linker, '-flavor', 'gnu', '-m', 'armelf', '--no-undefined', '-T', source/'experiments/ipc/guest.ld', *objects, '-o', elf])
        data = elf.read_bytes()
        h = struct.unpack_from('<16sHHIIIIIHHHHHH', data)
        assert h[0][:7] == b'\x7fELF\x01\x01\x01' and h[1:3] == (2, 40) and h[4] == 0x40200000
        segments = [struct.unpack_from('<8I', data, h[5]+i*h[9]) for i in range(h[10])]
        assert len(segments) == 2 and all(s[0] == 1 and s[2] == s[3] for s in segments)
        assert [s[6] for s in segments] == [5, 6]
        assert max(s[2]+s[5] for s in segments) <= 0x403fc000
        return elf

    first, repeat = build('first'), build('repeat')
    assert first.read_bytes() == repeat.read_bytes()
    logs = []
    for i, elf in enumerate([first, repeat]):
        command = [qemu, '-machine', 'virt,secure=off,virtualization=off', '-cpu', 'cortex-a15', '-m', '64M', '-display', 'none', '-serial', 'stdio', '-monitor', 'none', '-nic', 'none', '-no-reboot', '-semihosting-config', 'enable=on,target=native', '-kernel', elf]
        text = run('qemu-'+str(i+1), command)
        assert b'TASK cleanup ARM control-plane PASS' in text and b'assertion failure' not in text
        logs.append(text)
    assert logs[0] == logs[1]
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    result = dict(result='PASS', original_header=True, exact_task_and_pages=True, clean_builds_identical=True, cold_runs=2, source_hashes={n: sha(source/n) for n in names}, elf_sha256=sha(first), limitations='Single privileged ARM test context with mocked MMU/timer/User-entry; no real User execution, timer interrupt or MMU enforcement. Original header/address/32-bit descriptor arithmetic checked.')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    (out/'hashes.json').write_text(json.dumps({str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
