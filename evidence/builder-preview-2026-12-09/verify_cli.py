"""One-shot packaged CLI test in a new private HOME, not production."""
from pathlib import Path
import hashlib
import json
import os
import plistlib
import subprocess

stage = Path(__file__).resolve().parent
app = stage / 'MEILIS OS Builder Preview 20261209.app'
info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
identifier = 'org.meilis.osbuilder.preview20261209'
assert info['CFBundleIdentifier'] == identifier
binary = app / 'Contents/MacOS' / info['CFBundleExecutable']
subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(app)], check=True)
production = Path.home() / 'Library/Application Support/org.meilis.osbuilder'
def inventory(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(directory.rglob('*')) if p.is_file() and not p.is_symlink()}
expected = json.loads((stage / 'production-observed.json').read_text())
assert inventory(production) == expected
private = stage / 'preview-cli-home'
private.mkdir(exist_ok=False)
sysroot = subprocess.run([str(Path.home()/'.cargo/bin/rustc'), '--print', 'sysroot'], capture_output=True, text=True, check=True).stdout.strip()
private_bin = private / '.cargo/bin'
private_bin.mkdir(parents=True)
(private_bin/'rustc').symlink_to(Path(sysroot)/'bin/rustc')
env = {**os.environ, 'HOME': str(private), 'PATH': '/usr/bin:/bin:/usr/sbin:/sbin'}
results = {}
for action in ['--prepare-virtual', '--check-virtual']:
    result = subprocess.run([str(binary), action], env=env, capture_output=True, text=True, timeout=180)
    (stage/(action[2:]+'.stdout')).write_text(result.stdout)
    (stage/(action[2:]+'.stderr')).write_text(result.stderr)
    assert result.returncode == 0, (action, result.returncode, result.stderr)
    results[action] = json.loads(result.stdout)
    print('PASS actual packaged binary', action, flush=True)
managed = private / 'Library/Application Support' / identifier
serial = managed / 'virtual-armv7/verification.serial.log'
assert 'MEILIS VIRTUAL BOOT OK' in serial.read_text() and 'meilis> ' in serial.read_text()
assert not (private/'Library/Application Support/org.meilis.osbuilder').exists()
assert inventory(production) == expected
results.update(result='PASS', identifier=identifier, binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(), production_files_unchanged=len(expected), signature='local ad-hoc; not notarized')
(stage/'packaged-cli-result.json').write_text(json.dumps(results, indent=2)+'\n')
print('PASS packaged CLI namespace/boot and observed production baseline', flush=True)
