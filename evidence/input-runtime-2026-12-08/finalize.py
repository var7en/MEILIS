"""One-shot read-only acceptance checks and new runtime-input manifest."""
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
assert not result_path.exists(), 'Use a new manifest path for later work'


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


before = json.loads((stage / 'source-before.json').read_text())
changed = {name for name, old in before.items() if digest(root / name) != old}
expected = {
    'DAILY_PROGRESS.md', 'PROJECT_STATUS.md', 'WORKLOG.md', 'MASTER_ROADMAP.md',
    'UNFINISHED_TASKS.md', 'OS-BUILDER/ROADMAP.md', 'system/virt-armv7/README.md',
    'system/virt-armv7/experiments/organizer/README.md',
    'OS-BUILDER/src-tauri/build.rs', 'OS-BUILDER/src-tauri/src/builders/android.c',
    'system/virt-armv7/early.h', 'system/virt-armv7/keyboard.c',
    'system/virt-armv7/ramfb.c', 'system/virt-armv7/ui/phone.h',
    'system/virt-armv7/ui/tools.h',
}
assert changed == expected, (sorted(changed - expected), sorted(expected - changed))
added = ['system/virt-armv7/ui/' + n for n in [
    'text_entry.h', 'test_text_entry.c', 'test_runtime_host.py', 'test_runtime_input.py']]
assert all(name not in before and (root / name).is_file() for name in added)
prior = root / 'evidence/backlog-development-2026-12-08'
prior_baseline = json.loads((prior / 'baseline.json').read_text())
prior_changes = {name for name, old in prior_baseline.items() if digest(root / name) != old}
allowed_prior = expected | {'OS-BUILDER/src-tauri/src/lib.rs', 'OS-BUILDER/src-tauri/src/builders/virtual_machine.rs'}
assert prior_changes <= allowed_prior, sorted(prior_changes - allowed_prior)
protected = ['system/virt-armv7/build/' + n for n in ['hello.bin', 'longcalc.bin', 'init.img', 'meilis.elf']]
protected += ['system/virt-armv7/ui/layout.h', 'FOUNDATION/MEILIS_USER_DECISIONS.md']
assert all(digest(root / name) == prior_baseline[name] for name in protected)
frozen = json.loads((prior / 'final-verification.json').read_text())['evidence_hashes']
assert all(digest(prior / name) == old for name, old in frozen.items())
controls = root / 'evidence/controls-navigation-2026-12-08'
controls_manifest = json.loads((controls / 'evidence-manifest.json').read_text())
assert all(digest(controls / name) == old['sha256'] for name, old in controls_manifest.items())
production = Path.home() / 'Library/Application Support/org.meilis.osbuilder'
observed = json.loads((prior / 'production-observed-hashes.json').read_text())
current = {str(p.relative_to(production)): digest(p) for p in sorted(production.rglob('*')) if p.is_file() and not p.is_symlink()}
assert current == observed, 'Observed production files changed or paths added/removed'
a, b = stage / 'fixture-v3', stage / 'fixture-v3-repro'
names = {p.name for p in a.iterdir() if p.is_file()}
assert names == {p.name for p in b.iterdir() if p.is_file()}
assert all((a / n).read_bytes() == (b / n).read_bytes() for n in names)
assert len(names) == 23
fixtures = {n: digest(stage / n / 'meilis.elf') for n in ['fixture-v3', 'fixture-v3-repro', 'regression-final']}
assert fixtures['fixture-v3'] == '316267d30c733395a852715d8dbc75ccd17881276fa15c77419a25b25b7b7519'
assert fixtures['regression-final'] == '314b15e3b12fe528e7eab1f8d00238484fa96c899eefb7b8831381ff99af1324'
markers = {
    'host-runtime-fourth.log': ['PASS actual runtime bodies', '200000 transitions'],
    'input-qemu-fifth.log': ['PASS QEMU raw input'],
    'controls-final.log': ['PASS style=2 nav=2'],
    'communications-final.log': ['RESULT: Phone/SMS/settings QEMU PASS'],
    'communications-ram-final.log': ['RESULT: Phone/SMS/settings QEMU PASS'],
    'embedded-final.log': ['RESULT: isolated Builder bundled-source compile/ELF/boot PASS'],
    'android-native-second.log': ['PASS Android companion native compile/link ARM64 and ARMv7; runtime NOT TESTED'],
    'models.log': ['RESULT: isolated input/organizer models PASS'],
    'regression-final.log': ['RESULT: 32/32 QEMU checks plus persistence', 'PASS reproducible program, initial image and ELF'],
}
for name, required in markers.items():
    text = (stage / name).read_text()
    assert all(marker in text for marker in required), name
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
source_names = set(before) | set(added) | set(prior_baseline)
for name in source_names:
    path = root / name
    if path.suffix in {'.md', '.c', '.h', '.py'}:
        path.read_text(encoding='utf-8')
