"""One-shot finalization: bytes/AST/evidence only, no launch or SQLite open."""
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
def dump(node):return ast.dump(node,include_attributes=False)
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==323
helper='OS-BUILDER/src-tauri/src/builders/phone_project.py';test='OS-BUILDER/tests/test_portable_archive.py';logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/DEVELOPMENT.md'};new={test,'OS-BUILDER/docs/PORTABLE_ARCHIVE_CLEANUP.md'};changed=logs|docs|{helper}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==docs|{helper}
assert not new&set(b) and all((r/n).is_file() for n in new)
assert sha(r/test)==sha(s/'test_portable_archive.py');compile((r/test).read_text(),test,'exec')
old=ast.parse((s/'before'/helper).read_text());current=ast.parse((r/helper).read_text());a=old.body[-1];z=current.body[-1];assert a.name==z.name=='portable';assert [dump(v) for v in old.body[:-1]]==[dump(v) for v in current.body[:-1]]
assert [dump(v) for v in a.body[:4]]==[dump(v) for v in z.body[:4]];assert dump(a.body[-1])==dump(z.body[-1]);before_with=a.body[4];after_try=z.body[5];after_with=after_try.body[0];assert dump(before_with.items[0])==dump(after_with.items[0]);assert dump(before_with.body[0])==dump(after_with.body[1]);assert dump(a.body[5])==dump(after_try.body[1]);assert isinstance(after_try,ast.Try) and len(after_try.finalbody)==1
(s/'helper-change.diff').write_text(''.join(difflib.unified_diff((s/'before'/helper).read_text().splitlines(True),(r/helper).read_text().splitlines(True),fromfile='checkpoint/'+helper,tofile='current/'+helper)))
prior=r/'evidence/binary-packer-conformance-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==27;frozen={}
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
assert load(s/'baseline-v1/failure-analysis.json')['result']=='HARNESS_ERROR' and not (s/'baseline-v1/result.json').exists();assert load(s/'mutations-v1/failure-analysis.json')['result']=='HARNESS_ASSERTION_CLASSIFICATION_FAILURE' and not (s/'mutations-v1/result.json').exists()
d=s/'baseline-v2';res=load(d/'result.json');assert res['result']=='REPRODUCED_ASSERTION_FAILURE' and res['tests']==14 and res['repeats']==1;assert (d/'stderr-1').read_text().endswith('FAILED (failures=8)\n');assert sha(d/'source-inputs'/helper)==sha(s/'before'/helper)
for label in ['baseline-v2','host-v1','host-v2']:
 d=s/label;hashes=load(d/'source-hashes.json')
 for n,h in hashes.items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==h,(label,n)
 assert not list((d/'temp').iterdir())
 if label.startswith('host'):
  res=load(d/'result.json');assert res['result']=='PASS' and res['tests']==14 and res['repeats']==3
  for i,run in enumerate(res['runs'],1):assert run['returncode']==0 and (d/f'stderr-{i}').read_text().endswith('\nOK\n') and 'Ran 14 tests' in (d/f'stderr-{i}').read_text()
for n,h in load(s/'host-v2/source-hashes.json').items():assert sha(r/n)==h,n
assert load(s/'mutations-v2/result.json')==dict(result='PASS',unique_syntax_valid_assertion_mutants=8);records=load(s/'mutations-v2/records.json');assert len(records)==len({v['name'] for v in records})==8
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
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['portable-archive-cleanup-2026-12-09/builder.py','portable-archive-cleanup-2026-12-09/embedded.py','portable-archive-cleanup-2026-12-09/host.py','portable-archive-cleanup-2026-12-09/mutations.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-36/U-42 portable archive staging cleanup

- Reproduced8 actual assertions on exact old helper in baseline-v2: unpublished temporary ZIP survived construction/write/close/rename errors. Minimal phone_project.portable finally cleanup owns only staged path until successful replace, preserves original error on cleanup OSError, never chooses published bundle for cleanup. Archive contents/naming/launcher/return protocol unchanged. Baseline-v1 TestCase.fail name collision retained as HARNESS_ERROR, not accepted reproduction.
- Final opt-in tests14×3/8 unique syntax-valid source assertion mutants PASS: real ZIP contents/CRC/permissions, optional license/new-existing outputs, original exception incl control-flow, unrelated/old bytes-mode-mtime, descriptor closed before replace and no post-publish unlink. Partial mutations-v1 oracle order issue retained; fresh host-v2/mutations-v2 use member-set assertion before content reads. Actual fresh copied Builder88 passed1 ignored + non-test lib locked offline; embedded57 closure/compile/ELF/console boot PASS.
-323 baseline→325 source/doc paths,27 frozen predecessors/raw production56/installed5/canonical preserved; guest/index/receipt/SQLite protocol unchanged. Not crash recovery/hostile-FS/disk-full/storage/security/trust/ABI/full-package/physical qualification. OS refusal can leave staging; killed processes skip finally. Separate prepare ELF staging/late SQLite errors remain unqualified. Independent review unavailable. No live/frozen SQLite opens, installed/as-built/shortcut replacement, network/install/device/RF/publication/commit/push. U-36/U-40/U-42 IN_PROGRESS/all46 IDs/A-03/A-04/D gates/Mind-last retained. OS-BUILDER/docs/PORTABLE_ARCHIVE_CLEANUP.md; evidence/portable-archive-cleanup-2026-12-09/{README,AUDIT,HANDOFF}.md and final manifest/separate-process readback. Frozen one-shot runners not replayed.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='bounded portable archive staging cleanup',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,baseline_assertions=8,host_tests=14,host_repeats=3,syntax_valid_assertion_mutants=8,builder_tests_passed=88,builder_tests_ignored=1,builder_non_test_lib=True,embedded_files=57,independent_review=False,production_changed=False,source_helper_changed=True,guest_changed=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
