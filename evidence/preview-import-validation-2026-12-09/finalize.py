"""One-shot importer preservation, append-only logs and separate disk readback."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

stage=Path(__file__).resolve().parent
root=stage.parents[1]
output=stage/'final-verification.json'
assert not output.exists() and not (stage/'append-receipts.json').exists()

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()

def inventory(base):
    assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}

baseline=json.loads((stage/'baseline.json').read_text())
assert len(baseline)==298
changed={'OS-BUILDER/src-tauri/src/builders/phone.rs','PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','OS-BUILDER/DEVELOPMENT.md','WORKLOG.md','DAILY_PROGRESS.md'}
added={'OS-BUILDER/src-tauri/src/builders/phone_import_tests.rs','OS-BUILDER/docs/PREVIEW_LAYOUT_IMPORT.md'}
logs={'WORKLOG.md','DAILY_PROGRESS.md'}
assert changed<=baseline.keys() and not added.intersection(baseline)
for n,h in baseline.items():
    assert sha(stage/'before'/n)==h,n
    if n not in changed:assert sha(root/n)==h,n
assert {n for n in baseline if sha(root/n)!=baseline[n]}==changed-logs
for n in logs:assert (root/n).read_bytes()==(stage/'before'/n).read_bytes()
prior=root/'evidence/offline-input-inventory-2026-12-09'
assert sha(prior/'final-verification.json')==json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']
pm=json.loads((prior/'final-verification.json').read_text())
expected=dict(pm['frozen_evidence_unchanged'])
expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'))
assert len(expected)==14
frozen={}
for name,e in expected.items():
    base=root/'evidence'/name
    manifest=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json')
    assert sha(manifest)==e['manifest_sha256'],name
    m=json.loads(manifest.read_text())
    hashes={n:v['sha256'] for n,v in m.items()} if name=='controls-navigation-2026-12-08' else m['evidence_hashes']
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
run=stage/'host-final-v1'
host=json.loads((run/'acceptance.json').read_text())
assert host['result']=='PASS' and host['actual_crate']
assert (host['tests_passed_per_run'],host['ignored_guest_workflows'],host['full_runs'],host['new_import_tests'],host['deterministic_corpus_per_run'])==(27,1,3,13,50000)
assert len(host['mutation_checks'])==8
assert all(v['compiled'] and v['returncode']==101 and v['assertion_failure'] for v in host['mutation_checks'].values())
for n,h in json.loads((run/'hashes.json').read_text()).items():assert sha(run/n)==h,n
source=json.loads((run/'source-hashes.json').read_text());assert len(source)==372
for n,h in source.items():
    assert sha(run/'source-inputs'/n)==h,n
    if n not in changed:assert sha(root/n)==h,n
for n in ['OS-BUILDER/src-tauri/src/builders/phone.rs','OS-BUILDER/src-tauri/src/builders/phone_import_tests.rs']:
    assert sha(root/n)==source[n],n
assert '6 passed; 3 failed' in (stage/'host-baseline/stdout').read_text()
assert json.loads((stage/'host-baseline/result.json').read_text())['returncode']==101
before=(stage/'before/OS-BUILDER/src-tauri/src/builders/phone.rs').read_text()
reproduced=(stage/'host-baseline/source-inputs/OS-BUILDER/src-tauri/src/builders/phone.rs').read_text()
binding='#[cfg(test)]\n#[path = "phone_import_tests.rs"]\nmod import_tests;\n\n'
assert reproduced.replace(binding,'')==before
for n,h in json.loads((stage/'host-baseline/source-hashes.json').read_text()).items():assert sha(stage/'host-baseline/source-inputs'/n)==h,n
assert sha(root/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for ident in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident,status in [('34','IN_PROGRESS'),('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED')]:assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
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
matches=[s for s in ps.splitlines() if any(k in s for k in ['meilis-os-builder','qemu-system-arm','/MEILIS-preview','/test-ipc','/test-supervisor','/test-mutant','/test-pages','/test-task-cleanup','cargo test'])]
assert not matches,matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — Existing Preview import validation

- Existing Rust HOME2/3/4 importer hardened: strict ASCII bool tokens, latest numeric unknown/bare/incomplete record errors without older fallback, actual bounded UTF-8 read at 2,000,001 bytes/reject >2,000,000. Screen semantic validation and legacy field counts preserved; private parser/reader/transaction extraction, no new command/schema/guest output/build dependency.
- Copied actual-crate baseline with only test binding: 6 passed/3 assertion failures. Final actual crate 27 passed/1 intentionally ignored three full runs, 13 import tests and 50,000 deterministic parser inputs/run; 8/8 compiled assertion mutants. Existing migration/project/storage tests included. Rejection/stale previous/changed log no writes; explicit successful import only selected config/snapshot, icons/photo/colours/device/titles/other project preserved. No independent review; invalid child-session lookups created no reviewer.
- Trusted managed path, not hostile namespace/no-follow/atomic snapshot/authenticated serial protocol. Cargo offline executes normal cached dependency/build scripts in copied work; not a no-execution source inventory. Guest real_projects intentionally ignored; no new QEMU/GUI/package/device acceptance.
- 298 baseline paths plus new test/doc, 14 prior frozen stages, raw installed/production inventories, canonical ELF, append-only logs/local links/46 IDs preserved. build.rs/57 guest inputs/native/runtime/installed Builder/shortcut/as-built Preview/production SQLite/projects/disks untouched; no production/frozen SQLite open, GUI/network/download/install/publication/commit/push/ADB/RF/hardware.
- U-36 IN_PROGRESS for bounded host hardening, U-01 package/window/old-GUI/full rollback/install gates remain. U-34 bounded inventory IN_PROGRESS/U-35 repository NOT_STARTED; U-12/U-13/U-14/U-18 BLOCKED. A-03/A-04/D-01..D-12/storage/authority/hardware intact, D-02 deferred, Mind optional/last/NOT_STARTED. Full backlog not complete.
- Evidence: evidence/preview-import-validation-2026-12-09/README.md, AUDIT.md, HANDOFF.md; contract OS-BUILDER/docs/PREVIEW_LAYOUT_IMPORT.md. Next safe audit U-07/U-08/U-40, no arbitrary new persistent fields or gate removal.
'''
receipts={}
for n in sorted(logs):
    p=root/n;old=p.read_bytes()
    with p.open('ab') as f:f.write(entry.encode())
    assert p.read_bytes()==old+entry.encode()
    receipts[n]=dict(prefix_bytes=len(old),prefix_sha256=hashlib.sha256(old).hexdigest(),appended_bytes=len(entry.encode()))
(stage/'append-receipts.json').write_text(json.dumps(receipts,indent=2)+'\n')
assert {n for n in baseline if sha(root/n)!=baseline[n]}==changed

def included(p):
    parts=p.relative_to(stage).parts
    return not p.is_symlink() and p.is_file() and not set(parts).intersection({'before','work','temp','cargo-target','__pycache__'})

result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='Existing HOME2/3/4 host importer hardening, not new format/security/package acceptance',changed_baseline_files=sorted(changed),new_source_files=sorted(added),source_hashes={n:sha(root/n) for n in sorted(set(baseline)|added)},evidence_hashes={str(p.relative_to(stage)):sha(p) for p in sorted(stage.rglob('*')) if included(p)},frozen_evidence_unchanged=frozen,protected_inventory_files=protected,actual_crate_tests_passed=27,ignored_guest_workflows=1,full_runs=3,new_import_tests=13,corpus_inputs_per_run=50000,assertion_mutants=8,independent_review=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=['host-*/work','host-*/temp','cargo-target'],not_verified=['hostile filesystem/no-follow/atomic log snapshot/authenticated protocol','new QEMU/GUI/package/device acceptance','complete dependency cache/build hermeticity','full backlog completion'])
with output.open('x') as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items():assert sha(root/n)==h,n
for n,h in result['evidence_hashes'].items():assert sha(stage/n)==h,n
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:assert inventory(base)==json.loads((stage/(name+'-observed.json')).read_text()),name
r=dict(result='PASS',manifest_sha256=sha(output),source_files=len(result['source_hashes']),evidence_files=len(result['evidence_hashes']),frozen_stages=len(frozen),local_doc_links=links,production_files=protected['production'])
with (stage/'roundtrip-verification.json').open('x') as f:f.write(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
