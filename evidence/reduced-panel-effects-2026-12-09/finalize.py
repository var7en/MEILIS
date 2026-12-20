"""One-shot U-08 preservation and append-only logs; never rerun frozen outputs."""
import ast
from datetime import datetime,timezone
import hashlib,json,re,subprocess
from pathlib import Path
from urllib.parse import unquote
stage=Path(__file__).resolve().parent;root=stage.parents[1]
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
baseline=json.loads((stage/'baseline.json').read_text());assert len(baseline)==300
runtime={'system/virt-armv7/'+n for n in ['ui/phone.h','ui/panels.h','ui/settings.h','ramfb.c']}
changed=runtime|{'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','OS-BUILDER/DEVELOPMENT.md','WORKLOG.md','DAILY_PROGRESS.md'}
added={'system/virt-armv7/ui/'+n for n in ['test_reduced_effects_host.py','test_reduced_effects_input.py','REDUCED_EFFECTS.md']}
logs={'WORKLOG.md','DAILY_PROGRESS.md'}
assert changed<=baseline.keys() and not added.intersection(baseline)
for n,h in baseline.items():
    assert sha(stage/'before'/n)==h,n
    if n not in changed:assert sha(root/n)==h,n
assert {n for n in baseline if sha(root/n)!=baseline[n]}==changed-logs
for n in logs:assert (root/n).read_bytes()==(stage/'before'/n).read_bytes()
prior=root/'evidence/preview-import-validation-2026-12-09'
assert sha(prior/'final-verification.json')==json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']
pm=json.loads((prior/'final-verification.json').read_text())
expected=dict(pm['frozen_evidence_unchanged']);expected[prior.name]=dict(manifest_sha256=sha(prior/'final-verification.json'))
assert len(expected)==15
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
    actual=inventory(base);assert actual==json.loads((stage/(name+'-observed.json')).read_text()),name
    protected[name]=len(actual)
run=stage/'acceptance-v4';accept=json.loads((run/'acceptance.json').read_text())
assert accept['result']=='PASS' and accept['full_host_runs']==3 and accept['transitions_per_host_run']==100000
assert len(accept['compiled_assertion_mutants'])==7 and all(v['compiled'] and v['assertion_failure'] for v in accept['compiled_assertion_mutants'].values())
assert accept['qemu_regression']==32 and accept['persistence_regression'] and accept['reproducibility']
assert accept['legacy_host_suites']==3 and accept['legacy_input_suites']==3 and accept['legacy_style_navigation_combinations']==9
for mode in ['with-volume','without-volume']:
    d=json.loads((run/mode/'result.json').read_text())
    assert d['result']=='PASS' and d['reduced_style_navigation_combinations']==9 and d['reduced_group_routes']==3
    assert d['no_toggle_disk_or_HOME4_writes'] and not d['cold_boot_reduced']
supp=stage/'supplemental-v1';saccept=json.loads((supp/'acceptance.json').read_text())
assert saccept['result']=='PASS' and len(saccept['checks'])==3 and all(v['returncode']==0 for v in saccept['checks'].values())
assert '57 Builder inputs' in (supp/'embedded.stdout').read_text()
for n,h in json.loads((supp/'source-hashes.json').read_text()).items():
    assert sha(supp/'source-inputs'/n)==h,n
    if not n.startswith('system/virt-armv7/ui/test_'):assert sha(root/n)==h,n
source=json.loads((run/'source-hashes.json').read_text())
for n,h in source.items():
    assert sha(run/'source-inputs'/n)==h,n
    assert sha(root/'system/virt-armv7'/n)==h,n
