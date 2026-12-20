import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil

stage = Path(__file__).resolve().parent
root = stage.parents[1]
assert not (stage/'checkpoint.json').exists()
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
prior = root/'evidence/ipc-lifecycle-2026-12-09'
m = json.loads((prior/'final-verification.json').read_text())
r = json.loads((prior/'roundtrip-verification.json').read_text())
assert m['result'] == r['result'] == 'PASS'
assert sha(prior/'final-verification.json') == r['manifest_sha256'] == 'b66cd59846510eca333d3621cfba97ee12d6967c702f75eeb9236f56720e26da'
for n, h in m['evidence_hashes'].items():
    assert sha(prior/n) == h, n
for n, h in m['source_hashes'].items():
    assert sha(root/n) == h, n
    dest = stage/'before'/n
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root/n, dest)
for name in ['installed', 'production']:
    shutil.copy2(prior/(name+'-observed.json'), stage/(name+'-observed.json'))
(stage/'baseline.json').write_text(json.dumps(m['source_hashes'], indent=2)+'\n')
result = dict(at_utc=datetime.now(timezone.utc).isoformat(), source_files=len(m['source_hashes']),
              prior_manifest_sha256=r['manifest_sha256'], scope='Private host-only supervisor policy composition; no actual services/kernel/ABI integration')
(stage/'checkpoint.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
