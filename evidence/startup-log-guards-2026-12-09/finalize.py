"""One-shot new-stage preservation and append-only log finalizer; never rerun."""
import ast,hashlib,json,os,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
stage=Path(__file__).resolve().parent;root=stage.parents[1];output=stage/'final-verification.json'
assert not output.exists() and not (stage/'append-receipts.json').exists()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def inventory(base):
    assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
baseline=json.loads((stage/'baseline.json').read_text());assert len(baseline)==307
runtime={'OS-BUILDER/src-tauri/src/builders/virtual_machine.rs'};logs={'WORKLOG.md','DAILY_PROGRESS.md'}
changed=runtime|logs|{'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','OS-BUILDER/DEVELOPMENT.md'}
added={'OS-BUILDER/src-tauri/src/builders/startup_tests.rs','OS-BUILDER/docs/STARTUP_LOGS.md'}
assert changed<=baseline.keys() and not added.intersection(baseline)
for n,h in baseline.items():
    assert sha(stage/'before'/n)==h,n
    if n not in changed:assert sha(root/n)==h,n
assert {n for n in baseline if sha(root/n)!=baseline[n]}==changed-logs
for n in logs:assert (root/n).read_bytes()==(stage/'before'/n).read_bytes()
assert sha(stage/'startup_tests.rs')==sha(root/'OS-BUILDER/src-tauri/src/builders/startup_tests.rs')
prior=root/'evidence/resume-receipt-guards-2026-12-09';assert sha(prior/'final-verification.json')==json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']
pm=json.loads((prior/'final-verification.json').read_text());expected=dict(pm['frozen_evidence_unchanged']);expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'));assert len(expected)==18
frozen={}
for name,e in expected.items():
    base=root/'evidence'/name;manifest=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json')
    assert sha(manifest)==e['manifest_sha256'],name
    m=json.loads(manifest.read_text());hashes={n:v['sha256'] for n,v in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
    for n,h in hashes.items():assert sha(base/n)==h,(name,n)
    readback=base/'roundtrip-verification.json'
    if readback.exists():
        r=json.loads(readback.read_text());assert r['result']=='PASS' and r.get('manifest_sha256',r.get('final_manifest_sha256'))==sha(manifest)
    frozen[name]=dict(manifest_sha256=sha(manifest),evidence_files=len(hashes))
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
    observed=inventory(base);assert observed==json.loads((stage/(name+'-observed.json')).read_text()),name;protected[name]=len(observed)
run=stage/'host-final-v1';accept=json.loads((run/'acceptance.json').read_text())
assert accept['result']=='PASS' and accept['full_runs']==3 and accept['tests_passed_per_full_run']==68 and accept['new_startup_tests']==10 and accept['production_lib_check']
assert len(accept['compiled_assertion_mutants'])==12 and all(v['compiled'] and v['assertion_failure'] for v in accept['compiled_assertion_mutants'].values())
assert '3 passed; 6 failed;' in (stage/'host-baseline-v1/stdout').read_text()
for n in ['stdout','repeat.stdout','restored.stdout']:assert '68 passed; 0 failed; 1 ignored' in (run/n).read_text()
source=json.loads((run/'source-hashes.json').read_text());assert len(source)==381
for n,h in source.items():
    assert sha(run/'source-inputs'/n)==h,n
    assert sha(run/'work'/n)==h,n
    if n not in changed-runtime:assert sha(root/n)==h,n
observation=json.loads((stage/'prior-log-observation.json').read_text());assert observation['result']=='PASS' and observation['observed_logs']==457 and observation['largest_bytes']==143061
for n,e in observation['logs'].items():assert sha(root/n)==e['sha256'] and (root/n).stat().st_size==e['bytes'],n
assert sha(root/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(root/'UNFINISHED_TASKS.md').read_text();assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for ident in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident,status in [('08','IN_PROGRESS'),('34','IN_PROGRESS'),('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED')]:assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in stage.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
links=0
for doc in [root/n for n in changed|added if n.endswith('.md')]+[stage/n for n in ['README.md','HANDOFF.md','PLAN.md','AUDIT.md']]:
    for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        href=href.split('#',1)[0]
        if not href or '://' in href or href.startswith('mailto:'):continue
        target=doc.parent/unquote(href);assert target.exists() or target in [output,stage/'roundtrip-verification.json'],(str(doc),href);links+=1
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True)
matches=[s for s in ps.splitlines() if any(k in s for k in ['meilis-os-builder','qemu-system-arm','/MEILIS-preview','cargo test','accept_host.py','run_host.py'])];assert not matches,matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — Startup log guards, bounded U-36

- Existing start used three unbounded whole-file reads despite 25s deadline and output-only diagnostic bound. Private reader now accepts <=2000000 bytes/observes <=2000001, checks static/descriptor regularity; missing empty, other I/O/type/size errors use existing owned-child kill/wait cleanup. Boot/prompt/portrait-frame/strict UTF8/lossy 4000-char diagnostic/100ms cadence retained. Writer/screen art/manifest/receipt/SQLite/guest unchanged.
- Baseline copied actual crate extracted original file expressions and equivalent generic reader shim: 3 passed/6 compiled assertion failures. FIFO skipped to avoid known original blocking open. Final actual crate 68 passed/1 ignored x3, 10 new tests, 12/12 compiled assertion mutants, restored source and locked/offline production-lib check PASS. 381 captured inputs unchanged. Final static FIFO test executed; bypass mutant skips it. real_projects ignored. Structural source cleanup test, no actual start/SourceDirectory/workflow/GUI/QEMU or new runtime process proof.
- 457 historical evidence logs observed, largest 143061 bytes; not all-future compatibility. Read limits do not establish hostile-FS race/FIFO-substitution/hard-link/concurrent-edit defense, blocking-read deadline, log disk quota, streaming supervisor, storage/trust/package/device qualification. Existing cleanup OS errors still ignored. No independent review: attempted child-session lookups failed/no child ran. No rustfmt available/no component install.
- 307 baseline paths plus test/contract additions checked, 18 prior frozen stages/raw protected inventories preserved. Production/frozen SQLite never opened. Canonical ELF/installed Builder/shortcut/as-built Preview/production projects/disks untouched. No dependency/toolchain/network/download/install/publication/commit/push/device/RF action; local/uncommitted.
- Adjacent phone.rs already validates read/save/build snapshots and transactionally rechecks import, incoming log already bounded; no arbitrary 64KiB art cap or absent-guard claim. Full U-01..U-46 incomplete, U-36 IN_PROGRESS/U-12/U-13/U-14/U-18 BLOCKED, A-03/A-04/D-01..D-12 intact/D-02 deferred/Mind last. Further runtime work needs a separately reproduced reversible defect; frozen scripts/snapshots must not be rerun/restored over new work.
- Evidence: evidence/startup-log-guards-2026-12-09/README.md, AUDIT.md, HANDOFF.md; contract OS-BUILDER/docs/STARTUP_LOGS.md.
'''
receipts={}
for n in sorted(logs):
    p=root/n;old=p.read_bytes()
    with p.open('ab') as f:f.write(entry.encode())
    assert p.read_bytes()==old+entry.encode();receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(stage/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
assert {n for n in baseline if sha(root/n)!=baseline[n]}==changed
excluded={'before','work','cargo-target','temp','__pycache__'};files=[]
for base,dirs,names in os.walk(stage):
    dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink());files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='bounded U-36 startup log helper/integration guards, not startup process/package/device acceptance',changed_baseline_files=sorted(changed),new_source_files=sorted(added),source_hashes={n:sha(root/n) for n in sorted(set(baseline)|added)},evidence_hashes={str(p.relative_to(stage)):sha(p) for p in sorted(files)},frozen_evidence_unchanged=frozen,protected_inventory_files=protected,tested_source_files=len(source),acceptance_run='host-final-v1',assertion_mutants=12,independent_review=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=sorted(excluded),not_verified=['actual start/SourceDirectory/workflow/QEMU/GUI','runtime child cleanup; OS kill/wait errors','hostile-FS races/hard-links/FIFO substitution/concurrent edits','log disk quota/blocking-read deadline/all Builder I/O','package/physical/device/independent review/full backlog completion'])
with output.open('x') as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items():assert sha(root/n)==h,n
for n,h in result['evidence_hashes'].items():assert sha(stage/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(output),source_files=len(result['source_hashes']),evidence_files=len(result['evidence_hashes']),frozen_stages=len(frozen),local_doc_links=links,protected=protected),indent=2))
