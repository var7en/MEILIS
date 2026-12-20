"""One-shot final validation/append for bounded project update ordering."""
import ast,difflib,hashlib,json,os,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'final-verification.json';assert not out.exists() and not (s/'append-receipts.json').exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def inv(p):
 assert p.is_dir() and not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==313
logs={'WORKLOG.md','DAILY_PROGRESS.md'};mod='OS-BUILDER/src-tauri/src/project_manager/mod.rs';changed=logs|{mod,'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/DEVELOPMENT.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md'};new={'OS-BUILDER/src-tauri/src/project_manager/update_tests.rs','OS-BUILDER/docs/PROJECT_UPDATES.md'}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n in b if sha(r/n)!=b[n]}==changed-logs
assert not new&set(b) and all((r/n).is_file() for n in new)
assert (r/'OS-BUILDER/src-tauri/src/project_manager/update_tests.rs').read_bytes()==(s/'update_tests.rs').read_bytes()
old=(s/'before'/mod).read_text();expected=old;marker='    write_project_files(&project_dir, &manifest)?;\n';begin=old.index('pub fn update(');end=old.index('\npub fn delete(',begin);body=old[begin:end];assert body.count(marker)==1;body=body.replace(marker,'');key='        "project.update",\n        &input.name,\n    )?;\n';assert body.count(key)==1;body=body.replace(key,key+marker);expected=old[:begin]+body+old[end:];key='#[cfg(test)]\nmod manifest_tests;';assert expected.count(key)==1;expected=expected.replace(key,key+'\n\n#[cfg(test)]\nmod update_tests;');assert (r/mod).read_text()==expected
(s/'runtime.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),expected.splitlines(True),fromfile='before/'+mod,tofile='after/'+mod)))
prior=r/'evidence/game-close-cleanup-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');frozen_expected=dict(pm['frozen_evidence_unchanged']);frozen_expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(frozen_expected)==22;frozen={}
for name,e in frozen_expected.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==e['manifest_sha256'],name;m=load(p);hashes={n:v['sha256'] for n,v in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 if (base/'roundtrip-verification.json').exists():
  rb=load(base/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(base);assert current==c['protected'][name],name;protected[name]=len(current)
assert protected==dict(production=56,installed=5)
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
for stage in ['baseline-v1','host-v1']:
 hashes=load(s/stage/'source-hashes.json')
 for n,h in hashes.items():
  assert sha(s/stage/'source-inputs'/n)==h,(stage,n)
  if n.startswith('OS-BUILDER/src-tauri/src/'):
   assert h==(b[n] if stage=='baseline-v1' else sha(r/n)),(stage,n)
  if stage=='host-v1':assert sha(s/stage/'work'/n)==h,(stage,n)
 if stage=='baseline-v1':assert (s/stage/'work'/mod).read_text()==old+'\n#[cfg(test)]\nmod update_tests;\n'
 assert load(s/stage/'result.json')['source_snapshot_unchanged']
base=load(s/'baseline-v1/result.json');assert len(base['runs'])==1 and base['runs'][0]['returncode']==101 and '5 passed; 7 failed' in base['runs'][0]['summary'][0]
text=(s/'baseline-v1/stdout-1').read_text();assert text.count('failed: rejected update changed project files')==7
failures=re.findall(r'^    project_manager::update_tests::(\w+)\s*$',text,re.M);assert set(failures)=={'active_transaction_preserves_files','query_only_preserves_files','update_abort_preserves_files','update_fail_preserves_files','update_ignore_preserves_files','log_rejection_preserves_files_and_rolls_back_row','trigger_side_effects_roll_back_on_log_failure'}
for record in load(s/'host-v1/result.json')['runs']:assert record['returncode']==0 and '80 passed; 0 failed; 1 ignored' in record['summary'][0]
assert len(load(s/'host-v1/result.json')['runs'])==3
v1=load(s/'mutations-v1/records.json');v2=load(s/'mutations-v2/records.json');assert len(v1)==6 and len(v2)==3 and not v1[-1]['assertion_detected'] and v1[-1]['compiled'];assert 'Project metadata does not match its local manifest' in (s/'mutations-v1/skip-file-write/stdout').read_text()
accepted=[('mutations-v1',v) for v in v1[:5]]+[('mutations-v2',v) for v in v2];assert len({v['name'] for _,v in accepted})==8
for stage,v in accepted:
 assert v['compiled'] and v['assertion_detected'] and v['returncode']==101
 folder=s/stage/v['name'];assert sha(folder/'mutated-mod.rs')==v['mutated_sha256'];text=(folder/'stdout').read_text();assert v['expected'] in text and 'test result: FAILED. 0 passed; 1 failed;' in text
assert load(s/'mutations-v2/result.json')==dict(result='PASS',compiled_assertion_mutants=3,source_snapshot_unchanged=True)
assert load(s/'check-v1/result.json')==dict(result='PASS',returncode=0,source_snapshot_unchanged=True,actual_crate=True)
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for i in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{i} |'))
for i,st in [('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED'),('40','IN_PROGRESS')]:assert st in next(l for l in backlog.splitlines() if l.startswith(f'| U-{i} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in changed|new if n.endswith('.md')]+[s/n for n in ['README.md','PLAN.md','AUDIT.md','HANDOFF.md']]:
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['qemu-system-arm','/meilis-os-builder','/MEILIS-preview','project-update-order-2026-12-09/run_host.py','project-update-order-2026-12-09/mutations','project-update-order-2026-12-09/check.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-36 rejected project update ordering

- Reproduced seven actual-crate original full-tree assertions (five positive tests already pass): early SQLite transaction/metadata/count/log errors occurred after JSON/TOML rewrite. One existing file-writer call moved after transaction/metadata UPDATE/count/operation-log staging and before commit. Validation/managed manifest/schema2/manifest1/TOML/error strings/UI/guest57-input list unchanged; new cfg(test) module and12 tests only.
- Actual copied crate locked/offline80 passed1 ignored×3; in-memory SQLite/owned temp two-project trees; query_only/active transaction/ABORT/FAIL/IGNORE/log refusal/trigger rollback, full disk paths/types/bytes and logical DB/schema/sequence/rows/settings/cascade/version/integrity. Success metadata/created_at/files/TOML/one update log/actual open/other-project/sentinel; static directory/symlink guards roll back staged SQL. Input/future-manifest validation still before transaction acquisition.
- Eight unique compiled assertion mutants accepted (first5 mutations-v1, last3 mutations-v2); partial v1 missing-writer test hit open unwrap before direct assertion and strict runner stopped. Partial failure retained/not counted; v2 selects existing maximum-writer assertion, runs only remaining3, no runtime/live test change/first5 replay. Offline non-test lib check PASS. Guest source unchanged, earlier guest campaigns not replayed.
- Bounded early SQL rejection guarantee only. Sequential writes/partial-file/second-file/COMMIT error/crash can still diverge file/database state; no file rollback/atomic storage/recovery/FLUSH/hostile-FS/concurrent editing guarantee. Logical DB rollback not unchanged total_changes/page counters. No GUI/package/device/security architecture/independent review claim; failed reviewer lookups ran no child. U-36/U-40 IN_PROGRESS,46 IDs/all storage-authority-hardware/A-03/A-04/D gates/Mind-last retained.
- 313 baseline paths plus new test/contract,22 prior frozen stages/raw production56/installed5/canonical ELF preserved; no production/frozen SQLite open, installed/as-built/shortcut/canonical replacement, network/install/device/RF/publication/commit/push. Contract OS-BUILDER/docs/PROJECT_UPDATES.md, evidence/project-update-order-2026-12-09/{README,AUDIT,HANDOFF}.md; append-only logs/final byte manifest/separate-process readback without tests. Frozen one-shot runners never replayed.
'''
receipts={}
for n in sorted(logs):
 p=r/n;old=p.read_bytes();assert old==(s/'before'/n).read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==old+entry.encode();receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
assert {n for n in b if sha(r/n)!=b[n]}==changed
excluded={'before','work','cargo-target','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='early SQLite-rejected project updates do not write files, not cross-resource atomic storage',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,baseline_assertion_failures=7,new_tests=12,host_passed=80,host_ignored=1,host_repeats=3,compiled_assertion_mutants=8,independent_review=False,live_runtime_changed=True,guest_source_changed=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
