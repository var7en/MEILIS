#!/usr/bin/env python3
"""Create disposable copied-input evidence for the Stage 12 binding fixture."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

INPUTS = ("recovered_record_binding.py", "test_recovered_record_binding.py")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(destination: Path, args: tuple[str, ...]) -> tuple[int, str]:
    completed = subprocess.run(args, cwd=destination, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return completed.returncode, "$ " + " ".join(args[1:]) + "\n" + completed.stdout + completed.stderr


def run_once(destination: Path) -> dict[str, object]:
    transcript = ""
    for args in ((sys.executable, "-m", "py_compile", *INPUTS), (sys.executable, "test_recovered_record_binding.py")):
        code, output = command(destination, args)
        transcript += output
        if code:
            (destination / "transcript.txt").write_text(transcript)
            raise RuntimeError(f"copied acceptance command failed with {code}")
    source = destination / "recovered_record_binding.py"
    original = source.read_text()
    needle = "zlib.crc32(meta+payload)&0xffffffff!=checksum"
    if original.count(needle) != 1:
        raise RuntimeError("recovered-record validation mutation target missing or ambiguous")
    source.write_text(original.replace(needle, "False"))
    code, output = command(destination, (sys.executable, "test_recovered_record_binding.py"))
    transcript += "$ mutation: bypass recovered-record checksum validation must fail\n" + output
    if code == 0:
        (destination / "transcript.txt").write_text(transcript)
        raise RuntimeError("recovered-record checksum-bypass mutation unexpectedly passed")
    source.write_text(original)
    transcript = transcript.replace(str(destination), "<copied-source>")
    transcript = re.sub(r"Ran (\d+) tests? in \d+\.\d+s", r"Ran \1 tests in <elapsed>", transcript)
    (destination / "transcript.txt").write_text(transcript)
    return {
        "returncode": 0,
        "transcript_sha256": hashlib.sha256(transcript.encode()).hexdigest(),
        "source_sha256": {name: digest(destination / name) for name in INPUTS},
        "mutation": "recovered-record checksum validation bypass detected",
    }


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
        "stage": "Stage 12 private recovered-record binding model",
        "result": "PASS",
        "input_sha256": hashes,
        "cold_runs": runs,
        "checks": 9,
        "bounds": {"versions": [1, 2], "record_kinds": ["ORGANIZER_NOTE"], "payload_max_bytes": 256,
                   "record_id_bytes": 16, "revision_max": 9223372036854775807, "corpus_cases": 512,
                   "recovery_banks": 2, "record_ids": 1},
        "limits": [
            "host-only deterministic in-memory semantic model; no QEMU, ELF, disk, Builder, or production integration",
            "not a filesystem, on-disk format, shared Storage API/ABI, backup delivery, migration rollout, or durability proof",
            "fixture authority and issued ticket identity are local model objects, not Kernel-enforced security authority",
            "does not integrate Stage 10/11 sources, accepted evidence, or a runtime service; UNCERTAIN remains non-success",
        ],
    }
    (out / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
