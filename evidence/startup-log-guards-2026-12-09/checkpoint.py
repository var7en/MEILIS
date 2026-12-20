"""One-shot checkpoint for a new startup-log guard stage; raw hashes only."""
import hashlib,json,shutil
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1]
assert not (stage/'checkpoint.json').exists()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def inv(base):
    assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
prior=root/'evidence/resume-receipt-guards-2026-12-09';p=prior/'final-verification.json';m=json.loads(p.read_text());r=json.loads((prior/'roundtrip-verification.json').read_text())
assert sha(p)=='037c305d5b65f0d4072779299c732ddbca59fa76348cc1f03eeb9828b52d4e13' and r['result']=='PASS' and r['manifest_sha256']==sha(p)
for n,h in m['source_hashes'].items():
    assert sha(root/n)==h,n
    dest=stage/'before'/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,dest);assert sha(dest)==h
for n,h in m['evidence_hashes'].items():assert sha(prior/n)==h,n
(stage/'baseline.json').write_text(json.dumps(m['source_hashes'],indent=2)+'\n')
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
    observed=inv(base);assert observed==json.loads((prior/(name+'-observed.json')).read_text()),name
    (stage/(name+'-observed.json')).write_text(json.dumps(observed,indent=2)+'\n');protected[name]=len(observed)
result=dict(result='PASS',prior_manifest_sha256=sha(p),baseline_paths=len(m['source_hashes']),prior_evidence_files=len(m['evidence_hashes']),protected=protected,production_sqlite_opened=False)
(stage/'checkpoint.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
