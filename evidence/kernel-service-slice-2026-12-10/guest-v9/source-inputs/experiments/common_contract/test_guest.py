#!/usr/bin/env python3
"""Build and run the private D-13 ARMv7/QEMU conformance fixture."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess

HERE = Path(__file__).resolve().parent
INPUTS = [
    "test_guest.py", "guest_contract.c", "guest_support.h", "guest_support.c",
    "guest_start.S", "guest.ld", "GUEST_README.md",
]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert __debug__
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = out / "source-inputs"
    source.mkdir()
    for name in INPUTS:
        shutil.copy2(HERE / name, source / name)
    commands = []

    def run(label, command, timeout=60):
        command = [str(item) for item in command]
        commands.append({"label": label, "argv": command})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        result = subprocess.run(command, capture_output=True, timeout=timeout)
        (out / f"{label}.stdout").write_bytes(result.stdout)
        (out / f"{label}.stderr").write_bytes(result.stderr)
        assert result.returncode == 0, (label, result.returncode, result.stderr.decode(errors="replace"))
        assert not result.stderr, (label, result.stderr.decode(errors="replace"))
        return result.stdout.decode()

    clang = run("find-clang", ["xcrun", "--find", "clang"]).strip()
    sysroot = Path(run("rust-sysroot", [Path.home() / ".cargo/bin/rustc", "--print", "sysroot"]).strip())
    linker = sysroot / "lib/rustlib/aarch64-apple-darwin/bin/rust-lld"
    qemu = shutil.which("qemu-system-arm")
    assert qemu, "qemu-system-arm is required"
    run("clang-version", [clang, "--version"])
    run("linker-version", [linker, "-flavor", "gnu", "--version"])
    run("qemu-version", [qemu, "--version"])

    target = [clang, "--target=armv7-none-eabi", "-mcpu=cortex-a15", "-marm", "-mfloat-abi=soft"]
    objects = []
    for name in ["guest_contract.c", "guest_support.c", "guest_start.S"]:
        obj = out / f"{name}.o"
        flags = ["-ffreestanding", "-fno-builtin", "-fno-stack-protector", "-O2",
                 "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-mno-unaligned-access"]
        if name.endswith(".c"):
            flags += ["-std=c11", "-Wall", "-Wextra", "-Werror", "-pedantic"]
        run(f"compile-{name}", target + flags + ["-c", source / name, "-o", obj])
        objects.append(obj)
    elf = out / "common-contract-directed.elf"
    run("link", [linker, "-flavor", "gnu", "-m", "armelf", "--no-undefined", "-T", source / "guest.ld", *objects, "-o", elf])

    data = elf.read_bytes()
    header = struct.unpack_from("<16sHHIIIIIHHHHHH", data)
    assert header[0][:7] == b"\x7fELF\x01\x01\x01" and header[1:3] == (2, 40) and header[4] == 0x40200000
    segments = [struct.unpack_from("<8I", data, header[5] + i * header[9]) for i in range(header[10])]
    assert len(segments) == 2 and all(segment[0] == 1 and segment[2] == segment[3] for segment in segments)
    assert (segments[0][6], segments[1][6]) == (5, 6)

    command = [qemu, "-machine", "virt,secure=off,virtualization=off", "-cpu", "cortex-a15", "-m", "64M",
               "-display", "none", "-serial", "stdio", "-monitor", "none", "-nic", "none", "-no-reboot",
               "-semihosting-config", "enable=on,target=native", "-kernel", elf]
    logs = [run(f"qemu-{index}", command) for index in (1, 2)]
    assert logs[0] == logs[1]
    assert "D-13 common-contract directed fixture PASS" in logs[0]
    assert "assertion failure" not in logs[0]

    result = {
        "result": "PASS",
        "target": "ARMv7 Cortex-A15 QEMU virt; single privileged fixture; MMU/caches off",
        "cold_process_runs": 2,
        "elf_sha256": sha256(elf),
        "source_hashes": {str(path.relative_to(source)): sha256(path) for path in sorted(source.iterdir())},
        "limitations": "Directed private fixture only; not a MEILIS kernel/service integration, real process/VM/IPC enforcement, durable storage, security review or hardware qualification.",
    }
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    (out / "hashes.json").write_text(json.dumps({str(path.relative_to(out)): sha256(path) for path in sorted(out.rglob("*")) if path.is_file()}, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
