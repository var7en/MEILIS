#!/usr/bin/env python3
"""Create disposable, copied acceptance evidence for Stage 05 storage recovery.

This runner copies only the private host-model inputs into a new directory and
runs two independent Python processes there.  It never reads or modifies an
ELF, disk image, Builder data, or an existing evidence directory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


INPUTS = ("storage_recovery.py", "test_storage_recovery.py")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_once(destination: Path) -> dict[str, str | int]:
    commands = (
        (sys.executable, "-m", "py_compile", *INPUTS),
        (sys.executable, "test_storage_recovery.py"),
    )
    transcript = ""
    for command in commands:
        completed = subprocess.run(command, cwd=destination, text=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        transcript += "$ " + " ".join(command[1:]) + "\n"
        transcript += completed.stdout + completed.stderr
        if completed.returncode:
            (destination / "transcript.txt").write_text(transcript)
            raise RuntimeError(f"copied acceptance command failed with {completed.returncode}")
    (destination / "transcript.txt").write_text(transcript)
    return {"returncode": 0, "transcript_sha256": hashlib.sha256(transcript.encode()).hexdigest()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True,
                        help="new evidence directory; it must not already exist")
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists():
        raise SystemExit(f"refusing existing output: {out}")

    source = Path(__file__).resolve().parent
    out.mkdir(parents=True)
    source_hashes = {name: sha256(source / name) for name in INPUTS}
    runs = []
    try:
        for index in (1, 2):
            copied = out / f"cold-run-{index}" / "source"
            copied.mkdir(parents=True)
            for name in INPUTS:
                shutil.copy2(source / name, copied / name)
            result = run_once(copied)
            result["source_hashes"] = {name: sha256(copied / name) for name in INPUTS}
            runs.append(result)
        if runs[0]["source_hashes"] != source_hashes or runs[1]["source_hashes"] != source_hashes:
            raise RuntimeError("copied input hash mismatch")
        if runs[0]["transcript_sha256"] != runs[1]["transcript_sha256"]:
            raise RuntimeError("cold-run transcript mismatch")
        result = {
            "stage": "Stage 05 private storage recovery contract model",
            "result": "PASS",
            "input_sha256": source_hashes,
            "cold_runs": runs,
            "limits": [
                "host-only deterministic model; no QEMU, ELF, disk or production integration",
                "not a filesystem, on-disk format, durability or power-loss proof",
                "not a public app-data API, process/security implementation or authority proof",
            ],
        }
        (out / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    except Exception:
        # Keep the partial disposable output as a retained failed attempt.
        raise


if __name__ == "__main__":
    main()