syntax = {root / n for n in source_names if n.endswith('.py')} | set(stage.glob('*.py'))
for path in syntax:
    ast.parse(path.read_text(), filename=str(path))
# The retained Android source copy predates only test/docs edits and its generated layout.
runtime = root / 'system/virt-armv7'
android = stage / 'android-native-second/source'
for path in runtime.rglob('*'):
    rel = path.relative_to(runtime)
    if path.is_file() and path.suffix in {'.c', '.h', '.S', '.ld'} and 'build' not in rel.parts and rel != Path('ui/layout.h'):
        assert digest(path) == digest(android / rel), str(rel)
assert digest(root / 'OS-BUILDER/src-tauri/src/builders/android.c') == digest(android / 'android.c')
evidence_paths = [p for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and p != result_path and '__pycache__' not in p.parts]
manifest = {
    'observed_at_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Final isolated runtime-input acceptance; not publication, hardware qualification or independent security review',
    'source_before_files': len(before), 'source_before_changes': sorted(changed),
    'new_runtime_files': added,
    'protected_hashes': {n: digest(root / n) for n in protected},
    'fixture_elf_hashes': fixtures,
    'fixture_byte_identical_regular_files': len(names),
    'reproducibility_limits': 'Fixed local toolchain/profile; all-apps fixture layout differs from canonical-layout regression',
    'final_log_marker_checks': markers,
    'frozen_backlog_evidence_hashes_unchanged': len(frozen),
    'frozen_controls_evidence_hashes_unchanged': len(controls_manifest),
    'production_observed_files_unchanged': len(observed),
    'production_observation_limits': 'No additions in observed directory; not atomic or full user-data audit; symlinks not followed',
    'backlog_ids': len(ids), 'local_doc_links': links, 'python_syntax_files': len(syntax),
    'pending_jobs': [],
    'not_verified': ['independent review', 'Android runtime/APK install', 'Windows/Linux runtime', 'Preview separate guest window visual', 'new input in prior Preview package', 'organizer UI/persistence/delivery', 'public input ABI/IME/graphemes/bidi/full Unicode font', 'production Security/password manager/Mind', 'exact physical hardware/boot/recovery/modem/RF', 'full U-01..U-46 completion'],
    'source_hashes': {n: digest(root / n) for n in sorted(source_names)},
    'evidence_hashes': {str(p.relative_to(stage)): digest(p) for p in evidence_paths},
    'excluded_evidence': 'Symlinks, __pycache__, this self-referential result; includes retained failed attempts/backups/intermediate outputs, not all entries are final acceptance',
}
with result_path.open('x') as stream:
    stream.write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(f'PASS {len(before)} baseline files, {len(changed)} expected edits, {len(added)} new runtime files')
print(f'PASS all {len(names)} fixture files byte-identical; protected artifacts/decisions/layout unchanged')
print(f'PASS {len(frozen)} backlog and {len(controls_manifest)} controls frozen evidence hashes; {len(observed)} observed production files unchanged')
print(f'PASS 46 backlog IDs, {links} local links, {len(syntax)} Python syntax files, all final log markers')
print(f'Saved {len(source_names)} source hashes and {len(evidence_paths)} evidence hashes; NOT published; backlog NOT complete')
