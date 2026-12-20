"""Freeze a bounded staging write-count fix; no protected database opens."""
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
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==329
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/DEVELOPMENT.md','OS-BUILDER/docs/PROJECT_ELF_STAGING_CLEANUP.md'};helper='OS-BUILDER/src-tauri/src/builders/phone_project.py';test='OS-BUILDER/tests/test_project_elf_write_count.py';new={test};changed=logs|docs|{helper}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==changed-logs
assert (r/helper).read_text()==(s/'before'/helper).read_text().replace('                temp.write(elf.read_bytes())','                data=elf.read_bytes()\n                if temp.write(data)!=len(data):raise OSError("Incomplete ELF staging write")')
assert test not in b and sha(r/test)==sha(s/'test_project_elf_write_count.py')
base=load(s/'baseline-v1/result.json');assert base['result']=='REPRODUCED' and base['baseline_assertions']==8 and base['runner_postcheck_failed']
err=(s/'baseline-v1/write-count-1.stderr').read_text();assert err.count('AssertionError: 1 != 0 : incomplete staging write')==8 and 'FAILED (failures=8)' in err and 'errors=' not in err
assert len(base['reports'])==8 and all(v['replace_calls']==v['portable_calls']==1 and v['published_bytes']==v['actual']<v['source_bytes'] for v in base['reports'])
host=load(s/'host-v1/result.json');builder=load(s/'builder-v1/result.json');mut=load(s/'mutations-v1/result.json')
assert host['result']=='PASS' and host['unit_tests_per_run']==120 and host['repeats']==3 and host['new_tests']==9 and len(host['runs'])==12
for v in host['runs']:
 assert v['returncode']==0;err=(s/'host-v1'/(v['label']+'.stderr')).read_text();assert f"Ran {v['tests']} tests" in err and err.endswith('\nOK\n')
assert builder['result']=='PASS' and builder['tests_passed']==98 and builder['tests_ignored']==1 and builder['non_test_lib'] and builder['repeats']==1
assert '98 passed; 0 failed; 1 ignored' in (s/'builder-v1/test.stdout').read_text() and 'Finished' in (s/'builder-v1/check.stderr').read_text()
for label in ['baseline-v1','host-v1','builder-v1']:
 d=s/label;assert load(d/'result.json')['source_snapshot_unchanged']
 for n,h in load(d/'source-hashes.json').items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==h,(label,n)
 assert not list((d/'temp').glob('meilis-*'))
assert mut['result']=='PASS' and mut['unique_python_syntax_compiled_mutants']==mut['assertion_detected']==8 and len({v['sha256'] for v in mut['records']})==8
for v in mut['records']:
 d=s/'mutations-v1'/v['label'];assert v['syntax_compiled'] and v['test_detected'] and v['returncode']==1 and v['failed_tests']
 err=(d/'stderr').read_text();assert 'Ran 9 tests' in err and 'errors=' not in err and 'AssertionError:' in err and 'FAILED (failures=' in err
 assert sha(d/'work'/helper)==v['sha256'] and not list((d/'temp').iterdir())
for n,h in load(s/'mutations-v1/source-hashes.json').items():assert sha(s/'mutations-v1/source-inputs'/n)==h
prior=r/'evidence/resume-database-child-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==31;frozen={}
for name,v in stages.items():
 d=r/'evidence'/name;p=d/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(d/n)==h,(name,n)
 if (d/'roundtrip-verification.json').exists():
  rb=load(d/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5);assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
statuses=lambda text:re.findall(r'^\| U-(\d\d) \| ([^|]+) \| ([^|]+) \|',text,re.M);backlog=(r/'UNFINISHED_TASKS.md').read_text();assert statuses(backlog)==statuses((s/'before/UNFINISHED_TASKS.md').read_text()) and len(statuses(backlog))==46
assert [v[0] for v in statuses(backlog)]==[f'{i:02d}' for i in range(1,47)] and 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in docs]+list(s.glob('*.md')):
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('elf-staging-write-count-2026-12-10/'+name+'.py' in l for name in ['host','builder','mutations'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-10 — defensive ELF staging write-count refusal

- Fault-injected stream:8 baseline behavioral assertion failures/1 full-write control; real truncated ELF targets published under complete source SHA. prepare now holds bytes and rejects count!=len(data) before replace/portable with OSError, reuses existing pending cleanup. No schema/guest/format change. Not evidence of observed short-write frequency in macOS buffered files; no ZIP/dishonest-count/source-TOCTOU/crash/hostile-FS/transaction/rollback guarantee.
-9 new opt-in tests;120 Python cases×3 (43 inventory/24 packers/16 inspect/37 staging), fresh actual crate98 passed1 ignored and locked/offline non-test library,8 unique Python syntax-compiled assertion-detected mutants PASS. Original baseline runner postcheck double-counted traceback/source text; raw unittest/byte reports separately classified without replay. One read-only triage call incorrectly reused invalid historical sessionID despite prior warning: tool started no child; assistant error retained in unstarted-triage.md, no triage/review credit or retry. Independent review unavailable.
-330 source/doc paths/31 frozen predecessor stages/production56/installed5/canonical/all46 statuses/gates/Mind-last preserved; U-36/U-40/U-42 IN_PROGRESS. Existing layout/logs and unlink refusal/published ELF after later bundle failure limits remain. No new guest32/embedded57/native/QEMU/GUI/physical result, protected SQLite opens, installed/as-built/shortcut changes, network/install/device/RF/purchase/publication/commit/push. evidence/elf-staging-write-count-2026-12-10/{README,AUDIT,HANDOFF}.md, final manifest and separate-process readback. Frozen runners never replayed; not all46 completion or claim all possible local work exhausted.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='ELF staging stream write-count guard',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,new_tests=9,baseline_assertion_failures=8,baseline_runner_postcheck_failure=True,unit_tests_per_run=120,unit_repeats=3,builder_passed=98,builder_ignored=1,builder_repeats=1,non_test_lib=True,python_syntax_compiled_assertion_mutants=8,independent_review=False,unstarted_triage_call=True,guest_source_changed=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,backlog_statuses_unchanged=True,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
