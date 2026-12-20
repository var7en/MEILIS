"""One-shot ZIP count closeout: verify first, append logs late, freeze bytes."""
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
c=load(s/'checkpoint.json');b=c['source_hashes'];assert len(b)==334
helper='OS-BUILDER/src-tauri/src/builders/phone_project.py';test='OS-BUILDER/tests/test_portable_write_count.py';contract='OS-BUILDER/docs/PORTABLE_ARCHIVE_CLEANUP.md';new={test};logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','UNFINISHED_TASKS.md',contract};changed=logs|docs|{helper}
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==changed-logs
block='''class _ZipStagingWriter:
    def __init__(self, file):
        self.file=file

    def __getattr__(self, name):
        return getattr(self.file,name)

    def write(self, data):
        count=self.file.write(data)
        if count!=len(data):raise OSError("Incomplete ZIP staging write")
        return count


def portable(root,elf,digest,tag):'''
old=(s/'before'/helper).read_text();assert old.count('def portable(root,elf,digest,tag):')==1 and old.count('zipfile.ZipFile(f,')==1
assert (r/helper).read_text()==old.replace('def portable(root,elf,digest,tag):',block).replace('zipfile.ZipFile(f,','zipfile.ZipFile(_ZipStagingWriter(f),')
assert (r/contract).read_bytes().startswith((s/'before'/contract).read_bytes())
assert test not in b and sha(r/test)==sha(s/'test_portable_write_count.py')
base=load(s/'baseline-v1/result.json');assert base['result']=='REPRODUCED' and base['baseline_assertions']==9 and len(set(base['failed_test_ids']))==9 and base['new_tests']==13
text=(s/'baseline-v1/write-count-1.stderr').read_text();assert 'FAILED (failures=9)' in text and 'ERROR:' not in text
assert set(re.findall(r'^FAIL: (test_\w+) ',text,re.M))==set(base['failed_test_ids'])
obs=load(s/'baseline-observation-v2/result.json');assert obs['result']=='REPRODUCED' and obs['published_despite_invalid_count']==9 and obs['invalid_archives']==7 and len(obs['records'])==9
for v in obs['records']:assert v['published'] and sha(s/'baseline-observation-v2'/(v['case']+'.zip'))==v['sha256']
assert not (s/'baseline-observation-v1/result.json').exists() and "AssertionError: ('rewrite-short', None, None)" in (s/'baseline-observation-v1/stderr').read_text()
host=load(s/'host-v1/result.json');assert host['result']=='PASS' and host['unit_tests_per_run']==133 and host['repeats']==3 and host['new_tests']==13
for v in host['runs']:
 assert v['returncode']==0;text=(s/'host-v1'/(v['label']+'.stderr')).read_text();assert f"Ran {v['tests']} tests" in text and text.endswith('\nOK\n')
assert len(host['runs'])==12
for label in ['baseline-v1','host-v1','builder-v1']:
 d=s/label
 for n,h in load(d/'source-hashes.json').items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==h,(label,n)
assert sha(s/'host-v1/work'/helper)==sha(r/helper) and sha(s/'host-v1/work'/test)==sha(r/test)
mut=load(s/'mutations-v1/result.json');assert mut['result']=='PASS' and mut['unique_compiled_mutants']==mut['assertion_detected']==8 and len({v['sha256'] for v in mut['records']})==8
for v in mut['records']:
 d=s/'mutations-v1'/v['label'];assert sha(d/'work'/helper)==v['sha256'] and v['syntax_compiled'] and v['assertion_detected'] and v['returncode']==1
 text=(d/'stderr').read_text();assert 'FAIL:' in text and 'ERROR:' not in text and 'Ran 13 tests' in text
