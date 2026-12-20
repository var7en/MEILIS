#!/usr/bin/env python3
"""Build and run the isolated ARMv7 system-emulation smoke test."""

from datetime import datetime, timezone
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
LOG = ROOT / "logs" / "experiment.log"
MARKER = b"MEILIS_LEGACY_FIRST_ARMV7_OK"


def main() -> int:
    BUILD.mkdir(exist_ok=True)
    LOG.parent.mkdir(exist_ok=True)
    source = ROOT / "armv7-hello.S"
    obj = BUILD / "armv7-hello.o"
    image = BUILD / "armv7-hello.bin"

    clang = shutil.which("clang")
    qemu = shutil.which("qemu-system-arm")
    if not clang or not qemu:
        print("Required existing tools are missing: clang and qemu-system-arm.", file=sys.stderr)
        return 2

    commands = [
        [
            clang,
            "--target=armv7-none-eabi",
            "-mcpu=cortex-a9",
            "-marm",
            "-c",
            str(source),
            "-o",
            str(obj),
        ],
        [
            sys.executable,
            str(ROOT / "elf_text_to_bin.py"),
            str(obj),
            str(image),
        ],
    ]

    profiles = [
        (
            "virt / cortex-a15 (ARMv7-A)",
            [
                qemu,
                "-M",
                "virt",
                "-cpu",
                "cortex-a15",
                "-m",
                "512M",
                "-display",
                "none",
                "-serial",
                "none",
                "-monitor",
                "none",
                "-semihosting-config",
                "enable=on,target=native",
                "-device",
                f"loader,file={image},addr=0x40200000,cpu-num=0,force-raw=on",
            ],
        ),
        (
            "vexpress-a9 / cortex-a9 (ARMv7-A)",
            [
                qemu,
                "-M",
                "vexpress-a9",
                "-cpu",
                "cortex-a9",
                "-m",
                "512M",
                "-display",
                "none",
                "-serial",
                "none",
                "-monitor",
                "none",
                "-semihosting-config",
                "enable=on,target=native",
                "-device",
                f"loader,file={image},addr=0x60000000,cpu-num=0,force-raw=on",
            ],
        ),
    ]

    with LOG.open("a", encoding="utf-8") as log:
        def record(text: str) -> None:
            print(text)
            log.write(text + "\n")
            log.flush()

        record("")
        record("=" * 72)
        record(f"UTC start: {datetime.now(timezone.utc).isoformat()}")
        record(f"Host: {platform.platform()}")
        record(f"Python: {platform.python_version()}")
        record(f"clang: {clang}")
        record(f"qemu-system-arm: {qemu}")

        for command in commands:
            record("$ " + shlex.join(command))
            result = subprocess.run(
                command,
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )
            if result.stdout:
                for line in result.stdout.rstrip().splitlines():
                    record(line)
            record(f"exit status: {result.returncode}")
            if result.returncode:
                record("RESULT: BUILD FAILED")
                return result.returncode

        for name, qemu_command in profiles:
            record(f"QEMU profile: {name}")
            record("$ " + shlex.join(qemu_command))
            try:
                result = subprocess.run(
                    qemu_command,
                    cwd=ROOT,
                    text=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    timeout=8,
                    check=False,
                )
            except subprocess.TimeoutExpired as exc:
                output = exc.stdout or b""
                for line in output.decode(errors="replace").rstrip().splitlines():
                    record(line)
                record("QEMU timeout after 8 seconds; guest did not exit.")
                record(f"RESULT: INCONCLUSIVE ({name})")
                return 1

            output = result.stdout or b""
            for line in output.decode(errors="replace").rstrip().splitlines():
                record(line)
            record(f"QEMU exit status: {result.returncode}")
            if MARKER not in output or result.returncode != 0:
                record(f"RESULT: FAIL ({name}: marker and clean exit were not both observed)")
                return 1
            record(f"PROFILE RESULT: PASS ({name})")

        record("RESULT: PASS (all ARMv7-A QEMU system-emulation profiles exited cleanly)")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
