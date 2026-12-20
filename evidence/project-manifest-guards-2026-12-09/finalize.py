"""One-shot U-36 preservation, append-only logs, and manifest. Never rerun."""
import ast,hashlib,json,os,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
stage=Path(__file__).resolve().parent;root=stage.parents[1];output=stage/'final-verification.json'
assert not output.exists() and not (stage/'append-receipts.json').exists()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def inventory(base):
    assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
baseline=json.loads((stage/'baseline.json').read_text());assert len(baseline)==303
runtime={'OS-BUILDER/src-tauri/src/project_manager/mod.rs'}
logs={'WORKLOG.md','DAILY_PROGRESS.md'}
changed=runtime|logs|{'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','OS-BUILDER/DEVELOPMENT.md'}
added={'OS-BUILDER/src-tauri/src/project_manager/manifest_tests.rs','OS-BUILDER/docs/PROJECT_MANIFESTS.md'}
assert changed<=baseline.keys() and not added.intersection(baseline)
for n,h in baseline.items():
    assert sha(stage/'before'/n)==h,n
    if n not in changed:assert sha(root/n)==h,n
assert {n for n in baseline if sha(root/n)!=baseline[n]}==changed-logs
for n in logs:assert (root/n).read_bytes()==(stage/'before'/n).read_bytes()
prior=root/'evidence/reduced-panel-effects-2026-12-09'
assert sha(prior/'final-verification.json')==json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']
pm=json.loads((prior/'final-verification.json').read_text())
expected=dict(pm['frozen_evidence_unchanged']);expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'))
assert len(expected)==16
frozen={}
for name,e in expected.items():
    base=root/'evidence'/name;manifest=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json')
    assert sha(manifest)==e['manifest_sha256'],name
    m=json.loads(manifest.read_text());hashes={n:v['sha256'] for n,v in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
    for n,h in hashes.items():assert sha(base/n)==h,(name,n)
    readback=base/'roundtrip-verification.json'
    if readback.exists():
        r=json.loads(readback.read_text());assert r['result']=='PASS'
        assert r.get('manifest_sha256',r.get('final_manifest_sha256'))==sha(manifest)
    frozen[name]=dict(manifest_sha256=sha(manifest),evidence_files=len(hashes))
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
    assert inventory(base)==json.loads((stage/(name+'-observed.json')).read_text()),name
    protected[name]=len(inventory(base))
run=stage/'host-final-v2';accept=json.loads((run/'acceptance.json').read_text())
assert accept['result']=='PASS' and accept['full_runs']==3 and accept['tests_passed_per_full_run']==43
assert accept['new_manifest_tests']==16 and accept['ignored_guest_workflows']==1 and accept['production_lib_check']
assert len(accept['compiled_assertion_mutants'])==12 and all(v['compiled'] and v['assertion_failure'] for v in accept['compiled_assertion_mutants'].values())
assert '6 failed;' in (stage/'host-baseline-v1/stdout').read_text()
assert '41 passed; 0 failed; 1 ignored' in (stage/'host-final-v1/stdout').read_text()
for n in ['stdout','repeat.stdout','restored.stdout']:assert '43 passed; 0 failed; 1 ignored' in (run/n).read_text()
source=json.loads((run/'source-hashes.json').read_text())
for n,h in source.items():
    assert sha(run/'source-inputs'/n)==h,n
    assert sha(run/'work'/n)==h,n
    if n not in changed-runtime:assert sha(root/n)==h,n
assert sha(root/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for ident in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident,status in [('08','IN_PROGRESS'),('34','IN_PROGRESS'),('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED')]:assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in stage.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
links=0
for doc in [root/n for n in changed|added if n.endswith('.md')]+[stage/n for n in ['README.md','HANDOFF.md','PLAN.md','AUDIT.md']]:
    for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        href=href.split('#',1)[0]
        if not href or '://' in href or href.startswith('mailto:'):continue
        target=doc.parent/unquote(href)
        assert target.exists() or target in [output,stage/'roundtrip-verification.json'],(str(doc),href)
        links+=1
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True)
matches=[s for s in ps.splitlines() if any(k in s for k in ['meilis-os-builder','qemu-system-arm','/MEILIS-preview','cargo test','accept_host.py','run_host.py'])]
assert not matches,matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — Managed project manifests, bounded U-36

- Existing Builder project.json loader now limits actual reading to 65537 bytes, accepts at most 65536 and schemaVersion=1 before managed open log/update writes/delete staging; open reuses parsed manifest. Manifest v1/SQLite v2/config.toml/unknown-field tolerance unchanged. Update/delete already parsed and ID-checked through safe_project_dir before this stage: defect was missing size/version guards, not absence of validation.
- Baseline actual copied crate: 6 compiled assertion failures/8 passed. Final expanded actual crate: 43 passed/1 ignored x3, 16 new tests, 12/12 compiled assertion mutants and production-lib locked/offline check PASS. Exact 65535/65536 accepted, 65537/1 MiB refused, unsupported/malformed/UTF-8/ID/static paths no-write checks, reader short-read/error/consumed-byte probes, writer maxima/Unicode/unknown-field compatibility. Ignored real_projects workflow NOT RUN in this stage; guest source/canonical ELF unchanged, no new QEMU result claimed.
- No independent review: nonexistent child-session lookup failed, not review. Formatter absent; no toolchain/dependency/component installation. Trusted quiescent filesystem guard only, not race-free descriptor ownership, hard-link/FIFO races, concurrent edits, atomic storage/crash durability, general backup/migration or every screen/build entry point. Unknown fields remain accepted but normal update still rewrites defined fields, not lossless extensions.
- 303 baseline paths plus test/contract additions checked, 16 prior frozen stages and protected raw inventories preserved. Installed Builder/shortcut/as-built Preview/canonical ELF/production SQLite/projects/disks untouched. No production/frozen SQLite open, app launch/network/download/install/publication/commit/push/ADB/RF/hardware.
- U-36 IN_PROGRESS; U-12/U-13/U-14/U-18 BLOCKED, A-03/A-04/D-01..D-12 intact, D-02 deferred, optional Mind last/NOT_STARTED. Full backlog not complete. Next justified safe work: source-only audit existing screen/snapshot/ownership boundaries with synthetic fixtures, no format expansion or runtime change without a reproduced defect.
- Evidence: evidence/project-manifest-guards-2026-12-09/README.md, AUDIT.md, HANDOFF.md; contract OS-BUILDER/docs/PROJECT_MANIFESTS.md. Frozen one-shot scripts must not be rerun or snapshots restored over newer work.
'''
receipts={}
for n in sorted(logs):
    p=root/n;old=p.read_bytes()
    with p.open('ab') as f:f.write(entry.encode())
    assert p.read_bytes()==old+entry.encode()
    receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(stage/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
assert {n for n in baseline if sha(root/n)!=baseline[n]}==changed
excluded={'before','work','cargo-target','temp','__pycache__'}
files=[]
for base,dirs,names in os.walk(stage):
    dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(base)/d).is_symlink())
    files.extend(Path(base)/n for n in sorted(names) if not (Path(base)/n).is_symlink())
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='U-36 bounded version-aware managed project manifests, not new storage format/package/device qualification',changed_baseline_files=sorted(changed),new_source_files=sorted(added),source_hashes={n:sha(root/n) for n in sorted(set(baseline)|added)},evidence_hashes={str(p.relative_to(stage)):sha(p) for p in sorted(files)},frozen_evidence_unchanged=frozen,protected_inventory_files=protected,tested_source_files=len(source),acceptance_run='host-final-v2',assertion_mutants=12,independent_review=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=sorted(excluded),not_verified=['hostile filesystem races/hard-link ownership/concurrent edits/crash atomicity','all Builder operations/screen snapshots/backup/migration','physical/AppKit/GUI/package/device','independent review','full backlog completion'])
with output.open('x') as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items():assert sha(root/n)==h,n
for n,h in result['evidence_hashes'].items():assert sha(stage/n)==h,n
print(json.dumps(dict(result='PASS',manifest_sha256=sha(output),source_files=len(result['source_hashes']),evidence_files=len(result['evidence_hashes']),frozen_stages=len(frozen),local_doc_links=links,protected=protected),indent=2))
