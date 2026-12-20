"""Verify the built Preview on a private HOME; never open production project data."""
from pathlib import Path
import hashlib
import json
import os
import plistlib
import subprocess

root = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
app = evidence / 'MEILIS OS Builder Preview.app'
info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
identifier = 'org.meilis.osbuilder.preview20261208'
assert info['CFBundleIdentifier'] == identifier
assert info['CFBundleShortVersionString'] == '0.3.2'
binary = app / 'Contents/MacOS' / info['CFBundleExecutable']
assert binary.is_file()
subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(app)], check=True)
signature = subprocess.run(['/usr/bin/codesign', '-dv', '--verbose=4', str(app)], capture_output=True, text=True, check=True)
(evidence / 'builder-signature.txt').write_text(signature.stderr)
print('PASS Preview metadata and local signature integrity (not notarization or publisher trust)', flush=True)

production = Path.home() / 'Library/Application Support/org.meilis.osbuilder'
def inventory(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(directory.rglob('*')) if p.is_file() and not p.is_symlink()}
before = inventory(production)
private = evidence / 'preview-cli-home-tools'
private.mkdir(exist_ok=False)
rustc = Path.home() / '.cargo/bin/rustc'
sysroot = subprocess.run([str(rustc), '--print', 'sysroot'], capture_output=True, text=True, check=True).stdout.strip()
private_bin = private / '.cargo/bin'
private_bin.mkdir(parents=True)
(private_bin / 'rustc').symlink_to(Path(sysroot) / 'bin/rustc')
env = {**os.environ, 'HOME': str(private), 'PATH': '/usr/bin:/bin:/usr/sbin:/sbin'}
results = {}
for action in ['--prepare-virtual', '--check-virtual']:
    result = subprocess.run([str(binary), action], env=env, capture_output=True, text=True, timeout=180)
    (evidence / (action[2:] + '-tools.stdout')).write_text(result.stdout)
    (evidence / (action[2:] + '-tools.stderr')).write_text(result.stderr)
    assert result.returncode == 0, (action, result.returncode, result.stderr)
    results[action] = json.loads(result.stdout)
    print('PASS actual packaged binary', action, flush=True)
managed = private / 'Library/Application Support' / identifier
serial = managed / 'virtual-armv7/verification.serial.log'
assert 'MEILIS VIRTUAL BOOT OK' in serial.read_text() and 'meilis> ' in serial.read_text()
assert not (private / 'Library/Application Support/org.meilis.osbuilder').exists()
assert inventory(production) == before, 'Production data changed during isolated verification; investigate concurrent writers'
(evidence / 'production-observed-hashes.json').write_text(json.dumps(before, indent=2) + '\n')
results.update(identifier=identifier, binary=str(binary.relative_to(root)), binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(), production_files_unchanged=len(before), private_home=str(private.relative_to(root)), signature_integrity='PASS; local/ad-hoc, not notarized')
(evidence / 'builder-preview-result.json').write_text(json.dumps(results, indent=2) + '\n')
print('PASS isolated bundle namespace, actual bundled guest boot and unchanged observed production files', flush=True)
