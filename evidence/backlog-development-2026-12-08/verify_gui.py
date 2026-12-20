"""Read-only verification of Preview GUI artifacts and the observed production baseline."""
from pathlib import Path
import hashlib
import json
import shutil
import sqlite3
import subprocess
from datetime import datetime, timezone

stage = Path(__file__).resolve().parent
home = Path.home()
production = home / 'Library/Application Support/org.meilis.osbuilder'
preview = home / 'Library/Application Support/org.meilis.osbuilder.preview20261208'
out = stage / 'gui-verification'
out.mkdir(exist_ok=False)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


baseline = json.loads((stage / 'production-observed-hashes.json').read_text())
changed = [name for name, expected in baseline.items()
           if not (production / name).is_file() or digest(production / name) != expected]
assert not changed, changed
current = {str(p.relative_to(production)): digest(p)
           for p in sorted(production.rglob('*')) if p.is_file() and not p.is_symlink()}
added = sorted(set(current) - set(baseline))
assert not added, added
assert current == baseline

project_file = preview / 'projects/1/project.json'
project = json.loads(project_file.read_text())
assert project['id'] == 1 and project['name'] == 'Preview isolated verification 2026-12-08'
assert project_file.resolve().is_relative_to(preview.resolve())
connection = sqlite3.connect((preview / 'metadata.sqlite3').as_uri() + '?mode=ro', uri=True)
try:
    schema = connection.execute("SELECT name, sql FROM sqlite_master WHERE type='table'").fetchall()
    rows = connection.execute('SELECT * FROM projects').fetchall()
    assert len(rows) == 1 and project['name'] in rows[0], rows
finally:
    connection.close()

virtual = preview / 'virtual-armv7'
serials = list(virtual.glob('meilis-builder.*.serial.log'))
assert len(serials) == 1
serial = serials[0]
stem = serial.name.removesuffix('.serial.log')
serial_text = serial.read_text()
assert 'MEILIS VIRTUAL BOOT OK' in serial_text and 'meilis> ' in serial_text
launch = virtual / (stem + '.launch.log')
assert 'MEILIS FRAME 420x732' in launch.read_text()
elfs = list(virtual.glob('*.elf'))
assert len(elfs) == 1 and digest(elfs[0]) == elfs[0].stem
assert elfs[0].stem in launch.read_text()
raw = virtual / (stem + '.raw')
assert raw.is_file() and raw.stat().st_size > 0

processes = subprocess.run(['ps', '-axo', 'pid,ppid,command'], capture_output=True, text=True, check=True)
relevant = [line for line in processes.stdout.splitlines()
            if stem in line or str(stage / 'MEILIS OS Builder Preview.app/Contents/MacOS/meilis-os-builder') in line]
assert any('MEILIS-preview' in line for line in relevant)
assert any('/qemu-system-arm ' in line for line in relevant)
assert all(str(production) not in line for line in relevant)
(out / 'processes.txt').write_text('\n'.join(relevant) + '\n')
(out / 'preview-sqlite-readonly.json').write_text(json.dumps({'schema': schema, 'projects': rows}, ensure_ascii=False, indent=2) + '\n')
for path in [project_file, preview / 'projects/1/config.toml', serial, launch, virtual / (stem + '.build.log'), virtual / 'last-screen.json']:
    shutil.copy2(path, out / path.name)
result = {
    'observed_at_utc': datetime.now(timezone.utc).isoformat(),
    'production_baseline_files_unchanged': len(baseline),
    'production_added_files': added,
    'preview_identifier': preview.name,
    'project_id': project['id'],
    'project_name': project['name'],
    'guest_elf_sha256': digest(elfs[0]),
    'serial_boot': 'PASS',
    'launch_frame': '420x732',
    'gui_guest_window_visual': 'NOT VERIFIED: Computer Use lookup returned cgWindowNotFound',
    'artifacts': {str(p.relative_to(preview)): {'sha256': digest(p), 'bytes': p.stat().st_size}
                  for p in sorted(preview.rglob('*')) if p.is_file() and p.suffix not in {'.sqlite3', '.sqlite3-shm', '.sqlite3-wal'}},
    'limits': 'Read-only snapshot; not crash durability or full machine/user-data audit. Live disk hash may change later. GUI app message alone is not boot evidence.'
}
(out / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(f"PASS GUI project in Preview namespace; read-only SQLite confirms one synthetic project")
print(f"PASS actual guest serial boot and live Preview/QEMU processes; ELF {elfs[0].stem}")
print(f"PASS all {len(baseline)} observed production files unchanged, no added files")
print('Guest window visual verification remains NOT VERIFIED')
