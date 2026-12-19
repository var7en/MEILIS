#!/usr/bin/env python3
"""Apply the isolated experiment options to an existing Buildroot .config."""

import json
from pathlib import Path
import sys


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: set-buildroot-options.py OUTPUT/.config EXPERIMENT_ROOT")

    config_path = Path(sys.argv[1])
    experiment_root = Path(sys.argv[2]).resolve()
    if not config_path.is_file():
        raise SystemExit(f"Buildroot .config not found: {config_path}")

    settings = {
        "BR2_TARGET_ROOTFS_CPIO": "y",
        "BR2_TARGET_ROOTFS_CPIO_GZIP": "y",
        "BR2_TARGET_ROOTFS_CPIO_NONE": None,
        "BR2_ROOTFS_OVERLAY": json.dumps(
            str(experiment_root / "buildroot-external/board/vexpress-a9/rootfs-overlay")
        ),
        "BR2_PACKAGE_MEILIS_BOOT_TEST": "y",
        "BR2_JLEVEL": "2",
        "BR2_PRIMARY_SITE": json.dumps("https://sources.buildroot.net"),
        "BR2_PACKAGE_HOST_QEMU": None,
    }

    lines = config_path.read_text(encoding="utf-8").splitlines()
    for symbol, value in settings.items():
        prefix = f"{symbol}="
        unset = f"# {symbol} is not set"
        replacement = f"{prefix}{value}" if value is not None else unset
        found = False
        updated = []
        for line in lines:
            if line.startswith(prefix) or line == unset:
                if not found:
                    updated.append(replacement)
                    found = True
            else:
                updated.append(line)
        if not found:
            updated.append(replacement)
        lines = updated

    config_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Updated Buildroot options in {config_path}")


if __name__ == "__main__":
    main()
