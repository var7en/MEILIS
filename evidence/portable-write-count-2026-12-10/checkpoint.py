"""One-shot checkpoint for ZIP write-count investigation; raw inventories only."""
import hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def inv(p):
 assert p.is_dir() and not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
prior=r/'evidence/calendar-navigation-2026-12-10/final-verification.json';m=json.loads(prior.read_text());rb=json.loads((prior.parent/'roundtrip-verification.json').read_text());assert rb['result']=='PASS' and rb['manifest_sha256']==sha(prior)
assert not (s/'checkpoint.json').exists() and not (s/'before').exists()
for n,h in m['source_hashes'].items():
 assert sha(r/n)==h,n
 p=s/'before'/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/n,p);assert sha(p)==h
protected={name:inv(p) for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]}
assert {k:len(v) for k,v in protected.items()}==dict(production=56,installed=5)
for name in protected:assert protected[name]==json.loads((prior.parent/'checkpoint.json').read_text())['protected'][name]
for n,h in m['evidence_hashes'].items():assert sha(prior.parent/n)==h,n
c=dict(at_utc=datetime.now(timezone.utc).isoformat(),source_hashes=m['source_hashes'],predecessor=str(prior.relative_to(r)),predecessor_sha256=sha(prior),protected=protected,canonical_sha256=sha(r/'system/virt-armv7/build/meilis.elf'))
with (s/'checkpoint.json').open('x') as f:f.write(json.dumps(c,indent=2)+'\n')
print(json.dumps(dict(result='PASS',source_files=len(c['source_hashes']),predecessor_sha256=c['predecessor_sha256'],protected={k:len(v) for k,v in protected.items()}),indent=2))
