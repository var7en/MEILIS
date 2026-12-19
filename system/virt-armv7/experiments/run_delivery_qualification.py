#!/usr/bin/env python3
import argparse, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path
INPUTS = ('delivery_qualification.py', 'test_delivery_qualification.py')
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def execute(directory, args):
    process = subprocess.run(args, cwd=directory, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return process.returncode, '$ ' + ' '.join(args[1:]) + '\n' + process.stdout + process.stderr
def cold(directory):
    transcript = ''
    for args in ((sys.executable, '-m', 'py_compile', *INPUTS), (sys.executable, INPUTS[1])):
        code, output = execute(directory, args); transcript += output
        if code: raise RuntimeError('baseline failed')
    source = directory / INPUTS[0]; original = source.read_text()
    needle = "if not {'build','install','rollback','security'}.issubset(set(c.evidence)):return Status.INELIGIBLE"
    if original.count(needle) != 1: raise RuntimeError('evidence mutation target missing')
    source.write_text(original.replace(needle, 'if False: # required-evidence bypass'))
    code, output = execute(directory, (sys.executable, INPUTS[1])); transcript += '$ mutation: required-evidence bypass must fail\n' + output
    if code == 0: raise RuntimeError('required-evidence bypass passed')
    source.write_text(original); transcript = transcript.replace(str(directory), '<copied-source>')
    transcript = re.sub(r'Ran (\d+) tests? in \d+\.\d+s', r'Ran \1 tests in <elapsed>', transcript)
    (directory / 'transcript.txt').write_text(transcript)
    return {'returncode': 0, 'transcript_sha256': hashlib.sha256(transcript.encode()).hexdigest(), 'source_sha256': {name: digest(directory / name) for name in INPUTS}, 'mutation': 'required-evidence bypass detected'}
def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--out', required=True, type=Path); output = parser.parse_args().out.resolve()
    if output.exists(): raise SystemExit('refusing existing output')
    source = Path(__file__).resolve().parent; hashes = {name: digest(source / name) for name in INPUTS}; output.mkdir(parents=True); runs = []
    for number in (1, 2):
        copied = output / f'cold-run-{number}' / 'source'; copied.mkdir(parents=True)
        for name in INPUTS: shutil.copy2(source / name, copied / name)
        runs.append(cold(copied))
    if any(run['source_sha256'] != hashes for run in runs) or runs[0]['transcript_sha256'] != runs[1]['transcript_sha256']: raise RuntimeError('cold-run integrity mismatch')
    result = {'stage': 'Stage 23 private delivery-qualification model', 'result': 'PASS', 'checks': 7, 'input_sha256': hashes, 'cold_runs': runs, 'bounds': {'malformed_candidates': 128}, 'limits': ['host-only candidate-manifest fixture; no build, signing, package, upload, install, release, QEMU or physical-hardware access', 'manifest identity/evidence fields are test controls, not provenance, signature, licensing, independent review or supported-device qualification', 'does not authorize publication, production-data changes or unblock release/device blockers']}
    (output / 'result.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
if __name__ == '__main__': main()
