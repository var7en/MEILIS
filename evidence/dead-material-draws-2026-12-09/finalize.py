"""One-shot U-40 preservation finalizer; never rerun after success."""
import ast,hashlib,json,os,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
s=Path(__file__).resolve().parent;r=s.parents[1];output=s/'final-verification.json';assert not output.exists() and not (s/'append-receipts.json').exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def inventory(base):
 assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
 return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
baseline=json.loads((s/'baseline.json').read_text());assert len(baseline)==309
runtime={'system/virt-armv7/ui/'+n for n in ['rules.h','bot.h','games.h']};logs={'WORKLOG.md','DAILY_PROGRESS.md'}
changed=runtime|logs|{'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','OS-BUILDER/DEVELOPMENT.md'}
added={'system/virt-armv7/ui/test_dead_material.c','system/virt-armv7/ui/DEAD_MATERIAL.md'}
assert changed<=baseline.keys() and not added.intersection(baseline)
for n,h in baseline.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n in baseline if sha(r/n)!=baseline[n]}==changed-logs
for n in logs:assert (r/n).read_bytes()==(s/'before'/n).read_bytes()
prior=r/'evidence/startup-log-guards-2026-12-09';assert sha(prior/'final-verification.json')==json.loads((s/'checkpoint.json').read_text())['prior_manifest_sha256']
pm=json.loads((prior/'final-verification.json').read_text());expected=dict(pm['frozen_evidence_unchanged']);expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(expected)==19
frozen={}
for name,e in expected.items():
 base=r/'evidence'/name;manifest=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(manifest)==e['manifest_sha256'],name
 m=json.loads(manifest.read_text());hashes={n:v['sha256'] for n,v in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 rb=base/'roundtrip-verification.json'
 if rb.exists():
  rb=json.loads(rb.read_text());assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(manifest)
 frozen[name]=dict(manifest_sha256=sha(manifest),evidence_files=len(hashes))
checkpoint=json.loads((s/'checkpoint.json').read_text());protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 observed=inventory(base);assert observed==checkpoint['protected'][name],name;protected[name]=len(observed)
assert protected==dict(production=56,installed=5)
b=json.loads((s/'baseline-v2/result.json').read_text());assert b['result']=='EXPECTED_FAILURES' and len(b['runs'])==4 and all(x['compiled'] and x['assertion_failure'] for x in b['runs'])
h=json.loads((s/'host-final-v2/result.json').read_text());assert h['result']=='PASS' and h['full_runs']==3 and h['asan'] and h['ubsan'] and h['old_host_rules_and_games']
for i in range(1,4):assert '146403 predicate/leaf checks' in (s/f'host-final-v2/test_dead_material-run{i}.stdout').read_text()
mut=json.loads((s/'mutations-v2/result.json').read_text());assert mut['result']=='PASS' and mut['restored'] and len(mut['compiled_assertion_mutants'])==10 and all(x['compiled'] and x['assertion_failure'] for x in mut['compiled_assertion_mutants'])
g=json.loads((s/'guest-v2/result.json').read_text());assert g['result']=='PASS' and g['builds_identical'] and g['cold_runs']==2 and g['exact_game_headers'] and g['ui_platform_stubs']
for n,h in g['source_hashes'].items():
 assert sha(s/'guest-v2/source-inputs'/n)==h,n
 live=r/('system/virt-armv7/ui/'+n if n in ['rules.h','bot.h','games.h','pieces.h','test_dead_material.c'] else 'system/virt-armv7/experiments/ipc/'+n);assert sha(live)==h,n
for dir in ['host-final-v2','mutations-v2']:
 for n,h in json.loads((s/'host-final-v2/source-hashes.json').read_text()).items():assert sha(s/dir/'ui'/n)==h and sha(r/'system/virt-armv7/ui'/n)==h,n
reg=json.loads((s/'regression-readback-v1/result.json').read_text());assert reg['result']=='PASS' and reg['regression_checks']==32 and reg['scratch_persistence'] and reg['reproducibility'] and reg['builder_embedded_files']==57
source=json.loads((s/'regression-v1/source-hashes.json').read_text());assert len(source)==121
for n,h in source.items():assert sha(s/'regression-v1/source-inputs'/n)==h and sha(s/'regression-v1/work'/n)==h and sha(r/n)==h,n
su=json.loads((s/'supplemental-v1/result.json').read_text());assert su['result']=='PASS' and su['board_declaration_identical'] and su['signed_byte_cases']==512 and su['status']['ink_bounds']==[24,142,280,165]
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for ident in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident,status in [('08','IN_PROGRESS'),('34','IN_PROGRESS'),('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED'),('40','IN_PROGRESS')]:assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
links=0
for doc in [r/n for n in changed|added if n.endswith('.md')]+[s/n for n in ['README.md','HANDOFF.md','PLAN.md','AUDIT.md']]:
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  target=doc.parent/unquote(href);assert target.exists() or target in [output,s/'roundtrip-verification.json'],(str(doc),href);links+=1
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['qemu-system-arm','meilis-os-builder','/MEILIS-preview','regression.py','guest.py','mutations.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-40 limited dead-material draws

- Original copied rules baseline reproduced four legal-move material-class failures (end0 versus expected3). Runtime: pure sufficient predicate for K/K, K+B/K, K+N/K, bishops-only on one square color; exactly one king each, rejects unknown/other material. Not full position validator/dead solver. New draw3/zero bot score/distinct Russian UI; board declaration/wins±1/stalemate2/draughts/layout/save/build index retained.
- Host exact three headers strict ASan/UBSan x3, 146403 predicate/leaf checks/run plus captures/promotions/stalemate/mate/draughts, actual bot/controller/end blocking/undo/no-save; prior rule/perft197281/games suites PASS. 10 compiled assertion mutants/restored copy PASS. Supplemental512 signed-byte/side cases and negative transitions, static real-font status bounds [24,142,280,165] PASS. Unsupported LSan disabled; drawing/platform stubs, not rendered terminal-screen/physical/AppKit/package qualification.
- Directed original-header ARM two identical builds/two QEMU cold runs PASS, privileged harness/platform stubs. Actual OS32/32 plus existing scratch persistence/reproducibility and 57-file Builder closure/compile/console boot executions returned0. Outer wrapper wrong wording assertion failed after success; separate readback actual markers/121 captured-work-live source files/equal ELFs PASS without replay. Failed LSan/fixture/mutant-compile/guest-link/report attempts retained, not counted as acceptance. Independent review unavailable: failed child-session lookups, no child ran.
- 309 predecessor paths plus test/contract checked, 19 prior frozen stages/raw production56/installed5 inventories preserved, logs append-only. Production/frozen SQLite never opened; canonical ELF/installed/shortcut/as-built/production not replaced. No network/dependency/toolchain install/device/RF/publication/commit/push; local/uncommitted only.
- U-40 IN_PROGRESS: no persistent games/repetition/move-count/full tournament/network/3D. U-12/U-13/U-14/U-18 BLOCKED; storage/process/authority/hardware gates/A-03/A-04/D-01..D-12/D-02 deferred and Mind-last intact. Full backlog incomplete. Continue only separately scoped concrete safe work; frozen one-shot runners must not be rerun or restored over later work.
- Evidence: evidence/dead-material-draws-2026-12-09/README.md, AUDIT.md, HANDOFF.md; contract system/virt-armv7/ui/DEAD_MATERIAL.md.
'''
receipts={}
for n in sorted(logs):
 p=r/n;old=p.read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==old+entry.encode();receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n in baseline if sha(r/n)!=baseline[n]}==changed
excluded={'before','work','temp','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='U-40 sufficient material draws; not full tournament rules/persistence/rendered UI/package/device',changed_baseline_files=sorted(changed),new_source_files=sorted(added),source_hashes={n:sha(r/n) for n in sorted(set(baseline)|added)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},frozen_evidence_unchanged=frozen,protected_inventory_files=protected,tested_regression_source_files=len(source),host_runs=3,predicate_leaf_checks_per_run=146403,assertion_mutants=10,directed_arm_runs=2,qemu_regression=32,regression_report_recovery=True,independent_review=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=sorted(excluded),not_verified=['complete dead positions/legality/reachability','game persistence/repetition/move-count/tournament rules','rendered terminal UI/physical/AppKit/package/device','independent review/full backlog completion'])
with output.open('x') as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items():assert sha(r/n)==h,n
for n,h in result['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(output),source_files=len(result['source_hashes']),evidence_files=len(result['evidence_hashes']),frozen_stages=len(frozen),local_doc_links=links,protected=protected),indent=2))
