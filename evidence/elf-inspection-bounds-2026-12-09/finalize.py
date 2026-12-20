"""One-shot finalization: no tests, SQLite opens, launches or publication."""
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
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==319
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/DEVELOPMENT.md','OS-BUILDER/CHANGELOG.md'};runtime='system/virt-armv7/image.py';test='system/virt-armv7/test_image_inspect.py';new={test,'OS-BUILDER/docs/ELF_INSPECTION_BOUNDS.md'};changed=logs|docs|{runtime}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==changed-logs
assert not new&set(b) and all((r/n).is_file() for n in new)
original=(s/'before'/runtime).read_text();current=(r/runtime).read_text();expected=original.replace('    contents = path.read_bytes()\n    header = struct.unpack_from','    contents = path.read_bytes()\n    if len(contents) < 52:\n        raise ValueError("truncated ELF32 header")\n    header = struct.unpack_from',1)
old='''    segments = [struct.unpack_from("<8I", contents, header[5] + i * header[9])
                for i in range(header[10])]
    if len(segments) != 3:
        raise ValueError("expected separate RX, read-only and RW load segments")'''
fixed='''    if header[3] != 1 or header[8:11] != (52, 32, 3):
        raise ValueError("unexpected ELF32 version or header sizes")
    if header[5] < 52 or header[5] + 3 * 32 > len(contents):
        raise ValueError("ELF32 program table is outside the file")
    segments = [struct.unpack_from("<8I", contents, header[5] + i * header[9])
                for i in range(header[10])]
    for segment in segments:
        if (segment[4] > segment[5] or segment[1] > len(contents) or
                segment[4] > len(contents) - segment[1]):
            raise ValueError("ELF32 load segment is outside the file or memory size")'''
