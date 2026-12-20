"""Separate-process disk readback, one-shot output; no database open."""
import hashlib,json
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def inventory(base):
    assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
out=stage/'roundtrip-verification.json';assert not out.exists()
manifest=stage/'final-verification.json';m=json.loads(manifest.read_text());assert m['result']=='PASS'
for n,h in m['source_hashes'].items():assert sha(root/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(stage/n)==h,n
for n,h in json.loads((stage/'baseline.json').read_text()).items():assert sha(stage/'before'/n)==h,n
for name,e in m['frozen_evidence_unchanged'].items():
    base=root/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json')
    assert sha(p)==e['manifest_sha256'],name
    v=json.loads(p.read_text());hashes={n:x['sha256'] for n,x in v.items()} if name=='controls-navigation-2026-12-08' else v['evidence_hashes']
    for n,h in hashes.items():assert sha(base/n)==h,(name,n)
for n,r in json.loads((stage/'append-receipts.json').read_text()).items():
    data=(root/n).read_bytes();assert sha(stage/'before'/n)==r['prefix_sha256']
    assert data[:r['prefix_bytes']]==(stage/'before'/n).read_bytes()
    assert len(data)==r['prefix_bytes']+r['appended_bytes']
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
    assert inventory(base)==json.loads((stage/(name+'-observed.json')).read_text()),name
result=dict(result='PASS',manifest_sha256=sha(manifest),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(m['frozen_evidence_unchanged']),local_doc_links=m['local_doc_links'],protected_inventory_files=m['protected_inventory_files'],separate_process=True,production_sqlite_opened=False)
with out.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
