"""Verify this local virtual release; --freeze records one-shot final evidence manifests."""
import argparse
import hashlib
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--freeze', action='store_true')
args = parser.parse_args()
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
load = lambda path: json.loads(path.read_text())
record = load(evidence / 'publication.json')
manifest_path = evidence / 'source-final.json'
assert sha(manifest_path) == record['source_manifest_sha256']
manifest = load(manifest_path)
delta = {}
for name, expected in manifest.items():
    actual = sha(root / name)
    if actual != expected:
        assert name == 'system/virt-armv7/README.md', ('release source changed', name)
        delta[name] = {'at_publication': expected, 'documentation_final': actual}
assert len(manifest) == 131
assert set(delta) == {'system/virt-armv7/README.md'}
print('PASS 131 frozen source hashes; only declared README documentation delta; runtime code unchanged')
for group, folder in [('published', root / record['destination']), ('previous', evidence / 'previous-published')]:
    for name, expected in record[group].items():
        assert sha(folder / name) == expected, (group, name)
for name, expected in record['published'].items():
    assert sha(root / record['source'] / name) == expected, name
for name, expected in record['protected'].items():
    assert sha(root / name) == expected, name
assert sha(evidence / 'fixture/meilis.elf') == record['fixture_elf_sha256']
print('PASS four canonical staging/published/backup artifacts, all-apps fixture, decisions and layout')
for name, marker in record['checks_before_publication'].items():
    assert sha(evidence / name) == record['gate_log_sha256'][name], name
    assert marker in (evidence / name).read_text(), name
assert len(record['checks_before_publication']) == 17
controls = (evidence / 'controls-final.log').read_text()
for style in range(3):
    for nav in range(3):
        assert f'PASS style={style} nav={nav}:' in controls
post = load(evidence / 'post-publication.json')
assert post['result'] == 'PASS'
assert post['published'] == record['published']
assert post['publication_sha256'] == sha(evidence / 'publication.json')
assert post['source_manifest_sha256'] == sha(manifest_path)
assert post['checks'] == ['console', 'storage', 'namespace', 'screen-test', 'input-test', 'launcher-test', 'portrait-test']
assert 'RESULT: published console/storage/namespace/all-display PASS' in (evidence / 'post-publication.log').read_text()
print('PASS 17 hashed final gates, 9 style/nav combinations and hash-linked post-publication PASS')
backlog = (root / 'UNFINISHED_TASKS.md').read_text()
ids = re.findall(r'^\| (U-\d+) \|', backlog, re.MULTILINE)
assert ids == [f'U-{i:02d}' for i in range(1, 47)]
for ident, status in [('U-02', 'COMPLETED'), ('U-04', 'NOT_STARTED'), ('U-06', 'NOT_STARTED'), ('U-09', 'READY')]:
    row = next(line for line in backlog.splitlines() if line.startswith(f'| {ident} |'))
    assert status in row, row
print('PASS 46 stable backlog IDs; U-02 limited completion, groups/input/organizer remain open')
docs = ['README.md', 'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md',
        'system/virt-armv7/README.md', 'OS-BUILDER/README.md', 'OS-BUILDER/ROADMAP.md',
        'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md',
        'evidence/controls-navigation-2026-12-08/README.md']
future = {evidence / name for name in ['documentation-delta.json', 'documentation-final.json', 'evidence-manifest.json', 'final-audit.log']}
links = 0
for name in docs:
    path = root / name
    text = path.read_text()
    if name in ('WORKLOG.md', 'DAILY_PROGRESS.md'):
        current = text[text.rfind('\n## 2026-12-08 · '):]
    elif name == 'UNFINISHED_TASKS.md' or path.parent == evidence:
        current = text
    else:
        current = text.split('\n## ', 2)[1]
    assert 'controls-navigation-2026-12-08' in current or path.parent == evidence, name
    for target in re.findall(r'\]\(([^)]+)\)', current):
        if '://' in target or target.startswith('#'):
            continue
        dest = (path.parent / target.split('#')[0]).resolve()
        assert dest.exists() or (args.freeze and dest in future), (name, target)
        links += 1
for name in ('controls-contact.png', 'communications-contact.png'):
    assert (evidence / name).stat().st_size > 1000
paths = sorted((root / 'system/virt-armv7').rglob('*.py')) + sorted((root / 'OS-BUILDER/tests').rglob('*.py')) + sorted((root / 'OS-BUILDER/src-tauri/src').rglob('*.py')) + sorted(evidence.glob('*.py'))
for path in paths:
    compile(path.read_bytes(), str(path), 'exec')
print(f'PASS {len(docs)} current documentation sections, {links} local links, contact sheets and {len(paths)} Python syntax files')
doc_manifest = {name: sha(root / name) for name in docs}
delta_path = evidence / 'documentation-delta.json'
docs_path = evidence / 'documentation-final.json'
evidence_path = evidence / 'evidence-manifest.json'
if args.freeze:
    for path in (delta_path, docs_path, evidence_path):
        assert not path.exists(), ('frozen manifest must not be replaced', path)
    delta_path.write_text(json.dumps(delta, ensure_ascii=False, indent=2) + '\n')
    docs_path.write_text(json.dumps(doc_manifest, ensure_ascii=False, indent=2) + '\n')
assert load(delta_path) == delta
assert load(docs_path) == doc_manifest
excluded = {'evidence-manifest.json', 'final-audit.log'}
evidence_manifest = {}
for path in sorted(evidence.rglob('*')):
    if path.is_file() and '__pycache__' not in path.relative_to(evidence).parts:
        name = str(path.relative_to(evidence))
        if name not in excluded:
            evidence_manifest[name] = {'sha256': sha(path), 'bytes': path.stat().st_size}
if args.freeze:
    evidence_path.write_text(json.dumps(evidence_manifest, ensure_ascii=False, indent=2) + '\n')
assert load(evidence_path) == evidence_manifest
print(f'PASS final documentation, README delta and {len(evidence_manifest)} evidence files including failed attempts/backup')
print('Scope: local QEMU virt-11.1 Cortex-A15 ARMv7 only; installed Builder/shortcut/user data not replaced; no physical/RF or Android/Windows/Linux runtime qualification; no independent review')
print('Working ELF:', record['published']['meilis.elf'])
print('RESULT: final controls/navigation release audit PASS')
