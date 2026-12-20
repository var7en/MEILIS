"""One-shot bounded task cleanup preservation and separate readback."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

stage = Path(__file__).resolve().parent
root = stage.parents[1]
output = stage/'final-verification.json'
assert not output.exists() and not (stage/'append-receipts.json').exists()


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def inventory(base):
    assert base.is_dir()
    assert not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)): sha(p) for p in sorted(base.rglob('*')) if p.is_file()}


baseline = json.loads((stage/'baseline.json').read_text())
assert len(baseline) == 292
changed = {'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md',
           'OS-BUILDER/ROADMAP.md', 'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md',
           'system/virt-armv7/task.c', 'system/virt-armv7/README.md', 'system/virt-armv7/LAUNCH_LIFECYCLE.md'}
assert changed <= baseline.keys()
for n, h in baseline.items():
    assert sha(stage/'before'/n) == h, n
    if n not in changed:
        assert sha(root/n) == h, n
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/n).read_bytes() == (stage/'before'/n).read_bytes(), n
prior = root/'evidence/early-page-hygiene-2026-12-09'
pm = json.loads((prior/'final-verification.json').read_text())
expected_frozen = dict(pm['frozen_evidence_unchanged'])
expected_frozen[prior.name] = {'manifest_sha256': json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']}
assert len(expected_frozen) == 12
frozen = {}
for name, expected in expected_frozen.items():
    base = root/'evidence'/name
    manifest = base/('evidence-manifest.json' if name == 'controls-navigation-2026-12-08' else 'final-verification.json')
    assert sha(manifest) == expected['manifest_sha256'], name
    m = json.loads(manifest.read_text())
    hashes = {n: v['sha256'] for n, v in m.items()} if name == 'controls-navigation-2026-12-08' else m['evidence_hashes']
    for n, h in hashes.items():
        assert sha(base/n) == h, (name, n)
    readback = base/'roundtrip-verification.json'
    if readback.exists():
        r = json.loads(readback.read_text())
        assert r['result'] == 'PASS'
        assert r.get('manifest_sha256', r.get('final_manifest_sha256')) == sha(manifest)
    frozen[name] = dict(manifest_sha256=sha(manifest), evidence_files=len(hashes))
protected = {}
for name, base in [('production', Path.home()/'Library/Application Support/org.meilis.osbuilder'),
                   ('installed', Path.home()/'Applications/MEILIS OS Builder.app')]:
    observed = json.loads((stage/(name+'-observed.json')).read_text())
    assert inventory(base) == observed, name
    protected[name] = len(observed)
runtime = root/'system/virt-armv7'
added = {'system/virt-armv7/tests/test_task_cleanup.c', 'system/virt-armv7/tests/test_task_cleanup.py', 'system/virt-armv7/tests/test_task_cleanup_guest.py'}
assert not added.intersection(baseline)
assert sha(runtime/'early.h') == baseline['system/virt-armv7/early.h']
assert sha(runtime/'pages.c') == baseline['system/virt-armv7/pages.c']
old_task = (stage/'before/system/virt-armv7/task.c').read_text()
new_task = (runtime/'task.c').read_text()
assert new_task.replace('    if (!task_launch_active())\n        return IMAGE_FAILED;\n', '', 1) == old_task
for run_name in ['host-v2', 'guest-v1', 'qemu-v1']:
    run = stage/run_name
    result = json.loads((run/'result.json').read_text())
    assert result['result'] == 'PASS'
    for n, h in result['source_hashes'].items():
        assert sha(run/'source-inputs'/n) == h, (run_name, n)
        if n not in ['README.md', 'LAUNCH_LIFECYCLE.md']:
            assert sha(runtime/n) == h, (run_name, n)
        else:
            assert h == baseline['system/virt-armv7/'+n], (run_name, n)
    for n, h in json.loads((run/'hashes.json').read_text()).items():
        assert sha(run/n) == h, (run_name, n)
host = json.loads((stage/'host-v2/result.json').read_text())
assert host['exact_task_c'] and host['exact_pages_c'] and host['repeat_identical']
assert len(host['mutation_checks']) == 9
assert all(v['compiled'] and v['assertion'] and v['runtime_returncode'] == -6 and not v['sanitized'] for v in host['mutation_checks'].values())
bad = json.loads((stage/'host-baseline-v1/result.json').read_text())
assert bad['result'] == 'BASELINE DEFECT REPRODUCED' and bad['directed'] == 'PASS' and bad['inactive_step_returncode'] == -6
assert bad['source_hashes']['task.c'] == baseline['system/virt-armv7/task.c']
guest = json.loads((stage/'guest-v1/result.json').read_text())
assert guest['original_header'] and guest['exact_task_and_pages'] and guest['clean_builds_identical'] and guest['cold_runs'] == 2
qemu = json.loads((stage/'qemu-v1/result.json').read_text())
assert qemu['original_header'] and qemu['cold_boots'] == 2 and len(qemu['clean_builds_identical']) == 4
assert sha(stage/'regression-v1/meilis.elf') == qemu['elf_sha256'] == '59cb38cf61f98a48f6c725aa739265121efa20f27ecba39072c97c08a8dd50ad'
assert 'RESULT: 32/32 QEMU checks plus persistence' in (stage/'qemu-v1/regression-v1.log').read_text()
assert sha(runtime/'build/meilis.elf') == '944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog = (root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|', backlog, re.M) == [f'{i:02d}' for i in range(1, 47)]
for ident in ['12', '13', '14', '18']:
    assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'NOT_STARTED' in next(l for l in backlog.splitlines() if l.startswith('| U-37 |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in [root/n for n in added if n.endswith('.py')] + list(stage.glob('*.py')):
    ast.parse(p.read_text(), filename=str(p))
links = 0
for doc in [root/n for n in changed if n.endswith('.md')] + [stage/n for n in ['README.md', 'HANDOFF.md', 'PLAN.md', 'AUDIT.md']]:
    for href in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        href = href.split('#', 1)[0]
        if not href or '://' in href or href.startswith('mailto:'):
            continue
        target = doc.parent/unquote(href)
        assert target.exists() or target in [output, stage/'roundtrip-verification.json'], (str(doc), href)
        links += 1
processes = subprocess.check_output(['ps', '-axo', 'pid,ppid,command'], text=True)
matches = [s for s in processes.splitlines() if any(k in s for k in ['meilis-os-builder', 'qemu-system-arm', '/MEILIS-preview', '/test-ipc', '/test-supervisor', '/test-mutant', '/test-pages', '/test-task-cleanup'])]
assert not matches, matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(), matching_processes=matches), indent=2)+'\n')
entry = '''
## 2026-12-09 — Existing private task cleanup acceptance

- Единственное runtime изменение: task_launch_step возвращает IMAGE_FAILED при inactive до MMU/timer/User entry. Baseline defect сохранён: directed suite PASS, inactive вызов достиг mocked MMU с нулевыми pages и assertion -6. Existing screen caller уже guarded; не observed device exploit. Общий sync/async state остаётся private serialized, не public/reentrant API.
- Final host-v2 exact task/pages strict ASan/UBSan/repeat PASS: 1024 valid lengths/invalid bounds, code copy/zero tail/stack, partial-allocation rollback, unrelated owner/canaries, pause/resume retention/unmapping, close/exit/fault/timeout/relaunch/full-page wipe/context/maps/inactive effects. 9/9 compiled unsanitized assertion mutants -6. LSan disabled; host header explicit fixture adaptation, no MAP_FIXED; old baseline/host-v1 retained, final pause-only saved-context mock supersedes them.
- Same final directed C original-header ARM harness: two identical clean builds/two cold runs PASS. MMU/timer/User entry remain mocks, privileged MMU/cache-off control-plane only. Actual OS separately 32/32 QEMU plus prior isolated scratch persistence/reproducibility and two exact-source clean builds/cold boots PASS. Isolated ELF 59cb38cf61f98a48f6c725aa739265121efa20f27ecba39072c97c08a8dd50ad; not new persistence/delivery or physical durability.
- 292 baseline sources/three new tests, 12 prior frozen stages, installed/production raw inventories, 46 IDs/local links/append-only logs checked. Canonical ELF/installed Builder/shortcut/as-built Preview/production SQLite/projects/disks untouched; no GUI/SQLite open/package rebuild/install/download/publication/commit/push/ADB/RF/hardware. No own task/Builder/helper/QEMU processes. Independent review absent; failed child-session lookup calls created no child.
- U-12/U-13/U-14/U-18 remain BLOCKED; trusted single-active-task checks do not prove VM/process/security/concurrency/DMA/physical erasure. All storage/authority/hardware gates and A-03/A-04/D-01..D-12 retained, D-02 deferred. Mind U-37 optional/last/NOT_STARTED. Full backlog, old GUI/full rollback, physical/AppKit/mouse/package/device/modem/RF/Lite not completed.
- Evidence/recovery: evidence/task-cleanup-2026-12-09/README.md, AUDIT.md and HANDOFF.md. Next safe local prerequisite: audit existing offline component/profile manifests and read-only Builder inventory before bounded verifier U-34/U-35; no network/download/install/new trust root or dangerous reload.
'''
receipts = {}
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    p = root/n
    before = p.read_bytes()
    with p.open('ab') as f:
        f.write(entry.encode())
    assert p.read_bytes() == before + entry.encode()
    receipts[n] = dict(prefix_bytes=len(before), prefix_sha256=hashlib.sha256(before).hexdigest(), appended_bytes=len(entry.encode()))
(stage/'append-receipts.json').write_text(json.dumps(receipts, indent=2)+'\n')
assert {n for n in baseline if sha(root/n) != baseline[n]} == changed
result = dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(),
    scope='Existing private serialized single-task cleanup; mock control-plane directed checks plus separate actual OS regression; no canonical publication',
    changed_baseline_files=sorted(changed), new_source_files=sorted(added),
    source_hashes={n: sha(root/n) for n in sorted(set(baseline) | added)},
    evidence_hashes={str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts and 'before' not in p.relative_to(stage).parts},
    frozen_evidence_unchanged=frozen, protected_inventory_files=protected,
    assertion_mutants=9, original_header_directed_guest=True, directed_execution_boundaries='mock MMU/timer/User entry',
    actual_os_qemu_checks=32, independent_review=False, local_doc_links=links, backlog_ids=46,
    not_verified=['public/reentrant process API/VM/security/concurrency/DMA/physical erasure', 'original-ABI host test', 'old GUI/full application rollback', 'physical/AppKit/mouse/package guest acceptance', 'new persistence/delivery', 'hardware/modem/RF/Lite', 'full backlog completion'])
with output.open('x') as f:
    f.write(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
for n, h in result['source_hashes'].items():
    assert sha(root/n) == h, n
for n, h in result['evidence_hashes'].items():
    assert sha(stage/n) == h, n
for name, base in [('production', Path.home()/'Library/Application Support/org.meilis.osbuilder'),
                   ('installed', Path.home()/'Applications/MEILIS OS Builder.app')]:
    assert inventory(base) == json.loads((stage/(name+'-observed.json')).read_text()), name
readback = dict(result='PASS', manifest_sha256=sha(output), source_files=len(result['source_hashes']), evidence_files=len(result['evidence_hashes']), frozen_stages=len(frozen), local_doc_links=links, production_files=protected['production'])
with (stage/'roundtrip-verification.json').open('x') as f:
    f.write(json.dumps(readback, indent=2)+'\n')
print(json.dumps(readback, indent=2))
