#!/usr/bin/env python3
"""Create copied cold-run evidence for the private Stage 19 recovery fixture."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

INPUTS = ("recovery_selection.py", "test_recovery_selection.py")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def invoke(directory, args):
    process = subprocess.run(
        args, cwd=directory, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    return process.returncode, "$ " + " ".join(args[1:]) + "\n" + process.stdout + process.stderr


def cold_run(directory):
    transcript = ""
    for args in ((sys.executable, "-m", "py_compile", *INPUTS), (sys.executable, INPUTS[1])):
        code, output = invoke(directory, args)
        transcript += output
        if code:
            raise RuntimeError("baseline acceptance failed")

    source = directory / INPUTS[0]
    original = source.read_text()
    needle = "if any(not valid(candidate, self.object_id) for candidate in self.candidates):"
    if original.count(needle) != 1:
        raise RuntimeError("selection-validation mutation target missing")
    source.write_text(original.replace(needle, "if False:  # selection validation bypass"))
    code, output = invoke(directory, (sys.executable, INPUTS[1]))
    transcript += "$ mutation: selection validation bypass must fail\n" + output
    if code == 0:
        raise RuntimeError("selection-validation mutation passed")
    source.write_text(original)

    transcript = transcript.replace(str(directory), "<copied-source>")
    transcript = re.sub(r"Ran (\d+) tests? in \d+\.\d+s", r"Ran \1 tests in <elapsed>", transcript)
    (directory / "transcript.txt").write_text(transcript)
    return {
        "returncode": 0,
        "transcript_sha256": hashlib.sha256(transcript.encode()).hexdigest(),
        "source_sha256": {name: digest(directory / name) for name in INPUTS},
        "mutation": "selection-validation bypass detected",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    output = parser.parse_args().out.resolve()
    if output.exists():
        raise SystemExit("refusing existing output")
    source = Path(__file__).resolve().parent
    hashes = {name: digest(source / name) for name in INPUTS}
    output.mkdir(parents=True)
    runs = []
    for number in (1, 2):
        copied = output / f"cold-run-{number}" / "source"
        copied.mkdir(parents=True)
        for name in INPUTS:
            shutil.copy2(source / name, copied / name)
        runs.append(cold_run(copied))
    if any(run["source_sha256"] != hashes for run in runs):
        raise RuntimeError("copied source integrity mismatch")
    if runs[0]["transcript_sha256"] != runs[1]["transcript_sha256"]:
        raise RuntimeError("cold-run transcript mismatch")
    result = {
        "stage": "Stage 19 private recovery-selection model",
        "result": "PASS",
        "checks": 10,
        "input_sha256": hashes,
        "cold_runs": runs,
        "bounds": {"candidate_records": "test-controlled", "conflict_cases": 128},
        "limits": [
            "host-only immutable in-memory fixture; no crash detector, process restart, device, filesystem, Storage API, service, Kernel, QEMU or ELF integration",
            "published flag and integrity relation are test controls, not a journal, scan, repair, rollback/roll-forward or durable-medium protocol",
            "does not establish user-facing recovery UX, record parsing, authority enforcement, concurrent recovery or power-loss behavior",
            "does not authorize MEILFS01 writes, production-data changes or unblock U-11/U-15/U-12...U-18",
        ],
    }
    (output / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
