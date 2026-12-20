"""One-shot RAM-only tile-group acceptance/preservation manifest, no release."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

stage=Path(__file__).resolve().parent
root=stage.parents[1]
result_path=stage/'final-verification.json'
assert not result_path.exists(),'Use fresh stage for later work'
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
before=json.loads((stage/'baseline.json').read_text())
changed={n for n,v in before.items() if digest(root/n)!=v}
expected={
 'DAILY_PROGRESS.md','PROJECT_STATUS.md','WORKLOG.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md',
 'OS-BUILDER/ROADMAP.md','system/virt-armv7/README.md',
 'OS-BUILDER/src-tauri/build.rs','OS-BUILDER/src-tauri/src/builders/android.c',
 'system/virt-armv7/ramfb.c','system/virt-armv7/ui/phone.h','system/virt-armv7/ui/tools.h',
 'system/virt-armv7/ui/settings.h','system/virt-armv7/ui/panels.h',
 'system/virt-armv7/ui/test_runtime_host.py','system/virt-armv7/ui/test_organizer_host.py'}
assert changed==expected,(sorted(changed-expected),sorted(expected-changed))
added=['system/virt-armv7/ui/'+n for n in ['tile_groups.h','tile_groups_ui.h','test_tile_groups_host.py','test_tile_groups_input.py']]
assert all(n not in before and (root/n).is_file() for n in added)
for n in ['WORKLOG.md','DAILY_PROGRESS.md']:
    assert (root/n).read_bytes().startswith((stage/'before'/n).read_bytes()),n
checkpoint=json.loads((stage/'checkpoint.json').read_text())
prior=root/'evidence/organizer-ui-2026-12-08'
assert digest(prior/'final-verification.json')==checkpoint['prior_manifest_sha256']
pm=json.loads((prior/'final-verification.json').read_text())
assert before==pm['source_hashes']
frozen_counts={}
for directory in ['organizer-ui-2026-12-08','input-runtime-2026-12-08','backlog-development-2026-12-08']:
    base=root/'evidence'/directory
    m=json.loads((base/'final-verification.json').read_text())
    assert all(digest(base/n)==v for n,v in m['evidence_hashes'].items()),directory
    frozen_counts[directory]=len(m['evidence_hashes'])
base=root/'evidence/controls-navigation-2026-12-08'
m=json.loads((base/'evidence-manifest.json').read_text())
assert all(digest(base/n)==v['sha256'] for n,v in m.items())
frozen_counts[base.name]=len(m)
protected=['system/virt-armv7/build/'+n for n in ['hello.bin','longcalc.bin','init.img','meilis.elf']]
protected+=['system/virt-armv7/ui/layout.h','FOUNDATION/MEILIS_USER_DECISIONS.md']
assert all(digest(root/n)==before[n] for n in protected)
production=Path.home()/'Library/Application Support/org.meilis.osbuilder'
observed=json.loads((stage/'production-observed.json').read_text())
current={str(p.relative_to(production)):digest(p) for p in sorted(production.rglob('*')) if p.is_file() and not p.is_symlink()}
assert current==observed,'Observed production hashes/path set changed'
a,b=stage/'fixture-v3',stage/'fixture-v3-repro'
names={p.name for p in a.iterdir() if p.is_file()}
assert len(names)==23 and names=={p.name for p in b.iterdir() if p.is_file()}
assert all((a/n).read_bytes()==(b/n).read_bytes() for n in names)
fixtures={n:digest(stage/n/'meilis.elf') for n in ['fixture-v3','fixture-v3-repro','regression-v3','embedded-v3']}
assert fixtures['fixture-v3']=='c309d031d1ef90ad8b61e3aeb4712ef23f3818833628a1fc3ad85baa54abaaeb'
assert fixtures['regression-v3']==fixtures['embedded-v3']
markers={
 'groups-host-v3.log':['PASS tile groups actual UI/input','6561 memberships x4 projections','100000 transitions'],
 'input-host-v3.log':['PASS actual runtime bodies','200000 transitions'],
 'organizer-host-v3.log':['PASS actual organizer UI','100000 transitions'],
 'groups-qemu-v5.log':['PASS groups style=0','PASS groups style=1','PASS groups style=2','PASS separate-process cold boot','RESULT: RAM-only system groups QEMU PASS'],
 'groups-ram-v5.log':['PASS groups style=0','PASS groups style=1','PASS groups style=2','PASS separate-process cold boot','RESULT: RAM-only system groups QEMU PASS'],
 'input-qemu-v3.log':['PASS QEMU raw input'],
 'organizer-qemu-v3.log':['PASS QEMU organizer','separate-process cold boot empty'],
 'controls-v3.log':['PASS style=2 nav=2','RESULT: controls legacy/new QEMU PASS'],
 'communications-v3.log':['RESULT: Phone/SMS/settings QEMU PASS'],
 'communications-ram-v3.log':['RESULT: Phone/SMS/settings QEMU PASS'],
 'regression-v3.log':['RESULT: 32/32 QEMU checks plus persistence','PASS reproducible program, initial image and ELF'],
 'embedded-v3.log':['PASS complete local include closure for 57 Builder inputs','RESULT: isolated Builder bundled-source compile/ELF/boot PASS'],
 'android-native-v2.log':['PASS Android companion native compile/link ARM64 and ARMv7; APK/install/ADB/runtime NOT TESTED']}
for n,required in markers.items():
    text=(stage/n).read_text();assert all(m in text for m in required),n
for n,ram in [('groups-qemu-v5',False),('groups-ram-v5',True)]:
    assert json.loads((stage/n/'result.json').read_text())==dict(result='PASS',elf_sha256=fixtures['fixture-v3'],without_volume=ram)
for n in ['input-host-first.log','organizer-host-first.log','groups-qemu.log','groups-qemu-v2.log','groups-qemu-v4.log','groups-ram-v4.log','controls.log','android-native.log']:
    assert (stage/n).stat().st_size,n
backlog=(root/'UNFINISHED_TASKS.md').read_text()
ids=re.findall(r'^\| U-(\d\d) \|',backlog,re.M)
assert ids==[f'{i:02d}' for i in range(1,47)]
for ident in ['01','04','06','09']:
    assert 'IN_PROGRESS' in next(line for line in backlog.splitlines() if line.startswith(f'| U-{ident} |'))
docs=[root/n for n in sorted(expected) if n.endswith('.md')]+[stage/'README.md',stage/'HANDOFF.md']
links=0
for doc in docs:
    for match in re.finditer(r'\]\(([^)]+)\)',doc.read_text()):
        href=match.group(1).split('#',1)[0]
        if not href or '://' in href or href.startswith('mailto:'):continue
        assert (doc.parent/unquote(href)).exists(),(str(doc),href)
        links+=1
source_names=set(before)|set(added)
syntax={root/n for n in source_names if n.endswith('.py')}|set(stage.glob('*.py'))
for p in syntax:ast.parse(p.read_text(),filename=str(p))
for n in source_names:
    if (root/n).suffix in {'.md','.c','.h','.py','.rs'}:(root/n).read_text(encoding='utf-8')
runtime=root/'system/virt-armv7';android=stage/'android-native-v2/source';android_count=0
for p in runtime.rglob('*'):
    rel=p.relative_to(runtime)
    if p.is_file() and p.suffix in {'.c','.h','.S','.ld'} and 'build' not in rel.parts and rel!=Path('ui/layout.h'):
        assert digest(p)==digest(android/rel),str(rel)
        android_count+=1
assert digest(root/'OS-BUILDER/src-tauri/src/builders/android.c')==digest(android/'android.c')
viewed=['groups-qemu-v5/groups-style-0-editor.png','groups-qemu-v5/groups-style-0-rename.png','groups-qemu-v5/groups-style-2-open.png']
assert all((stage/n).is_file() for n in viewed)
paths=[p for p in sorted(stage.rglob('*')) if p.is_file() and not p.is_symlink() and p!=result_path and '__pycache__' not in p.parts]
manifest={
 'result':'PASS','observed_at_utc':datetime.now(timezone.utc).isoformat(),
 'scope':'Isolated RAM-only system tile groups; U-04 IN_PROGRESS, not release, migration, hardware or independent security review',
 'source_before_files':len(before),'source_before_changes':sorted(changed),'new_runtime_files':added,
 'protected_hashes':{n:digest(root/n) for n in protected},'fixture_elf_hashes':fixtures,
 'fixture_byte_identical_regular_files':len(names),'fixture_file_hashes':{n:digest(a/n) for n in sorted(names)},
 'reproducibility_limits':'Fixed local toolchain/profile; all-apps fixture differs from canonical-layout regression',
 'final_log_marker_checks':markers,'frozen_organizer_manifest_sha256':checkpoint['prior_manifest_sha256'],
 'frozen_evidence_hashes_unchanged':frozen_counts,'production_observed_files_unchanged':len(observed),
 'production_observation_limits':'Observed directory hashes and path set, not atomic/full user-data audit; symlinks not followed',
 'backlog_ids':len(ids),'local_doc_links':links,'python_syntax_files':len(syntax),
 'android_runtime_sources_matched':android_count,'viewed_final_captures':viewed,'pending_jobs':[],
 'not_verified':['group persistence/migration/restore','updated installed Builder/launcher/Preview package','independent review/security enforcement','organizer persistence/scheduler/delivery/sound/background service','full process teardown/IPC/authority isolation','Android APK/install/ADB/runtime','Windows/Linux runtime','prior Preview separate guest window visual','QEMU guest warm reset','public input ABI/IME/graphemes/bidi/full Unicode font','production Security/password manager/Mind','exact physical device/boot/recovery/modem/RF','Lite qualification','full U-01..U-46 completion'],
 'source_hashes':{n:digest(root/n) for n in sorted(source_names)},
 'evidence_hashes':{str(p.relative_to(stage)):digest(p) for p in paths},
 'excluded_evidence':'Symlinks, __pycache__, self-referential manifest and later roundtrip record; retained failures/intermediates are not final acceptance'}
with result_path.open('x') as f:f.write(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f'PASS {len(before)} baseline files; {len(changed)} expected edits; {len(added)} new sources; {len(names)} identical fixture files')
print(f'PASS protected/frozen evidence {frozen_counts}; {len(observed)} observed production files/path set')
print(f'PASS 46 IDs, {links} links, {len(syntax)} Python syntax files, final log markers and Android source identity')
print(f'Saved {len(source_names)} source hashes and {len(paths)} evidence hashes; U-04 remains IN_PROGRESS; NOT published')