builder=load(s/'builder-v1/result.json');assert builder['result']=='PASS' and builder['tests_passed']==98 and builder['tests_ignored']==1 and builder['non_test_lib'] and builder['actual_crate'] and not builder['actual_start_exercised']
sweep=load(s/'sweep-v1/result.json');assert sweep['result']=='PASS' and sweep['nonempty_writes_rejected']==31 and len({v['write_index'] for v in sweep['records']})==31 and sweep['baseline_archive_bytes_identical'] and sweep['empty_and_memoryview_writes'] and sweep['seek_tell_flush_closed_delegation']
assert (s/'sweep-v1/fixed.zip').read_bytes()==(s/'sweep-v1/baseline.zip').read_bytes() and sha(s/'sweep-v1/fixed.zip')==sweep['archive_sha256']
assert load(s/'stdlib-audit-v1/result.json')['result']=='OBSERVED'
embedded=re.findall(r'"([^"\n]+)"',(r/'OS-BUILDER/src-tauri/build.rs').read_text().split('let files = [',1)[1].split('];',1)[0]);assert len(embedded)==57
for n in embedded:assert sha(r/'system/virt-armv7'/n)==b['system/virt-armv7/'+n]
prior=r/c['predecessor'];assert sha(prior)==c['predecessor_sha256'];pm=load(prior);stages=dict(pm['frozen_evidence_unchanged']);stages[prior.parent.name]=dict(manifest_sha256=sha(prior));assert len(stages)==34;frozen={}
for name,v in stages.items():
 d=r/'evidence'/name;p=d/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(d/n)==h,(name,n)
 if (d/'roundtrip-verification.json').exists():
  rb=load(d/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5) and sha(r/'system/virt-armv7/build/meilis.elf')==c['canonical_sha256']
statuses=lambda text:re.findall(r'^\| U-(\d\d) \| ([^|]+) \| ([^|]+) \|',text,re.M)
backlog=(r/'UNFINISHED_TASKS.md').read_text();assert statuses(backlog)==statuses((s/'before/UNFINISHED_TASKS.md').read_text()) and len(statuses(backlog))==46
assert [v[0] for v in statuses(backlog)]==[f'{i:02d}' for i in range(1,47)] and 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in docs]+list(s.glob('*.md')):
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in list(s.glob('*.py'))+[r/test,r/helper]:ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('portable-write-count-2026-12-10/'+name+'.py' in l for name in ['host','builder','mutations','sweep','observe_baseline','stdlib_audit'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-10 — portable ZIP staging write counts

- Nine real-ZIP baseline assertions reproduced publication despite invalid underlying write counts. Separate exact baseline observation found7 invalid archives among9 cases; rewritten-header short count and full-byte overreport remained readable by accident. Private _ZipStagingWriter now delegates file attributes/positioning but rejects count!=len(data) with OSError before replace; pending cleanup remains unchanged.
-13 new opt-in tests;133 Python tests per run×3,31 nonempty real-write fault sweep/empty+memoryview+delegation,8 distinct syntax-compiled assertion-detected source mutants, fresh copied actual Rust crate98 passed1 ignored and locked/offline non-test lib PASS. Controlled successful baseline/fixed archive bytes identical. Guest57 unchanged, no new QEMU/GUI/physical/package/review acceptance.
- Failed observation-v1 assumed8 invalid archives; partial runner/ZIPs/error retained. Fresh v2 records actual7, not a runtime correction. Two invalid review-session calls spawned none, no independent review credited. Dishonest full-count, source TOCTOU, repeated error precedence, allocation context entry, unlink refusal, crash/fsync/durability/hostile-FS/multi-artifact rollback remain unqualified.
-335 indexed paths/34 frozen predecessors/production56/installed5/canonical/all46 statuses/gates/Mind-last preserved. No protected SQLite opens, package/shortcut/as-built replacement, installation/network/device/RF/purchase/publication/commit/push. evidence/portable-write-count-2026-12-10/{README,PLAN,ATTEMPTS,HANDOFF}.md and final/separate-process byte verification. U-36/U-42 stay IN_PROGRESS; not completion of MEILIS or exhaustion of safe local work.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='portable ZIP underlying staging write-count validation',source_hashes={n:sha(r/n) for n in sorted(set(b)|new)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=sorted(new),frozen_evidence_unchanged=frozen,protected_inventory_files=protected,baseline_assertion_failures=9,published_invalid_count_cases=9,invalid_baseline_archives=7,new_tests=13,python_tests_per_run=133,host_repeats=3,nonempty_write_faults=31,compiled_assertion_mutants=8,actual_crate_tests=98,actual_crate_ignored=1,offline_lib=True,baseline_successful_bytes_identical=True,embedded_files_unchanged=57,guest_source_changed=False,independent_review=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,backlog_statuses_unchanged=True,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
