"""One-shot native Preview input checkpoint; no production database opens."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
root=stage.parents[1]
assert not (stage/'checkpoint.json').exists()
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
prior=root/'evidence/builder-preview-2026-12-09'
m=json.loads((prior/'final-verification.json').read_text())
r=json.loads((prior/'roundtrip-verification.json').read_text())
assert m['result']==r['result']=='PASS'
assert digest(prior/'final-verification.json')==r['manifest_sha256']
for n,v in m['source_hashes'].items():assert digest(root/n)==v,n
for n,v in m['evidence_hashes'].items():assert digest(prior/n)==v,n
production=Path.home()/'Library/Application Support/org.meilis.osbuilder'
observed=json.loads((prior/'production-observed.json').read_text())
assert not any(p.is_symlink() for p in production.rglob('*'))
assert {str(p.relative_to(production)):digest(p) for p in production.rglob('*') if p.is_file()}==observed
names=set(m['source_hashes'])
for n in names:
    p=root/n
    if p.suffix in {'.md','.rs','.py','.json','.toml','.lock','.ts','.tsx','.css','.mjs','.html','.c','.h','.m','.java','.xml'}:
        dest=stage/'before'/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
(stage/'baseline.json').write_text(json.dumps({n:digest(root/n) for n in sorted(names)},indent=2)+'\n')
(stage/'production-observed.json').write_text(json.dumps(observed,indent=2)+'\n')
record=dict(at_utc=datetime.now(timezone.utc).isoformat(),prior_manifest_sha256=r['manifest_sha256'],source_files=len(names),evidence_files=len(m['evidence_hashes']),production_files=len(observed),scope='Reversible native Preview physical keyboard bridge; new helper/tests/outputs only, no installed app/production/canonical guest replacement')
with (stage/'checkpoint.json').open('x') as f:f.write(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
