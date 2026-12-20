"""One-shot byte finalization; no production tests, launches or SQLite open."""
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
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==321
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/DEVELOPMENT.md'};new={'system/virt-armv7/test_binary_packers.py','OS-BUILDER/docs/BINARY_PACKER_TESTS.md'};changed=logs|docs
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==docs
assert not new&set(b) and all((r/n).is_file() for n in new)
test='system/virt-armv7/test_binary_packers.py';assert sha(r/test)==sha(s/'test_binary_packers.py');compile((r/test).read_text(),str(r/test),'exec')
prior=r/'evidence/elf-inspection-bounds-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==26;frozen={}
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
d=s/'host-v1';hashes=load(d/'source-hashes.json');assert set(hashes)=={'initpack.py','pack_disk.py','test_binary_packers.py'}
for n,h in hashes.items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==sha(r/'system/virt-armv7'/n)==h,n
res=load(d/'result.json');assert res['result']=='PASS' and res['tests']==24 and res['repeats']==3 and res['mini_generated_per_run']==512 and res['disk_generated_per_run']==256 and res['source_snapshot_unchanged'] and len(res['runs'])==3
for i,run in enumerate(res['runs'],1):assert run['returncode']==0 and 'Ran 24 tests' in (d/f'stderr-{i}').read_text() and (d/f'stderr-{i}').read_text().endswith('\nOK\n')
assert not list((d/'temp').iterdir())
assert load(s/'mutations-v1/result.json')==dict(result='PASS',unique_syntax_valid_assertion_mutants=8);records=load(s/'mutations-v1/records.json');assert len(records)==len({v['name'] for v in records})==8
for v in records:
 d=s/'mutations-v1'/v['name'];assert v['syntax_valid'] and v['assertion_detected'] and v['returncode']==1;assert sha(d/'work'/v['file'])==v['source_sha256'];compile((d/'work'/v['file']).read_text(),v['file'],'exec');text=(d/'stderr').read_text();assert 'AssertionError:' in text and 'FAILED (failures=' in text and 'errors=' not in text
 for n,h in hashes.items():
  if n!=v['file']:assert sha(d/'work'/n)==h
 assert not list((d/'temp').iterdir())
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
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['binary-packer-conformance-2026-12-09/run_host.py','binary-packer-conformance-2026-12-09/mutations.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-42 binary packer conformance, test-only

- Added opt-in test_binary_packers.py:24 tests×3,512 MINI+256 MEILFS01 generated fixtures/run, independent golden bytes/fields/offsets/padding/CRCs and boundaries/count/name/alphabet/size/alignment/total limits. All five MINI damage generators/unknown rejection, input order/preservation; real disposable pack_disk CLI new0444/existing-file-symlink refusal/invalid-input no-output. Eight unique syntax-valid writer mutants caught by actual assertions, no errors/harness failure.
- No production defect reproduced, no production patch: packers/guest C+assembly/formats/57-entry Builder index/runtime/Cargo/GUI wiring unchanged. No new QEMU/Builder/package/physical/storage/security/trust/ABI qualification; test-only helper conformance, not crash atomicity/hostile-FS race or short-write/chmod failure recovery. Independent review unavailable.
-321 baseline→323 final source/doc paths,26 frozen predecessors/raw production56/installed5/canonical preserved. Four status/Builder docs and append-only logs/new test+contract only. No live/frozen SQLite opens, installed/as-built/shortcut/canonical replacement, network/install/device/RF/publication/commit/push. All46 IDs/U-42 IN_PROGRESS/storage-authority-hardware/A-03/A-04/D gates/Mind-last retained. Contract OS-BUILDER/docs/BINARY_PACKER_TESTS.md; evidence/binary-packer-conformance-2026-12-09/{README,AUDIT,HANDOFF}.md; final manifest/separate-process byte readback. Frozen one-shot runners not replayed.
'''
receipts={}
for n in sorted(logs):
 p=r/n;previous=p.read_bytes();assert previous==(s/'before'/n).read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==previous+entry.encode();receipts[n]=dict(prefix_bytes=len(previous),prefix_sha256=hashlib.sha256(previous).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n,h in b.items() if sha(r/n)!=h}==changed
excluded={'before','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='test-only existing MINI/MEILFS01 writer conformance',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,host_tests=24,host_repeats=3,mini_generated_per_run=512,disk_generated_per_run=256,syntax_valid_assertion_mutants=8,independent_review=False,production_changed=False,new_qemu_builder_qualification=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
