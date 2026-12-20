"""Verify the locally published controls release without touching user volumes."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
out = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'system/virt-armv7'))
import image

sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
record = json.loads((out / 'publication.json').read_text())
output = root / record['destination']
assert not (out / 'post-publication.json').exists()
for name, digest in record['published'].items():
    assert sha(output / name) == digest, name
for name, digest in record['previous'].items():
    assert sha(out / 'previous-published' / name) == digest, name
for name, digest in record['gate_log_sha256'].items():
    assert sha(out / name) == digest, name
manifest = out / 'source-final.json'
assert sha(manifest) == record['source_manifest_sha256']
for name, digest in json.loads(manifest.read_text()).items():
    assert sha(root / name) == digest, name
with tempfile.TemporaryDirectory(prefix='meilis-controls-published-', dir='/private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/opencode') as td:
    work = Path(td)
    elf = output / 'meilis.elf'
    assert image.console_roundtrip(elf)
    assert image.storage_roundtrip(elf, work)
    assert image.namespace_roundtrip(elf, work)
    for mode in image.SCREEN_CAPTURES:
        assert image.screen_roundtrip(elf, work, mode)
for name, digest in record['published'].items():
    assert sha(output / name) == digest, name
(out / 'post-publication.json').write_text(json.dumps({
    'result': 'PASS', 'checks': ['console', 'storage', 'namespace', *image.SCREEN_CAPTURES],
    'published': record['published'], 'publication_sha256': sha(out / 'publication.json'),
    'source_manifest_sha256': sha(manifest),
    'scope': 'Published canonical artifacts; disposable temporary volumes only; no physical devices or user-data migration',
}, indent=2) + '\n')
print('RESULT: published console/storage/namespace/all-display PASS; source, artifact, gate log and backup hashes verified', flush=True)