assert all(sha(run/'work'/n)==h for n,h in source.items() if n!='ui/layout.h')
assert sha(root/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog=(root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|',backlog,re.M)==[f'{i:02d}' for i in range(1,47)]
for ident in ['12','13','14','18']:assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident,status in [('08','IN_PROGRESS'),('34','IN_PROGRESS'),('35','NOT_STARTED'),('36','IN_PROGRESS'),('37','NOT_STARTED')]:assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in list(stage.glob('*.py'))+[root/n for n in added if n.endswith('.py')]:ast.parse(p.read_text(),filename=str(p))
links=0
for doc in [root/n for n in changed|added if n.endswith('.md')]+[stage/n for n in ['README.md','HANDOFF.md','PLAN.md','AUDIT.md']]:
    for href in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        href=href.split('#',1)[0]
        if not href or '://' in href or href.startswith('mailto:'):continue
        target=doc.parent/unquote(href)
        assert target.exists() or target in [output,stage/'roundtrip-verification.json'],(str(doc),href)
        links+=1
ps=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True)
matches=[s for s in ps.splitlines() if any(k in s for k in ['meilis-os-builder','qemu-system-arm','/MEILIS-preview','actual-effects','test_reduced_effects_input.py','cargo test'])]
assert not matches,matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches),indent=2)+'\n')
entry='''
## 2026-12-09 — Reduced panel effects, bounded U-08

- Replaced the destructive appearance-panel zero-effects action with a reversible RAM-only opaque glass() override, default off; also exposed in Settings. Existing effects/material/strength retained, no toggle emit/save/HOME4 or schema/build-input changes. Same bounds/hit targets; Home/Close retain shell flag, cold boot clears it.
- Final acceptance-v4: three actual-body strict ASan/UBSan runs, 100000 consecutive route toggles/run, all materials/strengths/full pixels/canaries/scratch and pre-change rendering equivalence; 7/7 compiled assertion mutants detected. Actual guest 32/32 plus existing scratch persistence/reproducibility, identical fixture rebuild, directed with/without private volume, three styles and nine enabled style/nav Home-retain/Close-wipe combinations per mode, group/shade/folder/appearance opaque pixels, no toggle writes and cold-boot default. Three existing host and three existing input suites plus legacy/current controls passed. Supplemental exact 57-file Builder closure compile/ELF/boot and communications with/without private volume passed.
- Initial surviving panel-stuck-on mutant exposed alternating-route test masking; v1 failure retained, oracle corrected to consecutive route toggles without changing runtime. v2 PASS retained. v3 interrupted by harness 120-second SIGTERM, not final PASS; no surviving test process observed before new v4 run. Representative lossless v2 PNGs viewed; label atlas widths fit. Headless/synthetic, not physical/AppKit/package/device qualification; no latency/energy/RAM savings claimed, no independent review obtained. Failed child-session lookups are not review.
- 300 baseline paths plus three new test/contract files checked, 15 prior frozen stages and protected raw inventories preserved; canonical ELF/installed Builder/shortcut/as-built Preview/production SQLite/projects/disks untouched. No production/frozen SQLite open, app launch/network/download/install/publication/commit/push/ADB/RF/hardware.
- U-08 remains IN_PROGRESS; guest icon import U-07 and unfinished-game persistence U-40 still need storage contracts, solar theme lacks place/time provider. U-12/U-13/U-14/U-18 BLOCKED, A-03/A-04/D-01..D-12 intact, D-02 deferred; Mind optional/last/NOT_STARTED. Full backlog not complete.
- Evidence: evidence/reduced-panel-effects-2026-12-09/README.md, AUDIT.md, HANDOFF.md; contract system/virt-armv7/ui/REDUCED_EFFECTS.md. Continue only justified safe prerequisites; no gate removal from UI/model PASS.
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
    return not p.is_symlink() and p.is_file() and not set(parts).intersection({'before','work','__pycache__'})
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='U-08 RAM-only reduced panel rendering, not persistent customization/package/device qualification',changed_baseline_files=sorted(changed),new_source_files=sorted(added),source_hashes={n:sha(root/n) for n in sorted(set(baseline)|added)},evidence_hashes={str(p.relative_to(stage)):sha(p) for p in sorted(stage.rglob('*')) if included(p)},frozen_evidence_unchanged=frozen,protected_inventory_files=protected,tested_guest_source_files=len(source),acceptance_run='acceptance-v4',assertion_mutants=7,independent_review=False,local_doc_links=links,backlog_ids=46,excluded_disposable_outputs=['*/work'],not_verified=['physical/AppKit/GUI/package/device','persistent override or guest icon/game app data','latency/RAM/energy savings or Lite','independent review','full backlog completion'])
with output.open('x') as f:f.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items():assert sha(root/n)==h,n
for n,h in result['evidence_hashes'].items():assert sha(stage/n)==h,n
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:assert inventory(base)==json.loads((stage/(name+'-observed.json')).read_text()),name
r=dict(result='PASS',manifest_sha256=sha(output),source_files=len(result['source_hashes']),evidence_files=len(result['evidence_hashes']),frozen_stages=len(frozen),local_doc_links=links,production_files=protected['production'])
with (stage/'roundtrip-verification.json').open('x') as f:f.write(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
