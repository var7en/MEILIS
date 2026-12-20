"""One-shot finalization, no database open, test replay or production launch."""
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
def body(text):
 start=text.index('    fn open_saved(');return text[start:text.index('\n    }\n',start)+6]
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==317
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/DEVELOPMENT.md','OS-BUILDER/CHANGELOG.md'};runtime='OS-BUILDER/src-tauri/src/builders/virtual_machine.rs';test='OS-BUILDER/src-tauri/src/builders/receipt_child_tests.rs';new={test,'OS-BUILDER/docs/PREVIEW_CHILD_HANDOFF.md'};changed=logs|docs|{runtime}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==changed-logs
assert not new&set(b) and all((r/n).is_file() for n in new)
old='''        result["pid"]=child.id().into();
        std::thread::spawn(move || { let _=child.wait(); });
        let next=root.join(format!("{session}.json"));
        File::create_new(&next).and_then(|mut f|f.write_all(result.to_string().as_bytes()))
            .and_then(|_|fs::rename(next,root.join("last-screen.json"))).map_err(message("Ошибка сохранения последней сборки"))'''
fixed='''        result["pid"]=child.id().into();
        let next=root.join(format!("{session}.json"));
        let saved=File::create_new(&next).and_then(|mut f|f.write_all(result.to_string().as_bytes()))
            .and_then(|_|fs::rename(next,root.join("last-screen.json"))).map_err(message("Ошибка сохранения последней сборки"));
        if let Err(error)=saved {
            let _=child.kill();
            let _=child.wait();
            return Err(error);
        }
        std::thread::spawn(move || { let _=child.wait(); });
        Ok(())'''
original=(s/'before'/runtime).read_text();assert original.count(old)==1;expected=original.replace(old,fixed).replace('#[cfg(test)]\n#[path = "resume_tests.rs"]','#[cfg(all(test, unix))]\n#[path = "receipt_child_tests.rs"]\nmod receipt_child_tests;\n\n#[cfg(test)]\n#[path = "resume_tests.rs"]');assert (r/runtime).read_text()==expected
assert sha(r/test)==sha(s/'receipt_child_tests.rs');assert body((r/test).read_text())==body(expected)
prior=r/'evidence/chess-special-transitions-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==24;frozen={}
for name,v in stages.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 if (base/'roundtrip-verification.json').exists():
  rb=load(base/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5)
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
for stage in ['baseline-v1','baseline-v2','host-v1']:
 d=s/stage;hashes=load(d/'source-hashes.json')
 for n,h in hashes.items():assert sha(d/'source-inputs'/n)==h
 res=load(d/'result.json');assert res['source_snapshot_unchanged'] and res['exact_body_adapter'] and not res['real_start_exercised']
 if stage=='baseline-v1':
  assert res['runs']==[dict(returncode=101,summary=[])];assert 'error[E0583]' in (d/'stderr-1').read_text()
 elif stage=='baseline-v2':
  text=(d/'stdout-1').read_text();assert res['runs'][0]['returncode']==101 and text.count('receipt failure left owned preview child running')==5 and '3 passed; 5 failed' in text
  assert body((d/'source-inputs'/runtime).read_text())==body(original)==body((d/'work'/test).read_text())
 else:
  assert len(res['runs'])==3
  for run in res['runs']:assert run['returncode']==0 and '88 passed; 0 failed; 1 ignored' in run['summary'][0]
  assert sha(d/'source-inputs'/runtime)==sha(r/runtime) and sha(d/'source-inputs'/test)==sha(r/test)
 assert not list((d/'temp').glob('meilis-receipt-child-*'))
