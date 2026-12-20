"""One-shot isolated organizer acceptance and preservation manifest; no publication."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

stage = Path(__file__).resolve().parent
root = stage.parents[1]
result_path = stage / 'final-verification.json'
assert not result_path.exists(), 'Use a new stage/manifest for subsequent work'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


before = json.loads((stage / 'baseline.json').read_text())
changed = {n for n, old in before.items() if digest(root / n) != old}
expected = {
    'DAILY_PROGRESS.md', 'PROJECT_STATUS.md', 'WORKLOG.md', 'MASTER_ROADMAP.md',
    'UNFINISHED_TASKS.md', 'OS-BUILDER/ROADMAP.md', 'system/virt-armv7/README.md',
    'system/virt-armv7/experiments/organizer/README.md',
    'system/virt-armv7/experiments/organizer/organizer.h',
    'OS-BUILDER/src-tauri/build.rs', 'system/virt-armv7/ramfb.c',
    'system/virt-armv7/ui/phone.h', 'system/virt-armv7/ui/tools.h',
    'system/virt-armv7/ui/test_runtime_host.py',
}
assert changed == expected, (sorted(changed - expected), sorted(expected - changed))
added = ['system/virt-armv7/ui/' + n for n in [
    'organizer_state.h', 'organizer_ui.h', 'test_organizer_state.c',
    'test_organizer_host.py', 'test_organizer_input.py']]
assert all(n not in before and (root / n).is_file() for n in added)
for name in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root / name).read_bytes().startswith((stage / 'before' / name).read_bytes()), name

prior = root / 'evidence/input-runtime-2026-12-08'
checkpoint = json.loads((stage / 'checkpoint.json').read_text())
assert digest(prior / 'final-verification.json') == checkpoint['prior_manifest_sha256']
prior_manifest = json.loads((prior / 'final-verification.json').read_text())
assert before == prior_manifest['source_hashes']
frozen = prior_manifest['evidence_hashes']
assert all(digest(prior / n) == old for n, old in frozen.items())
backlog_stage = root / 'evidence/backlog-development-2026-12-08'
backlog_manifest = json.loads((backlog_stage / 'final-verification.json').read_text())
backlog_frozen = backlog_manifest['evidence_hashes']
assert all(digest(backlog_stage / n) == old for n, old in backlog_frozen.items())
controls = root / 'evidence/controls-navigation-2026-12-08'
controls_manifest = json.loads((controls / 'evidence-manifest.json').read_text())
assert all(digest(controls / n) == old['sha256'] for n, old in controls_manifest.items())
protected = ['system/virt-armv7/build/' + n for n in ['hello.bin', 'longcalc.bin', 'init.img', 'meilis.elf']]
protected += ['system/virt-armv7/ui/layout.h', 'FOUNDATION/MEILIS_USER_DECISIONS.md']
assert all(digest(root / n) == before[n] for n in protected)
production = Path.home() / 'Library/Application Support/org.meilis.osbuilder'
observed = json.loads((backlog_stage / 'production-observed-hashes.json').read_text())
current = {str(p.relative_to(production)): digest(p) for p in sorted(production.rglob('*'))
           if p.is_file() and not p.is_symlink()}
assert current == observed, 'Observed production files or path set changed'

a, b = stage / 'fixture-v2', stage / 'fixture-v2-repro'
names = {p.name for p in a.iterdir() if p.is_file()}
assert names == {p.name for p in b.iterdir() if p.is_file()}
assert len(names) == 23
assert all((a / n).read_bytes() == (b / n).read_bytes() for n in names)
fixtures = {n: digest(stage / n / 'meilis.elf') for n in ['fixture-v2', 'fixture-v2-repro', 'regression-v2']}
assert fixtures['fixture-v2'] == '9760f249251a5f979ade95db4b4b2fadc27537d7e4bc984bc496bed5f8596b7d'
assert fixtures['regression-v2'] == '040d434beff52498d121f78b51021a2efd3b89211cb17d36f2d8e9aa281f1192'
markers = {
    'host-v2.log': ['PASS actual organizer UI', '100000 transitions'],
    'input-host-v2.log': ['PASS actual runtime bodies', '200000 transitions'],
    'qemu-v3.log': ['PASS QEMU organizer', 'CRUD/update', 'separate-process cold boot empty'],
    'qemu-ram-v3.log': ['PASS QEMU organizer', 'CRUD/update', 'separate-process cold boot empty'],
    'input-qemu-v2.log': ['PASS QEMU raw input'],
    'controls-v2.log': ['PASS style=2 nav=2', 'RESULT: controls legacy/new QEMU PASS'],
    'communications-v2.log': ['RESULT: Phone/SMS/settings QEMU PASS'],
    'communications-ram-v2.log': ['RESULT: Phone/SMS/settings QEMU PASS'],
    'embedded-v2.log': ['RESULT: isolated Builder bundled-source compile/ELF/boot PASS'],
    'android-v2.log': ['PASS Android companion native compile/link ARM64 and ARMv7; runtime NOT TESTED'],
    'models-final.log': ['RESULT: isolated input/organizer models PASS', '49673 Python datetime'],
    'regression-v2.log': ['RESULT: 32/32 QEMU checks plus persistence', 'PASS reproducible program, initial image and ELF'],
}
for name, required in markers.items():
    text = (stage / name).read_text()
    assert all(marker in text for marker in required), name
for name in ['qemu-v3', 'qemu-ram-v3']:
    result = json.loads((stage / name / 'result.json').read_text())
    assert result == {'result': 'PASS', 'elf_sha256': fixtures['fixture-v2']}, name
for name in ['build-first.log', 'qemu-v2.log', 'qemu-ram-v2.log']:
    assert (stage / name).stat().st_size, 'Retain failed attempts'

backlog = (root / 'UNFINISHED_TASKS.md').read_text()
ids = re.findall(r'^\| U-(\d\d) \|', backlog, re.M)
assert ids == [f'{i:02d}' for i in range(1, 47)]
for ident, status in [('01', 'IN_PROGRESS'), ('06', 'IN_PROGRESS'), ('09', 'IN_PROGRESS'), ('04', 'NOT_STARTED')]:
    assert status in next(line for line in backlog.splitlines() if line.startswith(f'| U-{ident} |'))
docs = [root / n for n in sorted(expected) if n.endswith('.md')] + [stage / 'README.md', stage / 'HANDOFF.md']
links = 0
for doc in docs:
    for match in re.finditer(r'\]\(([^)]+)\)', doc.read_text()):
        href = match.group(1).split('#', 1)[0]
        if not href or '://' in href or href.startswith('mailto:'):
            continue
        assert (doc.parent / unquote(href)).exists(), (str(doc), href)
        links += 1
source_names = set(before) | set(added)
for name in source_names:
    path = root / name
    if path.suffix in {'.md', '.c', '.h', '.py', '.rs'}:
        path.read_text(encoding='utf-8')
syntax = {root / n for n in source_names if n.endswith('.py')} | set(stage.glob('*.py'))
for path in syntax:
    ast.parse(path.read_text(), filename=str(path))
runtime = root / 'system/virt-armv7'
android = stage / 'android-v2/source'
android_sources = 0
for path in runtime.rglob('*'):
    rel = path.relative_to(runtime)
    if path.is_file() and path.suffix in {'.c', '.h', '.S', '.ld'} and 'build' not in rel.parts and rel != Path('ui/layout.h'):
        assert digest(path) == digest(android / rel), str(rel)
        android_sources += 1
assert digest(root / 'OS-BUILDER/src-tauri/src/builders/android.c') == digest(android / 'android.c')
evidence_paths = [p for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink()
                  and p != result_path and '__pycache__' not in p.parts]
manifest = {
    'result': 'PASS', 'observed_at_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Isolated RAM-only organizer UI acceptance, not publication, hardware qualification or independent security review',
    'source_before_files': len(before), 'source_before_changes': sorted(changed),
    'new_runtime_files': added,
    'protected_hashes': {n: digest(root / n) for n in protected},
    'fixture_elf_hashes': fixtures, 'fixture_byte_identical_regular_files': len(names),
    'fixture_file_hashes': {n: digest(a / n) for n in sorted(names)},
    'reproducibility_limits': 'Fixed local toolchain/profile; all-apps layout differs from canonical-layout regression',
    'final_log_marker_checks': markers,
    'frozen_input_manifest_sha256': checkpoint['prior_manifest_sha256'],
    'frozen_input_evidence_hashes_unchanged': len(frozen),
    'frozen_backlog_evidence_hashes_unchanged': len(backlog_frozen),
    'frozen_controls_evidence_hashes_unchanged': len(controls_manifest),
    'production_observed_files_unchanged': len(observed),
    'production_observation_limits': 'No additions/removals in observed directory; not atomic or full user-data audit; symlinks not followed',
    'backlog_ids': len(ids), 'local_doc_links': links, 'python_syntax_files': len(syntax),
    'android_runtime_sources_matched': android_sources, 'pending_jobs': [],
    'viewed_final_captures': ['qemu-v3/' + n + '.png' for n in ['body-limit-scroll', 'event-utc-controls', 'multiple-alarms-no-delivery']],
    'not_verified': ['independent review', 'organizer persistence/scheduler/delivery/sound/background service',
                     'complete process teardown/IPC/authority isolation', 'Android APK/install/runtime',
                     'Windows/Linux runtime', 'new installed Builder/launcher or updated Preview package',
                     'prior Preview separate guest window visual', 'QEMU guest warm reset',
                     'public input ABI/IME/graphemes/bidi/full Unicode font',
                     'production Security/password manager/Mind', 'exact physical device/boot/recovery/modem/RF',
                     'Lite qualification', 'full U-01..U-46 completion'],
    'source_hashes': {n: digest(root / n) for n in sorted(source_names)},
    'evidence_hashes': {str(p.relative_to(stage)): digest(p) for p in evidence_paths},
    'excluded_evidence': 'Symlinks, __pycache__, self-referential final manifest and later roundtrip record; includes retained failures/backups/intermediates, not all entries are final acceptance',
}
with result_path.open('x') as stream:
    stream.write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(f'PASS {len(before)} baseline files, {len(changed)} expected edits, {len(added)} new runtime files')
print(f'PASS {len(names)} fixture files byte-identical; protected artifacts/decisions/layout unchanged')
print(f'PASS frozen input={len(frozen)}, backlog={len(backlog_frozen)}, controls={len(controls_manifest)}; observed production={len(observed)}')
print(f'PASS 46 backlog IDs, {links} local links, {len(syntax)} Python syntax files; final log markers and Android source identity')
print(f'Saved {len(source_names)} source hashes and {len(evidence_paths)} evidence hashes; NOT published; backlog NOT complete')
