"""One-shot readback of durable hashes and local test-copy signature."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

stage = Path(__file__).resolve().parent
root = stage.parents[1]
output = stage/'roundtrip-verification.json'
assert not output.exists()
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()
manifest_path = stage/'final-verification.json'
manifest = json.loads(manifest_path.read_text())
assert manifest['result'] == 'PASS'
assert all(digest(root/n) == v for n, v in manifest['source_hashes'].items())
assert all(digest(stage/n) == v for n, v in manifest['evidence_hashes'].items())
observed = json.loads((stage/'production-observed.json').read_text())
production = Path.home()/'Library/Application Support/org.meilis.osbuilder'
assert not any(p.is_symlink() for p in production.rglob('*'))
current = {str(p.relative_to(production)):digest(p) for p in sorted(production.rglob('*')) if p.is_file()}
assert current == observed
app = stage/'MEILIS OS Builder Preview 20261209.app'
signature = subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(app)], capture_output=True, text=True)
assert signature.returncode == 0, signature.stderr
result = dict(result='PASS', observed_at_utc=datetime.now(timezone.utc).isoformat(),
              manifest_sha256=digest(manifest_path), source_files=len(manifest['source_hashes']),
              evidence_files=len(manifest['evidence_hashes']), production_observed_files=len(observed),
              test_copy_signature_exit=signature.returncode, test_copy_signature_output=signature.stdout+signature.stderr,
              limits='Readback/local ad-hoc integrity only; guest visual NOT VERIFIED, no installed release/full rollback/security/hardware qualification',
              statuses='U-01/U-04/U-06/U-09 IN_PROGRESS')
with output.open('x') as f:
    f.write(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
