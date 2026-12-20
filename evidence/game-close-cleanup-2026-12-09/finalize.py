"""One-shot bounded game lifecycle validation and append-only manifest."""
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
def inventory(base):
 assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
 return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
def load(p):return json.loads(p.read_text())
baseline=load(s/'baseline.json');assert len(baseline)==311;logs={'WORKLOG.md','DAILY_PROGRESS.md'}
changed=logs|{'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','OS-BUILDER/DEVELOPMENT.md','system/virt-armv7/ui/games.h'}
new={'system/virt-armv7/ui/test_game_cleanup.c','system/virt-armv7/ui/GAME_LIFECYCLE.md'}
for n,h in baseline.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n in baseline if sha(r/n)!=baseline[n]}==changed-logs
for n in logs:assert (r/n).read_bytes()==(s/'before'/n).read_bytes()
assert not new&set(baseline) and all((r/n).is_file() for n in new)
assert (r/'system/virt-armv7/ui/test_game_cleanup.c').read_bytes()==(s/'test_game_cleanup.c').read_bytes()
name='system/virt-armv7/ui/games.h';before=(s/'before'/name).read_text();after=(r/name).read_text();old='''static void end_game(bool ck){
    search_kind=-1;games[ck].side=0;saved_moves[ck]=0;menu_open[ck]=false;
}''';replacement='''static void clear_game_bytes(void *data,unsigned size){
    volatile unsigned char *bytes=data;
    for(unsigned i=0;i<size;i++)bytes[i]=0;
}
static void end_game(bool ck){
    clear_game_bytes(&games[ck],sizeof games[ck]);
    clear_game_bytes(history[ck],sizeof history[ck]);
    saved_moves[ck]=draft_mode[ck]=0;
    player[ck]=0;inverted[ck]=menu_open[ck]=false;
    if(search_kind<0||search_kind==(int)ck){
        clear_game_bytes(nodes,sizeof nodes);
        level=0;visited=seed_state=0;search_kind=-1;
    }
}''';assert before.count(old)==1 and after==before.replace(old,replacement)
(s/'runtime.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='before/'+name,tofile='after/'+name)))
prior=r/'evidence/dead-material-render-2026-12-09';checkpoint=load(s/'checkpoint.json');assert sha(prior/'final-verification.json')==checkpoint['prior_manifest_sha256'];pm=load(prior/'final-verification.json');expected=dict(pm['frozen_evidence_unchanged']);expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(expected)==21;frozen={}
for name,e in expected.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==e['manifest_sha256'],name;m=load(p);hashes={n:v['sha256'] for n,v in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 rb=base/'roundtrip-verification.json'
 if rb.exists():
  v=load(rb);assert v['result']=='PASS' and v.get('manifest_sha256',v.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inventory(base);assert current==checkpoint['protected'][name],name;protected[name]=len(current)
assert protected==dict(production=56,installed=5)
assert load(s/'baseline-v1/result.json')==dict(result='EXPECTED_BASELINE_FAILURE',reproduced=5)
base_records=load(s/'baseline-v1/records.json');assert len(base_records)==10
for i in range(1,6):
 assert base_records[(i-1)*2]['returncode']==0 and base_records[(i-1)*2+1]['returncode']!=0
 assert 'Assertion failed:' in (s/f'baseline-v1/case-{i}.stderr').read_text()
assert load(s/'host-v1/result.json')==dict(result='PASS',suites=4,repeats=3)
assert len(load(s/'host-v1/records.json'))==16 and all(c['returncode']==0 for c in load(s/'host-v1/records.json'))
for i in range(1,4):assert '5712 full-byte/ownership/lifecycle checks' in (s/f'host-v1/test_game_cleanup-{i}.stdout').read_text()
mutants=load(s/'mutations-v1/records.json');assert len(mutants)==12 and load(s/'mutations-v1/result.json')['result']=='PASS'
for c in mutants:
 assert c['compiled'] and c['assertion_detected'] and c['returncode']!=0
 assert 'Assertion failed:' in (s/'mutations-v1'/c['name']/'test.stderr').read_text()
guest=load(s/'guest-v1/result.json');assert guest['result']=='PASS' and guest['builds_identical'] and guest['cold_runs']==2 and guest['exact_game_headers']
assert sha(s/'guest-v1/first/game-cleanup.elf')==sha(s/'guest-v1/repeat/game-cleanup.elf')==guest['elf_sha256']
reg=load(s/'regression-v1/result.json');assert reg['result']=='PASS' and reg['regression_checks']==32 and reg['scratch_persistence'] and reg['reproducibility'] and reg['builder_embedded_files']==57
assert all(c['returncode']==0 for c in load(s/'regression-v1/commands.json'))
for stage,source_path,prefix,work_path,adapt in [
 ('regression-v1','source-inputs','','work',set()),
 ('pointer-v2','source-inputs','system/virt-armv7/','work',{'ramfb.c','ui/layout.h'})]:
 hashes=load(s/stage/'source-hashes.json')
 for n,h in hashes.items():
  assert sha(s/stage/source_path/n)==h and sha(r/(prefix+n))==h,(stage,n)
  if n not in adapt:assert sha(s/stage/work_path/n)==h,(stage,n)
for stage,expected_game in [('baseline-v1',baseline['system/virt-armv7/ui/games.h']),('host-v1',sha(r/'system/virt-armv7/ui/games.h')),('mutations-v1',sha(r/'system/virt-armv7/ui/games.h'))]:
 folder='source-inputs' if stage=='mutations-v1' else 'ui';hashes=load(s/stage/'source-hashes.json')
 for n,h in hashes.items():assert sha(s/stage/folder/n)==h,(stage,n)
 assert hashes['games.h']==expected_game
for n,h in guest['source_hashes'].items():assert sha(s/'guest-v1/source-inputs'/n)==h,n
for n in ['rules.h','bot.h','games.h','pieces.h','test_game_cleanup.c']:assert sha(s/'guest-v1/source-inputs'/n)==sha(r/'system/virt-armv7/ui'/n),n
ptr=load(s/'pointer-v2/result.json');assert ptr['result']=='PASS' and ptr['cold_runs']==4 and ptr['builds_identical'] and ptr['headers_exact'] and ptr['read_only_QMP_ram_probe']
assert load(s/'pointer-v1/result.json')['result']=='OBSERVER_FAILURE_BEFORE_QEMU'
assert 'assert len(symbols)==13' in (s/'pointer-v1/none1.stderr').read_text()
assert sha(s/'pointer-v2/build1/meilis.elf')==sha(s/'pointer-v2/build2/meilis.elf')==ptr['elf_sha256']
for n in ['ramfb.c','ui/layout.h']:
 b=(s/'pointer-v2/source-inputs'/n).read_text();a=(s/'pointer-v2/work'/n).read_text();assert a!=b
 assert (s/'pointer-v2'/(Path(n).name+'.diff')).read_text()==''.join(difflib.unified_diff(b.splitlines(True),a.splitlines(True),fromfile='live/'+n,tofile='test-only/'+n))
assert len(load(s/'pointer-v2/commands.json'))==4 and all(c['returncode']==0 for c in load(s/'pointer-v2/commands.json'))
for mode in ['none','disk']:
 a=load(s/f'pointer-v2/{mode}1/result.json');b=load(s/f'pointer-v2/{mode}2/result.json');assert a['result']==b['result']=='PASS' and a['frames']==b['frames'] and a['snapshots']==b['snapshots']
 for i,v in [(1,a),(2,b)]:
  base=s/f'pointer-v2/{mode}{i}'
  for flag in ['home_exact','close_target_full_zero','other_game_preserved','other_search_preserved','owner_close_search_zero','remove_confirmation_preserves','remove_target_zero','QMP_physical_RAM_read_only']:assert v[flag],flag
  assert v['compiler_eliminated_globals']==['seed_state']
  for label,hashes in v['snapshots'].items():
   for n,h in hashes.items():assert sha(base/label/(n+'.bin'))==h,(label,n)
   assert sha(base/label/'frame.ppm')==v['frames'][label],label
  if mode=='disk':assert v['disk_hashes']['initial']==v['disk_hashes']['after_home_close'] and sha(base/'state.raw')==v['disk_hashes']['after_config_actions']
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for ident in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident,status in [('35','NOT_STARTED'),('37','NOT_STARTED'),('40','IN_PROGRESS')]:assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in changed|new if n.endswith('.md')]+[s/n for n in ['README.md','PLAN.md','AUDIT.md','HANDOFF.md']]:
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['qemu-system-arm','meilis-os-builder','/MEILIS-preview','game-close-cleanup-2026-12-09/pointer-v2-runner.py','game-close-cleanup-2026-12-09/pointer-v2-worker.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-40 bounded game Close/remove RAM cleanup

- Five actual-header original assertion failures reproduced retained target board/history/controls/shared search and unconditional other-search cancellation. Only runtime games.h: private volatile byte helper/end_game clears every target board/64-history byte and target controls; shared nodes/counters clear if idle or owned by target. Other game/settings/active other search preserved; Home retains. Actual new-game menu reset/setup still valid, no board/save/layout/57-input list changes, no new persistence/allocation/process architecture.
- Strict ASan/UBSan cleanup5712 checks/run×3 plus rules/games/dead-material suites×3;256-pattern/two-game/three-owner matrix/full-byte snapshots/canaries/idempotence/menu restart/moves;12 compiled assertion mutants; two identical directed ARM builds/cold QEMU runs with platform/drawing stubs; fresh copied actual OS32/32+scratch persistence/reproducibility and Builder57 closure/compile/ELF/boot PASS.
- Two identical actual-OS legal-fixture builds/four cold QMP runs (twice no disk/twice private disk): real phone/controller/kernel/renderer/virtio pointer, ELF-symbol read-only physical-RAM snapshots and repeated frames. Home/reopen exact; Chess Close target zero/Checkers search preserved; Checkers owner Close shared stack zero; actual menu restart/moves/catalogue first confirmation unchanged/confirmed remove target zero, other game/settings preserved. Copied setup/tag only, no cleanup/render/input stubs. seed_state compiler-eliminated in actual ELF: no individual QMP-byte claim; host/source/directed ARM checks remain. Original missing-symbol observer failure before QEMU retained; versioned observer/fresh output, no guest probe.
- Private disk equal initial/post-Home+Close bytes only, not transient-write trace; later new-game/remove intentionally save configuration. Logical search owner can preserve stale deeper historical bytes; no all-copy secrecy/process teardown/security enforcement/scheduling redesign/physical/AppKit/package/device/independent review claim. U-40 IN_PROGRESS, U-12/U-13/U-14/U-18 BLOCKED, gates/A-03/A-04/D-01..D-12/D-02 deferred/Mind-last retained; whole backlog incomplete.
- 311 baseline paths, only allowed games/docs/log changes plus new test/contract;21 frozen stages/raw production56/installed5/canonical ELF preserved. No database open/network/install/toolchain/device/RF/installed-as-built-shortcut-canonical replacement/publication/commit/push. Evidence evidence/game-close-cleanup-2026-12-09/README.md/AUDIT.md/HANDOFF.md, contract system/virt-armv7/ui/GAME_LIFECYCLE.md. Frozen one-shot scripts never rerun.
'''
receipts={}
for n in sorted(logs):
 p=r/n;old=p.read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==old+entry.encode();receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n in baseline if sha(r/n)!=baseline[n]}==changed
excluded={'before','work','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='private built-in game full-byte target lifecycle/logical shared-search ownership, not process/security enforcement',changed_baseline_files=sorted(changed),new_source_files=sorted(new),source_hashes={n:sha(r/n) for n in sorted(set(baseline)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},frozen_evidence_unchanged=frozen,protected_inventory_files=protected,baseline_failures=5,host_cleanup_checks_per_run=5712,compiled_assertion_mutants=12,directed_ARM_cold_runs=2,actual_UI_QMP_cold_runs=4,actual_OS_regression_checks=32,builder_inputs=57,live_runtime_changed=True,independent_review=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items():assert sha(r/n)==h,n
for n,h in result['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(result['source_hashes']),evidence_files=len(result['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
