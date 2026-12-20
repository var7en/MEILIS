"""Freeze tested source bytes and publish only after all final gates pass."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

root = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'system/virt-armv7'))
import image

sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
source = evidence / 'regression-final'
output = root / 'system/virt-armv7/build'
baseline = json.loads((evidence / 'baseline.json').read_text())
protected = ['FOUNDATION/MEILIS_USER_DECISIONS.md', 'system/virt-armv7/ui/layout.h']
for name in protected:
    assert sha(root / name) == baseline[name], name
for name in image.ARTIFACTS:
    assert sha(output / name) == baseline['system/virt-armv7/build/' + name], name
checks = {
    'host-rerun-final.log': 'RESULT: four host suites including settings history overflow/cycles PASS',
    'regression-final.log': 'RESULT: 32/32 QEMU checks plus persistence',
    'recheck-final.log': 'RESULT: canonical post-regression console/storage/namespace/all-display recheck PASS',
    'communications-final.log': 'RESULT: Phone/SMS/settings QEMU PASS',
    'ram-final.log': 'RESULT: Phone/SMS/settings QEMU PASS',
    'volume-final.log': 'RESULT: MEILUI01 PASS',
    'apps-final.log': 'RESULT: bundled apps/actions/offline-store removal-and-restore PASS',
    'games-final.log': 'RESULT: MEILIS GAMES PASS',
    'embedded-final.log': 'RESULT: isolated Builder bundled-source compile/ELF/boot PASS',
    'workflow-rerun-final.log': 'RESULT: Builder discovery/installation/portable workflow PASS',
    'builder-rust-rerun-final.log': 'test result: ok. 9 passed; 0 failed; 1 ignored',
    'real-projects-final.log': 'test result: ok. 1 passed; 0 failed',
    'desktop-rust-rerun-final.log': 'test result: ok. 7 passed; 0 failed',
    'frontend-rerun-final.log': '✓ built',
    'python-syntax-final.log': 'PASS Python syntax compileall',
}
for name, marker in checks.items():
    assert marker in (evidence / name).read_text(), name
assert 'PASS reproducible program, initial image and ELF (two clean build directories)' in (evidence/'regression-final.log').read_text()
assert (evidence/'settings-final-contact.png').is_file()
manifest = {}
for folder in ['system/virt-armv7', 'OS-BUILDER/src', 'OS-BUILDER/src-tauri/src', 'OS-BUILDER/tests', 'src']:
    for path in sorted((root/folder).rglob('*')):
        if path.is_file() and not any(p in ('build', '__pycache__', 'target', 'node_modules') for p in path.relative_to(root/folder).parts):
            manifest[str(path.relative_to(root))] = sha(path)
for name in ['OS-BUILDER/src-tauri/build.rs', 'OS-BUILDER/src-tauri/Cargo.toml', 'OS-BUILDER/src-tauri/Cargo.lock', 'OS-BUILDER/package.json', 'OS-BUILDER/package-lock.json', 'Cargo.toml', 'Cargo.lock', *protected]:
    manifest[name] = sha(root/name)
manifest_path = evidence/'source-final.json'
assert not manifest_path.exists(), 'do not replace a frozen manifest'
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
backup = evidence/'previous-published'
backup.mkdir(exist_ok=False)
previous = {}
for name in image.ARTIFACTS:
    shutil.copyfile(output/name, backup/name)
    previous[name] = sha(output/name)
    assert sha(backup/name) == previous[name]
image.publish(source, output)
published = {name: sha(output/name) for name in image.ARTIFACTS}
for name in image.ARTIFACTS:
    assert published[name] == sha(source/name), name
record = {
    'date': '2026-12-07', 'source': str(source.relative_to(root)),
    'destination': str(output.relative_to(root)), 'previous': previous, 'published': published,
    'protected': {name: sha(root/name) for name in protected},
    'source_manifest_sha256': sha(manifest_path),
    'fixture_elf_sha256': sha(evidence/'device-final/meilis.elf'),
    'checks_before_publication': checks,
    'post_publication_recheck': 'PENDING',
    'scope': 'QEMU virt-11.1 Cortex-A15 ARMv7; no installed package replacement, physical device, RF, network attachment or user-data migration; Android runtime not tested',
}
(evidence/'publication.json').write_text(json.dumps(record, ensure_ascii=False, indent=2)+'\n')
print(f'PASS {len(checks)} final gates, {len(manifest)} source hashes, protected layout/decisions and verified backup')
print('PASS gated local publication; self-contained ELF replaced last')
print('Working ELF SHA-256:', published['meilis.elf'])
