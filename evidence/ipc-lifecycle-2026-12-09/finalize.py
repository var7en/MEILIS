"""One-shot preservation/readback for the isolated IPC lifecycle experiment."""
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
assert len(baseline) == 273
changed = {'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md',
           'OS-BUILDER/ROADMAP.md', 'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md'}
for n, h in baseline.items():
    assert sha(stage/'before'/n) == h, n
    if n not in changed:
        assert sha(root/n) == h, n
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/n).read_bytes() == (stage/'before'/n).read_bytes(), n

prior = root/'evidence/authority-model-2026-12-09'
pm = json.loads((prior/'final-verification.json').read_text())
expected_frozen = dict(pm['frozen_evidence_unchanged'])
expected_frozen[prior.name] = {'manifest_sha256': json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']}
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

experiment = root/'system/virt-armv7/experiments/ipc'
added = {str(p.relative_to(root)) for p in experiment.iterdir() if p.is_file()}
assert len(added) == 11 and not added.intersection(baseline)
for run_name in ['run-v1', 'run-v2', 'guest-v2']:
    run = stage/run_name
    result = json.loads((run/'result.json').read_text())
    assert result['result'] == 'PASS', run_name
    for n, h in result['source_hashes'].items():
        assert sha(run/'source-inputs'/n) == h, (run_name, n)
        if run_name != 'run-v1':
            assert sha(experiment.parent/n) == h, (run_name, n)
    for n, h in json.loads((run/'hashes.json').read_text()).items():
        assert sha(run/n) == h, (run_name, n)
    if run_name.startswith('run-'):
        assert result['transitions_per_seed'] == 100000 and result['repeat']
        assert result['snapshots_per_seed'] == 390 and result['mutation_checks'] == 8
        assert len(result['seeds']) == 2
        for outcomes in result['seeds'].values():
            assert len(outcomes) == 13 and all(v['pass_'] and v['deny'] for v in outcomes.values())
        mutations = json.loads((run/'mutations/result.json').read_text())
        assert mutations['result'] == 'PASS' and len(mutations['cases']) == 8
        assert all(v['rejected_by_assertion'] for v in mutations['cases'].values())
    else:
        assert result['cold_process_runs'] == 2
        assert sha(run/'ipc-directed.elf') == result['elf_sha256']
        assert (run/'qemu-1.stdout').read_bytes() == (run/'qemu-2.stdout').read_bytes()
        assert b'IPC directed PASS' in (run/'qemu-1.stdout').read_bytes()
        assert all(not p.read_bytes() for p in run.glob('*.stderr'))
assert 'all lengths copy independence' in (stage/'run-v2/directed.stdout').read_text()
assert 'undefined symbol: __aeabi_memclr8' in (stage/'guest-v1/link.stderr').read_text()
assert not (stage/'guest-v1/result.json').exists()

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
matches = [s for s in processes.splitlines() if any(k in s for k in ['meilis-os-builder', 'qemu-system-arm', '/MEILIS-preview', '/test-ipc'])]
assert not matches, matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(), matching_processes=matches), indent=2)+'\n')

entry = '''\n## 2026-12-09 — Private bounded IPC lifecycle model\n\n- Added separate trusted serialized copy request/reply model composed with unchanged authority header: 4 endpoints/16 slots/64 bytes each direction, sender quota 4, endpoint credits, FIFO, generations, cancel/timeout/revoke/close and wipe including unread replies. No kernel/Builder/public ABI integration or actual process/security enforcement.\n- Final host run-v2 PASS: strict C11 Clang ASan/UBSan, two 100000-transition event/list oracle corpora each repeated (400000 C executions), 390 complete semantic snapshots per seed, 8/8 targeted mutants rejected. Every length 0..64 copy independence/sanitized tails, terminal stability, intermediate domain close/sibling survival; denial state/output preservation and max generation/order/time directed tests. LeakSanitizer disabled, unsupported on host. run-v1 also PASS but superseded; preserved.\n- Final guest-v2 PASS: exact final directed C assertions freestanding compiled/linked and twice cold-started in separate ARMv7 Cortex-A15/QEMU ELF, own PL011/stack/semihost exit, no disk/network/GUI. One privileged context/MMU-caches off, no full oracle corpus on ARM, no runtime integration/VM/enforcement/hardware/performance claim. guest-v1 missing AEABI memory-helper link failure preserved, fixed in private support only. No independent review (child lookup errors).\n- Preserved baseline authority/runtime/Builder, installed/shortcut/canonical ELF/production profile and previous frozen stages as raw bytes. No SQLite opening, GUI launch, installs/publication/commit/push/ADB/RF/hardware; process readback has no own test Builder/helper/QEMU/IPC binary. Append-only logs and recursive evidence manifest/readback.\n- U-12/U-13/U-14/U-18 remain BLOCKED; full U-01..U-46 incomplete. Storage/delivery/physical AppKit/package/old-GUI/full rollback/device/security gates unchanged. A-03/A-04/D-01..D-12 retained, D-02 deferred. Mind U-37 last/NOT_STARTED, optional providers and changeable invocation name/phrase; no implied always-on microphone.\n- Evidence/recovery: evidence/ipc-lifecycle-2026-12-09/README.md and HANDOFF.md. Next bounded prerequisite: separate supervisor/restart-budget contract/model, no automatic replay of side-effecting IPC, no real-service/kernel integration after model PASS alone.\n'''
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
    scope='Private serialized IPC model, host oracle plus isolated privileged ARMv7 directed harness; no kernel integration/enforcement/public ABI',
    changed_baseline_files=sorted(changed), new_source_files=sorted(added),
    source_hashes={n: sha(root/n) for n in sorted(source_names)},
    evidence_hashes={str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts and 'before' not in p.relative_to(stage).parts},
    frozen_evidence_unchanged=frozen, protected_inventory_files=protected,
    unique_oracle_transitions=200000, repeated_c_executions=400000, full_snapshots_per_seed=390, mutation_checks=8,
    armv7_directed_cold_process_runs=2, independent_review=False, local_doc_links=links, backlog_ids=46,
    not_verified=['actual processes/kernel IPC/isolation/security', 'full oracle corpus on ARM', 'old GUI/full application rollback', 'physical/AppKit/package guest acceptance', 'persistence/delivery', 'hardware/modem/RF/Lite', 'full backlog completion'])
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
