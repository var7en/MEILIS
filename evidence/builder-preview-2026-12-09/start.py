"""One-shot U-01 preview baseline, before source edits or package build."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

stage=Path(__file__).resolve().parent
root=stage.parents[1]
checkpoint=stage/'checkpoint.json'
assert not checkpoint.exists()
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
prior=root/'evidence/tile-groups-2026-12-09'
m=json.loads((prior/'final-verification.json').read_text())
r=json.loads((prior/'roundtrip-verification.json').read_text())
assert m['result']==r['result']=='PASS'
assert digest(prior/'final-verification.json')==r['manifest_sha256']
for n,v in m['source_hashes'].items():assert digest(root/n)==v,n
for n,v in m['evidence_hashes'].items():assert digest(prior/n)==v,n
production=Path.home()/'Library/Application Support/org.meilis.osbuilder'
observed=json.loads((prior/'production-observed.json').read_text())
current={str(p.relative_to(production)):digest(p) for p in sorted(production.rglob('*')) if p.is_file() and not p.is_symlink()}
assert current==observed
names=set(m['source_hashes'])
for directory in ['OS-BUILDER/src','OS-BUILDER/locales','OS-BUILDER/scripts','OS-BUILDER/tests','OS-BUILDER/docs','OS-BUILDER/src-tauri/src','OS-BUILDER/src-tauri/capabilities']:
    for p in (root/directory).rglob('*'):
        if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts:names.add(str(p.relative_to(root)))
for directory in ['OS-BUILDER','OS-BUILDER/src-tauri']:
    for p in (root/directory).iterdir():
        if p.is_file() and not p.is_symlink():names.add(str(p.relative_to(root)))
baseline={n:digest(root/n) for n in sorted(names)}
for n in names:
    p=root/n
    if p.suffix in {'.md','.rs','.py','.json','.toml','.lock','.ts','.tsx','.css','.mjs','.html','.c','.h','.m','.java','.xml'}:
        dest=stage/'before'/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
(stage/'baseline.json').write_text(json.dumps(baseline,indent=2)+'\n')
(stage/'production-observed.json').write_text(json.dumps(observed,indent=2)+'\n')
record={'at_utc':datetime.now(timezone.utc).isoformat(),'prior_manifest_sha256':digest(prior/'final-verification.json'),'prior_source_count':len(m['source_hashes']),'prior_evidence_count':len(m['evidence_hashes']),'baseline_count':len(baseline),'production_observed_count':len(observed),'scope':'U-01 isolated preview package and migration/portable/GUI checks on copies; no production replacement/install/publication/hardware'}
with checkpoint.open('x') as f:f.write(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
