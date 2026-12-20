"""Checkpoint before private full-profile restore rehearsal; never open production SQLite."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import plistlib
import shutil

stage = Path(__file__).resolve().parent
root = stage.parents[1]
assert not (stage/'checkpoint.json').exists()
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(base):
    assert not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)): digest(p) for p in sorted(base.rglob('*')) if p.is_file()}
prior = root/'evidence/preview-keyboard-2026-12-09'
m = json.loads((prior/'final-verification.json').read_text())
r = json.loads((prior/'roundtrip-verification.json').read_text())
assert m['result'] == r['result'] == 'PASS' and digest(prior/'final-verification.json') == r['manifest_sha256']
for n, v in m['source_hashes'].items(): assert digest(root/n) == v, n
for n, v in m['evidence_hashes'].items(): assert digest(prior/n) == v, n
production = Path.home()/'Library/Application Support/org.meilis.osbuilder'
observed = json.loads((root/'evidence/builder-preview-2026-12-09/production-observed.json').read_text())
assert inventory(production) == observed
installed = Path.home()/'Applications/MEILIS OS Builder.app'
info = plistlib.loads((installed/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier'] == 'org.meilis.osbuilder'
baseline = m['source_hashes']
for n in baseline:
    p = stage/'before'/n; p.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(root/n, p)
(stage/'baseline.json').write_text(json.dumps(baseline, indent=2)+'\n')
(stage/'installed-observed.json').write_text(json.dumps(inventory(installed), indent=2)+'\n')
(stage/'production-observed.json').write_text(json.dumps(observed, indent=2)+'\n')
result = dict(at_utc=datetime.now(timezone.utc).isoformat(), prior_manifest_sha256=r['manifest_sha256'],
    source_files=len(baseline), evidence_files=len(m['evidence_hashes']), production_files=len(observed),
    installed_identifier=info['CFBundleIdentifier'], installed_version=info['CFBundleShortVersionString'],
    scope='Private full-profile file restore and old-binary GUI isolation rehearsal only; no installed/production/canonical replacement, no full rollback claim')
(stage/'checkpoint.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
