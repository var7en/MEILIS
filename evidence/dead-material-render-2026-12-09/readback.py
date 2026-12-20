"""Separate-process final byte readback; no replay or database connections."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];target=s/'roundtrip-verification.json';assert not target.exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def inventory(base):
 assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
 return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
m=json.loads((s/'final-verification.json').read_text());assert m['result']=='PASS' and not m['live_runtime_changed'] and not m['independent_review'];assert len(m['source_hashes'])==311 and len(m['frozen_evidence_unchanged'])==20
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
old=json.loads((s/'baseline.json').read_text());assert set(m['source_hashes'])==set(old)
assert {n for n,h in old.items() if sha(r/n)!=h}==set(m['changed_baseline_files'])
for n,h in old.items():assert sha(s/'before'/n)==h,n
for n,v in json.loads((s/'append-receipts.json').read_text()).items():
 b=(r/n).read_bytes();assert hashlib.sha256(b[:v['prefix_bytes']]).hexdigest()==v['prefix_sha256'] and len(b)==v['prefix_bytes']+v['appended_bytes'];assert b[:v['prefix_bytes']]==(s/'before'/n).read_bytes()
frozen_files=0
for name,v in m['frozen_evidence_unchanged'].items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'],name
 fm=json.loads(p.read_text());hashes={n:x['sha256'] for n,x in fm.items()} if name=='controls-navigation-2026-12-08' else fm['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 frozen_files+=len(hashes)
c=json.loads((s/'checkpoint.json').read_text());protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inventory(base);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5)
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
assert sha(s/'render-v2/build1/meilis.elf')==sha(s/'render-v2/build2/meilis.elf')=='d7aeb59dc6ecddbb232d5884f2dd00e87aee8f5328dfab4551a21eca0b8746ce'
for mode in ['none','disk']:
 a=json.loads((s/f'render-v2/{mode}1/result.json').read_text());b=json.loads((s/f'render-v2/{mode}2/result.json').read_text());assert a['frames']==b['frames'] and a['result']==b['result']=='PASS'
 if mode=='disk':
  import re
  expected=re.search(b'MEILUI01[0-9a-f]{64}',(s/'render-v2/build1/meilis.elf').read_bytes())[0].ljust(5632,b'\0')
  for i in [1,2]:assert (s/f'render-v2/disk{i}/state.raw').read_bytes()==expected
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),manifest_sha256=sha(s/'final-verification.json'),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=20,frozen_files=frozen_files,protected=protected,append_only_logs=True,canonical_preserved=True,runtime_changed=False,test_replayed=False,independent_review=False)
with target.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
