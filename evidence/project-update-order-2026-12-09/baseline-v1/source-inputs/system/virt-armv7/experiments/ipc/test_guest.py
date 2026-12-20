#!/usr/bin/env python3
"""Isolated ARMv7 directed model test; no OS/runtime/driver enforcement claim."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess

HERE = Path(__file__).resolve().parent


def main():
    assert __debug__
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = out/'source-inputs'
    (source/'ipc').mkdir(parents=True)
    (source/'authority').mkdir()
    for name in ['test_guest.py', 'ipc.h', 'test_ipc.c', 'guest_support.h', 'guest_support.c', 'guest_start.S', 'guest.ld']:
        shutil.copy2(HERE/name, source/'ipc'/name)
    shutil.copy2(HERE.parent/'authority/authority.h', source/'authority/authority.h')
    commands = []

    def run(label, command, timeout=60):
        command = list(map(str, command))
        commands.append(dict(label=label, argv=command))
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        try:
            result = subprocess.run(command, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            (out/(label+'.stdout')).write_bytes(exc.stdout or b'')
            (out/(label+'.stderr')).write_bytes(exc.stderr or b'')
            raise
        (out/(label+'.stdout')).write_bytes(result.stdout)
        (out/(label+'.stderr')).write_bytes(result.stderr)
        assert result.returncode == 0, (label, result.returncode, result.stderr.decode(errors='replace'))
        assert not result.stderr, (label, result.stderr)
        return result.stdout.decode()

    clang = run('find-clang', ['xcrun', '--find', 'clang']).strip()
    sysroot = Path(run('rust-sysroot', [Path.home()/'.cargo/bin/rustc', '--print', 'sysroot']).strip())
    linker = sysroot/'lib/rustlib/aarch64-apple-darwin/bin/rust-lld'
    qemu = shutil.which('qemu-system-arm')
    assert qemu
    run('clang-version', [clang, '--version'])
    run('linker-version', [linker, '-flavor', 'gnu', '--version'])
    run('qemu-version', [qemu, '--version'])
    target = [clang, '--target=armv7-none-eabi', '-mcpu=cortex-a15', '-marm', '-mfloat-abi=soft']
    objects = []
    for name in ['test_ipc.c', 'guest_support.c', 'guest_start.S']:
        obj = out/(name+'.o')
        flags = ['-DIM_GUEST', '-ffreestanding', '-fno-builtin', '-fno-stack-protector', '-O2',
                 '-fno-unwind-tables', '-fno-asynchronous-unwind-tables', '-mno-unaligned-access']
        if name.endswith('.c'):
            flags += ['-std=c11', '-Wall', '-Wextra', '-Werror', '-pedantic']
        run('compile-'+name, target+flags+['-c', source/'ipc'/name, '-o', obj])
        objects.append(obj)
    elf = out/'ipc-directed.elf'
    run('link', [linker, '-flavor', 'gnu', '-m', 'armelf', '--no-undefined', '-T', source/'ipc/guest.ld', *objects, '-o', elf])
    data = elf.read_bytes()
    h = struct.unpack_from('<16sHHIIIIIHHHHHH', data)
    assert h[0][:7] == b'\x7fELF\x01\x01\x01' and h[1:3] == (2, 40) and h[4] == 0x40200000
    segments = [struct.unpack_from('<8I', data, h[5]+i*h[9]) for i in range(h[10])]
    assert len(segments) == 2 and all(s[0] == 1 and s[2] == s[3] for s in segments)
    code, ram = segments
    assert (code[6], ram[6]) == (5, 6)
    assert code[2] == h[4] and code[2]+code[5] <= ram[2] and ram[2]+ram[5] <= 0x40400000
    command = [qemu, '-machine', 'virt,secure=off,virtualization=off', '-cpu', 'cortex-a15',
               '-m', '64M', '-display', 'none', '-serial', 'stdio', '-monitor', 'none',
               '-nic', 'none', '-no-reboot', '-semihosting-config', 'enable=on,target=native', '-kernel', elf]
    expected = ['directed lifecycle Q/I/R x cancel/expiry/revoke/endpoint/service/sender-close PASS',
                'IPC directed PASS']
    logs = []
    for i in range(2):
        text = run(f'qemu-{i+1}', command)
        assert all(marker in text for marker in expected), text
        assert 'all lengths copy independence' in text and 'assertion failure' not in text
        logs.append(text)
    assert logs[0] == logs[1]
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    result = dict(result='PASS', target='ARMv7 Cortex-A15 QEMU virt, MMU/caches off, single privileged test context',
                  cold_process_runs=2, directed_test_source='same test_ipc.c directed assertions as host',
                  source_hashes={str(p.relative_to(source)): sha(p) for p in sorted(source.rglob('*')) if p.is_file()},
                  elf_sha256=sha(elf), segments=segments,
                  limitations='Isolated model only. Not MEILIS kernel integration, processes/VM, IPC syscall/enforcement, hardware, performance or full ARM corpus acceptance.')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    (out/'hashes.json').write_text(json.dumps({str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
