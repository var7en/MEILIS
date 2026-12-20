"""Freeze reproduced calendar guard fix, with raw protected inventories only."""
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
c=load(s/'checkpoint.json');b=c['source_hashes'];assert len(b)==332
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','UNFINISHED_TASKS.md'}
helper='system/virt-armv7/ui/tools.h';test='system/virt-armv7/ui/test_calendar_host.py';new={test,'system/virt-armv7/ui/CALENDAR_NAVIGATION.md'};changed=logs|docs|{helper}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==changed-logs
old='if(x>370&&first.y<2105)shown_month+=count;';now='if(x>370&&(first.y<2105||(first.y==2105&&first.m<12)))shown_month+=count;'
assert (s/'before'/helper).read_text().count(old)==1
assert (r/helper).read_text()==(s/'before'/helper).read_text().replace(old,now)
assert new.isdisjoint(b) and sha(r/test)==sha(s/'test_calendar_host.py')
base=load(s/'baseline-v2/result.json');assert base['result']=='REPRODUCED' and base['assertion_failures']==11
for v in base['records']:
 assert v['returncode']==-6 and v['assertion']=='shown_month==before+days(2105,month)'
 err=(s/'baseline-v2'/f"month-{v['month']}.stderr").read_text();assert 'Assertion failed:' in err and 'AddressSanitizer' not in err and 'runtime error:' not in err
assert "undeclared identifier 'BACKGROUND'" in (s/'baseline-v1/compile.stderr').read_text() and not (s/'baseline-v1/result.json').exists()
assert not (s/'host-v1/result.json').exists()
for label in ['host-v2','host-v3','host-v4']:
 d=s/label;host=load(d/'result.json');assert host['result']=='PASS' and host['reference_days']==49673 and host['months_each_direction']==1632 and host['source_snapshot_unchanged']
 assert host['output']==(d/'stdout').read_text() and '155598 grouped checks' in host['output'] and not (d/'stderr').read_bytes() and not (d/'compile.stderr').read_bytes()
 for n,h in host['source_hashes'].items():assert sha(d/n)==h
 assert sha(d/'tools.h')==sha(r/helper)
assert (s/'host-v2/actual-calendar.c').read_bytes()==(s/'host-v3/actual-calendar.c').read_bytes()==(s/'host-v4/actual-calendar.c').read_bytes()
mut=load(s/'mutations-v1/result.json');assert mut['result']=='PASS' and mut['unique_compiled_mutants']==mut['assertion_detected']==10 and len({v['sha256'] for v in mut['records']})==10
for v in mut['records']:
 d=s/'mutations-v1'/v['label'];assert sha(d/'tools.h')==v['sha256'] and v['compiled'] and v['assertion_detected'] and v['returncode']==-6
 err=(d/'stderr').read_text();assert 'Assertion failed:' in err and 'AddressSanitizer' not in err and 'runtime error:' not in err
 assert not (d/'run/compile.stderr').read_bytes()
reg=load(s/'regression-v1/result.json');assert reg['result']=='PASS' and reg['regression_checks']==32 and reg['persistence'] and reg['reproducibility'] and reg['embedded_files']==57 and reg['source_snapshot_unchanged'] and reg['fresh_elfs_identical']
for n,h in load(s/'regression-v1/source-hashes.json').items():assert sha(s/'regression-v1/source-inputs'/n)==sha(s/'regression-v1/work'/n)==sha(r/n)==h,n
for n,h in reg['elf_sha256'].items():assert sha(s/'regression-v1'/n/'meilis.elf')==h
assert len(set(reg['elf_sha256'].values()))==1
prior=r/c['predecessor'];assert sha(prior)==c['predecessor_sha256'];pm=load(prior);stages=dict(pm['frozen_evidence_unchanged']);stages[prior.parent.name]=dict(manifest_sha256=sha(prior));assert len(stages)==33;frozen={}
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
for p in list(s.glob('*.py'))+[r/test]:ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('calendar-navigation-2026-12-10/'+name+'.py' in l for name in ['baseline','mutations','regression']) or ('test_calendar_host.py' in l and 'calendar-navigation-2026-12-10/host-' in l)];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-10 — calendar final-year month navigation

- Eleven exact-controller baseline assertions reproduced the calendar stopping at January2105. One tools.h forward guard now permits January..November advances within2105, saturating at December2105; previous/date/time/alarm/store/save/layout contracts unchanged. Opt-in test_calendar_host.py and CALENDAR_NAVIGATION contract added.
-155598 grouped checks×3 strict ASan/UBSan (leak detection disabled),49673 independent Python datetime reference days/1632 months each direction/10 unique compiled assertion-detected behavioral mutants PASS. Host drawing/focus/organizer/alarm stubs, not new framebuffer/physical/AppKit/package/review acceptance. Initial baseline compile missing BACKGROUND stub and evidence-location host invocation missing --source retained, not credited; expected-past harness correction preceded accepted runs.
- Fresh copied actual OS32/32/private scratch persistence/reproducibility/unchanged Builder57 closure+compile+ELF+console boot PASS; two fresh ELFs equal, canonical separately unchanged. No new persistence/delivery/scheduler/timezone/security/runtime architecture claim or exhaustion of possible local work.
-334 indexed source/doc paths/33 frozen predecessor stages/production56/installed5/canonical/all46 statuses/gates/Mind-last preserved. No protected SQLite opens, installed/as-built/shortcut replacement, install/network/device/RF/purchase/publication/commit/push. evidence/calendar-navigation-2026-12-10/{README,HANDOFF,ATTEMPTS}.md, final/separate-process readback; no frozen runners replayed. Continue substantive safe local work, U-09/U-42 remain IN_PROGRESS, not completion of MEILIS.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='calendar final-year month navigation guard',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,baseline_assertion_failures=11,host_grouped_checks=155598,reference_days=49673,months_each_direction=1632,host_repeats=3,compiled_assertion_mutants=10,guest_regression=32,private_persistence=True,reproducibility=True,embedded_files=57,fresh_elf_sha256=reg['elf_sha256'],independent_review=False,guest_source_changed=True,canonical_preserved=True,local_doc_links=links,backlog_ids=46,backlog_statuses_unchanged=True,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
