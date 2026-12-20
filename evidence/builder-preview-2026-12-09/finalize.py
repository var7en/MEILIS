"""One-shot limited U-01 preservation manifest, not release acceptance."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

stage = Path(__file__).resolve().parent
root = stage.parents[1]
output = stage / 'final-verification.json'
assert not output.exists()
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()
def inventory(base):
    return {str(p.relative_to(base)): digest(p) for p in sorted(base.rglob('*'))
            if p.is_file() and not p.is_symlink()}
baseline = json.loads((stage / 'baseline.json').read_text())
changed = {n for n, v in baseline.items() if digest(root/n) != v}
expected = {'OS-BUILDER/src-tauri/src/storage/mod.rs', 'PROJECT_STATUS.md',
            'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md', 'OS-BUILDER/ROADMAP.md',
            'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md'}
assert changed == expected, sorted(changed ^ expected)
added = 'OS-BUILDER/src-tauri/src/storage/tests.rs'
assert added not in baseline and (root/added).is_file()
for name in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/name).read_bytes().startswith((stage/'before'/name).read_bytes()), name
protected = ['system/virt-armv7/build/'+n for n in ['hello.bin', 'longcalc.bin', 'init.img', 'meilis.elf']]
protected += ['system/virt-armv7/ui/layout.h', 'FOUNDATION/MEILIS_USER_DECISIONS.md']
assert all(digest(root/n) == baseline[n] for n in protected)
checkpoint = json.loads((stage/'checkpoint.json').read_text())
prior = root/'evidence/tile-groups-2026-12-09'
assert digest(prior/'final-verification.json') == checkpoint['prior_manifest_sha256']
prior_roundtrip = json.loads((prior/'roundtrip-verification.json').read_text())
assert prior_roundtrip['result'] == 'PASS'
assert prior_roundtrip['manifest_sha256'] == checkpoint['prior_manifest_sha256']
frozen = {}
for directory in ['tile-groups-2026-12-09', 'organizer-ui-2026-12-08', 'input-runtime-2026-12-08', 'backlog-development-2026-12-08']:
    base = root/'evidence'/directory
    manifest = json.loads((base/'final-verification.json').read_text())
    if 'result' in manifest:
        assert manifest['result'] == 'PASS'
    assert all(digest(base/n) == v for n, v in manifest['evidence_hashes'].items()), directory
    frozen[directory] = dict(manifest_sha256=digest(base/'final-verification.json'), evidence_files=len(manifest['evidence_hashes']))
base = root/'evidence/controls-navigation-2026-12-08'
manifest = json.loads((base/'evidence-manifest.json').read_text())
assert all(digest(base/n) == v['sha256'] for n, v in manifest.items())
frozen[base.name] = dict(manifest_sha256=digest(base/'evidence-manifest.json'), evidence_files=len(manifest))
observed = json.loads((stage/'production-observed.json').read_text())
production = Path.home()/'Library/Application Support/org.meilis.osbuilder'
assert not any(p.is_symlink() for p in production.rglob('*'))
assert inventory(production) == observed
copies = json.loads((stage/'post-migration-copy-result.json').read_text())
assert copies['result'] == 'PASS_WITH_REFERENCE_SIDECARS'
for name, key in [('original', 'original_hashes'), ('new-version', 'new_version_hashes'), ('returned-to-previous', 'returned_hashes')]:
    assert inventory(stage/'migration-copies'/name) == copies[key], name
package = json.loads((stage/'package-result.json').read_text())
assert package['identifier'] == 'org.meilis.osbuilder.preview20261209'
assert package['version'] == '0.3.2'
asbuilt = stage/'builder-target/release/bundle/macos/MEILIS OS Builder Preview 20261209.app'
assert inventory(asbuilt) == json.loads((stage/'builder-as-built-manifest.json').read_text())
assert inventory(stage/'MEILIS OS Builder Preview 20261209.app') == package['test_copy_files']
assert len(package['embedded_source_hashes']) == 57
assert all(digest(root/'system/virt-armv7'/n) == v for n, v in package['embedded_source_hashes'].items())
cli = json.loads((stage/'packaged-cli-result.json').read_text())
assert cli['result'] == 'PASS' and cli['binary_sha256'] == package['binary_sha256']
gui = json.loads((stage/'gui-observation/result.json').read_text())
assert gui['guest_window_visual'] == 'NOT VERIFIED'
assert gui['guest_input_organizer_groups_in_packaged_window'] == 'NOT VERIFIED'
assert all(digest(stage/'gui-observation'/n) == v for n, v in gui['captured_log_hashes'].items())
markers = {
    'rust-tests-v2.log': ['14 passed; 0 failed; 1 ignored'],
    'real-projects.log': ['1 passed; 0 failed'],
    'embedded.log': ['PASS complete local include closure for 57 Builder inputs', 'RESULT: isolated Builder bundled-source compile/ELF/boot PASS'],
    'portable-workflow.log': ['RESULT: Builder discovery/installation/portable workflow PASS'],
    'packaged-cli.log': ['PASS actual packaged binary --prepare-virtual', 'PASS actual packaged binary --check-virtual', 'PASS packaged CLI namespace/boot'],
    'migration-check.log': ['all 7 tables/33 rows preserved; integrity_check=ok', 'PASS previous storage code reopens returned private copy']}
for name, required in markers.items():
    text = (stage/name).read_text()
    assert all(marker in text for marker in required), name
for name in ['rust-tests.log', 'post-migration-first-attempt.log']:
    assert (stage/name).stat().st_size
assert digest(stage/'embedded/meilis.elf') == '6b03548e7715e443e226805f8ad4b89ec43e98b7ddb3abd6e8ef678135385970'
backlog = (root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|', backlog, re.M) == [f'{i:02d}' for i in range(1, 47)]
for ident in ['01', '04', '06', '09']:
    assert 'IN_PROGRESS' in next(line for line in backlog.splitlines() if line.startswith(f'| U-{ident} |'))
docs = [root/n for n in expected if n.endswith('.md')] + [stage/'README.md', stage/'HANDOFF.md']
links = 0
for doc in docs:
    for href in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        href = href.split('#', 1)[0]
        if not href or '://' in href or href.startswith('mailto:'):
            continue
        assert (doc.parent/unquote(href)).exists(), (str(doc), href)
        links += 1
source_names = set(baseline) | {added}
for p in [root/n for n in source_names if n.endswith('.py')] + list(stage.glob('*.py')):
    ast.parse(p.read_text(), filename=str(p))
excluded = {'builder-target', 'migration-target', '__pycache__'}
paths = [p for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink()
         and not excluded.intersection(p.relative_to(stage).parts) and p != output]
paths += [p for p in sorted(asbuilt.rglob('*')) if p.is_file() and not p.is_symlink()]
result = dict(result='PASS', observed_at_utc=datetime.now(timezone.utc).isoformat(),
    scope='Limited U-01 package/CLI/migration-copy preservation checks; guest visual NOT VERIFIED, not release/full rollback/security/hardware qualification',
    baseline_files=len(baseline), changed_baseline_files=sorted(changed), new_source_files=[added],
    protected_hashes={n:digest(root/n) for n in protected}, frozen_evidence_unchanged=frozen,
    production_observed_files_unchanged=len(observed),
    production_limits='Point-in-time regular file hashes/path set, not atomic/full user-data audit; no production SQLite opened by harness',
    migration_result=copies['result'], migration_reference_sidecars=copies['original_added_sidecars'],
    package_identifier=package['identifier'], package_binary_sha256=package['binary_sha256'],
    embedded_sources=57, as_built_signature_exit=package['as_built_signature_exit'],
    test_copy_signature='Local ad-hoc integrity only; not notarization/publisher trust',
    guest_window_visual='NOT VERIFIED', packaged_guest_input_organizer_groups='NOT VERIFIED',
    log_marker_checks=markers, backlog_ids=46, local_doc_links=links,
    not_verified=['native general physical text/modifier/release/focus bridge', 'actual packaged guest visual/input/organizer/groups acceptance', 'old-package GUI/full profile restore/rollback', 'installed Builder/shortcut replacement', 'group/organizer persistence/delivery', 'full process/IPC/authority/security enforcement', 'independent review', 'Android APK/install/ADB/runtime', 'Windows/Linux runtime', 'exact hardware/boot/recovery/modem/RF', 'Lite qualification', 'QEMU guest warm reset', 'full U-01..U-46 completion'],
    source_hashes={n:digest(root/n) for n in sorted(source_names)},
    evidence_hashes={str(p.relative_to(stage)):digest(p) for p in paths},
    excluded_evidence='Cargo builder-target/migration-target caches except preserved as-built bundle; symlinks, __pycache__, self manifest and later readback. Live GUI profile not frozen; snapshots only. Failures retained, not acceptance.')
with output.open('x') as f:
    f.write(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(f'PASS {len(baseline)} baseline, {len(changed)} expected edits, 1 new test source; {len(source_names)} source hashes/{len(paths)} durable evidence hashes')
print(f'PASS protected, five frozen stages, 56 observed production files/path set; {links} links and 46 IDs')
print('Limited manifest saved; U-01 remains IN_PROGRESS; native guest visual/input NOT VERIFIED')
