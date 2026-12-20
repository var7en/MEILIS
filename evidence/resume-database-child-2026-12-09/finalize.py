"""One-shot bounded resume ownership finalization; never opens protected SQLite."""
import ast,hashlib,json,os,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'final-verification.json';assert not out.exists() and not (s/'append-receipts.json').exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def inv(p):
 assert p.is_dir() and not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==327
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/DEVELOPMENT.md','OS-BUILDER/docs/PREVIEW_CHILD_HANDOFF.md'}
vm='OS-BUILDER/src-tauri/src/builders/virtual_machine.rs';receipt='OS-BUILDER/src-tauri/src/builders/receipt_child_tests.rs';guard='OS-BUILDER/src-tauri/src/builders/resume_tests.rs';test='OS-BUILDER/src-tauri/src/builders/resume_child_tests.rs';contract='OS-BUILDER/docs/RESUME_DATABASE_CHILD.md';new={test,contract};changed=logs|docs|{vm,receipt,guard}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==changed-logs
for n in new:assert n not in b and (r/n).is_file()
original=(s/'before'/vm).read_text();current=(r/vm).read_text()
def method(text,name):
 start=text.index('    '+name+'(');rest=text[start:];return rest[:rest.index('\n    }\n')+6]
for name in ['pub fn project','fn start']:
 assert method(original,name)==method(current,name),name
assert (r/guard).read_text()==(s/'before'/guard).read_text().replace('"Self::open_saved("','"Self::open_saved_then("')
for filename,names in [(receipt,['fn open_saved','fn open_saved_then']),(test,['fn open_saved','fn open_saved_then','pub fn resume'])]:
 for name in names:assert method((r/filename).read_text(),name)==method(current,name),(filename,name)
assert method(current,'fn open_saved').count('|_|Ok(())')==1 and '.and_then(|_|after_save(result));' in method(current,'fn open_saved_then')
assert 'Self::open_saved_then(&source,&root,&mut last,|last|{' in method(current,'pub fn resume')
base=load(s/'baseline-v1/result.json');host=load(s/'host-v1/result.json');mut=load(s/'mutations-v2/result.json')
assert base['result']=='REPRODUCED' and base['baseline_assertions']==5 and base['tests_passed']==5
assert (s/'baseline-v1/stdout-1').read_text().count('resume database error left owned direct child running')==5
assert host['result']=='PASS' and host['tests_passed']==98 and host['tests_ignored']==1 and host['repeats']==3 and host['non_test_lib'] and host['new_tests']==10
assert all(x['returncode']==0 for x in host['runs']) and all('98 passed; 0 failed; 1 ignored' in (s/f'host-v1/stdout-{i}').read_text() for i in range(1,4))
assert 'Finished' in (s/'host-v1/check.stderr').read_text() and 'error[E' not in (s/'host-v1/check.stderr').read_text()
for label in ['baseline-v1','host-v1']:
 d=s/label;assert load(d/'result.json')['source_snapshot_unchanged']
 for n,h in load(d/'source-hashes.json').items():
  assert sha(d/'source-inputs'/n)==h
  if label!='baseline-v1' or n!=vm:assert sha(d/'work'/n)==h
 assert not list((d/'temp').glob('meilis-resume-db-*')) and not list((d/'temp').glob('meilis-receipt-child-*'))
assert mut['result']=='PASS' and mut['unique_compiled_mutants']==mut['test_detected']==8 and mut['adapter_mismatch_failures']==0
assert len({x['sha256'] for x in mut['records']})==8
for v in mut['records']:
 d=s/'mutations-v2'/v['label'];assert v['compiled'] and v['test_detected'] and v['returncode']==101 and v['failed_tests'] and all('adapter_' not in x for x in v['failed_tests'])
 assert 'running 18 tests' in (d/'stdout').read_text() and 'error[E' not in (d/'stderr').read_text()
 assert sha(d/'work'/vm)==v['sha256'];assert not list((d/'temp').glob('meilis-resume-db-*')) and not list((d/'temp').glob('meilis-receipt-child-*'))
assert len(load(s/'mutations-v1/progress.json'))==2 and not (s/'mutations-v1/result.json').exists()
for n,h in load(s/'mutations-v2/source-hashes.json').items():assert sha(s/'mutations-v2/source-inputs'/n)==h
prior=r/'evidence/local-regression-closeout-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==30;frozen={}
for name,v in stages.items():
 d=r/'evidence'/name;p=d/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(d/n)==h,(name,n)
 if (d/'roundtrip-verification.json').exists():
  rb=load(d/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current_inventory=inv(p);assert current_inventory==c['protected'][name];protected[name]=len(current_inventory)
assert protected==dict(production=56,installed=5);assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(r/'UNFINISHED_TASKS.md').read_text();oldback=(s/'before/UNFINISHED_TASKS.md').read_text();statuses=lambda text:re.findall(r'^\| U-(\d\d) \| ([^|]+) \| ([^|]+) \|',text,re.M);assert statuses(backlog)==statuses(oldback) and len(statuses(backlog))==46
assert [v[0] for v in statuses(backlog)]==[f'{i:02d}' for i in range(1,47)] and 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in docs|{contract}]+list(s.glob('*.md')):
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('resume-database-child-2026-12-09/'+name+'.py' in l for name in ['host','mutations'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-10 — resume database error: retain direct-child ownership

- Five baseline child-liveness assertions reproduced nonregular/future/malformed SQLite and UPDATE ABORT/FAIL errors leaving the owned test process running. Private post-save callback now retains direct child through the same resume AppState/open/lock/UPDATE; receipt/callback error best-effort kill/wait then original error, success background waiter; ordinary project wrapper no-op. No schema/receipt/guest/start/readiness change.
- Ten new Unix exact-body tests; actual copied crate98 passed1 ignored×3 and locked/offline non-test library PASS;8 unique compiled behavioral-test-detected mutants PASS. Partial mutations-v1 global-match ambiguity retained, fresh scoped v2 authoritative. Actual AppState/SQLite on fresh private paths, owned cat backend, no actual start/unpack/QEMU/GUI/device acceptance or new guest32/embedded57 run; no independent review.
- Already published receipt/earlier files/DB initialization may remain on later errors; no cross-resource rollback/retry/crash-atomicity, arbitrary FAIL-side-effect rollback, descendants or OS kill/wait-failure guarantee.329 source/doc paths/30 predecessor stages/raw production56/installed5/canonical/all46 IDs/statuses/gates/Mind-last preserved; U-36/U-40/U-42 IN_PROGRESS. No protected SQLite opens, installed/as-built/shortcut changes, network/install/device/RF/purchase/publication/commit/push. evidence/resume-database-child-2026-12-09/{README,AUDIT,HANDOFF,SCOPE}.md; final manifest and separate-process readback, frozen runners never replayed. Not completion of all46 tasks or claim all possible local work exhausted.
'''
receipts={}
for n in sorted(logs):
 p=r/n;previous=p.read_bytes();assert previous==(s/'before'/n).read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==previous+entry.encode();receipts[n]=dict(prefix_bytes=len(previous),prefix_sha256=hashlib.sha256(previous).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n,h in b.items() if sha(r/n)!=h}==changed
excluded={'before','cargo-target','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='resume post-receipt SQLite error direct-child ownership',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,new_unix_tests=10,baseline_assertion_failures=5,host_passed=98,host_ignored=1,host_repeats=3,non_test_lib=True,unique_compiled_test_detected_mutants=8,partial_mutations_v1=True,independent_review=False,actual_start_exercised=False,live_runtime_changed=True,guest_source_changed=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,backlog_statuses_unchanged=True,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
