"""One-shot checkpoint for bounded RAM-only reduced-panel effects."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
stage=Path(__file__).resolve().parent
root=stage.parents[1]
assert not (stage/'checkpoint.json').exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=root/'evidence/preview-import-validation-2026-12-09'
m=json.loads((prior/'final-verification.json').read_text())
r=json.loads((prior/'roundtrip-verification.json').read_text())
assert m['result']==r['result']=='PASS'
assert sha(prior/'final-verification.json')==r['manifest_sha256']=='ae4d79ae46336ff9188fa68a6ca386b66a9ca33dac0ba6fb3563aff731048d53'
assert len(m['source_hashes'])==300
for n,h in m['evidence_hashes'].items():assert sha(prior/n)==h,n
for n,h in m['source_hashes'].items():
    assert sha(root/n)==h,n
    p=stage/'before'/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/n,p)
for name in ['installed','production']:
    observed=json.loads((prior/(name+'-observed.json')).read_text())
    base=Path.home()/('Applications/MEILIS OS Builder.app' if name=='installed' else 'Library/Application Support/org.meilis.osbuilder')
    assert not any(p.is_symlink() for p in base.rglob('*'))
    assert {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}==observed
    shutil.copy2(prior/(name+'-observed.json'),stage/(name+'-observed.json'))
(stage/'baseline.json').write_text(json.dumps(m['source_hashes'],indent=2)+'\n')
r=dict(at_utc=datetime.now(timezone.utc).isoformat(),source_files=300,prior_manifest_sha256=r['manifest_sha256'],scope='U-08 RAM-only opaque panel override without config/schema/persistence changes')
(stage/'checkpoint.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
