"""Freeze the bounded Undo fix after successful tests; raw protected hashing only."""
import ast,hashlib,json,os,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'final-verification.json'
assert not out.exists() and not (s/'append-receipts.json').exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def inv(p):
 assert p.is_dir() and not any(x.is_symlink() for x in p.rglob('*'))
 return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
c=load(s/'checkpoint.json');b=c['source_hashes'];assert len(b)==330
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','UNFINISHED_TASKS.md','system/virt-armv7/ui/GAME_LIFECYCLE.md'}
helper='system/virt-armv7/ui/games.h';test='system/virt-armv7/ui/test_game_history.c';new={test,'system/virt-armv7/ui/GAME_HISTORY.md'};changed=logs|docs|{helper}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==changed-logs
old='            b->selected=b->promote=-1;search_kind=-1;';now='            b->selected=b->promote=-1;\n            if(search_kind==(int)draughts)search_kind=-1;'
assert (s/'before'/helper).read_text().count(old)==1
assert (r/helper).read_text()==(s/'before'/helper).read_text().replace(old,now)
assert new.isdisjoint(b) and sha(r/test)==sha(s/'test_game_history.c')
base=load(s/'baseline-v1/result.json');assert base['result']=='REPRODUCED' and base['assertion_failures']==4
for v in base['records']:
 assert v['returncode']==-6 and v['assertion']=='search_kind==old_owner'
for n,h in base['source_hashes'].items():assert sha(s/'baseline-v1/work'/n)==h
host=load(s/'host-v1/result.json');assert host['result']=='PASS' and host['tests']==6 and host['repeats']==3 and len(host['records'])==18 and host['source_unchanged']
for v in host['records']:
 assert v['returncode']==0 and 'PASS' in v['output']
 assert (s/'host-v1'/f"{v['test']}-{v['run']}.stdout").read_text()==v['output']
 assert not (s/'host-v1'/f"{v['test']}-{v['run']}.stderr").read_bytes()
 if v['test']=='test_game_history':assert '26800 grouped checks' in v['output']
for n,h in host['source_hashes'].items():assert sha(s/'host-v1/work'/n)==sha(r/'system/virt-armv7/ui'/n)==h
mut=load(s/'mutations-v1/result.json');assert mut['result']=='PASS' and mut['unique_compiled_mutants']==mut['assertion_detected']==10 and len({v['sha256'] for v in mut['records']})==10
for v in mut['records']:
 d=s/'mutations-v1'/v['label'];assert sha(d/'work/games.h')==v['sha256'] and v['compiled'] and v['assertion_detected'] and v['returncode']==-6
 err=(d/'stderr').read_text();assert 'Assertion failed:' in err and 'AddressSanitizer' not in err and 'runtime error:' not in err
arm=load(s/'arm-v2/result.json');assert arm['result']=='PASS' and arm['builds_identical'] and arm['cold_runs']==2 and arm['grouped_checks']==26800
for n,h in arm['source_hashes'].items():assert sha(s/'arm-v2/source-inputs'/n)==h
for label in ['first','repeat']:assert sha(s/'arm-v2'/label/'game-history.elf')==arm['elf_sha256']
for i in [1,2]:assert (s/'arm-v2'/f'qemu-{i}.stdout').read_bytes()==b'GAME HISTORY ARM 26800 grouped checks PASS\n'
assert '__aeabi_memcpy4' in (s/'arm-v1/first-link.stderr').read_text() and not (s/'arm-v1/result.json').exists()
reg=load(s/'regression-v1/result.json');assert reg['result']=='PASS' and reg['regression_checks']==32 and reg['persistence'] and reg['reproducibility'] and reg['embedded_files']==57 and reg['source_snapshot_unchanged'] and reg['fresh_elfs_identical']
for n,h in load(s/'regression-v1/source-hashes.json').items():assert sha(s/'regression-v1/source-inputs'/n)==sha(s/'regression-v1/work'/n)==h,n
for n,h in reg['elf_sha256'].items():assert sha(s/'regression-v1'/n/'meilis.elf')==h
assert len(set(reg['elf_sha256'].values()))==1
prior=r/c['predecessor'];assert sha(prior)==c['predecessor_sha256'];pm=load(prior);stages=dict(pm['frozen_evidence_unchanged']);stages[prior.parent.name]=dict(manifest_sha256=sha(prior));assert len(stages)==32;frozen={}
for name,v in stages.items():
 d=r/'evidence'/name;p=d/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(d/n)==h,(name,n)
 if (d/'roundtrip-verification.json').exists():
  rb=load(d/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5);assert sha(r/'system/virt-armv7/build/meilis.elf')==c['canonical_sha256']
statuses=lambda text:re.findall(r'^\| U-(\d\d) \| ([^|]+) \| ([^|]+) \|',text,re.M)
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert statuses(backlog)==statuses((s/'before/UNFINISHED_TASKS.md').read_text()) and len(statuses(backlog))==46
assert [v[0] for v in statuses(backlog)]==[f'{i:02d}' for i in range(1,47)] and 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in docs|new if n.endswith('.md')]+list(s.glob('*.md')):
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('game-history-ownership-2026-12-10/'+name+'.py' in l for name in ['baseline','host','mutations','arm','arm_v2','regression'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-10 — bounded game history and Undo search ownership

- Four actual-controller baseline assertions reproduced Undo cancelling the other game's paused search. Minimal games.h condition now invalidates only target-owned search; human+bot-round Undo/rules/64 capacity/board/save layout/Builder57 list unchanged. Opt-in test and GAME_HISTORY contract added.
-26800 grouped history/ownership checks×3 strict ASan/UBSan plus five previous suites×3,10 unique compiled assertion-detected mutants,two identical directed ARM builds/cold QEMU runs PASS; drawing/platform stubs, leak detection disabled. Capacity64/129 legal turns/full drain/branch/chains/free-stop/give-away/pending promotion/bot reply/other state/no-save. Fresh copied actual OS32/32/private persistence/reproducibility/embedded57 closure+compile+ELF+console boot PASS; two fresh ELFs equal, protected canonical checked separately.
- Original ARM link failure (missing private adapter memcpy4) retained; v2 adds only byte-copy wrapper. Assistant again supplied invalid historical subagent session despite plan: tool started no child, no independent review credit or further retry. Not full tournament/repetition/fifty-move/game persistence/physical/AppKit/package/render/security qualification.
-332 indexed source/doc paths/32 frozen predecessor stages/production56/installed5/canonical/all46 statuses/gates/Mind-last preserved. No protected SQLite opens, installed/as-built/shortcut replacement, install/network/device/RF/purchase/publication/commit/push. evidence/game-history-ownership-2026-12-10/{README,HANDOFF,ATTEMPTS}.md and final/separate-process readback; frozen runners never replayed. Continue safe concrete local work; this is not all46 completion or exhaustion of possible work.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='bounded game history and Undo shared-search ownership',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,baseline_assertion_failures=4,host_grouped_checks=26800,host_tests=6,host_repeats=3,compiled_assertion_mutants=10,arm_builds_identical=True,arm_cold_runs=2,guest_regression=32,private_persistence=True,reproducibility=True,embedded_files=57,independent_review=False,unstarted_review_call=True,guest_source_changed=True,canonical_preserved=True,local_doc_links=links,backlog_ids=46,backlog_statuses_unchanged=True,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
