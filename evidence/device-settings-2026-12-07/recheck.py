from pathlib import Path
import importlib.util
import hashlib
import tempfile
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'system/virt-armv7'))
spec = importlib.util.spec_from_file_location('meilis_image', root / 'system/virt-armv7/image.py')
image = importlib.util.module_from_spec(spec)
spec.loader.exec_module(image)
evidence = Path(__file__).resolve().parent
source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else evidence / 'regression-final'
elf = source / 'meilis.elf'
expected = hashlib.sha256(elf.read_bytes()).hexdigest() if len(sys.argv) > 1 else '598e4481d1f75ba8d6b84eb07bc19012351cc78e87840234453672a2eef379ed'
assert hashlib.sha256(elf.read_bytes()).hexdigest() == expected
with tempfile.TemporaryDirectory(prefix='meilis-device-recheck-', dir='/private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/opencode') as td:
    work = Path(td)
    assert image.console_roundtrip(elf)
    assert image.storage_roundtrip(elf, work)
    assert image.namespace_roundtrip(elf, work)
    for mode in image.SCREEN_CAPTURES:
        assert image.screen_roundtrip(elf, work, mode)
assert hashlib.sha256(elf.read_bytes()).hexdigest() == expected
print('RESULT: canonical post-regression console/storage/namespace/all-display recheck PASS; no ELF published', flush=True)
