import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil

stage = Path(__file__).resolve().parent
root = stage.parents[1]
assert not (stage/'checkpoint.json').exists()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
prior = root/'evidence/early-page-hygiene-2026-12-09'
m = json.loads((prior/'final-verification.json').read_text())
r = json.loads((prior/'roundtrip-verification.json').read_text())
assert m['result'] == r['result'] == 'PASS'
assert sha(prior/'final-verification.json') == r['manifest_sha256'] == '1a2737278fff61535e163df122a5db0d053b7006b9e102272d0d97623c8e9e83'
assert len(m['source_hashes']) == 292
for n, h in m['evidence_hashes'].items():
    assert sha(prior/n) == h, n
for n, h in m['source_hashes'].items():
    assert sha(root/n) == h, n
    dest = stage/'before'/n
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root/n, dest)
for name in ['installed', 'production']:
    observed = json.loads((prior/(name+'-observed.json')).read_text())
    base = Path.home()/('Applications/MEILIS OS Builder.app' if name == 'installed' else 'Library/Application Support/org.meilis.osbuilder')
    assert not any(p.is_symlink() for p in base.rglob('*'))
    assert {str(p.relative_to(base)): sha(p) for p in sorted(base.rglob('*')) if p.is_file()} == observed
    shutil.copy2(prior/(name+'-observed.json'), stage/(name+'-observed.json'))
(stage/'baseline.json').write_text(json.dumps(m['source_hashes'], indent=2)+'\n')
result = dict(at_utc=datetime.now(timezone.utc).isoformat(), source_files=len(m['source_hashes']), prior_manifest_sha256=r['manifest_sha256'], scope='Existing private task cleanup control-plane acceptance; no process architecture/canonical publication')
(stage/'checkpoint.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
