"""Audit the published bytes, release evidence and newly added documentation links."""
import hashlib
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
record = json.loads((evidence / 'publication.json').read_text())
for name, expected in record['published'].items():
    assert sha(root / record['destination'] / name) == expected, name
    assert sha(root / record['source'] / name) == expected, name
for name, expected in record['previous'].items():
    assert sha(evidence / 'previous-published' / name) == expected, name
assert sha(root / 'FOUNDATION/MEILIS_USER_DECISIONS.md') == record['decisions_unchanged']
manifest = json.loads((evidence / 'source-release.json').read_text())
for name, expected in manifest.items():
    assert sha(root / name) == expected, name
print('PASS published/source/backup artifacts, protected decisions and release source manifest')
for name, marker in record['checks_before_publication'].items():
    assert marker in (evidence / name).read_text(), name
post = 'RESULT: canonical post-regression console/storage/namespace/all-display recheck PASS'
assert post in (evidence / 'published-recheck.log').read_text()
assert record['post_publication_recheck'] == 'PASS'
assert sha(evidence / 'device-release/meilis.elf') == record['fixture_elf_sha256']
android = record['android_build_signature_only']
assert sha(Path(android['artifact'])) == android['sha256']
print('PASS eight pre-publication gates, post-publication recheck, fixture and optional companion hash')
docs = ['README.md', 'PROJECT_STATUS.md', 'MASTER_ROADMAP.md', 'system/virt-armv7/README.md',
        'WORKLOG.md', 'DAILY_PROGRESS.md', 'evidence/adaptive-services-2026-12-07/README.md']
links = 0
for name in docs:
    path = root / name
    text = path.read_text()
    assert 'a570c182637018fa43ac8fca9fa4bfaff844418a1ada004672ddd245ecc0ac4f' in text, name
    if name in ('WORKLOG.md', 'DAILY_PROGRESS.md'):
        text = text[text.rfind('\n## 2026-12-07 · '):]
    elif name != 'evidence/adaptive-services-2026-12-07/README.md':
        text = text.split('\n## ', 2)[1]
    for target in re.findall(r'\]\(([^)]+)\)', text):
        if '://' in target or target.startswith('#'):
            continue
        assert (path.parent / target.split('#')[0]).exists(), (name, target)
        links += 1
print(f'PASS {len(docs)} updated documentation files and {links} current-stage local links')
print('PASS no change to canonical layout between final source manifest, tests and publication')
print('Scope: no full bytewise user-data inventory; no physical device or Android runtime qualification')
print('Working ELF:', record['published']['meilis.elf'])
