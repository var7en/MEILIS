#!/usr/bin/env python3
"""Build one isolated ARM ELF and check its QEMU PL011 transcript per input."""

import argparse
import hashlib
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parent
MAILBOX = 0x40211000
SLOT = 0x40211100
HEADER = (0x30464341, 0, 60, 1, 0x40000000, 0x20000000, 4)
RESERVES = (
    0x40000000, 0x00200000,
    0x40200000, 0x00010000,
    0x40210000, 0x00001000,
    0x40211000, 0x00001000,
)
RECORD = HEADER + RESERVES


def changed(**fields):
    words = list(RECORD)
    for index, value in fields.items():
        words[int(index[1:])] = value
    return words


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, help="existing parent for throwaway files")
    parser.add_argument("--log", type=Path, required=True, help="new transcript path")
    args = parser.parse_args()
    with args.log.open("x", encoding="utf-8", buffering=1) as log:
        def record(message):
            print(message, file=log)

        def command(argv, cwd=None):
            record("$ " + shlex.join(map(str, argv)))
            result = subprocess.run(argv, cwd=cwd, timeout=30, capture_output=True, text=True)
            if result.stdout:
                record(result.stdout.rstrip())
            if result.stderr:
                record(result.stderr.rstrip())
            result.check_returncode()
            return result.stdout.strip()

        try:
            with tempfile.TemporaryDirectory(prefix="arc-handoff-", dir=args.scratch) as directory:
                work = Path(directory)
                rustc = Path.home() / ".cargo/bin/rustc"
                sysroot = Path(command([rustc, "--print", "sysroot"]))
                linker = sysroot / "lib/rustlib/aarch64-apple-darwin/bin/rust-lld"
                clang = command(["xcrun", "--find", "clang"])
                objdump = command(["xcrun", "--find", "llvm-objdump"])
                qemu = "qemu-system-arm"
                for tool in ([clang], [objdump], [linker, "-flavor", "gnu"], [qemu]):
                    command(tool + ["--version"])
                for name in ("entry.S", "fixture.c", "layout.ld", "run.py"):
                    record(f"SHA-256 {name}: {hashlib.sha256((SOURCE / name).read_bytes()).hexdigest()}")

                target = [clang, "--target=armv7-none-eabi", "-mcpu=cortex-a15", "-marm"]
                command(target + ["-c", SOURCE / "entry.S", "-o", "entry.o"], work)
                command(target + [
                    "-mfloat-abi=soft", "-O2", "-ffreestanding", "-fno-builtin",
                    "-fno-stack-protector", "-Wall", "-Wextra", "-Werror",
                    "-c", SOURCE / "fixture.c", "-o", "fixture.o",
                ], work)
                command([linker, "-flavor", "gnu", "-m", "armelf", "--no-undefined",
                         "-T", SOURCE / "layout.ld", "entry.o", "fixture.o", "-o", "fixture.elf"], work)
                record("SHA-256 fixture.elf: " + hashlib.sha256((work / "fixture.elf").read_bytes()).hexdigest())
                command([objdump, "-f", "-p", "-h", "fixture.elf"], work)

                cases = [("valid", SLOT, RECORD, "OK")] * 10 + [
                    ("unmapped_pointer", 0x70000000, RECORD, "BAD_POINTER"),
                    ("misaligned_pointer", SLOT + 1, RECORD, "BAD_POINTER"),
                    ("short_header", SLOT + 124, RECORD, "SHORT_HEADER"),
                    ("magic", SLOT, changed(w0=0), "BAD_MAGIC"),
                    ("version", SLOT, changed(w1=1), "BAD_VERSION"),
                    ("short_length", SLOT, changed(w2=56), "BAD_LENGTH"),
                    ("crosses_slot_end", SLOT + 72, RECORD, "BAD_LENGTH"),
                    ("too_many_reserves", SLOT, changed(w6=9), "BAD_LENGTH"),
                    ("profile", SLOT, changed(w3=2), "BAD_PROFILE"),
                    ("ram_overflow", SLOT, changed(w5=0xc0000000), "BAD_RAM"),
                    ("empty_reserve", SLOT, changed(w14=0), "BAD_RANGE"),
                    ("reserve_overflow", SLOT, changed(w13=0xfffffff0), "BAD_RANGE"),
                    ("outside_ram", SLOT, changed(w13=0x60000000), "OUTSIDE_RAM"),
                    ("overlap", SLOT, changed(w13=0x40210800), "OVERLAP"),
                    ("missing_slot", SLOT, changed(w13=0x40212000), "MISSING_RESERVE"),
                ]
                failures = 0
                for index, (name, pointer, words, expected) in enumerate(cases, 1):
                    # The slot case writes a complete record ending in scratch RAM;
                    # the validator's narrower slot must still reject the declared length.
                    record_address = pointer if name == "crosses_slot_end" else SLOT
                    payload = struct.pack(f"<{len(words)}I", *words)
                    (work / "record.bin").write_bytes(payload)
                    argv = [
                        qemu, "-M", "virt-11.1", "-cpu", "cortex-a15", "-smp", "1",
                        "-m", "512M", "-display", "none", "-serial", "stdio", "-monitor", "none",
                        "-nic", "none", "-semihosting-config", "enable=off", "-no-reboot",
                        "-device", "loader,file=fixture.elf,cpu-num=0",
                        "-device", f"loader,file=record.bin,addr={record_address:#x},force-raw=on",
                        "-device", f"loader,addr={MAILBOX:#x},data={pointer:#x},data-len=4",
                    ]
                    record(f"\nCase {index}: {name}; expected {expected}; record={payload.hex()}")
                    record("$ " + shlex.join(argv))
                    try:
                        result = subprocess.run(argv, cwd=work, timeout=1.5, stdin=subprocess.DEVNULL,
                                                capture_output=True)
                        serial, stderr, stop = result.stdout, result.stderr, f"exit {result.returncode}"
                    except subprocess.TimeoutExpired as error:
                        serial, stderr, stop = error.stdout or b"", error.stderr or b"", "host timeout"
                    passed = stop == "host timeout" and not stderr and serial == f"ARC_HANDOFF_V0 {expected}\n".encode()
                    record(f"{'PASS' if passed else 'FAIL'}: {stop}; serial={serial!r}; stderr={stderr!r}")
                    failures += not passed
                summary = f"RESULT: {len(cases) - failures}/{len(cases)} passed"
                record(summary)
                print(summary)
                return int(bool(failures))
        except (OSError, subprocess.SubprocessError) as error:
            record(f"FAIL before completion: {error}")
            raise


if __name__ == "__main__":
    raise SystemExit(run())
