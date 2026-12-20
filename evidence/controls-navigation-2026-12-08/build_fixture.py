"""Build a private all-apps controls fixture without modifying canonical layout/artifacts."""
from pathlib import Path
import json
import shutil
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
out = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'system/virt-armv7'))
sys.path.insert(0, str(root / 'OS-BUILDER/src-tauri/src/builders'))
import image
import phone_project

config = json.loads((root / 'evidence/settings-readiness-2026-12-07/device-final/config.json').read_text())
target = out / 'fixture'
target.mkdir(exist_ok=False)
with tempfile.TemporaryDirectory(prefix='meilis-controls-build-', dir=out) as td:
    guest = Path(td) / 'guest'
    shutil.copytree(root / 'system/virt-armv7', guest, ignore=shutil.ignore_patterns('build', '__pycache__'))
    image.ROOT = guest
    (guest / 'ui/layout.h').write_text(phone_project.header(config))
    image.build(target, screen_volume=True)
(target / 'config.json').write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n')
print('PASS isolated all-apps fixture build; canonical layout and ELF untouched', flush=True)
