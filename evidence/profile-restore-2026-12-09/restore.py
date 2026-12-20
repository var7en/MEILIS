"""One-shot offline file-copy restore. SQLite opens only writable analysis clones."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import stat

stage = Path(__file__).resolve().parent
root = stage.parents[1]
assert (stage/'checkpoint.json').exists()
assert not (stage/'restore-result.json').exists()
prior = root/'evidence/builder-preview-2026-12-09'
source = prior/'migration-copies/new-version'
def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()
def inventory(base):
    entries = sorted(base.rglob('*'))
    assert base.is_dir() and not base.is_symlink()
    for p in entries:
        mode = p.lstat().st_mode
        assert stat.S_ISREG(mode) or stat.S_ISDIR(mode), str(p)
        if p.name.endswith('-wal'): assert p.stat().st_size == 0, str(p)
    return {str(p.relative_to(base)): digest(p) for p in entries if p.is_file()}
manifest = json.loads((prior/'final-verification.json').read_text())
prefix = 'migration-copies/new-version/'
expected = {n[len(prefix):]: v for n, v in manifest['evidence_hashes'].items() if n.startswith(prefix)}
assert len(expected) == 56
assert inventory(source) == expected
backup = stage/'private/backup'
restored = stage/'private/restored'
assert not backup.exists() and not restored.exists()
shutil.copytree(source, backup)
assert inventory(backup) == expected
shutil.copytree(backup, restored)
assert inventory(restored) == expected

def semantic(profile, clone):
    assert not clone.exists()
    shutil.copytree(profile, clone)
    db = sqlite3.connect(clone/'metadata.sqlite3')
    try:
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert db.execute('PRAGMA user_version').fetchone() == (2,)
        schema = db.execute('SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name').fetchall()
        names = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        rows = {}
        for name in names:
            quoted = '"'+name.replace('"','""')+'"'
            rows[name] = db.execute('SELECT * FROM '+quoted+' ORDER BY rowid').fetchall()
        return schema, rows
    finally:
        db.close()
a = semantic(backup, stage/'private/analysis-backup')
b = semantic(restored, stage/'private/analysis-restored')
assert a == b
assert len(a[1]) == 7 and sum(map(len, a[1].values())) == 33
for profile in [source, backup, restored]: assert inventory(profile) == expected
production = Path.home()/'Library/Application Support/org.meilis.osbuilder'
assert inventory(production) == json.loads((stage/'production-observed.json').read_text())
result = dict(result='PASS', at_utc=datetime.now(timezone.utc).isoformat(),
              files=56, non_database_files=55, tables=7, rows=33, schema_and_rows_equal=True,
              integrity_check='ok', user_version=2, source_and_backup_and_restored_hashes=expected,
              production_unchanged=True, sqlite_open_scope='Only two writable analysis clones',
              limitation='Offline full-profile file-copy restore only; no live backup, old GUI acceptance, production restore or full rollback qualification')
(stage/'restore-result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k != 'source_and_backup_and_restored_hashes'}, ensure_ascii=False, indent=2))
