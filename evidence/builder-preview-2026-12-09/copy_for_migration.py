"""Copy only observed regular production files; never open the original SQLite."""
import hashlib
import json
from pathlib import Path
import shutil

stage = Path(__file__).resolve().parent
production = Path.home() / 'Library/Application Support/org.meilis.osbuilder'
expected = json.loads((stage / 'production-observed.json').read_text())
def inventory(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(directory.rglob('*')) if p.is_file() and not p.is_symlink()}
assert inventory(production) == expected
assert not any(production.rglob('*-wal')), 'Live WAL requires a different consistent-copy procedure'
assert not any(p.is_symlink() for p in production.rglob('*')), 'Do not follow production links'
private = stage / 'migration-copies'
private.mkdir(exist_ok=False)
original = private / 'original'
original.mkdir()
for name in expected:
    source = production / name
    assert source.is_file() and not source.is_symlink()
    target = original / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
assert inventory(original) == expected
assert inventory(production) == expected
shutil.copytree(original, private / 'new-version')
result = {'result': 'PASS', 'observed_regular_files': len(expected),
          'total_bytes': sum((original / n).stat().st_size for n in expected),
          'method': 'byte copies checked against baseline before/after; original SQLite never opened',
          'limits': 'not an atomic/live backup or full production audit; no WAL or symlinks observed'}
(stage / 'migration-copy-result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
