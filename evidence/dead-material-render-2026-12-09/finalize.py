"""One-shot preservation/manifest for evidence-only rendering follow-up."""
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
baseline=json.loads((s/'baseline.json').read_text());assert len(baseline)==311;logs={'WORKLOG.md','DAILY_PROGRESS.md'}
changed=logs|{'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','OS-BUILDER/DEVELOPMENT.md','system/virt-armv7/ui/DEAD_MATERIAL.md'}
for n,h in baseline.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n in baseline if sha(r/n)!=baseline[n]}==changed-logs
for n in logs:assert (r/n).read_bytes()==(s/'before'/n).read_bytes()
prior=r/'evidence/dead-material-draws-2026-12-09';checkpoint=json.loads((s/'checkpoint.json').read_text());assert sha(prior/'final-verification.json')==checkpoint['prior_manifest_sha256']
pm=json.loads((prior/'final-verification.json').read_text());expected=dict(pm['frozen_evidence_unchanged']);expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(expected)==20;frozen={}
for name,e in expected.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==e['manifest_sha256'],name
 m=json.loads(p.read_text());hashes={n:v['sha256'] for n,v in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 rb=base/'roundtrip-verification.json'
 if rb.exists():
  v=json.loads(rb.read_text());assert v['result']=='PASS' and v.get('manifest_sha256',v.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 observed=inventory(base);assert observed==checkpoint['protected'][name],name;protected[name]=len(observed)
assert protected==dict(production=56,installed=5)
accept=json.loads((s/'render-v2/result.json').read_text());assert accept['result']=='PASS' and accept['builds_identical'] and accept['cold_runs']==4 and accept['compiled_assertion_mutants']==1 and accept['status_pixel_oracle'] and not accept['live_runtime_changes']
source=json.loads((s/'render-v2/source-hashes.json').read_text())
for n,h in source.items():
 assert sha(s/'render-v2/source-inputs'/n)==h,n
 if n!='ui/DEAD_MATERIAL.md':assert sha(r/'system/virt-armv7'/n)==h,n
 if n not in ['ramfb.c','ui/layout.h']:assert sha(s/'render-v2/work'/n)==h,n
for name,record in [('ramfb.c','fixture.diff'),('ui/layout.h','layout-tag.diff')]:
 before=(s/'render-v2/source-inputs'/name).read_text();after=(s/'render-v2/work'/name).read_text();assert before!=after
 assert (s/'render-v2'/record).read_text()==''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='live/'+name,tofile='test-only/'+name))
for n in ['rules.h','bot.h','games.h']:
 p='system/virt-armv7/ui/'+n;assert sha(r/p)==baseline[p] and sha(s/'render-v2/work/ui'/n)==baseline[p]
commands=json.loads((s/'render-v2/commands.json').read_text());assert len(commands)==5 and [c['returncode'] for c in commands[:4]]==[0]*4 and commands[4]['returncode']!=0
for mode in ['none','disk']:
 a=json.loads((s/f'render-v2/{mode}1/result.json').read_text());b=json.loads((s/f'render-v2/{mode}2/result.json').read_text());assert a['result']==b['result']=='PASS' and a['frames']==b['frames']
 for v in [a,b]:assert v['terminal_blocked'] and v['home_retained'] and v['undo_restored'] and v['close_reopened_menu'] and v['disk_unchanged'] and not v['stubs']
 if mode=='disk':assert (s/'render-v2/disk1/state.raw').read_bytes()==(s/'render-v2/disk2/state.raw').read_bytes()
assert 'status pixel mismatch' in (s/'render-v2/text-mutant.stderr').read_text()
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for ident in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident,status in [('35','NOT_STARTED'),('37','NOT_STARTED'),('40','IN_PROGRESS')]:assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in changed if n.endswith('.md')]+[s/n for n in ['README.md','PLAN.md','AUDIT.md','HANDOFF.md']]:
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any(k in l for k in ['qemu-system-arm','meilis-os-builder','/MEILIS-preview','dead-material-render-2026-12-09/render.py','dead-material-render-2026-12-09/worker.py'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — U-40 real ramfb material-draw rendering follow-up

- Evidence-only, no live runtime edits. Fresh exact ARM tree has a recorded screen_init fixture injection and a copied-layout MEILUI01 tag declaration required for screen-volume builds: synthetic legal K+B/K, white turn/two local players/light theme/chess installed-visible. Adjudication not injected: actual virtio pointer/controller e1-d1 invokes unchanged rules. Actual ramfb/text/font/coverage/mix/board/kernel/QEMU, no platform/drawing stubs.
- Two identical clean fixture builds, four cold QMP runs (twice no disk/twice private MEILUI01 disk), exact full status-band bytes equal separately implemented Python atlas/blend oracle sharing the shipped font data. Wrong stalemate/win strings differ. Full snapshots, terminal pointer-blocking/Home-reopen retention/Undo active-state restoration/redraw/Close-menu PASS; repeated full frames equal per disk mode. Private5632-byte disk final bytes unchanged (not a transient-write trace). Separate compiled text-only mutant reaches actual draw then fails pixel oracle; failure retained and expected, no live mutant/source overwrite. render-v1 build failed before QEMU due missing volume_tag in raw layout; retained separately; render-v2 adds only test-copy tag declaration.
- Qualifies this light 480x800 QEMU fixture, not unadapted production setup, full-game replay, arbitrary themes/styles/scales, physical/AppKit/package/device, full tournament/dead solver/persistence or process/security isolation. Previous 32/32/scratch persistence/reproducibility/57-file Builder regression belongs to prior unchanged-runtime stage and was not rerun. No independent review: invalid session lookups created no child; not review evidence.
- 311 predecessor paths checked, only contract/status/docs and append-only logs change; 20 frozen stages/production56/installed5 raw byte inventories/canonical ELF preserved. No DB open/network/install/toolchain/device/RF/installed/shortcut/as-built replacement/publication/commit/push. U-40 IN_PROGRESS, U-12/U-13/U-14/U-18 BLOCKED, storage/authority/process/hardware gates/A-03/A-04/D-01..D-12/D-02 deferred/Mind-last retained. Full backlog remains incomplete.
- Evidence: evidence/dead-material-render-2026-12-09/README.md, AUDIT.md, HANDOFF.md, fixture.diff and full PPM captures; runtime contract system/virt-armv7/ui/DEAD_MATERIAL.md. Frozen one-shot runners must not be rerun or restored over later work.
'''
receipts={}
for n in sorted(logs):
 p=r/n;old=p.read_bytes()
 with p.open('ab') as f:f.write(entry.encode())
 assert p.read_bytes()==old+entry.encode();receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(s/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n');assert {n for n in baseline if sha(r/n)!=baseline[n]}==changed
excluded={'before','work','mutant-work','__pycache__'};files=[]
for base,dirs,names in os.walk(s):
 dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='evidence-only real ramfb rendering of injected synthetic setup, not full runtime/package/device acceptance',changed_baseline_files=sorted(changed),new_source_files=[],source_hashes={n:sha(r/n) for n in sorted(baseline)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},frozen_evidence_unchanged=frozen,protected_inventory_files=protected,cold_runs=4,builds_identical=True,compiled_pixel_mutants=1,live_runtime_changed=False,independent_review=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items():assert sha(r/n)==h,n
for n,h in result['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(baseline),evidence_files=len(result['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
