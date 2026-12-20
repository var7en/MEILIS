"""Separate-process raw-byte verification, not rerunning test campaigns."""
import hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'roundtrip-verification.json';assert not out.exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def inv(p):
 assert p.is_dir() and not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
m=load(s/'final-verification.json');c=load(s/'checkpoint.json');b=c['source_hashes'];assert m['result']=='PASS' and len(m['source_hashes'])==332 and len(m['frozen_evidence_unchanged'])==32
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
assert set(m['source_hashes'])==set(b)|set(m['new_source_files'])
assert {n for n,h in b.items() if sha(r/n)!=h}==set(m['changed_baseline_files'])
for n,h in b.items():assert sha(s/'before'/n)==h
for n,v in load(s/'append-receipts.json').items():
 data=(r/n).read_bytes();assert data[:v['prefix_bytes']]==(s/'before'/n).read_bytes();assert hashlib.sha256(data[:v['prefix_bytes']]).hexdigest()==v['prefix_sha256'];assert len(data)==v['prefix_bytes']+v['appended_bytes']
count=0
for name,v in m['frozen_evidence_unchanged'].items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];fm=load(p);hashes={n:x['sha256'] for n,x in fm.items()} if name=='controls-navigation-2026-12-08' else fm['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 count+=len(hashes)
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5) and sha(r/'system/virt-armv7/build/meilis.elf')==c['canonical_sha256']
assert m['baseline_assertion_failures']==4 and m['host_grouped_checks']==26800 and m['host_tests']==6 and m['host_repeats']==3 and m['compiled_assertion_mutants']==10 and m['arm_cold_runs']==2 and m['arm_builds_identical']
assert m['guest_regression']==32 and m['private_persistence'] and m['reproducibility'] and m['embedded_files']==57 and m['guest_source_changed'] and m['unstarted_review_call'] and not m['independent_review']
statuses=lambda text:re.findall(r'^\| U-(\d\d) \| ([^|]+) \| ([^|]+) \|',text,re.M)
assert statuses((r/'UNFINISHED_TASKS.md').read_text())==statuses((s/'before/UNFINISHED_TASKS.md').read_text()) and len(statuses((r/'UNFINISHED_TASKS.md').read_text()))==46
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),manifest_sha256=sha(s/'final-verification.json'),source_files=332,evidence_files=len(m['evidence_hashes']),frozen_stages=32,frozen_files=count,protected=protected,append_only_logs=True,canonical_preserved=True,production_unchanged=True,backlog_statuses_unchanged=True,test_replayed=False,independent_review=False)
with out.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
