"""Capture the bounded controls/navigation change before editing runtime sources."""
import hashlib
import json
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[2]
out = Path(__file__).resolve().parent
backup = out / 'before'
backup.mkdir(exist_ok=False)
previous = json.loads((root / 'evidence/organizer-foundation-2026-12-08/baseline.json').read_text())
manifest = {}
for name, expected in previous.items():
    path = root / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == expected, name
    manifest[name] = digest
for name in ('system/virt-armv7/ui/settings.h', 'system/virt-armv7/ui/panels.h',
             'system/virt-armv7/ui/phone.h', 'system/virt-armv7/ui/test_communications.py'):
    dest = backup / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / name, dest)
(out / 'baseline.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(f'PASS pre-change baseline: {len(manifest)} hashes, four editable source backups')
