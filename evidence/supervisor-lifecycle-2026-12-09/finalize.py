"""One-shot preservation/readback for the private supervisor experiment."""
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
assert len(baseline) == 284
changed = {'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md',
           'OS-BUILDER/ROADMAP.md', 'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md'}
for n, h in baseline.items():
    assert sha(stage/'before'/n) == h, n
    if n not in changed:
        assert sha(root/n) == h, n
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/n).read_bytes() == (stage/'before'/n).read_bytes(), n

prior = root/'evidence/ipc-lifecycle-2026-12-09'
pm = json.loads((prior/'final-verification.json').read_text())
expected_frozen = dict(pm['frozen_evidence_unchanged'])
expected_frozen[prior.name] = {'manifest_sha256': json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']}
assert len(expected_frozen) == 10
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

experiment = root/'system/virt-armv7/experiments/supervisor'
added = {str(p.relative_to(root)) for p in experiment.iterdir() if p.is_file()}
assert len(added) == 6 and not added.intersection(baseline)
for run_name in ['run-v1', 'run-v2']:
    run = stage/run_name
    result = json.loads((run/'result.json').read_text())
    assert result['result'] == 'PASS', run_name
    assert len(result['source_hashes']) == 10
    for n, h in result['source_hashes'].items():
        assert sha(run/'source-inputs'/n) == h, (run_name, n)
        if run_name == 'run-v2':
            assert sha(experiment.parent/n) == h, (run_name, n)
    for n, h in json.loads((run/'hashes.json').read_text()).items():
        assert sha(run/n) == h, (run_name, n)
    assert result['transitions_per_seed'] == 100000 and result['repeat']
    assert result['snapshots_per_seed'] == 390 and result['mutation_checks'] == 8
    assert len(result['seeds']) == 2
    for outcomes in result['seeds'].values():
        assert len(outcomes) == 9 and all(v['pass_'] and v['deny'] for v in outcomes.values())
    mutations = json.loads((run/'mutations/result.json').read_text())
    assert mutations['result'] == 'PASS' and len(mutations['cases']) == 8
    assert all(v['compile_returncode'] == 0 and v['rejected_by_assertion'] for v in mutations['cases'].values())
    assert result['armv7'] == 'freestanding compile ONLY, no link/boot/runtime'
assert 'resource-recovery zeroed-root simultaneous-leases lifetime-retirement PASS' in (stage/'run-v2/directed.stdout').read_text()
assert sha(stage/'run-v1/source-inputs/supervisor/supervisor.h') == sha(experiment/'supervisor.h')

backlog = (root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|', backlog, re.M) == [f'{i:02d}' for i in range(1, 47)]
for ident in ['12', '13', '14', '18']:
    assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'NOT_STARTED' in next(l for l in backlog.splitlines() if l.startswith('| U-37 |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in list(experiment.glob('*.py')) + list(stage.glob('*.py')):
    ast.parse(p.read_text(), filename=str(p))
links = 0
for doc in [root/n for n in changed] + [stage/'README.md', stage/'HANDOFF.md', stage/'PLAN.md', experiment/'README.md']:
    for href in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        href = href.split('#', 1)[0]
        if not href or '://' in href or href.startswith('mailto:'):
            continue
        assert (doc.parent/unquote(href)).exists() or (doc.parent/unquote(href)) in [output, stage/'roundtrip-verification.json'], (str(doc), href)
        links += 1
processes = subprocess.check_output(['ps', '-axo', 'pid,ppid,command'], text=True)
matches = [s for s in processes.splitlines() if any(k in s for k in ['meilis-os-builder', 'qemu-system-arm', '/MEILIS-preview', '/test-ipc', '/test-supervisor', '/test-mutant'])]
assert not matches, matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(), matching_processes=matches), indent=2)+'\n')

entry = '''\n## 2026-12-09 — Private supervisor/restart-budget experiment\n\n- Added trusted serialized policy composition over unchanged authority/IPC models: four generation-scoped services, bounded attempts per explicit recovery epoch, fixed backoff, startup/health leases, fresh domain/root/endpoint and synchronous stop/crash/watchdog/remove cleanup. No actual service launch, processes, scheduler, VM enforcement, public ABI or architecture adoption.\n- Final host run-v2 PASS: strict C11 Clang ASan/UBSan, two 100000-transition control-plane oracle corpora each repeated (400000 C executions), 390 complete semantic snapshots per seed, success/denial for all nine operations, 8/8 selected compiled mutants rejected. Q/I/R cleanup, sender wipe, GONE/no replay, expiry order, all allocation failure stages/partial cleanup, resource recovery, zeroed replacement root, simultaneous leases, stale reports, generation retirement and uint64 limits directed PASS. Random corpus has no client messages/global resource pressure. run-v1 PASS preserved.\n- ARMv7 compile-only, no supervisor link/boot/runtime. LeakSanitizer disabled as unsupported; mutation binaries intentionally unsanitized. No independent review (failed child-session lookup attempts created no child), no security audit. Numeric fixture limits are not approved Lite budgets.\n- Baseline 284 sources, six new experiment files, ten prior frozen stages and raw installed/production inventories checked; canonical ELF/runtime/Builder/package/shortcut/SQLite unchanged. No GUI/SQLite opens/install/download/publication/commit/push/ADB/RF/hardware; no own model/Builder/helper/QEMU processes. Append-only WORKLOG/DAILY_PROGRESS, recursive manifest and separate readback.\n- All 46 backlog IDs retained; U-12/U-13/U-14/U-18 BLOCKED. Old GUI isolation/full rollback, physical AppKit/mouse/package, persistence/delivery/device/security gates unchanged. A-03/A-04/D-01..D-12 retained, D-02 deferred. Mind U-37 last/NOT_STARTED, optional local/explicit online/future provider, changeable invocation name/phrase and separate opt-in voice.\n- Evidence/recovery: evidence/supervisor-lifecycle-2026-12-09/README.md and HANDOFF.md. Next bounded implementation: release-time wiping in existing private early-page allocator with host whole-page/denial/reservation tests and separate QEMU regression, without canonical ELF replacement or process-gate relaxation.\n'''
receipts = {}
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    p = root/n
    before = p.read_bytes()
    with p.open('ab') as f:
        f.write(entry.encode())
    assert p.read_bytes() == before + entry.encode()
    receipts[n] = dict(prefix_bytes=len(before), prefix_sha256=hashlib.sha256(before).hexdigest(), appended_bytes=len(entry.encode()))
(stage/'append-receipts.json').write_text(json.dumps(receipts, indent=2)+'\n')
source_names = set(baseline) | added
assert {n for n in baseline if sha(root/n) != baseline[n]} == changed
result = dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(),
    scope='Private trusted serialized supervisor policy host experiment; ARMv7 compile-only; no actual service launch/kernel integration/enforcement/public ABI',
    changed_baseline_files=sorted(changed), new_source_files=sorted(added),
    source_hashes={n: sha(root/n) for n in sorted(source_names)},
    evidence_hashes={str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts and 'before' not in p.relative_to(stage).parts},
    frozen_evidence_unchanged=frozen, protected_inventory_files=protected,
    unique_oracle_transitions=200000, repeated_c_executions=400000, full_snapshots_per_seed=390, mutation_checks=8,
    armv7='compile-only', independent_review=False, local_doc_links=links, backlog_ids=46,
    not_verified=['actual processes/service launcher/kernel IPC/isolation/security', 'supervisor ARM runtime', 'old GUI/full application rollback', 'physical/AppKit/package guest acceptance', 'persistence/delivery', 'hardware/modem/RF/Lite', 'full backlog completion'])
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
