"""One-shot, baseline-guarded local controls release; not an installed Builder update."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'system/virt-armv7'))
import image

sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
source = evidence / 'regression'
output = root / 'system/virt-armv7/build'
baseline = json.loads((evidence / 'baseline.json').read_text())
expected_delta = {
    'system/virt-armv7/image.py', 'system/virt-armv7/ui/settings.h',
    'system/virt-armv7/ui/panels.h', 'system/virt-armv7/ui/phone.h',
    'system/virt-armv7/ui/test_communications.py',
}
assert {name for name, digest in baseline.items() if sha(root / name) != digest} == expected_delta
for name in expected_delta:
    assert sha(evidence / 'before' / name) == baseline[name], name
protected = ['FOUNDATION/MEILIS_USER_DECISIONS.md', 'system/virt-armv7/ui/layout.h']
for name in protected:
    assert sha(root / name) == baseline[name], name
previous_release = json.loads((root / 'evidence/settings-readiness-2026-12-07/publication.json').read_text())['published']
assert previous_release['meilis.elf'] == baseline['system/virt-armv7/build/meilis.elf']
for name in image.ARTIFACTS:
    assert sha(output / name) == previous_release[name], name
assert sha(source / 'meilis.elf') == '944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
assert sha(evidence / 'fixture/meilis.elf') == 'd864519b0f596830bcd3c7b34b9bc16786b69671eab956a5a426374b28bcc8ea'
checks = {
    'host.log': 'RESULT: four host suites including settings history overflow/cycles PASS',
    'actions.log': 'PASS actual tile action: invalid IDs, all 16384 notification pairs, theme, capability routes; ASan/UBSan',
    'regression.log': 'RESULT: 32/32 QEMU checks plus persistence',
    'recheck.log': 'RESULT: canonical post-regression console/storage/namespace/all-display recheck PASS',
    'controls-final.log': 'RESULT: controls legacy/new QEMU PASS',
    'communications.log': 'RESULT: Phone/SMS/settings QEMU PASS',
    'ram.log': 'RESULT: Phone/SMS/settings QEMU PASS',
    'volume.log': 'RESULT: MEILUI01 PASS',
    'apps.log': 'RESULT: bundled apps/actions/offline-store removal-and-restore PASS',
    'games.log': 'RESULT: MEILIS GAMES PASS',
    'embedded.log': 'RESULT: isolated Builder bundled-source compile/ELF/boot PASS',
    'workflow.log': 'RESULT: Builder discovery/installation/portable workflow PASS',
    'builder-rust.log': 'test result: ok. 9 passed; 0 failed; 1 ignored',
    'real-projects-final.log': 'test result: ok. 1 passed; 0 failed',
    'desktop-rust.log': 'test result: ok. 7 passed; 0 failed',
    'frontend.log': '✓ built',
    'python-syntax-final.log': 'PASS Python syntax compile:',
}
for name, marker in checks.items():
    assert marker in (evidence / name).read_text(), name
assert 'PASS reproducible program, initial image and ELF (two clean build directories)' in (evidence / 'regression.log').read_text()
controls = (evidence / 'controls-final.log').read_text()
for style in range(3):
    for nav in range(3):
        assert f'PASS style={style} nav={nav}:' in controls
assert (evidence / 'controls-contact.png').is_file()
manifest = {}
for folder in ['system/virt-armv7', 'OS-BUILDER/src', 'OS-BUILDER/src-tauri/src', 'OS-BUILDER/tests', 'src']:
    for path in sorted((root / folder).rglob('*')):
        if path.is_file() and not any(p in ('build', '__pycache__', 'target', 'node_modules') for p in path.relative_to(root / folder).parts):
            manifest[str(path.relative_to(root))] = sha(path)
for name in ['OS-BUILDER/src-tauri/build.rs', 'OS-BUILDER/src-tauri/Cargo.toml', 'OS-BUILDER/src-tauri/Cargo.lock', 'OS-BUILDER/package.json', 'OS-BUILDER/package-lock.json', 'Cargo.toml', 'Cargo.lock', *protected]:
    manifest[name] = sha(root / name)
manifest_path = evidence / 'source-final.json'
assert not manifest_path.exists(), 'frozen manifest must not be replaced'
assert not (evidence / 'publication.json').exists()
assert not (evidence / 'previous-published').exists()
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
backup = evidence / 'previous-published'
backup.mkdir(exist_ok=False)
previous = {}
for name in image.ARTIFACTS:
    shutil.copyfile(output / name, backup / name)
    previous[name] = sha(output / name)
    assert sha(backup / name) == previous[name]
image.publish(source, output)
published = {name: sha(output / name) for name in image.ARTIFACTS}
for name in image.ARTIFACTS:
    assert published[name] == sha(source / name), name
record = {
    'date': '2026-12-08', 'source': str(source.relative_to(root)),
    'destination': str(output.relative_to(root)), 'previous': previous, 'published': published,
    'protected': {name: sha(root / name) for name in protected},
    'source_manifest_sha256': sha(manifest_path),
    'fixture_elf_sha256': sha(evidence / 'fixture/meilis.elf'),
    'checks_before_publication': checks,
    'gate_log_sha256': {name: sha(evidence / name) for name in checks},
    'post_publication_recheck': 'PENDING: recorded separately in post-publication.json',
    'scope': 'Local canonical artifacts only; QEMU virt-11.1 Cortex-A15 ARMv7. No installed Builder, shortcuts, user projects/SQLite/disks, physical devices, RF or network attachment changed. Android/Windows/Linux runtime not qualified. No independent review completed.',
}
(evidence / 'publication.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
print(f'PASS {len(checks)} final gates, {len(manifest)} source hashes, five expected baseline changes, protected layout/decisions and verified backup')
print('PASS gated local publication; self-contained ELF replaced last')
print('Working ELF SHA-256:', published['meilis.elf'])
