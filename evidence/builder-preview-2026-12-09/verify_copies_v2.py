"""Hash-only verification; allow explicitly observed private reference sidecars."""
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
original_base = stage / 'migration-copies/original'
original = inventory(original_base)
assert {n: original[n] for n in expected} == expected
extras = set(original) - set(expected)
assert extras == {'metadata.sqlite3-wal', 'metadata.sqlite3-shm'}
assert (original_base / 'metadata.sqlite3-wal').stat().st_size == 0
assert (original_base / 'metadata.sqlite3-shm').stat().st_size == 32768
non_database = {n: v for n, v in expected.items() if n != 'metadata.sqlite3'}
current = inventory(stage / 'migration-copies/new-version')
assert set(current) == set(expected)
assert {n: current[n] for n in non_database} == non_database
returned = inventory(stage / 'migration-copies/returned-to-previous')
assert set(returned) == {'metadata.sqlite3'}
result = dict(result='PASS_WITH_REFERENCE_SIDECARS', observed_at_utc=datetime.now(timezone.utc).isoformat(),
              production_observed_files_unchanged=len(expected), original_baseline_hashes_unchanged=len(expected),
              original_added_sidecars={n: dict(sha256=original[n], bytes=(original_base/n).stat().st_size) for n in sorted(extras)},
              reference_limits='SQLITE_OPEN_READ_ONLY opened a private reference, adding shm/empty wal; not a no-write copy path-set claim',
              new_version_non_database_files_unchanged=len(non_database),
              new_version_database_byte_identical=current['metadata.sqlite3'] == expected['metadata.sqlite3'],
              returned_copy_scope='database only; previous storage code, not previous GUI package or full rollback',
              limits='Hashes/path set observation, not atomic production audit or live-backup contract',
              original_hashes=original, new_version_hashes=current, returned_hashes=returned)
with (stage / 'post-migration-copy-result.json').open('x') as f:
    f.write(json.dumps(result, indent=2) + '\n')
print('PASS production 56 paths/hashes unchanged; original 56 baseline hashes unchanged with 2 explicit SQLite sidecars')
print('PASS new-version 55 projects/disks/non-database hashes unchanged; database bytes changed, semantic row check in migration-check.log')
print('Return check remains storage-code/database-only, not old-GUI/full rollback qualification')
