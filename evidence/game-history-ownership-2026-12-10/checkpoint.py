import hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1]
assert not (s/'checkpoint.json').exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=r/'evidence/elf-staging-write-count-2026-12-10/final-verification.json'
assert sha(p)=='fbccdc6b1543aac809c5f3f3fedb7c312eccac892547141b952241299dccc726'
m=json.loads(p.read_text());assert json.loads((p.parent/'roundtrip-verification.json').read_text())['result']=='PASS'
for n,h in m['source_hashes'].items():
 assert sha(r/n)==h,n
 dst=s/'before'/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/n,dst);assert sha(dst)==h
for n,h in m['evidence_hashes'].items():assert sha(p.parent/n)==h,n
def inventory(p):
 assert not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
protected={name:inventory(path) for name,path in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]}
previous=json.loads((p.parent/'checkpoint.json').read_text())['protected'];assert protected==previous
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
result=dict(at_utc=datetime.now(timezone.utc).isoformat(),predecessor=str(p.relative_to(r)),predecessor_sha256=sha(p),source_hashes=m['source_hashes'],protected=protected,canonical_sha256=sha(r/'system/virt-armv7/build/meilis.elf'))
(s/'checkpoint.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS checkpoint330 source/doc paths, predecessor5181 evidence hashes, production56/installed5/canonical unchanged')