assert expected.count(old)==1;expected=expected.replace(old,fixed);assert current==expected
assert sha(r/test)==sha(s/'test_image_inspect.py');compile(current,str(r/runtime),'exec');compile((r/test).read_text(),str(r/test),'exec')
(s/'runtime.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),current.splitlines(True),fromfile='before/'+runtime,tofile=runtime)))
prior=r/'evidence/preview-receipt-child-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==25;frozen={}
for name,v in stages.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 if (base/'roundtrip-verification.json').exists():
  rb=load(base/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current_inv=inv(p);assert current_inv==c['protected'][name];protected[name]=len(current_inv)
assert protected==dict(production=56,installed=5)
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
for stage in ['baseline-v1','host-v1','host-v2','builder-v1','regression-v1','regression-v2']:
 d=s/stage;hashes=load(d/'source-hashes.json')
 for n,h in hashes.items():assert sha(d/'source-inputs'/n)==h,(stage,n)
 if stage in ['builder-v1','regression-v1','regression-v2']:
  for n,h in hashes.items():assert sha(d/'work'/n)==h,(stage,n)
 assert sha(d/'source-inputs'/runtime)==(b[runtime] if stage=='baseline-v1' else sha(r/runtime))
 if stage in ['baseline-v1','host-v1','host-v2']:
  res=load(d/'result.json');assert res['source_snapshot_unchanged']
  assert sha(d/'work'/test)==load(d/'command.json')['test_sha256']
  if stage=='baseline-v1':
   text=(d/'stderr-1').read_text();assert res['runs'][0]['returncode']==1 and 'Ran 6 tests' in text and 'FAILED (failures=22)' in text and text.count('AssertionError: ValueError not raised')==22 and 'errors=' not in text
  else:
   assert len(res['runs'])==3
   for i,run in enumerate(res['runs'],1):assert run['returncode']==0 and 'Ran 16 tests' in (d/f'stderr-{i}').read_text() and (d/f'stderr-{i}').read_text().endswith('\nOK\n')
   if stage=='host-v2':assert sha(d/'work'/test)==sha(r/test)
  assert not list((d/'temp').iterdir())
assert load(s/'builder-v1/result.json')==dict(result='PASS',actual_crate=True,tests_passed=88,tests_ignored=1,non_test_lib=True,source_snapshot_unchanged=True,runs=[dict(action='test',returncode=0),dict(action='check',returncode=0)])
assert '88 passed; 0 failed; 1 ignored' in (s/'builder-v1/test.stdout').read_text()
assert load(s/'regression-v1/failure-analysis.json')['result']=='HARNESS_ASSERTION_FAILURE' and not (s/'regression-v1/result.json').exists()
reg=load(s/'regression-v2/result.json');assert reg['result']=='PASS' and reg['regression_checks']==32 and reg['scratch_persistence'] and reg['reproducibility'] and reg['builder_embedded_files']==57 and reg['exact_sources_unchanged'] and reg['before_after_guest_identical']
assert 'RESULT: 32/32 QEMU checks plus persistence;' in (s/'regression-v2/regression.stdout').read_text()
assert 'PASS complete local include closure for 57 Builder inputs' in (s/'regression-v2/builder-embedded.stdout').read_text()
assert len(set(reg['elf_sha256'].values()))==1
for n,h in reg['elf_sha256'].items():assert h==sha(s/'regression-v2'/n/'meilis.elf')
for n,h in load(s/'regression-v2/source-hashes.json').items():assert sha(s/'regression-v2/before-work'/n)==(b[runtime] if n==runtime else h),n
assert load(s/'mutations-v1/result.json')==dict(result='PASS',syntax_valid_assertion_mutants=8);records=load(s/'mutations-v1/records.json');assert len(records)==len({v['name'] for v in records})==8
for v in records:
 d=s/'mutations-v1'/v['name'];assert v['syntax_valid'] and v['assertion_detected'] and v['returncode']==1;assert sha(d/'work/image.py')==v['image_sha256'];assert sha(d/'work'/Path(test).name)==sha(r/test);text=(d/'stderr').read_text();assert 'AssertionError:' in text and 'FAILED (failures=' in text and 'errors=' not in text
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
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['elf-inspection-bounds-2026-12-09/run_host','elf-inspection-bounds-2026-12-09/mutations','elf-inspection-bounds-2026-12-09/regression.py','elf-inspection-bounds-2026-12-09/builder.py','elf-inspection-bounds-2026-12-09/regression-v1/work/system/virt-armv7/image.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-36 ARM ELF inspection file bounds

- Six selected baseline tests/22 assertion failures reproduce original image.inspect accepting missing load bytes, invalid file ranges/file>memory sizes and inconsistent ELF version/header sizes; canonical ELF truncated after program table also accepted. Minimal helper-only fix adds ELF52/version1/PH32/count3/table bounds and each segment file<=memory/file range before existing guest-memory checks. No guest C/assembly/layout/format/index change, not a general loader/trust/instruction/ABI verifier or bounded file reader.
-16 opt-in unittest tests×3 (host-v2), all160 fixture shortened prefixes, canonical copies/no writes/exact returned bytes+SHA, valid BSS/table gap/preserved memory checks,4096 independently classified deterministic ranges/run; eight unique syntax-valid source assertion mutants PASS. Host-v1 also16×3 PASS, v2 strengthens paired empty initial-image test before mutations, all snapshots retained. Independent review unavailable. Regression-v1 retained a harness-only canonical-equality assertion failure after successful OS/Builder checks; fresh v2 compares original-helper and fixed-helper builds instead. Fresh copied real-OS32/32 plus scratch persistence/two-build reproducibility and Builder57 closure/compile/boot PASS; before/after/embedded output ELF identical to each other, not the older protected canonical (which remains unchanged). Fresh locked/offline actual Builder crate88 passed1 ignored/non-test lib PASS, no real preview start/GUI/profile.
-319 baseline/321 final source-doc paths,25 frozen predecessors/raw production56/installed5/canonical preserved. Only image.py helper, new reusable test/contract, six status/Builder docs and append-only logs. No production/frozen SQLite opens, installed/as-built/shortcut/canonical replacement, network/install/device/RF/publication/commit/push; source57 list unchanged, embedded image.py bytes updated only in copied crate. U-36 IN_PROGRESS/all46 IDs/storage-authority-hardware/A-03/A-04/D gates/Mind-last retained. Contract OS-BUILDER/docs/ELF_INSPECTION_BOUNDS.md; evidence/elf-inspection-bounds-2026-12-09/{README,AUDIT,HANDOFF}.md; final manifest and separate-process byte readback. Frozen one-shot runners never replayed.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='ARM ELF32 file and header bounds in local build helper, not trust or general loader',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,host_tests=16,host_repeats=3,generated_range_cases_per_run=4096,baseline_assertion_failures=22,syntax_valid_assertion_mutants=8,builder_passed=88,builder_ignored=1,regression_checks=32,builder_embedded_files=57,independent_review=False,live_build_helper_changed=True,guest_runtime_changed=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
