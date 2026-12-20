"""Check the Builder source inventory and build only the files actually bundled by build.rs.

No user projects, installed applications, devices or published images are changed.
"""
import argparse
from pathlib import Path
import re
import shutil
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=False)
source = root / 'system/virt-armv7'
build_rs = (root / 'OS-BUILDER/src-tauri/build.rs').read_text()
array = build_rs.split('let files = [', 1)[1].split('];', 1)[0]
names = re.findall(r'"([^"]+)"', array)
assert len(names) == len(set(names)), 'duplicate bundled source'
for name in names:
    path = source / name
    assert path.is_file(), name
    if path.suffix in ('.h', '.c', '.S'):
        for include in re.findall(r'^\s*#include\s+"([^"]+)"', path.read_text(), re.M):
            target = (path.parent / include).resolve()
            assert str(target.relative_to(source)) in names, (name, include)
print(f'PASS complete local include closure for {len(names)} Builder inputs', flush=True)
with tempfile.TemporaryDirectory(prefix='embedded-sources-', dir=out.parent) as tmp:
    guest = Path(tmp) / 'guest'
    for name in names:
        dest = guest / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, dest)
    sys.path.insert(0, str(guest))
    import image
    image.build(out)
    image.inspect(out / 'meilis.elf')
    assert image.console_roundtrip(out / 'meilis.elf')
print('RESULT: isolated Builder bundled-source compile/ELF/boot PASS; no publication', flush=True)
