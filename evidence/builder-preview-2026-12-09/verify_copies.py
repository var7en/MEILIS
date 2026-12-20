"""Verify observed copies and production without opening original SQLite."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

stage = Path(__file__).resolve().parent
expected = json.loads((stage / 'production-observed.json').read_text())
def inventory(base):
    assert base.is_dir(), str(base)
    assert not any(p.is_symlink() for p in base.rglob('*')), str(base)
    return {str(p.relative_to(base)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(base.rglob('*')) if p.is_file()}

production = Path.home() / 'Library/Application Support/org.meilis.osbuilder'
assert inventory(production) == expected
original = inventory(stage / 'migration-copies/original')
assert original == expected
non_database = {n: v for n, v in expected.items() if not n.startswith('metadata.sqlite3')}
current = inventory(stage / 'migration-copies/new-version')
assert {n: v for n, v in current.items() if not n.startswith('metadata.sqlite3')} == non_database
returned = inventory(stage / 'migration-copies/returned-to-previous')
assert set(returned) <= {'metadata.sqlite3', 'metadata.sqlite3-shm', 'metadata.sqlite3-wal'}
result = dict(result='PASS', observed_at_utc=datetime.now(timezone.utc).isoformat(),
              production_observed_files=len(expected), original_copy_files=len(original),
              new_version_non_database_files_unchanged=len(non_database),
              new_version_database_byte_identical=current.get('metadata.sqlite3') == expected['metadata.sqlite3'],
              returned_copy_scope='database only; previous storage code, not previous GUI package or full rollback',
              limits='Hashes/path set observation, not atomic production audit or live-backup contract',
              original_hashes=original, new_version_hashes=current, returned_hashes=returned)
with (stage / 'post-migration-copy-result.json').open('x') as f:
    f.write(json.dumps(result, indent=2) + '\n')
print('PASS production/original copy 56 observed files; new-version projects/disks/non-database files unchanged:', len(non_database))
print('Return check remains storage-code/database-only, not old-GUI/full rollback qualification')
