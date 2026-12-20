"""One-shot source-only inventory stage preservation and separate readback."""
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
    with path.open('rb') as file:
        for block in iter(lambda: file.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def inventory(base):
    assert base.is_dir()
    assert not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)): sha(p) for p in sorted(base.rglob('*')) if p.is_file()}


baseline = json.loads((stage/'baseline.json').read_text())
assert len(baseline) == 295
changed = {'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md',
           'OS-BUILDER/ROADMAP.md', 'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md'}
added = {'OS-BUILDER/scripts/offline_input_inventory.py', 'OS-BUILDER/tests/test_offline_input_inventory.py',
         'OS-BUILDER/docs/OFFLINE_INPUT_INVENTORY.md'}
assert changed <= baseline.keys() and not added.intersection(baseline)
for n, h in baseline.items():
    assert sha(stage/'before'/n) == h, n
    if n not in changed:
        assert sha(root/n) == h, n
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/n).read_bytes() == (stage/'before'/n).read_bytes(), n
prior = root/'evidence/task-cleanup-2026-12-09'
assert sha(prior/'final-verification.json') == json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']
pm = json.loads((prior/'final-verification.json').read_text())
expected_frozen = dict(pm['frozen_evidence_unchanged'])
expected_frozen[prior.name] = dict(manifest_sha256=sha(prior/'final-verification.json'))
assert len(expected_frozen) == 13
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
run = stage/'host-v3'
host = json.loads((run/'result.json').read_text())
assert host['result'] == 'PASS' and host['indexed_inputs'] == 57 and host['tests_per_run'] == 43
assert host['repeated_test_runs'] == 2 and host['deterministic_snapshot'] and host['explicit_local_pin_match']
assert len(host['mutation_checks']) == 8
assert all(v == dict(parsed=True, returncode=1, assertion_failures=True) for v in host['mutation_checks'].values())
assert len(host['source_hashes']) == 60
for n, h in host['source_hashes'].items():
    assert sha(run/'source-inputs'/n) == sha(root/n) == h, n
for n, h in json.loads((run/'hashes.json').read_text()).items():
    assert sha(run/n) == h, n
assert (run/'snapshot-1.stdout').read_bytes() == (run/'snapshot-2.stdout').read_bytes() == (run/'local-snapshot.json').read_bytes()
assert json.loads((run/'check.stdout').read_text())['result'] == 'MATCH'
for name in ['host-v1', 'host-v2']:
    assert not (stage/name/'result.json').exists()
    assert sha(stage/name/'source-inputs/OS-BUILDER/scripts/offline_input_inventory.py') == sha(root/'OS-BUILDER/scripts/offline_input_inventory.py')
assert 'FAILED (errors=1)' in (stage/'host-v1/mutant-unreviewed-generator.stderr').read_text()
assert '\nOK\n' in (stage/'host-v2/mutant-duplicate-json.stderr').read_text()
assert sha(root/'system/virt-armv7/build/meilis.elf') == '944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog = (root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|', backlog, re.M) == [f'{i:02d}' for i in range(1, 47)]
for ident in ['12', '13', '14', '18']:
    assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
for ident, status in [('34', 'IN_PROGRESS'), ('35', 'NOT_STARTED'), ('37', 'NOT_STARTED')]:
    assert status in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in [root/n for n in added if n.endswith('.py')] + list(stage.glob('*.py')):
    ast.parse(p.read_text(), filename=str(p))
links = 0
for doc in [root/n for n in changed | added if n.endswith('.md')] + [stage/n for n in ['README.md', 'HANDOFF.md', 'PLAN.md', 'AUDIT.md']]:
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
assert {n for n in baseline if sha(root/n) != baseline[n]} == changed - {'WORKLOG.md', 'DAILY_PROGRESS.md'}
entry = '''
## 2026-12-09 — Offline Builder source-input inventory

- Read-only audit reused existing literal 57-file build.rs index. repositories/dependencyResolver are placeholders, platforms selection-only, virtual inspect creates dirs/unpacks/executes discovery; not used on production. No new production package/profile schema or trust root invented.
- Added opt-in developer-only Python snapshot/check helper and contract; no Cargo/Tauri/GUI/runtime wiring. Strict grammar/generator-shape/path/case/schema/duplicate-key/byte limits; no-follow directory-relative reads, hardlink/nonregular/FIFO rejection, per-read mutation checks and index reread. Trusted quiescent POSIX root/ancestors, not atomic snapshot/hostile-race security boundary.
- Final isolated host-v3: 43 tests twice, two byte-identical CLI snapshots, explicit local SHA pin MATCH, 8/8 parsed assertion mutants. host-v1 retained unintended fixture OSError under generator mutant; host-v2 retained surviving duplicate-JSON mutant from incomplete-invalid test input. Tests corrected; helper unchanged across runs. SHA identity is not publisher authenticity/signature, licence clearance, complete build closure, dependency resolution or feature-tested compatibility; excluded host helpers/toolchains/project data explicitly documented.
- 295 baseline sources plus helper/test/doc, 13 prior frozen stages, installed/production raw hashes, append-only logs, 46 IDs and local links preserved. Canonical ELF/57-file list/runtime/Rust capabilities/native/as-built Preview/installed Builder/shortcut/production SQLite/projects/disks untouched. No GUI/SQLite open, new QEMU/package/device acceptance, network/download/install/publication/commit/push/ADB/RF/hardware. Independent review absent; child-session lookup failures created no reviewer.
- U-34 IN_PROGRESS for source-byte prerequisite only; U-35 repository/resolver/network NOT_STARTED. U-12/U-13/U-14/U-18 BLOCKED; storage/authority/hardware and A-03/A-04/D-01..D-12 gates intact, D-02 deferred. Mind optional/last/NOT_STARTED. Full backlog not completed.
- Evidence: evidence/offline-input-inventory-2026-12-09/README.md, AUDIT.md, HANDOFF.md; commands/limits OS-BUILDER/docs/OFFLINE_INPUT_INVENTORY.md. Next safe audit: remaining local prerequisites U-07/U-08/U-36/U-40 before new bounded stage; no arbitrary persistent format extension or external repository without trust/recovery contracts.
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
    scope='Opt-in developer source-list byte inventory; trusted quiescent POSIX root, not repository/package/hardware verification',
    changed_baseline_files=sorted(changed), new_source_files=sorted(added),
    source_hashes={n: sha(root/n) for n in sorted(set(baseline) | added)},
    evidence_hashes={str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts and 'before' not in p.relative_to(stage).parts},
    frozen_evidence_unchanged=frozen, protected_inventory_files=protected,
    indexed_inputs=57, tests_per_run=43, repeated_test_runs=2, assertion_mutants=8,
    independent_review=False, local_doc_links=links, backlog_ids=46,
    not_verified=['authenticity/signatures/revocation/licensing/provenance clearance', 'complete build closure/dependency/hardware/ABI/compatibility', 'atomic multi-file snapshot/hostile concurrent namespace defense', 'repository/download/install/health/rollback', 'new QEMU/GUI/package/device acceptance', 'full backlog completion'])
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
