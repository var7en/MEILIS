"""One-shot checkpoint before bounded manifest guard changes; raw protected reads only."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,shutil
stage=Path(__file__).resolve().parent;root=stage.parents[1]
assert not (stage/'checkpoint.json').exists()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
prior=root/'evidence/reduced-panel-effects-2026-12-09';manifest=prior/'final-verification.json'
m=json.loads(manifest.read_text());r=json.loads((prior/'roundtrip-verification.json').read_text())
assert m['result']==r['result']=='PASS' and sha(manifest)==r['manifest_sha256']
for n,h in m['source_hashes'].items():assert sha(root/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(prior/n)==h,n
for n,h in m['source_hashes'].items():
    p=stage/'before'/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,p);assert sha(p)==h
(stage/'baseline.json').write_text(json.dumps(m['source_hashes'],indent=2)+'\n')
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
    assert not any(p.is_symlink() for p in base.rglob('*'))
    observed={str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
    assert observed==json.loads((prior/(name+'-observed.json')).read_text())
    (stage/(name+'-observed.json')).write_text(json.dumps(observed,indent=2)+'\n');protected[name]=len(observed)
receipt=dict(at_utc=datetime.now(timezone.utc).isoformat(),prior_stage=prior.name,prior_manifest_sha256=sha(manifest),separate_readback='PASS',source_files=len(m['source_hashes']),prior_evidence_files=len(m['evidence_hashes']),protected_inventory_files=protected,production_sqlite_opened=False)
(stage/'checkpoint.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
