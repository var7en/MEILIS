"""One-shot test-only finalizer; no database open or test replay."""
import ast,hashlib,json,os,re,subprocess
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
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==315
logs={'WORKLOG.md','DAILY_PROGRESS.md'};changed=logs|{'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md'};new={'system/virt-armv7/ui/test_chess_special.c','system/virt-armv7/ui/CHESS_SPECIAL_TESTS.md'}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n in b if sha(r/n)!=b[n]}==changed-logs
assert not new&set(b) and all((r/n).is_file() for n in new)
assert (r/'system/virt-armv7/ui/test_chess_special.c').read_bytes()==(s/'test_chess_special.c').read_bytes()
prior=r/'evidence/project-update-order-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');expected=dict(pm['frozen_evidence_unchanged']);expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(expected)==23;frozen={}
for name,v in expected.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 if (base/'roundtrip-verification.json').exists():
  rb=load(base/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(base);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5)
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
for stage in ['host-v1','host-v2','host-v3']:
 for n,h in load(s/stage/'source-hashes.json').items():
  assert sha(s/stage/'source'/n)==h
  if n!='test_chess_special.c':assert sha(r/'system/virt-armv7/ui'/n)==h
 records=load(s/stage/'records.json');result=load(s/stage/'result.json');assert result['source_unchanged']
 if stage=='host-v1':
  assert result['result']=='FAIL' and len(records)==8
  for v in records:
   assert v['returncode']==0 if v['name'].startswith('compile') else v['returncode']==-6 and 'detect_leaks is not supported on this platform' in v['stderr']
 else:
  assert result['result']=='PASS' and len(records)==12 and all(v['returncode']==0 and not v['stderr'] for v in records)
  for i in range(1,4):assert next(v for v in records if v['name']==f'all-{i}')['stdout']=='PASS chess special transitions: 326 fixture/probe/controller checks, case 0\n'
assert sha(s/'host-v3/source/test_chess_special.c')==sha(s/'test_chess_special.c')
assert load(s/'mutations-v1/result.json')==dict(result='PASS',compiled_assertion_mutants=11,source_snapshot_unchanged=True)
mutants=load(s/'mutations-v1/records.json');assert len(mutants)==len({v['name'] for v in mutants})==11
for v in mutants:
 d=s/'mutations-v1'/v['name'];assert v['compiled'] and v['assertion_detected'] and v['returncode']==-6 and sha(d/v['file'])==v['mutated_sha256'];assert 'Assertion failed:' in (d/'run.stderr').read_text();assert sha(d/'test_chess_special.c')==sha(s/'test_chess_special.c')
g=load(s/'guest-v1/result.json');assert g['result']=='PASS' and g['builds_identical'] and g['cold_runs']==2 and g['exact_game_headers']
for n,h in g['source_hashes'].items():
 assert sha(s/'guest-v1/source-inputs'/n)==h
 if n.endswith('.h') and n!='guest_support.h':assert sha(r/'system/virt-armv7/ui'/n)==h
for build in ['first','repeat']:assert sha(s/'guest-v1'/build/'chess-special.elf')==g['elf_sha256']
for i in [1,2]:assert (s/'guest-v1'/f'qemu-{i}.stdout').read_bytes()==b'CHESS SPECIAL ARM 326 fixture/probe/controller checks PASS\n'
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for i in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{i} |'))
for i,st in [('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED'),('40','IN_PROGRESS'),('42','IN_PROGRESS')]:assert st in next(l for l in backlog.splitlines() if l.startswith(f'| U-{i} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in changed|new if n.endswith('.md')]+[s/n for n in ['README.md','PLAN.md','AUDIT.md','HANDOFF.md']]:
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['qemu-system-arm','/meilis-os-builder','/MEILIS-preview','chess-special-transitions-2026-12-09/host-','chess-special-transitions-2026-12-09/mutations.py','chess-special-transitions-2026-12-09/guest.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-40/U-42 special chess transitions (test-only)

- New opt-in exact-header test_chess_special.c:326 grouped fixture/probe/controller checks per run, fresh host ASan/UBSan×3 PASS. Both colours/directions castling rights/blockers/attacked origin-transit-destination; en passant victim/self-check/evasion/expiry/full-byte allowed/denied legality probe restoration; four promotions straight/capture; actual game_ui pending/completed undo/both orientations/other-game/settings/no-save preservation. No runtime defect reproduced; no runtime/board/save/build.rs57-input change.
- Eleven targeted successfully compiled assertion mutants PASS; two byte-identical directed ARMv7 builds/two cold QEMU326-check runs PASS. Same UI drawing/timer/save stubs; ARM adapts libc/assert/output/entry only. Controller expected transitions use existing rules as integration oracle; direct special effects separately asserted; promotion-button order has independent test-local constant. Not independent chess engine/full tournament/render/physical/package/process/review qualification.
- host-v1 failed before assertions on macOS unsupported detect_leaks=1; retained/not counted as game defect/PASS. host-v2 disables unsupported leak option and passes326×3; before mutants host-v3 strengthens independent promotion-order oracle and repeats fresh copied test inputs, all PASS. LeakSanitizer unqualified. Old6338-position/88-sudoku/perft/full OS/Builder campaigns not replayed or newly claimed.
-315 baseline/317 final sources-docs,23 predecessor frozen stages/protected production56/installed5/canonical ELF preserved; three status/backlog docs plus append-only logs, two new test/docs only. No production/frozen SQLite opens, installed/as-built/shortcut/canonical replacement, network/install/device/RF/publication/commit/push. U-40/U-42 IN_PROGRESS;46 IDs/all storage-authority-hardware/A-03/A-04/D gates/Mind-last retained. CHESS_SPECIAL_TESTS.md and evidence/chess-special-transitions-2026-12-09/{README,AUDIT,HANDOFF}.md; final byte manifest/separate-process readback, frozen one-shot runners never replayed.
'''
receipts={}
for n in sorted(logs):
 p=r/n;old=p.read_bytes();assert old==(s/'before'/n).read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==old+entry.encode();receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n in b if sha(r/n)!=b[n]}==changed
excluded={'before','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='bounded special chess transitions and actual controller undo, test-only',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,fixture_probe_controller_checks=326,host_repeats=3,compiled_assertion_mutants=11,arm_builds_identical=True,arm_cold_runs=2,independent_review=False,live_runtime_changed=False,guest_source_changed=False,local_doc_links=links,backlog_ids=46,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
