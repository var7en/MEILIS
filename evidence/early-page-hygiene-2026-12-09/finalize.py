"""One-shot early-page hygiene preservation and separate readback."""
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
assert len(baseline) == 290
changed = {'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md',
           'OS-BUILDER/ROADMAP.md', 'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md',
           'system/virt-armv7/pages.c', 'system/virt-armv7/README.md'}
for n, h in baseline.items():
    assert sha(stage/'before'/n) == h, n
    if n not in changed:
        assert sha(root/n) == h, n
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/n).read_bytes() == (stage/'before'/n).read_bytes(), n
prior = root/'evidence/supervisor-lifecycle-2026-12-09'
pm = json.loads((prior/'final-verification.json').read_text())
expected_frozen = dict(pm['frozen_evidence_unchanged'])
expected_frozen[prior.name] = {'manifest_sha256': json.loads((stage/'checkpoint.json').read_text())['prior_manifest_sha256']}
assert len(expected_frozen) == 11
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
added = {'system/virt-armv7/tests/test_pages.c', 'system/virt-armv7/tests/test_pages.py'}
assert not added.intersection(baseline)
assert sha(runtime/'early.h') == baseline['system/virt-armv7/early.h']
for run_name in ['host-v3', 'qemu-v1']:
    run = stage/run_name
    result = json.loads((run/'result.json').read_text())
    assert result['result'] == 'PASS'
    for n, h in result['source_hashes'].items():
        assert sha(run/'source-inputs'/n) == h, (run_name, n)
        if n != 'README.md':
            assert sha(runtime/n) == h, (run_name, n)
    for n, h in json.loads((run/'hashes.json').read_text()).items():
        assert sha(run/n) == h, (run_name, n)
host = json.loads((stage/'host-v3/result.json').read_text())
assert host['exact_pages_c'] and host['c_executions'] == 400000 and host['repeat']
assert host['reservation_masks'] == 16 and host['all_misaligned_offsets'] == 4095
mutations = host['mutation_checks']
assert len(mutations) == 8
assert all(v['compile_returncode'] == 0 and v['runtime_returncode'] < 0 and v['rejected'] for v in mutations.values())
assert sum(v['assertion'] for v in mutations.values()) == 7
assert mutations['no-range-check']['runtime_returncode'] == -10 and not mutations['no-range-check']['assertion']
for failed in ['host-v1', 'host-v2']:
    assert not (stage/failed/'result.json').exists()
    commands = json.loads((stage/failed/'commands.json').read_text())
    assert commands[-1]['returncode'] != 0
