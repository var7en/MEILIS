"""One-shot preservation manifest for limited native Preview keyboard evidence."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

stage = Path(__file__).resolve().parent
root = stage.parents[1]
output = stage / 'final-verification.json'
assert not output.exists()
def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()
def inventory(base):
    return {str(p.relative_to(base)): digest(p) for p in sorted(base.rglob('*'))
            if p.is_file() and not p.is_symlink()}
baseline = json.loads((stage/'baseline.json').read_text())
changed = {n for n, v in baseline.items() if digest(root/n) != v}
expected = {'OS-BUILDER/src-tauri/src/builders/preview.m', 'PROJECT_STATUS.md',
            'MASTER_ROADMAP.md', 'UNFINISHED_TASKS.md', 'OS-BUILDER/ROADMAP.md',
            'OS-BUILDER/CHANGELOG.md', 'WORKLOG.md', 'DAILY_PROGRESS.md'}
assert changed == expected, sorted(changed ^ expected)
added = {'OS-BUILDER/tests/native_preview_driver.m', 'OS-BUILDER/tests/test_native_preview.py'}
assert not added.intersection(baseline)
assert all((root/n).is_file() for n in added)
for n in ['WORKLOG.md', 'DAILY_PROGRESS.md']:
    assert (root/n).read_bytes().startswith((stage/'before'/n).read_bytes()), n
protected = ['system/virt-armv7/build/'+n for n in ['hello.bin', 'longcalc.bin', 'init.img', 'meilis.elf']]
protected += ['system/virt-armv7/ui/layout.h', 'FOUNDATION/MEILIS_USER_DECISIONS.md']
assert all(digest(root/n) == baseline[n] for n in protected)
checkpoint = json.loads((stage/'checkpoint.json').read_text())
prior = root/'evidence/builder-preview-2026-12-09'
assert digest(prior/'final-verification.json') == checkpoint['prior_manifest_sha256']
frozen = {}
for directory in ['builder-preview-2026-12-09', 'tile-groups-2026-12-09', 'organizer-ui-2026-12-08', 'input-runtime-2026-12-08', 'backlog-development-2026-12-08']:
    base = root/'evidence'/directory
    m = json.loads((base/'final-verification.json').read_text())
    if 'result' in m:
        assert m['result'] == 'PASS'
    assert all(digest(base/n) == v for n, v in m['evidence_hashes'].items()), directory
    readback = base/'roundtrip-verification.json'
    if readback.exists():
        r = json.loads(readback.read_text())
        field = 'final_manifest_sha256' if directory == 'organizer-ui-2026-12-08' else 'manifest_sha256'
        assert r['result'] == 'PASS' and r[field] == digest(base/'final-verification.json')
    frozen[directory] = dict(manifest_sha256=digest(base/'final-verification.json'), evidence_files=len(m['evidence_hashes']))
base = root/'evidence/controls-navigation-2026-12-08'
m = json.loads((base/'evidence-manifest.json').read_text())
assert all(digest(base/n) == v['sha256'] for n, v in m.items())
frozen[base.name] = dict(manifest_sha256=digest(base/'evidence-manifest.json'), evidence_files=len(m))
production = Path.home()/'Library/Application Support/org.meilis.osbuilder'
observed = json.loads((prior/'production-observed.json').read_text())
assert not any(p.is_symlink() for p in production.rglob('*'))
assert inventory(production) == observed
matrix = json.loads((stage/'matrix-v5/result.json').read_text())
assert matrix['result'] == 'PASS'
assert [(r['name'], r['exit']) for r in matrix['runs']] == [(n, 0) for n in ['runtime', 'organizer', 'groups', 'organizer-no-volume', 'groups-no-volume']]
source_names = set(baseline) | added
bridge_names = {'OS-BUILDER/src-tauri/src/builders/preview.m'} | added
for run in matrix['runs']:
    name = run['name']
    result = json.loads((stage/'matrix-v5'/name/'result.json').read_text())
    assert result['result'] == 'PASS' and result['guest_test'] and result['mappings'] == 67
    assert result['source_sha256'] == {n: digest(root/n) for n in bridge_names}
    log = (stage/'matrix-v5'/(name+'.log')).read_text()
    assert 'PASS actual QEMU guest assertions through native Display' in log and 'exit=0' in log
native = (stage/'window-v3-diagnostic/native.log').read_text()
assert native.count('EVENT keyDown') == native.count('EVENT keyUp') == 1
assert 'code=0 active=1 key=1 ready=1' in native
assert native.count('data = a;') == 2 and 'down = 1;' in native and 'down = 0;' in native
assert 'EVENT mouseDown' not in native and 'EVENT mouseUp' not in native
assert not json.loads((stage/'window-cleanup-readback.json').read_text())['matching_processes']
backlog = (root/'UNFINISHED_TASKS.md').read_text()
assert re.findall(r'^\| U-(\d\d) \|', backlog, re.M) == [f'{i:02d}' for i in range(1, 47)]
for ident in ['01', '04', '06', '09']:
    assert 'IN_PROGRESS' in next(l for l in backlog.splitlines() if l.startswith(f'| U-{ident} |'))
docs = [root/n for n in expected if n.endswith('.md')] + [stage/'README.md', stage/'HANDOFF.md']
links = 0
for doc in docs:
    for href in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        href = href.split('#', 1)[0]
        if not href or '://' in href or href.startswith('mailto:'):
            continue
        assert (doc.parent/unquote(href)).exists(), (str(doc), href)
        links += 1
for p in [root/n for n in source_names if n.endswith('.py')] + list(stage.glob('*.py')):
    ast.parse(p.read_text(), filename=str(p))
paths = [p for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink()
         and '__pycache__' not in p.parts and p != output]
result = dict(result='PASS', observed_at_utc=datetime.now(timezone.utc).isoformat(),
    scope='Limited source/synthetic-native-to-actual-QEMU checks and preservation; not complete window/physical/package acceptance or release certification',
    baseline_files=len(baseline), changed_baseline_files=sorted(changed), new_source_files=sorted(added),
    protected_hashes={n: digest(root/n) for n in protected}, frozen_evidence_unchanged=frozen,
    production_observed_files_unchanged=len(observed),
    production_limits='Point-in-time regular file paths/hashes only, not atomic/full audit; no production SQLite open',
    native_mappings=67, actual_qemu_matrix=matrix,
    window_observation='Disposable Home/clocks observed; diagnostic tool-generated A AppKit/QMP down/up; no editable target or physical qualification',
    diagnostic_mouse='No mouseDown/up in Display log after background attempts; cause unresolved, not evidence of pointer bridge defect',
    autorepeat='Intentionally suppressed pending owner-preserving guest contract; no synthetic up/down rearm',
    backlog_ids=46, local_doc_links=links,
    not_verified=['physical keyboard/AppKit routing', 'real window fields/EN-RU/organizer/groups/Command/focus/Caps', 'packaged guest acceptance', 'old-package GUI/full profile restore/rollback', 'installed Builder/shortcut replacement', 'organizer/groups persistence/delivery', 'full process/IPC/authority/security', 'independent review', 'Android/Windows/Linux runtime', 'exact hardware/boot/recovery/modem/RF/Lite', 'QEMU warm reset', 'full U-01..U-46 completion'],
    source_hashes={n: digest(root/n) for n in sorted(source_names)},
    evidence_hashes={str(p.relative_to(stage)): digest(p) for p in paths},
    excluded_evidence='Symlinks, __pycache__, this self manifest and later readback; failures retained, not acceptance')
with output.open('x') as f:
    f.write(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(f'PASS {len(source_names)} source/{len(paths)} evidence hashes; six frozen stages; {len(observed)} production paths/hashes')
print(f'PASS matrix 5/5, {links} local links, 46 IDs; window/physical/package gates remain open')
