"""One-shot final preservation/readback for the private authority experiment."""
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
changed = {'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md',
           'OS-BUILDER/ROADMAP.md', 'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md'}
for n, h in baseline.items():
    assert sha(stage/'before'/n) == h, n
    if n not in changed:
        assert sha(root/n) == h, n
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/n).read_bytes() == (stage/'before'/n).read_bytes(), n

frozen = {}
keyboard = root/'evidence/preview-keyboard-2026-12-09'
km = json.loads((keyboard/'final-verification.json').read_text())
expected_frozen = dict(km['frozen_evidence_unchanged'])
expected_frozen[keyboard.name] = {'manifest_sha256': '3c8b4fdfb0eeff72ab40c77d71e2b1e54332f987a918c2d115ae126e9540177f'}
expected_frozen['profile-restore-2026-12-09'] = {'manifest_sha256': json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']}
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

experiment = root/'system/virt-armv7/experiments/authority'
added = {str(p.relative_to(root)) for p in experiment.iterdir() if p.is_file()}
assert len(added) == 6 and not added.intersection(baseline)
run = stage/'run-v3'
result = json.loads((run/'result.json').read_text())
assert result['result'] == 'PASS' and result['transitions_per_seed'] == 100000
assert result['repeat'] and result['semantic_snapshots_per_seed'] == 390 and result['mutation_checks'] == 7
for n, h in result['source_hashes'].items():
    assert sha(experiment/n) == sha(run/'source-inputs'/n) == h, n
for n, h in json.loads((run/'hashes.json').read_text()).items():
    assert sha(run/n) == h, n
mutations = json.loads((run/'mutations/result.json').read_text())
assert mutations['result'] == 'PASS' and len(mutations['cases']) == 7
assert all(v['rejected_by_assertion'] for v in mutations['cases'].values())
assert 'reverse-depth-32' in (run/'directed.stdout').read_text()
assert all(not (run/n).read_bytes() for n in ['compile.stderr', 'armv7-compile.stderr', 'directed.stderr'])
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
        assert (doc.parent/unquote(href)).exists(), (str(doc), href)
        links += 1
processes = subprocess.check_output(['ps', '-axo', 'pid,ppid,command'], text=True)
matches = [s for s in processes.splitlines() if any(k in s for k in ['meilis-os-builder', 'qemu-system-arm', '/MEILIS-preview', '/test-authority'])]
assert not matches, matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(), matching_processes=matches), indent=2)+'\n')

entry = '''\n## 2026-12-09 — Private authority/resource lifecycle model\n\n- Created isolated host-only model: generation-scoped domains/objects/grants, attenuated rights, unique object/grant quotas, subtree revoke and domain close/wipe. Trusted identity and serialized callers only; no runtime/Builder integration, public ABI or actual kernel security enforcement.\n- Final run-v3 PASS: strict Clang C11, ASan/UBSan, 2 x 100000 oracle transitions then each repeated (400000 C executions), 390 full semantic snapshots per seed, directed reverse-slot chain depth 32/intermediate close/independent quotas/stale reuse/wipe/retired slots. 7/7 deliberately broken copies rejected. ARMv7 freestanding compile-only, no link/boot/ARM runtime.\n- run-v1 failed before directed tests because host LeakSanitizer unsupported; explicitly disabled thereafter. run-v2 is earlier/superseded, all failure logs kept. Separate child review unavailable (lookup errors); oracle/mutation are self-tests, not independent review.\n- U-12/U-13/U-14/U-18 remain BLOCKED. U-01 old GUI/package/physical input and storage/hardware gates remain open. A-03/A-04/D-01..D-12 unchanged; D-02 deferred. No installs/publication/commit/push/ADB/RF/hardware; installed/production inventories and protected baseline source bytes/frozen stages verified. No UI launched; process readback has no test Builder/helper/QEMU/authority binary.\n- User clarification U-37: implement Mind in the very last queue; default invocation name «Мейлис», user can change name/phrase. Optional local/explicit online/future own provider with device checks; no implied always-listening microphone or silent cloud fallback. Requirements only, NOT_STARTED.\n- Evidence/recovery: evidence/authority-model-2026-12-09/README.md and HANDOFF.md. Next bounded candidate: separate host-only IPC request/queue lifecycle contract before implementation, not guest/kernel integration.\n'''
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
    scope='Private serialized host-only authority model; no kernel enforcement/public ABI or production qualification',
    changed_baseline_files=sorted(changed), new_source_files=sorted(added),
    source_hashes={n: sha(root/n) for n in sorted(source_names)},
    evidence_hashes={str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts and 'before' not in p.relative_to(stage).parts},
    frozen_evidence_unchanged=frozen, protected_inventory_files=protected,
    unique_oracle_transitions=200000, repeated_c_executions=400000, full_snapshots_per_seed=390, mutation_checks=7,
    independent_review=False, local_doc_links=links, backlog_ids=46,
    not_verified=['actual processes/IPC/kernel isolation/security', 'ARM runtime', 'old GUI/full application rollback', 'physical/AppKit routing/packaged guest acceptance', 'persistence/delivery', 'hardware/modem/RF/Lite', 'full backlog completion'])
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