qemu = json.loads((stage/'qemu-v1/result.json').read_text())
assert qemu['original_header'] and qemu['positive_cold_boots'] == 2
assert qemu['no_release_wipe_mutant_cold_boots'] == 2
assert len(qemu['clean_builds_identical']) == 4
assert sha(stage/'regression-v1/meilis.elf') == qemu['elf_sha256'] == '6c5794047af168948db0a013f89568bf3ba4b0db95448909e45253a15cb0e3f8'
assert 'RESULT: 32/32 QEMU checks plus persistence' in (stage/'qemu-v1/regression-v1.log').read_text()
assert (stage/'qemu-v1/mutant.log').read_text().count("serial=b'MEILIS BOOT\\r\\nMEILIS HANDOFF OK\\r\\nMEILIS VECTOR OK\\r\\nMEILIS ERROR PAGES\\r\\n'") == 2
assert sha(runtime/'build/meilis.elf') == '944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
backlog = (root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|', backlog, re.M) == [f'{i:02d}' for i in range(1, 47)]
for ident in ['12', '13', '14', '18']:
    assert 'BLOCKED' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
assert 'NOT_STARTED' in next(l for l in backlog.splitlines() if l.startswith('| U-37 |'))
assert 'в самую последнюю очередь' in backlog and 'имя/фразу вызова' in backlog
for p in [runtime/'tests/test_pages.py'] + list(stage.glob('*.py')):
    ast.parse(p.read_text(), filename=str(p))
links = 0
for doc in [root/n for n in changed if n.endswith('.md')] + [stage/'README.md', stage/'HANDOFF.md', stage/'PLAN.md']:
    for href in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        href = href.split('#', 1)[0]
        if not href or '://' in href or href.startswith('mailto:'):
            continue
        target = doc.parent/unquote(href)
        assert target.exists() or target in [output, stage/'roundtrip-verification.json'], (str(doc), href)
        links += 1
processes = subprocess.check_output(['ps', '-axo', 'pid,ppid,command'], text=True)
matches = [s for s in processes.splitlines() if any(k in s for k in ['meilis-os-builder', 'qemu-system-arm', '/MEILIS-preview', '/test-ipc', '/test-supervisor', '/test-mutant', '/test-pages'])]
assert not matches, matches
(stage/'process-readback.json').write_text(json.dumps(dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(), matching_processes=matches), indent=2)+'\n')
entry = '''\n## 2026-12-09 — Existing early-page release hygiene\n\n- Existing pages_release now volatile-wipes the whole 4096-byte page after validation and before owner=0; boot self-check dirties/checks full pages and verifies immediate release zeros before reuse. Original ARM API/address/boot-record ABI/owner semantics preserved. Trusted serialized single-CPU pool, not new allocator/process/security enforcement, concurrency/DMA/physical-remanence proof.\n- Host-v3 PASS: exact pages.c with explicit host-only header adaptation (pool 0x140400000, range.base uintptr_t; not original ABI), hint-only mmap/no MAP_FIXED, strict C11 ASan/UBSan, 16 reservation masks/4095 misaligned offsets/full-byte state and adjacent/reserved canaries. Two 100000-step seeds repeated: 200000 unique corpus steps, 400000 executed steps including dirty/verify operations. Eight compiled unsanitized mutants detected: seven assertions and one no-range-check SIGBUS/UB crash, not eight assertions. Failed host-v1 mapping and host-v2 startup signal retained. LSan disabled; independent review absent (child-session lookup failures created no child).\n- Original-header ARM/QEMU PASS: two identical clean builds/two cold boots, separate no-wipe mutant twice stops at exact ERROR PAGES. Existing regression 32/32 plus prior isolated scratch persistence/reproducibility PASS; not new application/organizer persistence or physical durability. New isolated ELF 6c5794047af168948db0a013f89568bf3ba4b0db95448909e45253a15cb0e3f8.\n- 290 baseline sources, two new tests, 11 prior frozen stages, installed/production raw inventories, 46 backlog IDs, local links and append-only logs checked, recursive manifest plus separate readback. Canonical ELF/installed Builder/shortcut/as-built Preview/production SQLite/projects/disks untouched; package/native inputs unchanged. No GUI/SQLite opens/install/download/publication/commit/push/ADB/RF/hardware actions; no own test/Builder/helper/QEMU processes.\n- U-12/U-13/U-14/U-18 remain BLOCKED; all storage/authority/security/hardware gates, A-03/A-04/D-01..D-12 and D-02 deferred retained. Mind U-37 optional/last/NOT_STARTED, changeable invocation and separate opt-in voice. Full backlog, old GUI/full rollback, physical/AppKit/mouse/package acceptance, persistence/delivery/device/modem/RF/Lite not completed.\n- Evidence/recovery: evidence/early-page-hygiene-2026-12-09/README.md and HANDOFF.md. Next bounded prerequisite: audit existing task launch/close/failure cleanup and add directed isolated resource-return tests for uncovered paths, no new process architecture or canonical publication.\n'''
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
    scope='Existing trusted single-CPU early-page hygiene; adapted-header host plus original-header ARM/QEMU, no canonical publication',
    changed_baseline_files=sorted(changed), new_source_files=sorted(added),
    source_hashes={n: sha(root/n) for n in sorted(set(baseline) | added)},
    evidence_hashes={str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts and 'before' not in p.relative_to(stage).parts},
    frozen_evidence_unchanged=frozen, protected_inventory_files=protected,
    unique_corpus_steps=200000, repeated_corpus_steps=400000, assertion_mutants=7, sigbus_mutants=1,
    original_header_qemu=True, independent_review=False, local_doc_links=links, backlog_ids=46,
    not_verified=['process/VM/security/concurrency/DMA/physical erasure', 'original-ABI host test', 'old GUI/full application rollback', 'physical/AppKit/mouse/package guest acceptance', 'new persistence/delivery', 'hardware/modem/RF/Lite', 'full backlog completion'])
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
