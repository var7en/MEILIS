"""One-shot finalization, byte/AST/evidence checks only; no GUI or SQLite open."""
import ast,difflib,hashlib,json,os,re,subprocess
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
def dump(n):return ast.dump(n,include_attributes=False)
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==325
helper='OS-BUILDER/src-tauri/src/builders/phone_project.py';test='OS-BUILDER/tests/test_project_elf_staging.py';logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/DEVELOPMENT.md'};new={test,'OS-BUILDER/docs/PROJECT_ELF_STAGING_CLEANUP.md'};changed=logs|docs|{helper}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==docs|{helper}
assert not new&set(b) and all((r/n).is_file() for n in new)
assert sha(r/test)==sha(s/'test_project_elf_staging.py');compile((r/test).read_text(),test,'exec')
old=ast.parse((s/'before'/helper).read_text());cur=ast.parse((r/helper).read_text());assert len(old.body)==len(cur.body)
for a,z in zip(old.body,cur.body):
 if isinstance(a,ast.FunctionDef) and a.name=='prepare':
  assert z.name=='prepare' and dump(a.body[0])==dump(z.body[0]) and len(a.body)==len(z.body)==2
  assert dump(a.body[1].items[0])==dump(z.body[1].items[0]);aa=a.body[1].body;zz=z.body[1].body;assert len(aa)==len(zz)==9
  assert [dump(v) for v in aa[:4]]==[dump(v) for v in zz[:4]] and [dump(v) for v in aa[6:]]==[dump(v) for v in zz[6:]]
  t=zz[5];assert isinstance(t,ast.Try) and dump(aa[4].items[0])==dump(t.body[0].items[0]) and dump(aa[4].body[0])==dump(t.body[0].body[1]) and dump(aa[5])==dump(t.body[1]);assert len(t.finalbody)==1
 else:assert dump(a)==dump(z)
(s/'helper-change.diff').write_text(''.join(difflib.unified_diff((s/'before'/helper).read_text().splitlines(True),(r/helper).read_text().splitlines(True),fromfile='checkpoint/'+helper,tofile='current/'+helper)))
prior=r/'evidence/portable-archive-cleanup-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==28;frozen={}
for name,v in stages.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 if (base/'roundtrip-verification.json').exists():
  rb=load(base/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5);assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
for label in ['baseline-v1','baseline-v2','host-v1','host-v2']:
 d=s/label;res=load(d/'result.json');hashes=load(d/'source-hashes.json');assert res['tests']==28 and res['project_elf_tests']==res['previous_zip_tests']==14 and res['source_snapshot_unchanged']
 for n,h in hashes.items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==h,(label,n)
 assert not list((d/'temp').iterdir())
 if label.startswith('baseline'):
  assert res['result']=='REPRODUCED_ASSERTION_FAILURE' and res['repeats']==1 and res['runs'][0]['returncode']==1 and (d/'stderr-1').read_text().endswith('FAILED (failures=6)\n') and sha(d/'source-inputs'/helper)==b[helper]
 else:
  assert res['result']=='PASS' and res['repeats']==3
  for i,run in enumerate(res['runs'],1):assert run['returncode']==0 and (d/f'stderr-{i}').read_text().endswith('\nOK\n') and 'Ran 28 tests' in (d/f'stderr-{i}').read_text()
for n,h in load(s/'host-v2/source-hashes.json').items():assert sha(r/n)==h,n
assert load(s/'mutations-v1/failure-analysis.json')['result']=='HARNESS_ASSERTION_CLASSIFICATION_FAILURE' and not (s/'mutations-v1/result.json').exists();assert 'FAILED (failures=4, errors=1)' in (s/'mutations-v1/skip-screen-check/stderr').read_text()
assert load(s/'mutations-v2/result.json')==dict(result='PASS',unique_syntax_valid_assertion_mutants=8);records=load(s/'mutations-v2/records.json');assert len(records)==len({v['name'] for v in records})==len({v['source_sha256'] for v in records})==8
hashes=load(s/'host-v2/source-hashes.json')
for v in records:
 d=s/'mutations-v2'/v['name'];assert v['syntax_valid'] and v['assertion_detected'] and v['returncode']==1;assert sha(d/'work'/helper)==v['source_sha256'];compile((d/'work'/helper).read_text(),helper,'exec');text=(d/'stderr').read_text();assert 'AssertionError:' in text and 'FAILED (failures=' in text and 'errors=' not in text
 for n,h in hashes.items():
  if n!=helper:assert sha(d/'work'/n)==h
 assert not list((d/'temp').iterdir())
