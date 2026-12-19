#!/usr/bin/env python3
"""Create disposable copied-input evidence for the Stage 10 reopen/query model."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

INPUTS = ("storage_reopen_query.py", "test_storage_reopen_query.py")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_once(destination: Path) -> dict[str, object]:
    transcript = ""
    for command in ((sys.executable, "-m", "py_compile", *INPUTS), (sys.executable, "test_storage_reopen_query.py")):
        completed = subprocess.run(command, cwd=destination, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        transcript += "$ " + " ".join(command[1:]) + "\n" + completed.stdout + completed.stderr
        if completed.returncode:
            (destination / "transcript.txt").write_text(transcript)
            raise RuntimeError(f"copied acceptance command failed with {completed.returncode}")
    transcript = re.sub(r"Ran (\\d+) tests? in \\d+\\.\\d+s", r"Ran \\1 tests in <elapsed>", transcript)
    (destination / "transcript.txt").write_text(transcript)
    return {"returncode": 0, "transcript_sha256": hashlib.sha256(transcript.encode()).hexdigest(),
            "source_sha256": {name: digest(destination / name) for name in INPUTS}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new evidence directory; must not already exist")
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists():
        raise SystemExit(f"refusing existing output: {out}")
    source = Path(__file__).resolve().parent
    hashes = {name: digest(source / name) for name in INPUTS}
    out.mkdir(parents=True)
    runs = []
    for index in (1, 2):
        copied = out / f"cold-run-{index}" / "source"
        copied.mkdir(parents=True)
        for name in INPUTS:
            shutil.copy2(source / name, copied / name)
        runs.append(run_once(copied))
    if any(run["source_sha256"] != hashes for run in runs):
        raise RuntimeError("copied input hash mismatch")
    if runs[0]["transcript_sha256"] != runs[1]["transcript_sha256"]:
        raise RuntimeError("cold-run transcript mismatch")
    result = {
        "stage": "Stage 10 private Storage UNCERTAIN reopen/query model",
        "result": "PASS",
        "input_sha256": hashes,
        "cold_runs": runs,
        "checks": 5,
        "limits": [
            "host-only deterministic in-memory model; no QEMU, ELF, disk, Builder, or production integration",
            "not a filesystem, on-disk protocol, FLUSH/power-loss/durability proof, or OS recovery",
            "not a public Storage API/ABI, IPC/process/security implementation, or authority proof",
            "query resolves a test-controlled candidate observation and does not retroactively turn UNCERTAIN into saved-success",
        ],
    }
    (out / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