assert load(s/'lib-check-v1/result.json')==dict(result='PASS',returncode=0,non_test_lib=True)
assert not (s/'mutations-v1/result.json').exists() and not (s/'mutations-v1/skip-owned-cleanup/stdout').exists()
assert load(s/'mutations-v2/result.json')==dict(result='PASS',compiled_assertion_mutants=7,source_snapshot_unchanged=True)
records=load(s/'mutations-v2/records.json');assert len(records)==len({v['name'] for v in records})==7
for v in records:
 d=s/'mutations-v2'/v['name'];assert v['compiled'] and v['assertion_detected'] and v['returncode']==101;cmd=load(d/'command.json')
 for n,h in cmd['mutated_sha256'].items():assert sha(d/'work'/n)==h
 assert body((d/'work'/runtime).read_text())==body((d/'work'/test).read_text())!=body(expected)
 text=(d/'stdout').read_text();assert 'panicked at' in text and 'test result: FAILED.' in text and 'Finished `test`' in (d/'stderr').read_text();assert not list((d/'temp').glob('meilis-receipt-child-*'))
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for i in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{i} |'))
for i,st in [('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED'),('40','IN_PROGRESS'),('42','IN_PROGRESS')]:assert st in next(l for l in backlog.splitlines() if l.startswith(f'| U-{i} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in docs|new if n.endswith('.md')]+[s/n for n in ['README.md','PLAN.md','AUDIT.md','HANDOFF.md']]:
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['qemu-system-arm','/meilis-os-builder','/MEILIS-preview','preview-receipt-child-2026-12-09/run_host','preview-receipt-child-2026-12-09/mutations','preview-receipt-child-2026-12-09/lib_check'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-36 preview receipt failure direct-child ownership

- Five reproduced baseline assertions: exact original open_saved adapter returned receipt error but left its direct owned preview child alive. Minimal source-only fix keeps child until receipt create/write/rename succeeds; on error established best-effort kill/wait then original error; success hands child to existing waiter. No schema/source57/guest/SQLite/index/start readiness change.
- Eight new Unix exact-body adapter tests with private cat/held-stdin backend, no actual start/resume/QEMU/GUI. Occupied regular/directory/symlink/missing parent/rename errors, sentinels, success live child/PID/exact JSON/unknown metadata and three pre-start errors checked. Full fresh locked/offline actual crate88 passed1 ignored×3/non-test lib/seven unique compiled assertion mutants PASS. Fixture Drop releases baseline child on panic; only owned child tested/killed.
- baseline-v1 E0583 module-path compile error retained, baseline-v2 five actual assertions; mutations-v1 text-ambiguity guard failed before compiler, v2 narrows both exact bodies to open_saved/seven assertions. Harness failures not counted as runtime defects or PASS. No independent review, process-tree supervisor/kill-wait-failure/crash durability/atomic storage/partial-write cleanup/later resume SQLite rollback qualification; staged receipts/result/source-local changes may remain.
-317 baseline/319 final source-doc paths,24 frozen predecessor stages/raw production56/installed5/canonical preserved. Runtime open_saved plus cfg(test), new test/contract, six status/Builder docs and append-only logs only. No production/frozen SQLite open, installed/as-built/shortcut/canonical replacement, guest test replay, network/install/device/RF/publication/commit/push. All46 IDs/U-36 IN_PROGRESS/storage-authority-hardware/A-03/A-04/D gates/Mind-last retained. Contract OS-BUILDER/docs/PREVIEW_CHILD_HANDOFF.md; evidence/preview-receipt-child-2026-12-09/{README,AUDIT,HANDOFF}.md; final byte manifest/separate-process readback. Frozen one-shot runners never replayed.
'''
receipts={}
for n in sorted(logs):
 p=r/n;old=p.read_bytes();assert old==(s/'before'/n).read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==old+entry.encode();receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n,h in b.items() if sha(r/n)!=h}==changed
excluded={'before','cargo-target','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='preview receipt failure direct owned child handoff, exact-body test adapter',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,new_unix_tests=8,baseline_assertion_failures=5,host_passed=88,host_ignored=1,host_repeats=3,compiled_assertion_mutants=7,independent_review=False,actual_start_exercised=False,live_runtime_changed=True,guest_source_changed=False,local_doc_links=links,backlog_ids=46,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