for label in ['builder-v1','embedded-v1']:
 d=s/label;res=load(d/'result.json');assert res['result']=='PASS' and res['source_snapshot_unchanged']
 for n,h in load(d/'source-hashes.json').items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==h,(label,n)
 if label=='builder-v1':assert res['actual_crate'] and res['tests_passed']==88 and res['tests_ignored']==1 and res['non_test_lib'] and all(v['returncode']==0 for v in res['runs']) and '88 passed; 0 failed; 1 ignored' in (d/'test.stdout').read_text()
 else:assert res['builder_embedded_files']==57 and res['compile_elf_boot'] and sha(d/'build/meilis.elf')==res['elf_sha256'] and load(d/'command.json')['returncode']==0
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
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('project-elf-staging-cleanup-2026-12-09/'+name+'.py' in l for name in ['builder','embedded','host','mutations'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-36/U-42 project ELF staging cleanup

- Reproduced6 actual baseline assertions: prepare left unpublished temporary ELF after partial-write/close/read/rename/control-flow failures and did not attempt cleanup on denied unlink. Minimal prepare-only pending path/finally unlink until successful rename, original error preserved on cleanup OSError. Existing digest/naming/screen gate/archive/return protocol and portable function unchanged.
-14 new deterministic private ELF fixture tests +14 previous real-ZIP tests×3/8 unique syntax-valid prepare assertion mutants PASS. Partial mutations-v1 retained: skipped-screen variant exposed fabricated default-MagicMock path, strict assertion-only classification rejected it. Strong pre-allocation AssertionError oracle in fresh baseline-v2/host-v2/mutations-v2. Actual copied Builder88 passed1 ignored + locked offline non-test library; embedded57 closure/compile/ELF/console boot PASS. Not new full32 guest suite/real screen/GUI/package/physical acceptance.
-325 baseline→327 source/doc paths,28 frozen predecessors/raw production56/installed5/canonical preserved. Guest/index/receipt/SQLite unchanged. Best effort only: OS refusal can leave staging, process kill skips finally; no short-write/crash/disk-full/hostile-FS/multi-artifact rollback/storage/security qualification. Earlier layout/log writes remain and published ELF survives later archive failure; context-entry allocation and late SQLite errors unqualified. Independent review unavailable. No installed/as-built/shortcut replacement, live/frozen SQLite opens, network/install/device/RF/publication/commit/push. U-36/U-40/U-42 IN_PROGRESS/all46 IDs/A-03/A-04/D gates/Mind-last retained. OS-BUILDER/docs/PROJECT_ELF_STAGING_CLEANUP.md; evidence/project-elf-staging-cleanup-2026-12-09/{README,AUDIT,HANDOFF}.md, final manifest/separate readback. Frozen one-shot runners not replayed.
'''
receipts={}
for n in sorted(logs):
 p=r/n;previous=p.read_bytes();assert previous==(s/'before'/n).read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==previous+entry.encode();receipts[n]=dict(prefix_bytes=len(previous),prefix_sha256=hashlib.sha256(previous).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n,h in b.items() if sha(r/n)!=h}==changed
excluded={'before','__pycache__','cargo-target'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='bounded project ELF staging cleanup',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,baseline_assertions=6,host_tests=28,new_elf_tests=14,previous_zip_tests=14,host_repeats=3,syntax_valid_assertion_mutants=8,builder_tests_passed=88,builder_tests_ignored=1,builder_non_test_lib=True,embedded_files=57,independent_review=False,production_changed=False,source_helper_changed=True,guest_changed=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
