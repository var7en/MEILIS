#!/usr/bin/env python3
"""Check the existing Linux comparator's console without logging into the guest."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import selectors
import shlex
import subprocess
import time


REQUIRED = (
    "MEILIS_LINUX_BOOT_OK",
    "MEILIS_DEVTMPFS_MOUNT_OK",
    "MEILIS_DEV_NODES_OK",
    "login:",
)
DEVICE_ERROR = re.compile(r"can't open /dev/(?:null|ttyAMA0)\b")
DEFAULT_IMAGES = Path(__file__).resolve().parents[1] / "stage-6-2" / "qemu-input"


def check_console(command, log, timeout):
    with subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    ) as guest, selectors.DefaultSelector() as selector:
        selector.register(guest.stdout, selectors.EVENT_READ)
        deadline = time.monotonic() + timeout
        tail = ""
        missing = set(REQUIRED)
        try:
            while missing:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    return f"FAIL: timeout; missing {', '.join(sorted(missing))}"
                data = os.read(guest.stdout.fileno(), 65536)
                if not data:
                    return f"FAIL: console closed; missing {', '.join(sorted(missing))}"
                text = data.decode("utf-8", errors="replace")
                log.write(text)
                window = tail + text
                if DEVICE_ERROR.search(window):
                    return "FAIL: guest could not open a required device node"
                missing.difference_update(marker for marker in REQUIRED if marker in window)
                tail = window[-128:]
            return "PASS: boot, devtmpfs, device nodes and serial login prompt observed"
        finally:
            if guest.poll() is None:
                guest.terminate()
                try:
                    guest.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    guest.kill()
                    guest.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, default=DEFAULT_IMAGES)
    parser.add_argument("--qemu", default="qemu-system-arm")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--log", type=Path, required=True)
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")

    kernel, dtb, initrd = (
        (args.images / name).resolve()
        for name in ("zImage", "vexpress-v2p-ca9.dtb", "rootfs.cpio.gz")
    )
    command = [
        args.qemu, "-M", "vexpress-a9", "-cpu", "cortex-a9", "-smp", "1",
        "-m", "512M", "-display", "none", "-serial", "stdio", "-monitor",
        "none", "-nic", "none", "-no-reboot", "-kernel", str(kernel),
        "-dtb", str(dtb), "-initrd", str(initrd),
        "-append", "console=ttyAMA0,115200 rdinit=/init",
    ]
    try:
        version = subprocess.check_output(
            [args.qemu, "--version"], text=True, timeout=5
        ).splitlines()[0]
        with args.log.open("x", encoding="utf-8") as log:
            log.write(f"{version}\n$ {shlex.join(command)}\n")
            for image in (kernel, dtb, initrd):
                digest = hashlib.sha256()
                with image.open("rb") as source:
                    for chunk in iter(lambda: source.read(65536), b""):
                        digest.update(chunk)
                log.write(f"SHA-256 {digest.hexdigest()}  {image}\n")
            try:
                result = check_console(command, log, args.timeout)
            except OSError as error:
                result = f"FAIL: {error}"
            log.write(f"\n{result}\n")
    except (OSError, subprocess.SubprocessError) as error:
        parser.exit(2, f"Could not run console check: {error}\n")
    print(result)
    return 0 if result.startswith("PASS:") else 1


if __name__ == "__main__":
    raise SystemExit(main())
