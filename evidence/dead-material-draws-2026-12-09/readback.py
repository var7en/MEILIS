"""Separate-process final disk readback; no database opens or test reruns."""
import hashlib,json
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def inventory(base):
 assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
 return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
out=s/'roundtrip-verification.json';assert not out.exists();manifest=s/'final-verification.json';m=json.loads(manifest.read_text());assert m['result']=='PASS'
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
for n,h in json.loads((s/'baseline.json').read_text()).items():assert sha(s/'before'/n)==h,n
for name,e in m['frozen_evidence_unchanged'].items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==e['manifest_sha256'],name
 v=json.loads(p.read_text());hashes={n:x['sha256'] for n,x in v.items()} if name=='controls-navigation-2026-12-08' else v['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
for n,receipt in json.loads((s/'append-receipts.json').read_text()).items():
 data=(r/n).read_bytes();assert sha(s/'before'/n)==receipt['prefix_sha256'];assert data[:receipt['prefix_bytes']]==(s/'before'/n).read_bytes();assert len(data)==receipt['prefix_bytes']+receipt['appended_bytes']
checkpoint=json.loads((s/'checkpoint.json').read_text())
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:assert inventory(base)==checkpoint['protected'][name],name
result=dict(result='PASS',manifest_sha256=sha(manifest),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(m['frozen_evidence_unchanged']),local_doc_links=m['local_doc_links'],protected_inventory_files=m['protected_inventory_files'],separate_process=True,production_sqlite_opened=False)
with out.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
