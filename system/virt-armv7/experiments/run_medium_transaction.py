#!/usr/bin/env python3
"""Create copied cold-run evidence for the private Stage 18 semantic fixture."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

INPUTS = ("medium_transaction.py", "test_medium_transaction.py")

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def invoke(directory, args):
    process = subprocess.run(args, cwd=directory, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return process.returncode, "$ " + " ".join(args[1:]) + "\n" + process.stdout + process.stderr

def cold_run(directory):
    transcript = ""
    for args in ((sys.executable, "-m", "py_compile", *INPUTS), (sys.executable, INPUTS[1])):
        code, output = invoke(directory, args); transcript += output
        if code: raise RuntimeError("baseline acceptance failed")
    source = directory / INPUTS[0]; original = source.read_text()
    needle = "and (frame.object_id, frame.object_generation, frame.revision, frame.digest)"
    if original.count(needle) != 1: raise RuntimeError("integrity mutation target missing")
    source.write_text(original.replace(needle, "and False # descriptor-pair bypass\n            #"))
    code, output = invoke(directory, (sys.executable, INPUTS[1]))
    transcript += "$ mutation: descriptor-pair validation bypass must fail\n" + output
    if code == 0: raise RuntimeError("descriptor-pair mutation passed")
    source.write_text(original)
    transcript = transcript.replace(str(directory), "<copied-source>")
    transcript = re.sub(r"Ran (\d+) tests? in \d+\.\d+s", r"Ran \1 tests in <elapsed>", transcript)
    (directory / "transcript.txt").write_text(transcript)
    return {"returncode": 0, "transcript_sha256": hashlib.sha256(transcript.encode()).hexdigest(), "source_sha256": {name: digest(directory / name) for name in INPUTS}, "mutation": "descriptor-pair validation bypass detected"}

def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--out", required=True, type=Path)
    output = parser.parse_args().out.resolve()
    if output.exists(): raise SystemExit("refusing existing output")
    source = Path(__file__).resolve().parent; hashes = {name: digest(source / name) for name in INPUTS}; output.mkdir(parents=True); runs = []
    for number in (1, 2):
        copied = output / f"cold-run-{number}" / "source"; copied.mkdir(parents=True)
        for name in INPUTS: shutil.copy2(source / name, copied / name)
        runs.append(cold_run(copied))
    if any(run["source_sha256"] != hashes for run in runs) or runs[0]["transcript_sha256"] != runs[1]["transcript_sha256"]: raise RuntimeError("cold-run integrity mismatch")
    result = {"stage": "Stage 18 private medium/transaction model", "result": "PASS", "checks": 9, "input_sha256": hashes, "cold_runs": runs, "bounds": {"payload_bytes": "test-controlled", "fault_phases": 5, "corrupt_descriptors": 128}, "limits": ["host-only in-memory logical fixture; no device, filesystem, Storage API, service, Kernel, QEMU or ELF integration", "logical barriers and faults are test controls, not flush, cache, driver, power-loss or durable-media behavior", "does not establish a checksum choice, transaction implementation, recovery repair or concurrent semantics", "does not authorize MEILFS01 writes, production-data changes or unblock U-11/U-15/U-12...U-18"]}
    (output / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
if __name__ == "__main__": main()
