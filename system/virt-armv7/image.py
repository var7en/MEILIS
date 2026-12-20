#!/usr/bin/env python3
"""Local build and QEMU runner for the first MEILIS virtual image."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shlex
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import zlib

import initpack
import pack_disk


ROOT = Path(__file__).resolve().parent
PROGRAMS = ("hello", "longcalc")
ARTIFACTS = ("hello.bin", "longcalc.bin", "init.img", "meilis.elf")
STAGES = (
    "MEILIS BOOT", "MEILIS HANDOFF OK", "MEILIS VECTOR OK",
    "MEILIS PAGES OK", "MEILIS TIMER IRQ OK", "MEILIS MMU FAULT OK",
    "MEILIS MEMORY MAP RO OK", "MEILIS INIT IMAGE OK", "MEILIS VIRTUAL BOOT OK",
)
NEGATIVES = {
    "TEST_BAD_VERSION": ("boot", STAGES[:1] + ("MEILIS ERROR HANDOFF_HEADER",)),
    "TEST_OVERLAP": ("boot", STAGES[:1] + ("MEILIS ERROR HANDOFF_OVERLAP",)),
    "TEST_BAD_POINTER": ("boot", STAGES[:1] + ("MEILIS ERROR HANDOFF_POINTER",)),
    "TEST_TRUNCATED": ("boot", STAGES[:1] + ("MEILIS ERROR HANDOFF_HEADER",)),
    "TEST_OVERFLOW": ("boot", STAGES[:1] + ("MEILIS ERROR HANDOFF_RANGE",)),
    "TEST_FRAMEBUFFER_MISSING": ("boot", STAGES[:1] + ("MEILIS ERROR HANDOFF_COVERAGE",)),
    "TEST_RESERVE_MISSING": ("boot", STAGES[:3] + ("MEILIS ERROR PAGES",)),
    "TEST_TIMER_MASKED": ("platform", STAGES[:4] + ("MEILIS ERROR TIMER",)),
    "TEST_MMU_MAPPED": ("mmu", STAGES[:5] + ("MEILIS ERROR MMU",)),
    "TEST_MMU_MAP_WRITABLE": ("mmu", STAGES[:5] + ("MEILIS ERROR MAP_PROTECTION",)),
}
INIT_NEGATIVES = (
    "INIT_TRUNCATED", "INIT_BAD_RANGE", "INIT_OVERSIZE_FILE", "INIT_OVERLAP", "INIT_DUPLICATE",
)


def describe(argv):
    print("$ " + shlex.join(map(str, argv)), flush=True)


def command(argv, cwd=None):
    describe(argv)
    result = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=30)
    if result.stdout:
        print(result.stdout.rstrip(), flush=True)
    if result.stderr:
        print(result.stderr.rstrip(), flush=True)
    result.check_returncode()
    return result.stdout.strip()


def inspect(path):
    contents = path.read_bytes()
    if len(contents) < 52:
        raise ValueError("truncated ELF32 header")
    header = struct.unpack_from("<16sHHIIIIIHHHHHH", contents)
    if header[0][:7] != b"\x7fELF\x01\x01\x01" or header[1:3] != (2, 40):
        raise ValueError("expected static ARM ELF32 executable")
    if header[3] != 1 or header[8:11] != (52, 32, 3):
        raise ValueError("unexpected ELF32 version or header sizes")
    if header[5] < 52 or header[5] + 3 * 32 > len(contents):
        raise ValueError("ELF32 program table is outside the file")
    segments = [struct.unpack_from("<8I", contents, header[5] + i * header[9])
                for i in range(header[10])]
    for segment in segments:
        if (segment[4] > segment[5] or segment[1] > len(contents) or
                segment[4] > len(contents) - segment[1]):
            raise ValueError("ELF32 load segment is outside the file or memory size")
    code, initial, data = segments
    if not (code[0] == initial[0] == data[0] == 1 and (code[6], initial[6], data[6]) == (5, 4, 6)
            and code[3] == header[4] == 0x40200000
            and 0 < initial[4] == initial[5] <= 16384
            and code[3] + code[5] <= initial[3]
            and initial[3] + initial[5] <= data[3] and data[3] + data[5] <= 0x40300000):
        raise ValueError("unexpected entry, segment permissions or image bounds")
    print(f"ARM ELF32 entry={header[4]:#x}; disjoint RX/R/RW load segments; "
          f"sha256={hashlib.sha256(contents).hexdigest()}", flush=True)
    return contents


def build(directory, variant=None, persistence=False, screen_volume=False):
    if sys.platform == "linux":
        clang = shutil.which("clang")
        linker = shutil.which("ld.lld")
        if not clang or not linker:
            raise RuntimeError("ARMv7 requires clang and ld.lld on PATH")
    else:
        rustc = Path.home() / ".cargo/bin/rustc"
        sysroot = Path(command([rustc, "--print", "sysroot"]))
        linker = sysroot / "lib/rustlib/aarch64-apple-darwin/bin/rust-lld"
        clang = command(["xcrun", "--find", "clang"])
    target = [clang, "--target=armv7-none-eabi", "-mcpu=cortex-a15", "-marm", "-mfloat-abi=soft"]
    command([clang, "--version"])
    command([linker, "-flavor", "gnu", "--version"])
    programs = []
    for name in PROGRAMS:
        obj, binary = name + ".o", name + ".bin"
        command(target + ["-c", ROOT / "programs" / (name + ".S"), "-o", obj], directory)
        command([linker, "-flavor", "gnu", "-m", "armelf", "--no-undefined", "--oformat=binary",
                 "-T", ROOT / "programs/program.ld", obj, "-o", binary], directory)
        program = (directory / binary).read_bytes()
        programs.append((name, 2, program))
        print(f"{binary}: {len(program)} bytes sha256={hashlib.sha256(program).hexdigest()}", flush=True)
    files = ROOT / "init-files"
    packed = initpack.pack([
        ("welcome.txt", 1, (files / "welcome.txt").read_bytes()),
        ("route.txt", 1, (files / "route.txt").read_bytes()),
    ] + programs)
    initial = initpack.test_image(packed, variant if variant in INIT_NEGATIVES else None)
    (directory / "init.img").write_bytes(initial)
    print(f"init.img: {len(initial)} bytes sha256={hashlib.sha256(initial).hexdigest()}", flush=True)
    assembly = ("start", "task_entry", "task_program", "init_blob")
    for name in assembly:
        command(target + ["-c", ROOT / (name + ".S"), "-o", name + ".o"], directory)
    modules = ("boot", "kernel", "platform", "mmu", "pages", "console", "task",
               "init_image", "block", "diskfs", "ramfb", "keyboard")
    if persistence:
        modules += ("experiments/persistence", "experiments/namespace_guest")
    for name in modules:
        defines = [f"-D{variant}"] if variant in NEGATIVES and name == NEGATIVES[variant][0] else []
        if name=="init_image":
            import zlib
            defines.append(f"-DMEILIS_INIT_CRC={zlib.crc32(initial)}u")
        if screen_volume and name in ("ramfb","block"):defines.append("-DMEILIS_SCREEN_VOLUME")
        if persistence:
            defines.append("-DMEILIS_PERSIST_EXPERIMENT")
        if name=="ramfb" or (persistence and name in ("diskfs", "experiments/namespace_guest")):
            defines.append("-mno-unaligned-access")
        command(target + [
            "-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-fno-stack-protector",
            "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-Wall", "-Wextra", "-Werror",
        ] + defines + ["-c", ROOT / (name + ".c"), "-o", Path(name).name + ".o"], directory)
    command([linker, "-flavor", "gnu", "-m", "armelf", "--no-undefined",
             "-T", ROOT / "link.ld"] + [Path(name).name + ".o" for name in assembly + modules] +
            ["-o", "meilis.elf"], directory)
    path = directory / "meilis.elf"
    inspect(path)
    return path


def qemu_args(image, disk=None, fail_sector=None, scratch_write=False, fail_flush=False):
    if (scratch_write and disk is None) or (fail_flush and not scratch_write):
        raise ValueError("persistence options require the isolated scratch disk")
    machine = os.getenv("MEILIS_QEMU_MACHINE", "virt-11.1")
    if machine not in ("virt-11.1", "virt-10.0"):
        raise ValueError("Unsupported MEILIS_QEMU_MACHINE")
    argv = [
        "qemu-system-arm", "-M", f"{machine},secure=off,virtualization=off,gic-version=2",
        "-cpu", "cortex-a15", "-smp", "1", "-m", "512M", "-display", "none",
        "-serial", "stdio", "-monitor", "none", "-nic", "none", "-no-reboot",
        "-semihosting-config", "enable=off", "-d", "guest_errors",
        "-device", f"loader,file={image},cpu-num=0",
    ]
    if disk is not None:
        sizes = {"persistence.raw": 3 * 512, "namespace-transaction.raw": 262 * 512}
        if scratch_write and (disk.is_symlink() or not disk.is_file() or
                              disk.stat().st_size != sizes.get(disk.name)):
            raise ValueError("write experiment accepts only its disposable scratch files")
        backend = {
            "driver": "raw", "read-only": not scratch_write,
            "file": {"driver": "file", "filename": str(disk), "read-only": not scratch_write},
        }
        if scratch_write:
            backend["cache"] = {"no-flush": False}
        if fail_sector is not None:
            backend = {
                "driver": "blkdebug", "read-only": True, "image": backend,
                "inject-error": [{"event": "none", "iotype": "read", "sector": fail_sector,
                                  "errno": 5, "once": True}],
            }
        if isinstance(fail_flush, Path):
            backend = {"driver": "nbd", "server": {"type": "unix", "path": str(fail_flush)},
                       "cache": {"no-flush": False}}
        elif fail_flush:
            backend = {
                "driver": "blkdebug", "read-only": False, "image": backend,
                "inject-error": [{"event": "none", "iotype": "flush", "errno": 5, "once": True}],
            }
        backend["node-name"] = "fixture"
        argv += [
            "-global", "virtio-mmio.force-legacy=false",
            "-blockdev", json.dumps(backend, separators=(",", ":")),
            "-device", "virtio-blk-device,drive=fixture",
        ]
    return argv


def guest(image, expected):
    argv = qemu_args(image)
    describe(argv)
    try:
        result = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=2)
    except subprocess.TimeoutExpired as error:
        serial, stderr = error.stdout or b"", error.stderr or b""
        print(f"serial={serial!r}; stderr={stderr!r}; stopped by harness", flush=True)
        transcript = ("\r\n".join(expected) + "\r\n").encode()
        if expected == STAGES:
            transcript += b"meilis> "
        return not stderr and serial == transcript
    print(f"unexpected QEMU exit {result.returncode}; serial={result.stdout!r}; "
          f"stderr={result.stderr!r}", flush=True)
    return False


def stop_guest(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def publish(source, output):
    # The runnable ELF is self-contained. Replace it last, atomically on the
    # destination volume; the companion artifacts are for local inspection.
    with tempfile.TemporaryDirectory(prefix=".publish-", dir=output) as directory:
        staging = Path(directory)
        for name in ARTIFACTS:
            shutil.copyfile(source / name, staging / name)
        for name in ARTIFACTS:
            (staging / name).replace(output / name)


def console_roundtrip(image, disk=None, fail_sector=None, disk_checks=None,
                      scratch_write=False, fail_flush=False, qmp_fd=None, keyboard=False,
                      pointer=False, portrait=False, rtc=None):
    argv = qemu_args(image, disk, fail_sector, scratch_write, fail_flush)
    inherited = ()
    if rtc: argv+=["-rtc","base="+rtc]
    if qmp_fd is not None:
        argv += display_devices(keyboard, pointer, portrait)
        argv += ["-chardev", f"socket,id=screenqmp,fd={qmp_fd}"]
        if os.getenv("MEILIS_QEMU_MACHINE") == "virt-10.0":
            argv += ["-mon", "chardev=screenqmp,mode=control"]
        else:
            argv += ["-object", "monitor-qmp,id=screen-monitor,chardev=screenqmp"]
        inherited = (qmp_fd,)
    describe(argv)
    prompt = b"meilis> "
    with subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, bufsize=0,
                          pass_fds=inherited) as process, selectors.DefaultSelector() as reader:
        reader.register(process.stdout, selectors.EVENT_READ)
        reader.register(process.stderr, selectors.EVENT_READ)
        pending = b""

        def read_response():
            nonlocal pending
            deadline = time.monotonic() + 4
            while prompt not in pending:
                remaining = deadline - time.monotonic()
                events = reader.select(remaining) if remaining > 0 else []
                if not events:
                    raise ValueError(f"console prompt timed out; partial={pending!r}")
                for key, _ in events:
                    block = os.read(key.fileobj.fileno(), 4096)
                    if key.fileobj is process.stderr:
                        if block:
                            raise ValueError(f"QEMU stderr={block!r}")
                        reader.unregister(key.fileobj)
                    elif not block:
                        raise ValueError(f"QEMU closed serial; partial={pending!r}")
                    else:
                        pending += block
                        if len(pending) > 8192:
                            raise ValueError("serial response too large")
            text, pending = pending.split(prompt, 1)
            print(f"serial={text + prompt!r}", flush=True)
            return text.decode("utf8").replace("\r\n", "\n")

        def exchange(data):
            print(f"input={data!r}", flush=True)
            if process.stdin.write(data) != len(data):
                raise ValueError("short serial write")
            return read_response()

        def expect(data, expected):
            actual = exchange(data)
            if actual != expected:
                raise ValueError(f"expected {expected!r}, got {actual!r}")

        def uptime():
            output = exchange(b"uptime\r")
            match = re.fullmatch(r"uptime\nuptime seconds=(\d+) ticks=0x([0-9a-f]{16}) frequency_hz=(\d+)\n", output)
            if match is None:
                raise ValueError(f"invalid uptime output: {output!r}")
            seconds, ticks, hz = int(match[1]), int(match[2], 16), int(match[3])
            if hz <= 0 or ticks <= 0 or seconds != ticks // hz:
                raise ValueError(f"inconsistent timer values: {output!r}")
            return seconds, ticks, hz

        try:
            if read_response() != "\n".join(STAGES) + "\n":
                raise ValueError("unexpected boot transcript")
            if disk_checks is not None:
                disk_checks(expect)
                return True
            if disk is not None:
                expect(b"disk\n", "disk\ndisk: virtio-blk read-only sectors=4 sector_bytes=512\n")
                expect(b"disk read 0\n", "disk read 0\nMEILIS read-only storage fixture.\n")
                if fail_sector is not None:
                    expect(b"disk read 1\n", "disk read 1\ndisk: unavailable: device returned a read error\n")
                    expect(b"disk read 0\n", "disk read 0\ndisk: unavailable: device returned a read error\n")
                    expect(b"run hello\n", "run hello\nrun: exit result=451 resources=released\n")
                    print("PASS backend read error reported, failed queue not reused, console still usable",
                          flush=True)
                    return True
                expect(b"disk read 1\n", "disk read 1\nSector one came from the virtual disk.\n")
                expect(b"disk read 4\n", "disk read 4\ndisk: sector out of range\n")
                expect(b"disk read 4294967295\n", "disk read 4294967295\ndisk: sector out of range\n")
                expect(b"disk read 4294967296\n", "disk read 4294967296\nusage: disk read SECTOR\n")
                expect(b"disk read 2\n", "disk read 2\ndisk: incomplete record\n")
                expect(b"disk read 3\n", "disk read 3\ndisk: invalid record\n")
                for _ in range(6):  # carry the queue ring across its wrap boundary
                    expect(b"disk read 1\n", "disk read 1\nSector one came from the virtual disk.\n")
                expect(b"run hello\n", "run hello\nrun: exit result=451 resources=released\n")
                print("PASS read-only virtio-blk, sector bounds, incomplete record and queue reuse",
                      flush=True)
                return True
            expect(b"  help \t\r\n", "  help  \ncommands: help status uptime memory diag task task check ls cat run queue disk screen\n")
            expect(b"screen\n", "screen\nscreen: unavailable: etc/ramfb absent\n")
            expect(b"disk\n", "disk\ndisk: unavailable: no virtio-blk device\n")
            expect(b"disk read 0\n", "disk read 0\ndisk: unavailable: no virtio-blk device\n")
            expect(b"disk ls\n", "disk ls\ndisk: unavailable: no virtio-blk device\n")
            expect(b"disk cat welcome.txt\n", "disk cat welcome.txt\ndisk: unavailable: no virtio-blk device\n")
            expect(b"persist get\n", "persist get\nerror: unknown command; try help\n")
            expect(b"persist set alpha\n", "persist set alpha\nerror: unknown command; try help\n")
            status = "status: running virt-armv7 timer_test_irqs=2 task_timeout_irqs="
            expect(b"statux\x7fs\n", "statux\b \bs\n" + status + "0\n")
            first_seconds, first_ticks, hz = uptime()
            memory = exchange(b"memory\n")
            if not re.fullmatch(r"memory\nmemory ram_kib=524288 reserved_kib=[1-9]\d* "
                                r"pool_pages=4 free=3 owned=0 reserved=1\n", memory):
                raise ValueError(f"invalid memory counters: {memory!r}")
            expect(b"diag\r", "diag\ndiag read-only: page_map=ok counter=ok\n")
            # Give the guest clock time to cross an integer-second boundary.
            time.sleep(1.1)
            second_seconds, second_ticks, second_hz = uptime()
            if second_seconds <= first_seconds or second_ticks <= first_ticks or second_hz != hz:
                raise ValueError("counter or seconds did not advance consistently")
            expect(b"diag write\n", "diag write\nerror: unknown command; try help\n")
            expect(b"help\x00\n", "help\nerror: invalid or too long input\n")
            expect(b"x" * 72 + b"\n", "x" * 63 + "\nerror: invalid or too long input\n")
            expect(b"memory\n", memory)
            demo = ("task\ntask: user exit result=17 stack=released\n"
                    "task: user exit result=27 stack=released\n")
            expect(b"task\r", demo)
            expect(b"memory\n", memory)
            expect(b"task check\n",
                   "task check\ntask check: unsupported call rejected\n"
                   "task check: unmapped read rejected\ntask check: RX write rejected\n"
                   "task check: kernel read rejected\n")
            expect(b"task\n", demo)
            expect(b"memory\n", memory)
            expect(b"diag\r", "diag\ndiag read-only: page_map=ok counter=ok\n")
            expect(b"ls\n", "ls\nfile welcome.txt\nfile route.txt\nexec hello\nexec longcalc\n")
            expect(b"cat welcome.txt\r", "cat welcome.txt\nДобро пожаловать в MEILIS.\nЭти файлы доступны для чтения.\n")
            expect(b"cat route.txt\n", "cat route.txt\nНажмите значок на главном экране.\nДля возврата нажмите полоску внизу.\n")
            expect(b"cat hello\n", "cat hello\nerror: not a text file\n")
            expect(b"cat missing\n", "cat missing\nerror: no such file\n")
            expect(b"run\n", "run\nusage: run NAME\n")
            expect(b"run missing\n", "run missing\nerror: no such file\n")
            expect(b"run welcome.txt\n", "run welcome.txt\nerror: not executable\n")
            launched = "run hello\nrun: exit result=451 resources=released\n"
            expect(b"run hello\n", launched)
            expect(b"memory\n", memory)
            expect(b"run longcalc\n", "run longcalc\nrun: time budget exceeded resources=released\n")
            expect(b"status\n", "status\n" + status + "1\n")
            expect(b"memory\n", memory)
            expect(b"run hello\n", launched)
            expect(b"memory\n", memory)
            expect(b"queue hello missing\n", "queue hello missing\nerror: no such file\n")
            expect(b"queue hello\n", "queue hello\nusage: queue FIRST SECOND\n")
            expect(b"queue longcalc hello\n", "queue longcalc hello\n"
                   "queue: longcalc ready\nqueue: hello ready\n"
                   "queue: longcalc running\nqueue: longcalc timed-out resources=released\n"
                   "queue: hello running\nqueue: hello done result=451 resources=released\n")
            expect(b"status\n", "status\n" + status + "2\n")
            expect(b"memory\n", memory)
            expect(b"queue hello longcalc\n", "queue hello longcalc\n"
                   "queue: hello ready\nqueue: longcalc ready\n"
                   "queue: hello running\nqueue: hello done result=451 resources=released\n"
                   "queue: longcalc running\nqueue: longcalc timed-out resources=released\n")
            expect(b"status\n", "status\n" + status + "3\n")
            expect(b"memory\n", memory)
            expect(b"task\n", demo)
            print("PASS initial image, User-mode timer budgets, FIFO queue and page cleanup", flush=True)
            return True
        except (ValueError, OSError) as error:
            print(f"FAIL interactive PL011: {error}", flush=True)
            return False
        finally:
            stop_guest(process)


def storage_roundtrip(image, directory):
    def sector(text, declared=None):
        length = len(text) if declared is None else declared
        return (b"MEILDAT1" + struct.pack("<H", length) + text).ljust(512, b"\0")

    fixture = (
        sector(b"MEILIS read-only storage fixture.\n") +
        sector(b"Sector one came from the virtual disk.\n") +
        sector(b"short\n", 503) +
        bytes(512)
    )
    disk = directory / "read-only-fixture.raw"
    with disk.open("xb") as raw:
        raw.write(fixture)
    disk.chmod(0o444)
    print(f"Generated temporary disk {disk}: size={len(fixture)}, "
          f"sha256={hashlib.sha256(fixture).hexdigest()}", flush=True)
    passed = console_roundtrip(image, disk)
    error_passed = console_roundtrip(image, disk, fail_sector=1)
    if disk.read_bytes() != fixture:
        print("FAIL temporary disk changed", flush=True)
        return False
    print("PASS temporary disk unchanged", flush=True)
    return passed and error_passed


def pack_namespace(disk):
    command([sys.executable, ROOT / "pack_disk.py", ROOT / "disk-files", disk])
    contents = disk.read_bytes()
    print(f"Packed namespace: sha256={hashlib.sha256(contents).hexdigest()}", flush=True)
    return contents


def namespace_roundtrip(image, directory):
    disk = directory / "namespace.raw"
    original = pack_namespace(disk)
    if pack_namespace(directory / "namespace-repacked.raw") != original:
        raise ValueError("two offline namespace images differ")
    print("PASS reproducible offline namespace image", flush=True)
    sector = pack_disk.SECTOR_SIZE
    _, _, count, _, _ = pack_disk.HEADER.unpack_from(original)
    capacity = len(original) // sector
    journal = (ROOT / "disk-files/journal.txt").read_text("ascii")
    welcome = (ROOT / "disk-files/welcome.txt").read_text("ascii")
    if not sector < len(journal) <= 2 * sector:
        raise ValueError("expected journal fixture to span two sectors")
    _, first_sector, _, _, _ = pack_disk.ENTRY.unpack_from(original, sector)
    tail_sector = first_sector + 1
    listing = f"disk ls\njournal.txt bytes={len(journal)}\nwelcome.txt bytes={len(welcome)}\n"
    hello = "run hello\nrun: exit result=451 resources=released\n"

    def valid(expect):
        expect(b"disk ls\n", listing)
        expect(b"disk cat welcome.txt\n", "disk cat welcome.txt\n" + welcome)
        expect(b"disk cat journal.txt\n", "disk cat journal.txt\n" + journal)
        expect(b"disk cat missing.txt\n", "disk cat missing.txt\ndisk fs: no such file\n")
        expect(b"disk cat ../welcome.txt\n", "disk cat ../welcome.txt\ndisk fs: no such file\n")
        expect(b"cat welcome.txt\n", "cat welcome.txt\nДобро пожаловать в MEILIS.\nЭти файлы доступны для чтения.\n")
        expect(b"run hello\n", hello)
        print("PASS named file reads over virtio-blk, including a multi-sector file", flush=True)

    def changed_byte(offset):
        data = bytearray(original)
        data[offset] ^= 1
        return bytes(data)

    def replace_directory(offset, replacement):
        table = bytearray(original[sector:2 * sector])
        table[offset:offset + len(replacement)] = replacement
        return pack_disk.pack_header(count, capacity, table) + table + original[2 * sector:]

    passed = console_roundtrip(image, disk, disk_checks=valid)
    cases = (
        ("header-checksum", changed_byte(24), b"disk ls", "disk fs: invalid header"),
        ("directory-checksum", changed_byte(sector), b"disk ls", "disk fs: directory checksum failed"),
        ("invalid-name", replace_directory(0, b"/"), b"disk ls", "disk fs: invalid directory"),
        ("duplicate-name", replace_directory(pack_disk.ENTRY.size, original[sector:sector + 16]),
         b"disk ls", "disk fs: invalid directory"),
        ("extent-bounds", replace_directory(16, struct.pack("<I", capacity)),
         b"disk ls", "disk fs: invalid directory"),
        ("late-file-corruption", changed_byte(tail_sector * sector + 8),
         b"disk cat journal.txt", "disk fs: file checksum failed"),
        ("late-file-io", original, b"disk cat journal.txt", "disk: unavailable: device returned a read error"),
    )
    for name, data, request, error in cases:
        fixture = directory / (name + ".raw")
        with fixture.open("xb") as output:
            output.write(data)
        fixture.chmod(0o444)
        print(f"Namespace negative: {name}, sha256={hashlib.sha256(data).hexdigest()}", flush=True)

        def rejected(expect):
            expect(request + b"\n", request.decode("ascii") + "\n" + error + "\n")
            expect(b"run hello\n", hello)
            print(f"PASS {name}: exact refusal, no partial output, console still usable", flush=True)

        ok = console_roundtrip(image, fixture, fail_sector=tail_sector if name == "late-file-io" else None,
                               disk_checks=rejected)
        passed = passed and ok and fixture.read_bytes() == data
    return passed and disk.read_bytes() == original


def persistence_roundtrip(image, directory):
    sector = pack_disk.SECTOR_SIZE
    guard = b"MEILLOG1".ljust(sector, b"\0")
    blank = bytes(sector)
    initial = guard + blank + blank
    hello = "run hello\nrun: exit result=451 resources=released\n"

    def new_scratch(name, contents):
        folder = directory / name
        folder.mkdir()
        disk = folder / "persistence.raw"
        with disk.open("xb") as file:
            file.write(contents)
        return disk

    def slot(generation, text):
        body = (struct.pack("<4sII", b"SLT1", generation, len(text)) + text).ljust(sector - 4, b"\0")
        return body + struct.pack("<I", zlib.crc32(body))

    disk = new_scratch("restart-chain", initial)
    alpha, beta = slot(1, b"alpha"), slot(2, b"beta")

    def run(label, expect, path=disk, writable=True, fail_flush=False):
        print(f"Persistence boot: {label}; starting sha256={hashlib.sha256(path.read_bytes()).hexdigest()}",
              flush=True)
        if not console_roundtrip(image, path, disk_checks=expect, scratch_write=writable,
                                 fail_flush=fail_flush):
            raise ValueError(f"persistence boot failed: {label}")

    def first_boot(expect):
        expect(b"disk\n", "disk\ndisk: virtio-blk scratch FLUSH sectors=3 sector_bytes=512\n")
        expect(b"persist get\n", "persist get\npersist: empty\n")
        expect(b"persist set alpha\n", "persist set alpha\npersist: committed generation=1 flush=ok\n")
        expect(b"run hello\n", hello)

    def reboot(expect):
        expect(b"persist get\n", "persist get\npersist: generation=1 value=alpha\n")
        expect(b"persist set beta\n", "persist set beta\npersist: committed generation=2 flush=ok\n")
        expect(b"persist get\n", "persist get\npersist: generation=2 value=beta\n")

    def recover(expect):
        expect(b"persist get\n", "persist get\npersist: generation=1 value=alpha\n")
        expect(b"run hello\n", hello)

    run("write alpha", first_boot)
    if disk.read_bytes() != guard + alpha + blank:
        raise ValueError("first boot modified bytes outside slot 1 or did not persist it")
    run("read alpha after restart, write beta", reboot)
    if disk.read_bytes() != guard + alpha + beta:
        raise ValueError("second boot did not preserve alpha when publishing beta")
    print("PASS write and explicit FLUSH across two QEMU instances, previous slot unchanged", flush=True)

    # Only the second half of the newest sector is replaced with the old
    # contents of that same slot. No live VM or real disk is involved.
    with disk.open("r+b", buffering=0) as file:
        file.seek(2 * sector + sector // 2)
        file.write(blank[sector // 2:])
        os.fsync(file.fileno())
    torn = guard + alpha + beta[:sector // 2] + blank[sector // 2:]
    run("recover alpha after synthetic torn beta", recover)
    if disk.read_bytes() != torn:
        raise ValueError("recovery modified the scratch image")
    print("PASS torn newer slot ignored; previous committed slot recovered without writing", flush=True)

    wrong = new_scratch("wrong-signature", b"MEILFS01".ljust(sector, b"\0") + blank + blank)
    before = wrong.read_bytes()

    def rejected(expect):
        expect(b"persist set alpha\n", "persist set alpha\npersist: refused scratch signature\n")

    run("reject non-scratch signature", rejected, path=wrong)
    if wrong.read_bytes() != before:
        raise ValueError("non-scratch signature did not prevent a write")
    print("PASS writable test image without scratch signature unchanged", flush=True)

    flush_error = new_scratch("flush-error", initial)

    def failed_flush(expect):
        expect(b"persist set alpha\n", "persist set alpha\n"
               "disk: unavailable: device returned a write or flush error\n"
               "persist: commit not acknowledged\n")
        expect(b"run hello\n", hello)

    run("reject commit acknowledgment on injected FLUSH error", failed_flush,
        path=flush_error, fail_flush=True)
    print("PASS injected FLUSH error reported and commit not acknowledged", flush=True)


def namespace_guest_roundtrip(image, directory):
    sector = pack_disk.SECTOR_SIZE
    bank_sectors = 2 + pack_disk.MAX_FILES * (pack_disk.MAX_FILE // sector)
    source = directory / "seed-files"
    source.mkdir()

    stable = b"two data sectors\n" * 60
    (source / "stable.txt").write_bytes(stable)

    def fixture(value, extra=None):
        (source / "note.txt").write_bytes(value)
        if extra is not None:
            (source / "added.txt").write_bytes(extra)
        return pack_disk.build(source)

    def descriptor(volume, generation):
        fields = struct.pack("<8sQII", b"MEILTX01", generation, len(volume), zlib.crc32(volume))
        return (fields + struct.pack("<I", zlib.crc32(fields))).ljust(sector, b"\0")

    alpha, beta = fixture(b"alpha"), fixture(b"beta")
    initial = (descriptor(alpha, 1) + bytes(sector) +
               alpha.ljust(bank_sectors * sector, b"\0") + bytes(bank_sectors * sector))
    disk = directory / "namespace-transaction.raw"

    def run(label, check, fail_flush=False):
        if not console_roundtrip(image, disk, disk_checks=check, scratch_write=True,
                                 fail_flush=fail_flush):
            raise ValueError(f"namespace transaction failed: {label}")
        print(f"PASS guest namespace transaction: {label}", flush=True)

    def get(expect, generation, value, files=2):
        expect(b"txn get\n", f"txn get\ntxn: generation={generation} files={files}\n")
        expect(b"txn cat note.txt\n", f"txn cat note.txt\n{value}\n")
        expect(b"txn cat stable.txt\n", "txn cat stable.txt\n" + stable.decode("ascii"))

    def set_file(expect, name, value, generation):
        command = f"txn set {name} {value}\n"
        expect(command.encode(), command + f"txn: committed generation={generation} flushes=2\n")

    def write(expect):
        get(expect, 1, "alpha")
        set_file(expect, "note.txt", "beta", 2)
        get(expect, 2, "beta")

    disk.write_bytes(initial)
    run("two FLUSH operations and readback", write)
    committed = disk.read_bytes()
    target = (2 + bank_sectors) * sector
    expected = (initial[:sector] + descriptor(beta, 2) + initial[2 * sector:target] +
                beta + initial[target + len(beta):])
    if committed != expected:
        raise ValueError("guest touched sectors outside the target descriptor and bank volume")
    run("restart sees beta", lambda expect: get(expect, 2, "beta"))

    for label, offset in (("torn descriptor", sector + 24), ("damaged second data sector", target + 4 * sector)):
        damaged = bytearray(committed)
        damaged[offset] ^= 1
        disk.write_bytes(damaged)
        run(label + " recovers alpha", lambda expect: get(expect, 1, "alpha"))
        if disk.read_bytes() != damaged:
            raise ValueError("recovery should not modify the medium")

    damaged = bytearray(committed)
    damaged[target + sector + 16] ^= 1  # change note.txt's directory extent
    damaged[sector:2 * sector] = descriptor(damaged[target:target + len(beta)], 2)
    disk.write_bytes(damaged)
    run("valid outer CRC with invalid directory recovers alpha", lambda expect: get(expect, 1, "alpha"))

    def ambiguous(expect):
        expect(b"txn get\n", "txn get\ntxn: no unambiguous valid scratch generation\n")

    tied = committed[:sector] + descriptor(beta, 1) + committed[2 * sector:]
    disk.write_bytes(tied)
    run("refuse ambiguous generations", ambiguous)
    if disk.read_bytes() != tied:
        raise ValueError("ambiguous disk changed")

    def flush_failure(expect):
        expect(b"txn set note.txt beta\n", "txn set note.txt beta\ntxn: commit not acknowledged\n")
        expect(b"run hello\n", "run hello\nrun: exit result=451 resources=released\n")

    disk.write_bytes(initial)
    run("reject acknowledgement on virtio FLUSH error", flush_failure, fail_flush=True)
    if disk.read_bytes()[:2 * sector] != initial[:2 * sector]:
        raise ValueError("first FLUSH failure must leave both descriptors intact")
    run("restart after failed first FLUSH sees alpha", lambda expect: get(expect, 1, "alpha"))

    from experiments.fault_backend import second_flush_fault
    disk.write_bytes(initial)
    with second_flush_fault(disk, directory / "flush.sock") as address:
        run("reject acknowledgement on second virtio FLUSH error", flush_failure, fail_flush=address)
    if disk.read_bytes() != committed:
        raise ValueError("descriptor and bank must reach the backend before failure of second FLUSH")
    run("restart finds intact unacknowledged beta", lambda expect: get(expect, 2, "beta"))

    def reuse(expect):
        set_file(expect, "added.txt", "third", 3)
        get(expect, 3, "beta", files=3)
        set_file(expect, "note.txt", "fourth", 4)
        get(expect, 4, "fourth", files=3)
        expect(b"txn cat added.txt\n", "txn cat added.txt\nthird\n")

    run("repeat commits across both banks with insertion and replacement", reuse)
    later = bytearray(disk.read_bytes())
    third, fourth = fixture(b"beta", b"third"), fixture(b"fourth", b"third")
    if (later[:2 * sector] != descriptor(third, 3) + descriptor(fourth, 4) or
            later[2 * sector:2 * sector + len(third)] != third or
            later[target:target + len(fourth)] != fourth):
        raise ValueError("reused bank did not match the independent packer")
    later[target + sector] ^= 1
    disk.write_bytes(later)
    run("recover generation 3 after reuse and a damaged generation 4",
        lambda expect: get(expect, 3, "beta", files=3))

    def refused(expect):
        expect(b"txn set note.txt beta\n", "txn set note.txt beta\ntxn: no unambiguous valid scratch generation\n")

    blank = bytes(len(initial))
    disk.write_bytes(blank)
    run("refuse blank scratch disk", refused)
    if disk.read_bytes() != blank:
        raise ValueError("unrecognized disk changed")


def display_devices(keyboard=True, pointer=True, portrait=False):
    args = ["-device", "ramfb"]
    if keyboard or pointer:
        args += ["-global", "virtio-mmio.force-legacy=false"]
    if keyboard:
        args += ["-device", "virtio-keyboard-device"]
    if pointer:
        args += ["-device", "virtio-tablet-device"]
    if portrait:
        args += ["-fw_cfg", "name=opt/meilis/layout,string=portrait"]
    return args


def screen_roundtrip(image, directory, mode="screen-test", layout=None, clock_test=None):
    portrait = mode == "portrait-test"
    width, height = (480, 800) if portrait else (880, 520)
    margin = 28 if portrait else 64
    focus = bytes.fromhex("eaeaea")
    white = bytes.fromhex("ffffff")
    accent = bytes.fromhex("000000")
    background = bytes.fromhex("ffffff")
    leading = f"screen\nscreen: ramfb {width}x{height}"
    qmp, guest_end = socket.socketpair()
    with qmp, guest_end:
        qmp.settimeout(5)
        with qmp.makefile("rb") as replies:
            def receive():
                line = replies.readline()
                if not line:
                    raise ValueError("QMP closed unexpectedly")
                return json.loads(line)

            def execute(name, **arguments):
                message = {"execute": name, "arguments": arguments}
                print(f"qmp> {message!r}", flush=True)
                qmp.sendall(json.dumps(message).encode("ascii") + b"\n")
                response = receive()
                while "event" in response:
                    response = receive()
                if "return" not in response:
                    raise ValueError(f"QMP {name} failed: {response!r}")

            def capture(name):
                path = directory / name
                execute("screendump", filename=str(path), format="ppm")
                contents = path.read_bytes()
                header = f"P6\n{width} {height}\n255\n".encode()
                if not contents.startswith(header) or len(contents) != len(header) + width * height * 3:
                    raise ValueError("unexpected QEMU screenshot dimensions or format")
                return contents[len(header):]

            def pixel(frame, x, y):
                start = (y * width + x) * 3
                return frame[start:start + 3]

            def tab_is_selected(frame, tab):
                if portrait and tab==0:
                    return pixel(frame,240,783)==accent and pixel(frame,240,629)==focus
                return pixel(frame, margin + 92 * tab + 42, 62) == focus

            def has_ink(frame, x, y, w=60, h=28):
                # Check a region within a white card for fully shaded text pixels.
                ink = bytes.fromhex("000000")
                return any(pixel(frame, col, row) == ink
                           for row in range(y, y + h) for col in range(x, x + w))

            def assert_antialias(frame):
                colors = {pixel(frame, x, y) for x in range(margin, margin + 100)
                          for y in (range(14,51) if portrait else range(118,160))}
                if background not in colors or len(colors) < 8:
                    raise ValueError("title lacks expected antialiased glyph coverage")

            def key(code, down):
                execute("input-send-event", events=[
                    {"type": "key", "data": {"down": down, "key": {"type": "qcode", "data": code}}}
                ])

            def press(code):
                key(code, True)
                key(code, False)

            def tap(x, y, destination=None):
                for down, (px,py) in [(True,(x,y)), (False,destination or (x,y))]:
                    execute("input-send-event", events=[
                        {"type": "abs", "data": {"axis": "x", "value": round(px * 32767 / (width - 1))}},
                        {"type": "abs", "data": {"axis": "y", "value": round(py * 32767 / (height - 1))}},
                        {"type": "btn", "data": {"down": down, "button": "left"}},
                    ])

            def wait_capture(name, matches):
                deadline = time.monotonic() + 3
                while True:
                    frame = capture(name)
                    if matches(frame):
                        print(f"PASS captured {name} {width}x{height}, sha256={hashlib.sha256(frame).hexdigest()}",
                              flush=True)
                        return frame
                    if time.monotonic() >= deadline:
                        raise ValueError(f"QEMU display did not reach expected frame: {name}")
                    time.sleep(0.02)

            def report(expect, view="", count=0, free=3):
                expect(b"screen\n", leading + f" free={free} timer_test_irqs=2 task_timeout_irqs={count}"
                       + (f" view={view}" if view else "") + "\n")

            def check_keyboard(expect):
                overview = wait_capture("interactive-overview.ppm", lambda frame: tab_is_selected(frame, 0))
                assert_antialias(overview)
                press("2")
                diagnostics = wait_capture("interactive-diagnostics.ppm", lambda frame: tab_is_selected(frame, 2))
                press("a")
                report(expect, "diagnostics")
                if capture("interactive-unchanged.ppm") != diagnostics:
                    raise ValueError("an unmapped key changed System")
                for _ in range(6):  # wraps the keyboard ring
                    press("1")
                    wait_capture("interactive-switch.ppm", lambda frame: frame == overview)
                    press("2")
                    wait_capture("interactive-switch.ppm", lambda frame: frame == diagnostics)
                report(expect, "diagnostics")
                expect(b"run hello\n", "run hello\nrun: exit result=451 resources=released\n")
                print("PASS keyboard navigation, ignored input and queue reuse", flush=True)

            def check_launcher(expect):
                result_x = 64 + 388 + 16 + 22
                press("3")
                wait_capture("launcher-ready.ppm", lambda frame: tab_is_selected(frame, 1))
                report(expect, "launcher selected=hello state=READY")
                expect(b"ls\n", "ls\nfile welcome.txt\nfile route.txt\nexec hello\nexec longcalc\n")
                press("ret")
                wait_capture("launcher-hello.ppm", lambda frame: has_ink(frame, result_x, 392))
                report(expect, "launcher selected=hello last=hello state=EXITED result=451")
                press("down")
                wait_capture("launcher-selected.ppm", lambda frame: pixel(frame, 413, 339) == focus)
                report(expect, "launcher selected=longcalc last=hello state=EXITED result=451")
                press("ret")
                press("2")
                report(expect, "diagnostics launch=RUNNING", free=1)
                during = capture("launcher-during-task.ppm")
                if not tab_is_selected(during, 2):
                    raise ValueError("diagnostics did not reach scanout during launch")
                report(expect, "diagnostics launch=RUNNING", free=1)
                press("3")
                press("ret")
                wait_capture("launcher-timeout.ppm", lambda frame:
                             tab_is_selected(frame, 1) and pixel(frame, 416, 420) == accent
                             and not has_ink(frame, result_x, 392))
                report(expect, "launcher selected=longcalc last=longcalc state=TIMED OUT", 1)
                press("up")
                wait_capture("launcher-return.ppm", lambda frame: pixel(frame, 413, 267) == focus)
                report(expect, "launcher selected=hello last=longcalc state=TIMED OUT", 1)
                press("ret")
                wait_capture("launcher-after-timeout.ppm", lambda frame: has_ink(frame, result_x, 392))
                report(expect, "launcher selected=hello last=hello state=EXITED result=451", 1)
                print("PASS desktop launcher and live diagnostics during user task", flush=True)

            def check_project(expect):
                config=layout
                cells=config["home"]
                groups=[f["items"] for f in config["folders"]]
                effects=list(config["effects"])
                bg,fg=map(lambda c:bytes.fromhex(c[1:]), (config["paper"],config["ink"]))
                dark=cells[0]=="1" or (clock_test and "06:" in clock_test)
                if dark: bg,fg=fg,bg
                lines=config.get("lines",False)
                report(expect,"overview")
                def navigation_visible(frame,color):
                    if config.get("nav",0):
                        return any(pixel(frame,x,y)==color for x in range(200,280) for y in range(779,798))
                    return pixel(frame,240,783)==color
                home=wait_capture("project-home.ppm", lambda f: navigation_visible(f,fg))
                if pixel(home,5,5)!=bg:
                    raise ValueError("wrong theme")
                cols,rows=config.get("grid",[4,6])
                custom_grid=(cols,rows)!=(4,6)
                def coord(i):
                    if custom_grid:return (int((i%cols+.5)*480/cols),64+int((i//cols+.5)*688/rows))
                    return (60+i%4*120, 680 if i>=20 else 104+112*(i//4))
                if clock_test:
                    if cells[0]!="2":raise ValueError("clock test requires auto")
                    tap(*coord(cells[1:].index("6")))
                    report(expect,"watch stopped")
                    tap(240,611)
                    tap(140,349)
                    time.sleep(.28)
                    tap(140,349)
                    report(expect,"watch stopped")
                    capture("project-watch.ppm")
                    tap(240,785)
                    tap(*coord(cells[1:].index("C")))
                    report(expect,"calendar")
                    tap(240,611);tap(240,785)
                    report(expect,"overview")
                    time.sleep(6)
                    report(expect,"overview ringing=1")
                    tap(350,491)
                    time.sleep(.1)
                    report(expect,"overview ringing=2")
                    tap(350,491)
                    report(expect,"overview")
                    wait_capture("switched.ppm",lambda f:pixel(f,5,5)==fg)
                    print("PASS auto boundary, alarm and reminder", clock_test)
                    return
                quick=config.get("quick","2700")
                photo=bytes.fromhex(config.get("photo","")) if config.get("wall_on") else b""
                def back(x,y):
                    if not photo:return bg
                    k=(y//4*120+x//4)*3
                    return bytes((a*13+c*3+8)//16 for a,c in zip(bg,photo[k:k+3]))
                for i,id in enumerate(int(c,36) for c in cells[1:]):
                    x,y=coord(i)
                    if custom_grid:pass
                    elif id and id not in (8,9) and config["icons"][id-1]:
                        rgba=bytes.fromhex(config["icons"][id-1])
                        for n in range(4096):
                            alpha=(rgba[4*n+3]+8)//16
                            expected=bytes((b*(16-alpha)+c*alpha+8)//16 for b,c in zip(back(x-32+n%64,y-32+n//64),rgba[4*n:4*n+3]))
                            if pixel(home,x-32+n%64,y-32+n//64)!=expected:
                                raise ValueError(f"wrong custom icon {id}")
                    elif lines and id:
                        if pixel(home,x-29,y)!=back(x-29,y) or not any(pixel(home,c,r)==fg
                               for c in range(x-21,x+22) for r in range(y-22,y+23)):
                            raise ValueError(f"not a line icon {id}")
                    elif pixel(home,x-27,y)!=(fg if id else back(x-27,y)):
                        raise ValueError(f"wrong slot {i}")
                    if not id:
                        continue
                    if id in (8,9):
                        tap(x,y)
                        report(expect,f"overview panel={id-5}")
                        capture("project-folder.ppm")
                        tap(369,250)
                        report(expect,"overview")
                        nested=[int(c,36) for c in groups[id-8]]
                    else: nested=[id]
                    for offset,app in enumerate(nested):
                        tap(x,y)
                        if id in (8,9):
                            report(expect,f"overview panel={id-5}")
                            tap(102+134*(offset%3),342+120*(offset//3))
                        report(expect,["","launcher selected=hello state=READY","diagnostics","files selected=welcome.txt",
                                       "calc value=0","dial digits=0","watch stopped","store","","","chess moves=0","checkers moves=0","calendar","sms bytes=0","browser","sokoban playing","sudoku playing"][app])
                        if app==4:
                            for j in (0,15,9,14):
                                tap(78+108*(j%4),349+100*(j//4))
                            report(expect,"calc value=9")
                            capture("project-calc.ppm")
                            for j in (3,13,14):
                                tap(78+108*(j%4),349+100*(j//4))
                            report(expect,"calc value=error")
                            tap(78,649)
                            report(expect,"calc value=0")
                            for j in (8,3,9,14):tap(78+108*(j%4),349+100*(j//4))
                            report(expect,"calc value=0,5")
                        if app==5:
                            tap(96,349)
                            report(expect,"dial digits=1")
                            tap(384,649)
                            report(expect,"dial digits=0")
                        if app==6:
                            tap(120,349)
                            report(expect,"watch ticking")
                            tap(120,349)
                            report(expect,"watch stopped")
                        if app==15:
                            tap(350,652);tap(350,652)
                            report(expect,"sokoban solved");capture("sokoban.ppm")
                        if app==16:
                            tap(155,191);tap(380,654)
                            report(expect,"sudoku playing");capture("sudoku.ppm")
                        if app in (10,11):
                            capture("board-menu.ppm")
                            tap(390,223);tap(242,666)
                        if app==10:
                            tap(267,541);tap(267,433)
                            report(expect,"chess moves=1")
                            capture("chess.ppm")
                        if app==11:
                            tap(51,487);tap(105,433)
                            report(expect,"checkers moves=1")
                            capture("checkers.ppm")
                        if app==12:
                            tap(422,91);tap(82,91)
                            report(expect,"calendar")
                            capture("calendar.ppm")
                        if app==13:
                            tap(30,435);tap(74,435)
                            report(expect,"sms bytes=4")
                            tap(400,666);tap(244,732)
                            report(expect,"sms bytes=2")
                            capture("sms.ppm")
                        tap(240,785)
                        report(expect,"overview")
                        wait_capture("project-back.ppm",lambda f:f==home)
                tap(408,33)
                tap(56,33)
                new=list(cells[1:])
                if "0" in new:
                    src=next(i for i,c in enumerate(new) if c!='0')
                    dst=new.index('0')
                    tap(*coord(src))
                    tap(*coord(dst))
                    new[src],new[dst]=new[dst],new[src]
                tap(408,33)
                wait_capture("project-edited.ppm",lambda f: pixel(f,5,5)==fg and navigation_visible(f,bg))
                def changed(view):
                    time.sleep(0.04)
                    extra=" ".join([*map(str,effects),*(g or "-" for g in groups),str(int(lines)),quick,str(int(config.get("wall_on",False))),*map(str,config.get("notices",[31,31])),str(config.get("nav",0)),str(cols),str(rows)])
                    controls=config.get('controls',{'style':0,'material':0,'strength':50,'tiles':[1,2,3,4,5,6]})
                    extra+=' '+' '.join(map(str,[controls['style'],controls['material'],controls['strength']]))+' '+''.join(map(str,controls['tiles']))
                    expect(b"screen\n","HOME4 "+str(int(not dark))+''.join(new)+" "+extra+
                           "\nscreen\nscreen: ramfb 480x800 free=3 timer_test_irqs=2 task_timeout_irqs=0 view="+view+"\n")
                changed("overview")
                src,dst=new.index("7"),new.index("2")
                tap(*coord(src),destination=coord(dst))
                new[src],new[dst]=new[dst],new[src]
                changed("overview")
                tap(*coord(dst))
                report(expect,"store")
                capture("project-store.ppm")
                for row,app in enumerate("46351ABCDEFG"):
                    if row in (5,10):tap(242,680);report(expect,"store")
                    row%=5
                    y=242+90*row
                    if app in new or app in "".join(groups):
                        tap(344,y); report(expect,"store")
                        tap(344,y)
                        quick=quick.replace(app,"0")
                        if app in new: new[new.index(app)]="0"
                        else: groups=[group.replace(app,"") for group in groups]
                        changed("store")
                if set(new)-{"8","9"}!={"2","7","0"} or any(groups):
                    raise ValueError("required apps missing from core")
                tap(240,785); report(expect,"overview")
                capture("project-core.ppm")
                tap(*coord(dst)); report(expect,"store")
                for row,app in enumerate("46351ABCDEFG"):
                    if row in (5,10):tap(242,680);report(expect,"store")
                    row%=5
                    tap(344,242+90*row)
                    new[new.index("0")]=app
                    changed("store")
                tap(100,10,destination=(100,250))
                report(expect,"store panel=1")
                tap(425,250); effects[0]=100; changed("store panel=1")
                tap(52,340); effects[1]=0; changed("store panel=1")
                clear=capture("project-clear.ppm")
                tap(52,340,destination=(420,340)); effects[1]=100; changed("store panel=1")
                blurred=capture("project-blur.ppm")
                region=slice(161*width*3,190*width*3)
                if clear[region]==blurred[region]:
                    raise ValueError("no blur behind panel")
                tap(351,137); report(expect,"store panel=2")
                tap(240,447); effects[2]=50; changed("store panel=2")
                tap(240,537); effects[3]=50; changed("store panel=2")
                capture("project-effects.ppm")
                tap(370,248); report(expect,"store")
                print("PASS sliders, blur pixels, independent layers",flush=True)
                tap(240,785)
                report(expect,"overview")
                for folder in "89":
                    if folder in new:
                        tap(*coord(new.index(folder)))
                        tap(240,557)
                        new[new.index(folder)]="0"
                        changed("overview")
                src,dst=new.index("4"),new.index("6")
                tap(*coord(src),destination=coord(dst))
                new[src],new[dst]="0","8"
                groups[0]="64"
                changed("overview")
                tap(*coord(dst)); report(expect,"overview panel=3")
                capture("project-created-folder.ppm")
                tap(240,557)
                new[dst]="6";new[new.index("0")]="4";groups[0]=""
                changed("overview")
                print("PASS create and unpack folder in guest",flush=True)
                print("PASS protected apps, guest drag, remove and add via offline store",flush=True)
                print("PASS project layout, actions, theme and guest edit",cells,flush=True)

            def check_portrait(expect):
                home = wait_capture("portrait-home.ppm", lambda frame: tab_is_selected(frame, 0))
                assert_antialias(home)
                tap(460, 600)
                report(expect, "overview")
                if capture("portrait-outside.ppm") != home:
                    raise ValueError("tap outside controls changed Home")
                tap(420, 690)
                wait_capture("portrait-apps.ppm", lambda frame: tab_is_selected(frame, 1))
                report(expect, "launcher selected=hello state=READY")
                tap(185, 416)
                wait_capture("portrait-result.ppm", lambda frame: has_ink(frame, 50, 686, w=76, h=32))
                report(expect, "launcher selected=hello last=hello state=EXITED result=451")
                tap(111, 342)
                report(expect, "launcher selected=longcalc last=hello state=EXITED result=451")
                tap(246, 80)
                wait_capture("portrait-system.ppm", lambda frame: tab_is_selected(frame, 2))
                report(expect, "diagnostics")
                tap(334, 80)
                default_file = wait_capture("portrait-files.ppm", lambda frame: tab_is_selected(frame, 3))
                report(expect, "files selected=welcome.txt")
                tap(113, 326)
                report(expect, "files selected=route.txt")
                wait_capture("portrait-document.ppm", lambda frame:
                             tab_is_selected(frame, 3) and frame != default_file)
                tap(68, 80)
                if wait_capture("portrait-return.ppm", lambda frame: tab_is_selected(frame, 0)) != home:
                    raise ValueError("touch navigation did not restore Home")
                tap(420,690)
                tap(185,416);tap(400,30)
                report(expect,"overview")
                tap(420,690)
                report(expect,"launcher selected=longcalc last=longcalc state=CLOSED")
                tap(96,270);tap(185,416)
                time.sleep(.05)
                report(expect,"launcher selected=hello last=hello state=EXITED result=451")
                print("PASS close longcalc, pages returned, hello 451")
                tap(246,80);tap(240,635);tap(240,228);tap(240,448)
                report(expect,"diagnostics")
                expect(b"run hello\n","run hello\nerror: program launch or exit failed\n")
                tap(164,80);tap(185,416)
                report(expect,"launcher selected=hello last=hello state=FAILED")
                tap(246,80);tap(240,635);tap(240,448)
                report(expect,"diagnostics")
                expect(b"run hello\n","run hello\nrun: exit result=451 resources=released\n")
                print("PASS quarantine prevents both console and screen launch, release restores hello")
                print("PASS portrait tap-only navigation, app selection and user-mode app result", flush=True)

            def check_display_only(expect):
                before = capture("boot.ppm")
                assert_antialias(before)
                if pixel(before, 3, 3) != background or pixel(before, margin + 40, 220) not in (focus, white):
                    raise ValueError("Home did not reach the display")
                report(expect)
                expect(b"run longcalc\n", "run longcalc\nrun: time budget exceeded resources=released\n")
                report(expect, count=1)
                after = capture("after-timeout.ppm")
                if before != after:
                    raise ValueError("serial-only job changed Home in display-only mode")
                print("PASS display without input and serial timeout diagnostics", flush=True)

            def check(expect):
                if "QMP" not in receive():
                    raise ValueError("missing QMP greeting")
                execute("qmp_capabilities")
                checks = {"screen-test": check_display_only, "input-test": check_keyboard,
                          "launcher-test": check_launcher, "portrait-test": check_portrait}
                (check_project if layout else checks[mode])(expect)

            return console_roundtrip(image, disk_checks=check, qmp_fd=guest_end.fileno(),
                                     keyboard=mode in ("input-test", "launcher-test"),
                                     pointer=portrait, portrait=portrait, rtc=clock_test or ("2026-12-05T12:00:00" if layout else None))


SCREEN_CAPTURES = {
    "screen-test": ("boot.ppm", "after-timeout.ppm"),
    "input-test": ("interactive-overview.ppm", "interactive-diagnostics.ppm"),
    "launcher-test": ("launcher-ready.ppm", "launcher-hello.ppm", "launcher-timeout.ppm"),
    "portrait-test": ("portrait-home.ppm", "portrait-apps.ppm", "portrait-result.ppm",
                      "portrait-system.ppm", "portrait-files.ppm", "portrait-document.ppm"),
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "run", "disk-shell", "screen-run", "test", "console-test",
                                           "storage-test", "namespace-test", "persist-test", "namespace-guest-test", *SCREEN_CAPTURES])
    parser.add_argument("--out", type=Path, default=ROOT / "build")
    parser.add_argument("--scratch", type=Path)
    parser.add_argument("--capture-dir", type=Path, help="new directory for display test PPM snapshots")
    parser.add_argument("--no-keyboard", action="store_true", help="open screen-run with ramfb only")
    parser.add_argument("--portrait", action="store_true", help="open the portrait QEMU workspace")
    args = parser.parse_args()
    if args.capture_dir is not None and args.action not in SCREEN_CAPTURES:
        parser.error("--capture-dir requires a display test")
    if (args.no_keyboard or args.portrait) and args.action != "screen-run":
        parser.error("display options require screen-run")
    output = args.out.resolve()
    if args.action in ("persist-test", "namespace-guest-test"):
        if args.out != ROOT / "build":
            parser.error("write experiments use only internal temporary output")
        with tempfile.TemporaryDirectory(prefix="meilis-persist-", dir=args.scratch) as directory:
            work = Path(directory)
            experiment = work / "experiment"
            experiment.mkdir()
            check = persistence_roundtrip if args.action == "persist-test" else namespace_guest_roundtrip
            check(build(experiment, persistence=True), work)
        print(f"RESULT: {args.action} PASS; no ELF published", flush=True)
        return 0
    if args.action == "build" and output == (ROOT / "build").resolve():
        parser.error("build requires a separate --out directory; test publishes the working ELF")
    image = output / "meilis.elf"
    if args.action in ("run", "disk-shell", "screen-run"):
        inspect(image)
        with tempfile.TemporaryDirectory(prefix="meilis-shell-", dir=args.scratch) as directory:
            disk = None
            if args.action == "disk-shell":
                disk = Path(directory) / "namespace.raw"
                pack_namespace(disk)
            argv = qemu_args(image, disk)
            if args.action == "screen-run":
                argv[argv.index("-display") + 1] = "cocoa"
                argv += ["-rtc","base=localtime"]
                argv += display_devices(keyboard=not args.no_keyboard, pointer=not args.no_keyboard,
                                        portrait=args.portrait)
            describe(argv)
            with subprocess.Popen(argv) as process:
                try:
                    return process.wait()
                except KeyboardInterrupt:
                    stop_guest(process)
                    return 130
    if args.action == "console-test":
        inspect(image)
        return int(not console_roundtrip(image))
    if args.action in SCREEN_CAPTURES:
        inspect(image)
        with tempfile.TemporaryDirectory(prefix="meilis-screen-", dir=args.scratch) as directory:
            work = Path(directory)
            if not screen_roundtrip(image, work, args.action):
                return 1
            if args.capture_dir is not None:
                args.capture_dir.mkdir()
                for name in SCREEN_CAPTURES[args.action]:
                    shutil.copyfile(work / name, args.capture_dir / name)
            return 0
    if args.action in ("storage-test", "namespace-test"):
        inspect(image)
        with tempfile.TemporaryDirectory(prefix="meilis-storage-", dir=args.scratch) as directory:
            check = storage_roundtrip if args.action == "storage-test" else namespace_roundtrip
            return int(not check(image, Path(directory)))
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="meilis-armv7-", dir=args.scratch) as directory:
        work = Path(directory)
        first = work / "first"
        first.mkdir()
        staged = build(first)
        if args.action == "build":
            publish(first, output)
            print(f"Image: {image}")
            return 0
        second = work / "second"
        second.mkdir()
        build(second)
        for name in ARTIFACTS:
            if (first / name).read_bytes() != (second / name).read_bytes():
                raise ValueError(f"two clean builds differ: {name}")
        print("PASS reproducible program, initial image and ELF (two clean build directories)", flush=True)
        command(["qemu-system-arm", "--version"])
        passed = 0
        for index in range(10):
            ok = guest(staged, STAGES)
            passed += ok
            print(f"{'PASS' if ok else 'FAIL'} boot {index + 1}/10", flush=True)
        for variant, (_, expected) in NEGATIVES.items():
            case = work / variant
            case.mkdir()
            ok = guest(build(case, variant), expected)
            passed += ok
            print(f"{'PASS' if ok else 'FAIL'} {variant}", flush=True)
        for variant in INIT_NEGATIVES:
            case = work / variant
            case.mkdir()
            ok = guest(build(case, variant), STAGES[:7] + ("MEILIS ERROR INIT_IMAGE",))
            passed += ok
            print(f"{'PASS' if ok else 'FAIL'} {variant}", flush=True)
        passed += console_roundtrip(staged)
        passed += storage_roundtrip(staged, work)
        passed += namespace_roundtrip(staged, work)
        for mode in SCREEN_CAPTURES:
            passed += screen_roundtrip(staged, work, mode)
        total = 13 + len(SCREEN_CAPTURES) + len(NEGATIVES) + len(INIT_NEGATIVES)
        if passed != total:
            print(f"RESULT: {passed}/{total} QEMU checks; output image not replaced")
            return 1
        experiment = work / "persistence"
        experiment.mkdir()
        persistence_roundtrip(build(experiment, persistence=True), work)
        print("PASS isolated persistence regression", flush=True)
        publish(first, output)
        print(f"RESULT: {passed}/{total} QEMU checks plus persistence; image={image}")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
