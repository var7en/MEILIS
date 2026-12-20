"""Read-only final checks; write a new manifest without changing frozen releases."""
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone
from urllib.parse import unquote

stage = Path(__file__).resolve().parent
root = stage.parents[1]
result_path = stage / 'final-verification.json'
assert not result_path.exists()


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


baseline = json.loads((stage / 'baseline.json').read_text())
changed = [name for name, old in baseline.items() if digest(root / name) != old]
expected_changes = {'OS-BUILDER/src-tauri/src/lib.rs', 'OS-BUILDER/src-tauri/src/builders/virtual_machine.rs'}
assert set(changed) == expected_changes, changed
model_dir = root / 'system/virt-armv7/experiments/organizer'
docs = [root / name for name in ['UNFINISHED_TASKS.md', 'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'WORKLOG.md', 'DAILY_PROGRESS.md', 'OS-BUILDER/ROADMAP.md']]
docs += [model_dir / 'README.md', stage / 'README.md']
backlog = docs[0].read_text()
ids = re.findall(r'^\| U-(\d\d) \|', backlog, re.M)
assert ids == [f'{i:02d}' for i in range(1, 47)]
for ident in ['01', '06', '09']:
    row = next(line for line in backlog.splitlines() if line.startswith(f'| U-{ident} |'))
    assert 'IN_PROGRESS' in row
links = 0
for doc in docs:
    for match in re.finditer(r'\]\(([^)]+)\)', doc.read_text()):
        href = match.group(1).split('#', 1)[0]
        if not href or '://' in href or href.startswith('mailto:'):
            continue
        assert (doc.parent / unquote(href)).exists(), (doc, href)
        links += 1
python_files = [model_dir / 'test_models.py', stage / 'verify_gui.py', stage / 'verify_preview.py', Path(__file__)]
for path in python_files:
    ast.parse(path.read_text(), filename=str(path))
production = Path.home() / 'Library/Application Support/org.meilis.osbuilder'
observed = json.loads((stage / 'production-observed-hashes.json').read_text())
current = {str(p.relative_to(production)): digest(p) for p in sorted(production.rglob('*')) if p.is_file() and not p.is_symlink()}
assert current == observed
app = stage / 'MEILIS OS Builder Preview.app'
subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', str(app)], check=True)
for name in ['models-first.log', 'models-repeat.log']:
    assert 'RESULT: isolated input/organizer models PASS' in (stage / name).read_text()
assert '11 passed; 0 failed; 1 ignored' in (stage / 'builder-rust.log').read_text()
assert '1 passed; 0 failed' in (stage / 'real-projects.log').read_text()
assert 'workflow PASS' in (stage / 'portable-workflow-final.log').read_text()
source_paths = {root / name for name in baseline} | set(docs) | {p for p in model_dir.iterdir() if p.is_file()}
source_hashes = {str(p.relative_to(root)): digest(p) for p in sorted(source_paths)}
evidence_paths = {p for p in stage.iterdir() if p.is_file() and p != result_path}
for folder in ['gui-verification', 'models-first', 'models-repeat', 'MEILIS OS Builder Preview.app']:
    evidence_paths.update(p for p in (stage / folder).rglob('*') if p.is_file() and not p.is_symlink())
manifest = {
    'observed_at_utc': datetime.now(timezone.utc).isoformat(),
    'baseline_files': len(baseline),
    'baseline_changes': changed,
    'baseline_unchanged': len(baseline) - len(changed),
    'backlog_ids': len(ids),
    'local_doc_links': links,
    'python_syntax_files': len(python_files),
    'production_observed_files_unchanged': len(observed),
    'preview_local_signature_integrity': 'PASS, ad-hoc not notarized',
    'models_host_repeat': 'PASS; isolated, no runtime integration',
    'source_hashes': source_hashes,
    'evidence_hashes': {str(p.relative_to(stage)): digest(p) for p in sorted(evidence_paths)},
    'excluded_evidence': 'Builder target/cache/private HOME copies and old app directories are not recursively hashed here; original manifests remain separate. Live Preview RAM/disk may change later.',
    'not_verified': ['guest separate window visual', 'independent review', 'installed Builder update', 'full U-01..U-46 completion', 'production storage/security/hardware qualification']
}
result_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(f'PASS {len(baseline)} baseline files: only two expected Builder source changes; canonical ELF/layout/decisions unchanged')
print(f'PASS 46 ordered backlog IDs, {links} local doc links, {len(python_files)} Python syntax files')
print(f'PASS all {len(observed)} observed production files unchanged; Preview local signature integrity')
print(f'Saved {len(source_hashes)} source/doc hashes and {len(evidence_paths)} evidence hashes; full backlog NOT COMPLETE')
