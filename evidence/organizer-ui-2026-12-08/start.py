"""Start an isolated organizer UI stage after verifying the prior checkpoint."""
import hashlib
import json
from pathlib import Path
import shutil
from datetime import datetime, timezone

stage = Path(__file__).resolve().parent
root = stage.parents[1]
previous = root / 'evidence/input-runtime-2026-12-08'
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()
manifest = json.loads((previous / 'final-verification.json').read_text())
for key, base in [('source_hashes', root), ('evidence_hashes', previous)]:
    assert all(digest(base / name) == old for name, old in manifest[key].items()), key
names = set(manifest['source_hashes'])
files = {name: digest(root / name) for name in sorted(names)}
assert not (stage / 'baseline.json').exists()
(stage / 'baseline.json').write_text(json.dumps(files, indent=2) + '\n')
for name in files:
    if (root / name).suffix in {'.md', '.h', '.c', '.py', '.rs'}:
        target = stage / 'before' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, target)
(stage / 'checkpoint.json').write_text(json.dumps({
    'at_utc': datetime.now(timezone.utc).isoformat(),
    'prior_manifest_sha256': digest(previous / 'final-verification.json'),
    'prior_source_hashes_verified': len(manifest['source_hashes']),
    'prior_evidence_hashes_verified': len(manifest['evidence_hashes']),
    'canonical_elf': digest(root / 'system/virt-armv7/build/meilis.elf'),
    'scope': 'RAM-only organizer UI; isolated outputs only; no publication/installation',
}, indent=2) + '\n')
print('PASS prior checkpoint source/evidence hashes; baseline and backups created')
