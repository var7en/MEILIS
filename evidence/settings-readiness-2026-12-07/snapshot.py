"""Snapshot touched sources and protected artifacts before the settings readiness pass."""
import hashlib
import json
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[2]
out = Path(__file__).resolve().parent
names = [
    'system/virt-armv7/ui/settings.h', 'system/virt-armv7/ui/phone.h',
    'system/virt-armv7/ui/test_communications.py', 'OS-BUILDER/src-tauri/build.rs',
    'system/virt-armv7/ui/layout.h', 'FOUNDATION/MEILIS_USER_DECISIONS.md',
] + ['system/virt-armv7/build/' + name for name in ('hello.bin','longcalc.bin','init.img','meilis.elf')]
backup = out / 'before'
backup.mkdir(exist_ok=False)
manifest = {}
for name in names:
    path = root / name
    dest = backup / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, dest)
    manifest[name] = hashlib.sha256(path.read_bytes()).hexdigest()
(out / 'baseline.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('PASS snapshot of touched sources, canonical layout, decisions and published artifacts')
