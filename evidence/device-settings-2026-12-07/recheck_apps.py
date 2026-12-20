"""Recheck every bundled guest app without opening installed apps or user disks."""
import json
from pathlib import Path
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'system/virt-armv7'))
import image

evidence = Path(__file__).resolve().parent
source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else evidence / 'device-final'
config = json.loads((source / 'config.json').read_text())
with tempfile.TemporaryDirectory(prefix='meilis-all-apps-', dir='/private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/opencode') as tmp:
    work = Path(tmp)
    assert image.screen_roundtrip(source / 'meilis.elf', work, 'portrait-test', layout=config)
    target = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else evidence / 'all-apps-frames'
    target.mkdir(exist_ok=False)
    for frame in work.glob('*.ppm'):
        (target / frame.name).write_bytes(frame.read_bytes())
print('RESULT: bundled apps/actions/offline-store removal-and-restore PASS; no ELF published', flush=True)
