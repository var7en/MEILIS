"""Publish only the gated canonical release; retain the previous four artifacts."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'system/virt-armv7'))
import image

evidence = Path(__file__).resolve().parent
source = evidence / 'regression-release'
output = root / 'system/virt-armv7/build'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
manifest = json.loads((evidence / 'source-release.json').read_text())
for name, expected in manifest.items():
    assert sha(root / name) == expected, name
baseline = json.loads((evidence / 'baseline.json').read_text())
decisions = 'FOUNDATION/MEILIS_USER_DECISIONS.md'
assert sha(root / decisions) == baseline[decisions]
assert sha(output / 'meilis.elf') == baseline['system/virt-armv7/build/meilis.elf']
checks = {
    'policy-release.log': 'PASS release source manifest recorded',
    'regression-release.log': 'RESULT: 32/32 QEMU checks plus persistence',
    'recheck-release.log': 'RESULT: canonical post-regression console/storage/namespace/all-display recheck PASS',
    'communications-release.log': 'RESULT: Phone/SMS/settings QEMU PASS',
    'ram-release.log': 'RESULT: Phone/SMS/settings QEMU PASS',
    'volume-release.log': 'RESULT: MEILUI01 PASS',
    'all-apps-release.log': 'RESULT: bundled apps/actions/offline-store removal-and-restore PASS',
    'games-release.log': 'RESULT: MEILIS GAMES PASS',
}
for name, marker in checks.items():
    assert marker in (evidence / name).read_text(), name
backup = evidence / 'previous-published'
backup.mkdir(exist_ok=False)
previous = {}
for name in image.ARTIFACTS:
    shutil.copyfile(output / name, backup / name)
    previous[name] = sha(output / name)
    assert sha(backup / name) == previous[name]
image.publish(source, output)
published = {}
for name in image.ARTIFACTS:
    published[name] = sha(output / name)
    assert published[name] == sha(source / name)
record = {
    'date': '2026-12-07', 'source': str(source.relative_to(root)),
    'destination': str(output.relative_to(root)), 'previous': previous,
    'published': published, 'decisions_unchanged': sha(root / decisions),
    'fixture_elf_sha256': sha(evidence / 'device-release/meilis.elf'),
    'android_build_signature_only': json.loads((evidence / 'android-release/result.json').read_text()),
    'checks_before_publication': checks,
    'post_publication_recheck': 'PENDING',
    'scope': 'QEMU virt-11.1 Cortex-A15 ARMv7; optional Android build/signature only; no physical devices, host bootloader or network attachment',
}
(evidence / 'publication.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
print('PASS gated local publication, backup verified, self-contained ELF replaced last')
print('Working ELF SHA-256:', published['meilis.elf'])
