"""Audit released bytes and gates; allow only the explicitly recorded README-only delta."""
import argparse
import hashlib
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--record-doc-delta', action='store_true')
args = parser.parse_args()
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
record = json.loads((evidence/'publication.json').read_text())
manifest_path = evidence/'source-final.json'
assert sha(manifest_path) == record['source_manifest_sha256']
manifest = json.loads(manifest_path.read_text())
delta = {}
for name, expected in manifest.items():
    actual = sha(root/name)
    if actual != expected:
        assert name == 'system/virt-armv7/README.md', ('release source changed', name)
        delta[name] = {'at_publication': expected, 'documentation_final': actual}
delta_path = evidence/'documentation-delta.json'
if args.record_doc_delta:
    assert not delta_path.exists(), 'documentation delta already frozen'
    delta_path.write_text(json.dumps(delta, ensure_ascii=False, indent=2)+'\n')
assert delta == json.loads(delta_path.read_text())
print(f'PASS {len(manifest)} frozen source hashes; only explicitly recorded documentation delta ({len(delta)} README)')
for group, folder in [('published', root/record['destination']), ('previous', evidence/'previous-published')]:
    for name, expected in record[group].items():
        assert sha(folder/name) == expected, (group, name)
for name, expected in record['published'].items():
    assert sha(root/record['source']/name) == expected, name
for name, expected in record['protected'].items():
    assert sha(root/name) == expected, name
assert sha(evidence/'device-final/meilis.elf') == record['fixture_elf_sha256']
print('PASS four published/source/backup artifacts, fixture, canonical layout and protected decisions')
for name, marker in record['checks_before_publication'].items():
    assert marker in (evidence/name).read_text(), name
assert record['post_publication_recheck'] == 'PASS'
assert 'RESULT: canonical post-regression console/storage/namespace/all-display recheck PASS' in (evidence/'published-recheck.log').read_text()
print(f"PASS {len(record['checks_before_publication'])} final gates and post-publication recheck")
docs = ['README.md', 'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'system/virt-armv7/README.md',
        'OS-BUILDER/README.md', 'OS-BUILDER/ARCHITECTURE.md', 'OS-BUILDER/ROADMAP.md',
        'WORKLOG.md', 'DAILY_PROGRESS.md', 'evidence/settings-readiness-2026-12-07/README.md']
links = 0
for name in docs:
    path = root/name
    text = path.read_text()
    digest = record['published']['meilis.elf']
    assert digest in text, name
    if name in ('WORKLOG.md', 'DAILY_PROGRESS.md'):
        current = text[text.rfind('\n## 2026-12-07 · '):]
    elif name == 'evidence/settings-readiness-2026-12-07/README.md':
        current = text
    else:
        current = text.split('\n## ', 2)[1]
    for target in re.findall(r'\]\(([^)]+)\)', current):
        if '://' in target or target.startswith('#'):
            continue
        assert (path.parent/target.split('#')[0]).exists(), (name, target)
        links += 1
assert (evidence/'settings-final-contact.png').stat().st_size > 1000
print(f'PASS {len(docs)} current documentation sections, {links} local links and final contact sheet')
print('Scope: verified virtual profile only; installed Builder/shortcut not replaced, no Android runtime or physical/RF qualification')
print('Working ELF:', record['published']['meilis.elf'])
print('RESULT: final settings/readiness release audit PASS')
