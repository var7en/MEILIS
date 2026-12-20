import hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];assert not (s/'checkpoint.json').exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=r/'evidence/game-history-ownership-2026-12-10/final-verification.json';assert sha(p)=='22cf77731354598cf13c2534f0dcc75a10e0246ca2d030209be8de2cfc79b83a'
m=json.loads(p.read_text());rb=json.loads((p.parent/'roundtrip-verification.json').read_text());assert rb['result']=='PASS' and rb['manifest_sha256']==sha(p)
for n,h in m['source_hashes'].items():
 assert sha(r/n)==h,n
 dst=s/'before'/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/n,dst);assert sha(dst)==h
for n,h in m['evidence_hashes'].items():assert sha(p.parent/n)==h,n
def inventory(p):
 assert not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
protected={name:inventory(path) for name,path in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]}
assert protected==json.loads((p.parent/'checkpoint.json').read_text())['protected']
canonical=sha(r/'system/virt-armv7/build/meilis.elf');assert canonical=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
result=dict(at_utc=datetime.now(timezone.utc).isoformat(),predecessor=str(p.relative_to(r)),predecessor_sha256=sha(p),source_hashes=m['source_hashes'],protected=protected,canonical_sha256=canonical)
(s/'checkpoint.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS calendar checkpoint332 sources, predecessor689 evidence files, production56/installed5/canonical')
