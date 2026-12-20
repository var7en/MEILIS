"""Separate-process byte readback, no database connection/test replay."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'roundtrip-verification.json';assert not out.exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def inv(p):
 assert not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
m=load(s/'final-verification.json');b=load(s/'baseline.json');assert m['result']=='PASS' and len(m['source_hashes'])==315 and len(m['frozen_evidence_unchanged'])==22
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
assert set(m['source_hashes'])==set(b)|set(m['new_source_files']);assert {n for n,h in b.items() if sha(r/n)!=h}==set(m['changed_baseline_files'])
for n,h in b.items():assert sha(s/'before'/n)==h,n
for n,v in load(s/'append-receipts.json').items():
 data=(r/n).read_bytes();assert data[:v['prefix_bytes']]==(s/'before'/n).read_bytes();assert hashlib.sha256(data[:v['prefix_bytes']]).hexdigest()==v['prefix_sha256'];assert len(data)==v['prefix_bytes']+v['appended_bytes']
count=0
for name,v in m['frozen_evidence_unchanged'].items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];fm=load(p);hashes={n:x['sha256'] for n,x in fm.items()} if name=='controls-navigation-2026-12-08' else fm['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 count+=len(hashes)
c=load(s/'checkpoint.json');protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5)
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
p='OS-BUILDER/src-tauri/src/project_manager/mod.rs';before=(s/'before'/p).read_text();after=(r/p).read_text()
start=before.index('pub fn update(');end=before.index('\npub fn delete(',start);old=before[start:end];start2=after.index('pub fn update(');end2=after.index('\npub fn delete(',start2);new=after[start2:end2];call='    write_project_files(&project_dir, &manifest)?;\n';assert old.count(call)==new.count(call)==1 and old.replace(call,'')==new.replace(call,'')
assert old.index(call)<old.index('let transaction = connection')
assert new.index('let transaction = connection')<new.index('let changed = transaction')<new.index('if changed != 1')<new.index('record_operation(')<new.index(call)<new.index('.commit()')
assert before[:start]==after[:start2]
assert before[end:].replace('#[cfg(test)]\nmod manifest_tests;','#[cfg(test)]\nmod manifest_tests;\n\n#[cfg(test)]\nmod update_tests;')==after[end2:]
assert (r/'OS-BUILDER/src-tauri/src/project_manager/update_tests.rs').read_bytes()==(s/'update_tests.rs').read_bytes()
assert m['compiled_assertion_mutants']==8 and m['new_tests']==12 and m['host_passed']==80 and m['host_repeats']==3 and not m['guest_source_changed'] and not m['independent_review']
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),manifest_sha256=sha(s/'final-verification.json'),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=22,frozen_files=count,protected=protected,append_only_logs=True,canonical_preserved=True,exact_one_call_ordering_rechecked=True,guest_sources_unchanged=True,test_replayed=False,independent_review=False)
with out.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
