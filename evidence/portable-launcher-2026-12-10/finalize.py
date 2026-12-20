"""One-shot launcher test-only closeout; verify before late append-only logs."""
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
c=load(s/'checkpoint.json');b=c['source_hashes'];assert len(b)==335
logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','UNFINISHED_TASKS.md'};changed=logs|docs;test='OS-BUILDER/tests/test_portable_launcher.py';contract='OS-BUILDER/docs/PORTABLE_LAUNCHER_TESTS.md';new={test,contract};template='OS-BUILDER/src-tauri/src/builders/start_os.py'
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==docs
assert not new&set(b) and all((r/n).is_file() for n in new)
host=load(s/'host-v1/result.json');assert host['result']=='PASS' and host['launcher_tests']==27 and host['launcher_repeats']==3 and host['selected_prior_regression_tests']==93 and host['real_child_fake_qemu_cases_per_run']==4 and not host['runtime_modified'] and not host['real_qemu'] and len(host['runs'])==8
for v in host['runs']:
 assert v['returncode']==0;text=(s/'host-v1'/(v['label']+'.stderr')).read_text();assert f"Ran {v['tests']} tests" in text and text.endswith('\nOK\n') and 'FAIL:' not in text and 'ERROR:' not in text
hashes=load(s/'host-v1/source-hashes.json');assert set(hashes)==set(b)|{test}
for n,h in hashes.items():
 for d in ['source-inputs','work']:assert sha(s/'host-v1'/d/n)==h,(d,n)
 assert h==(sha(r/n) if n==test else b[n]),n
mut=load(s/'mutations-v1/result.json');assert mut['result']=='PASS' and mut['unique_compiled_mutants']==mut['assertion_detected']==10 and len(mut['records'])==10 and len({v['sha256'] for v in mut['records']})==10
for v in mut['records']:
 d=s/'mutations-v1'/v['label'];assert sha(d/'work'/template)==v['sha256'] and v['syntax_compiled'] and v['returncode']==1 and v['failure_ids'];ast.parse((d/'work'/template).read_text());text=(d/'stderr').read_text();assert 'Ran 27 tests' in text and 'FAIL:' in text and 'ERROR:' not in text
 for n,h in hashes.items():
  if n!=template:assert sha(d/'work'/n)==h,(v['label'],n)
 assert not list((d/'temp').iterdir())
assert not list((s/'host-v1/temp').iterdir())
assert len(re.findall(r'^    def test_', (r/test).read_text(),re.M))==27
embedded=re.findall(r'"([^"\n]+)"',(r/'OS-BUILDER/src-tauri/build.rs').read_text().split('let files = [',1)[1].split('];',1)[0]);assert len(embedded)==57
for n in embedded:assert sha(r/'system/virt-armv7'/n)==b['system/virt-armv7/'+n]
prior=r/c['predecessor'];assert sha(prior)==c['predecessor_sha256'];pm=load(prior);stages=dict(pm['frozen_evidence_unchanged']);stages[prior.parent.name]=dict(manifest_sha256=sha(prior));assert len(stages)==35;frozen={}
for name,v in stages.items():
 d=r/'evidence'/name;p=d/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);eh={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in eh.items():assert sha(d/n)==h,(name,n)
 if (d/'roundtrip-verification.json').exists():
  rb=load(d/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(eh))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5) and sha(r/'system/virt-armv7/build/meilis.elf')==c['canonical_sha256']
statuses=lambda text:re.findall(r'^\| U-(\d\d) \| ([^|]+) \| ([^|]+) \|',text,re.M)
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert statuses(backlog)==statuses((s/'before/UNFINISHED_TASKS.md').read_text()) and [v[0] for v in statuses(backlog)]==[f'{i:02d}' for i in range(1,47)]
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in docs|{contract}]+list(s.glob('*.md')):
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in list(s.glob('*.py'))+[r/test]:ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('portable-launcher-2026-12-10/'+name+'.py' in l for name in ['host','mutations'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-10 — portable launcher host contract, test-only

- No new runtime defect established and no launcher/helper/guest/runtime/embedded-list changes. Added27 opt-in tests of exact generated start.py from real fixture ZIPs: digest-before-disk, static file/link/size/tag guards, existing payload+metadata, private Cyrillic/spaced cwd, QEMU list argv/display/exit/exception/ignored arbitrary CLI arguments.
- Copied-source27 tests×3 PASS, selected93 prior archive/ELF/inventory tests PASS,10 distinct syntax-compiled assertion-detected template mutants PASS. Four cases per run execute real private Python child with private fake QEMU; no actual QEMU/GUI/Rust/guest/physical/platform/package/review qualification. --check remains a headless QEMU launch, not validate-only.
- Static guards do not provide hostile-FS/TOCTOU/locking; executable trust/version/fallback, disk partial creation/cleanup/short writes/durability, ELF symlinks/special paths remain unqualified. Invalid helper session call failed before spawn, no independent review credited. No failed test campaign replayed.
-337 indexed paths/35 frozen predecessors/production56/installed5/canonical/all46 statuses/gates/Mind-last preserved. No protected SQLite opens, installation/package/shortcut/as-built replacement, network/device/RF/purchase/publication/commit/push. evidence/portable-launcher-2026-12-10/{README,PLAN,ATTEMPTS,HANDOFF}.md plus manifest/separate byte readback. U-36/U-42 stay IN_PROGRESS; not MEILIS completion or exhaustion of safe work.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='portable launcher test-only host contract',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,launcher_tests=27,launcher_repeats=3,selected_prior_regression_tests=93,real_child_fake_qemu_cases_per_run=4,compiled_assertion_mutants=10,runtime_modified=False,real_qemu=False,independent_review=False,embedded_files_unchanged=57,canonical_preserved=True,local_doc_links=links,backlog_ids=46,backlog_statuses_unchanged=True,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected),indent=2))
