"""Consolidated test-only closeout; verify snapshots and append logs only after PASS."""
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
b=load(s/'baseline.json');c=load(s/'checkpoint.json');assert len(b)==327;logs={'WORKLOG.md','DAILY_PROGRESS.md'};docs={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/DEVELOPMENT.md'};changed=logs|docs
for n,h in b.items():
 assert sha(s/'before'/n)==h,n
 if n not in changed:assert sha(r/n)==h,n
assert {n for n,h in b.items() if sha(r/n)!=h}==docs
prior=r/'evidence/project-elf-staging-cleanup-2026-12-09';assert sha(prior/'final-verification.json')==c['prior_manifest_sha256'];pm=load(prior/'final-verification.json');stages=dict(pm['frozen_evidence_unchanged']);stages[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(stages)==29;frozen={}
for name,v in stages.items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'];m=load(p);hashes={n:x['sha256'] for n,x in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 if (base/'roundtrip-verification.json').exists():
  rb=load(base/'roundtrip-verification.json');assert rb['result']=='PASS' and rb.get('manifest_sha256',rb.get('final_manifest_sha256'))==sha(p)
 frozen[name]=dict(manifest_sha256=sha(p),evidence_files=len(hashes))
protected={}
for name,p in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inv(p);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5);assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
for label in ['host-v1','guest-v1']:
 d=s/label;res=load(d/'result.json');assert res['result']=='PASS' and res['source_snapshot_unchanged']
 for n,h in load(d/'source-hashes.json').items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==h,(label,n)
 assert all(v['returncode']==0 for v in res['runs'])
 if label=='host-v1':
  assert load(d/'source-hashes.json')==b and res['unit_tests_per_run']==111 and res['repeats']==3 and res['native_synthetic_mappings']==67 and not res['physical_tested'];assert len(res['runs'])==13
  for v in res['runs'][:-1]:
   text=(d/(v['label']+'.stderr')).read_text();assert f"Ran {v['tests']} tests" in text and text.endswith('\nOK\n')
  native=load(d/'native/result.json');assert native['result']=='PASS' and native['mappings']==67 and not native['guest_test'];assert not list((d/'temp').iterdir())
 else:
  assert res['regression_checks']==32 and res['persistence'] and res['reproducibility'] and res['embedded_files']==57 and res['fresh_elfs_identical'];assert len(set(res['elf_sha256'].values()))==1
  for n,h in res['elf_sha256'].items():assert sha(d/n/'meilis.elf')==h
  assert 'RESULT: 32/32 QEMU checks plus persistence;' in (d/'regression.stdout').read_text() and 'PASS reproducible program, initial image and ELF' in (d/'regression.stdout').read_text()
  assert 'PASS complete local include closure for 57 Builder inputs' in (d/'embedded.stdout').read_text() and 'RESULT: isolated Builder bundled-source compile/ELF/boot PASS; no publication' in (d/'embedded.stdout').read_text()
assert load(prior/'builder-v1/result.json')['tests_passed']==88 and load(prior/'builder-v1/result.json')['non_test_lib'];assert sha(prior/'builder-v1/source-inputs/OS-BUILDER/src-tauri/src/builders/phone_project.py')==b['OS-BUILDER/src-tauri/src/builders/phone_project.py']
backlog=(r/'UNFINISHED_TASKS.md').read_text();oldback=(s/'before/UNFINISHED_TASKS.md').read_text();statuses=lambda text:re.findall(r'^\| U-(\d\d) \| ([^|]+) \| ([^|]+) \|',text,re.M);assert statuses(backlog)==statuses(oldback) and len(statuses(backlog))==46
assert [v[0] for v in statuses(backlog)]==[f'{i:02d}' for i in range(1,47)];assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
links=0
for doc in [r/n for n in docs]+[s/n for n in ['README.md','PLAN.md','AUDIT.md','HANDOFF.md','REMAINING.md']]:
 for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
  href=href.split('#',1)[0]
  if not href or '://' in href or href.startswith('mailto:'):continue
  p=doc.parent/unquote(href);assert p.exists() or p in [out,s/'roundtrip-verification.json'],(str(doc),href);links+=1
for p in s.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True);matches=[l for l in ps.splitlines() if any('local-regression-closeout-2026-12-09/'+name+'.py' in l for name in ['guest','host'])];assert not matches,matches
(s/'process-readback.json').write_text(json.dumps(dict(result='PASS',matching_owned_runners=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — consolidated local regression after ZIP/ELF staging cleanup

- Test-only closeout:111 Python unittest cases×3 (inventory43/packers24/ELF inspect16/ZIP14+ELF staging14), strict native bridge synthetic67 mappings PASS. Fresh copied full OS32/32 QEMU plus private persistence/reproducibility and embedded57 compile/ELF/console boot PASS, two fresh outputs identical. No physical/AppKit/mouse/full package/GUI acceptance. Actual copied Builder88 passed1 ignored + offline non-test library is referenced from immediately preceding frozen project ELF stage on exact current helper, not rerun or counted as a new result.
- No runtime/helper/guest/index/schema/protocol change.327 source/doc paths/29 frozen predecessors/production56/installed5/canonical preserved; four status docs/two append-only logs updated only. All46 IDs/titles/statuses/gates/Mind-last unchanged. Known crash/hostile-FS/multi-artifact rollback/late SQLite/process descendants/kill-failure limits remain. Two assistant review session lookups did not start; no review credit and no further lookup retries, independent review unavailable.
- No installed/as-built/shortcut replacement, live/frozen SQLite opens, network/install/device/RF/publication/commit/push. Storage/authority/process/security/trust/hardware/physical qualification prerequisites remain; not completion of all46 tasks or claim that all possible local work is exhausted. evidence/local-regression-closeout-2026-12-09/{README,AUDIT,HANDOFF,REMAINING}.md, immutable manifest and separate-process readback. Frozen runners not replayed.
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
m=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='test-only consolidated local regression',source_hashes={n:sha(r/n) for n in sorted(b)},evidence_hashes={str(p.relative_to(s)):sha(p) for p in sorted(files)},changed_baseline_files=sorted(changed),new_source_files=[],frozen_evidence_unchanged=frozen,protected_inventory_files=protected,unit_tests_per_run=111,unit_repeats=3,native_synthetic_mappings=67,guest_qemu_checks=32,persistence=True,reproducibility=True,embedded_files=57,builder_crate_rerun=False,builder_predecessor_tests_passed=88,builder_predecessor_tests_ignored=1,independent_review=False,production_changed=False,source_helper_changed=False,guest_changed=False,canonical_preserved=True,local_doc_links=links,backlog_ids=46,backlog_statuses_unchanged=True,excluded_outputs=sorted(excluded))
with out.open('x') as f:f.write(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(out),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=len(frozen),protected=protected,local_doc_links=links),indent=2))
