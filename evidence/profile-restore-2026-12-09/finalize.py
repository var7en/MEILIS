"""Finalize once; preserve prior frozen manifests and protected source bytes."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

stage=Path(__file__).resolve().parent
root=stage.parents[1]
assert not (stage/'final-verification.json').exists()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(base):
    assert not any(p.is_symlink() for p in base.rglob('*'))
    return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
assert json.loads((stage/'restore-result.json').read_text())['result']=='PASS'
assert json.loads((stage/'isolation-result.json').read_text())['gui_launched'] is False
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
    assert inventory(base)==json.loads((stage/(name+'-observed.json')).read_text())
changed={'PROJECT_STATUS.md','MASTER_ROADMAP.md','UNFINISHED_TASKS.md','OS-BUILDER/ROADMAP.md','OS-BUILDER/CHANGELOG.md','WORKLOG.md','DAILY_PROGRESS.md'}
baseline=json.loads((stage/'baseline.json').read_text())
for n,h in baseline.items():
    if n not in changed: assert sha(root/n)==h,n
prior=root/'evidence/preview-keyboard-2026-12-09'
m=json.loads((prior/'final-verification.json').read_text())
for n,h in m['evidence_hashes'].items(): assert sha(prior/n)==h,n
processes=subprocess.check_output(['ps','-axo','pid,ppid,command'],text=True)
matches=[s for s in processes.splitlines() if any(k in s for k in ['meilis-os-builder','qemu-system-arm','/MEILIS-preview'])]
assert not matches,matches
(stage/'cleanup-readback.json').write_text(json.dumps(dict(at_utc=datetime.now(timezone.utc).isoformat(),matching_processes=matches,result='PASS'),indent=2)+'\n')
entry='''\n## 2026-12-09 — Private profile restore rehearsal\n\n- PASS offline full-profile file-copy backup→restore: 56 hashes/55 non-DB files; schema/7 tables/33 rows/integrity_check=ok/user_version=2 on writable analysis clones only. Frozen and production SQLite not opened.\n- Own Preview 58753/helper 53900 closed by identity-matched SIGTERM; helper child QEMU 53912 absent, ps readback has no Builder/helper/QEMU. No GUI tool post-close relaunch. User apps untouched.\n- Disposable sentinel sandbox read/write denial PASS, private read/write allowed. Old-GUI persistent isolation not proved because GUI tool may LaunchServices-relaunch outside shell sandbox. Old installed bundle NOT LAUNCHED; acceptance BLOCKED/NOT TESTED, not full rollback/live backup.\n- Production 56 paths/hashes, installed inventory, protected sources/canonical ELF and frozen keyboard evidence unchanged. U-01/U-36 IN_PROGRESS; authority/storage/hardware gates retained. Independent child review unavailable (session lookup errors), no install/commit/push/publication/ADB/RF.\n- Evidence: evidence/profile-restore-2026-12-09/README.md. Next: bounded private host-only ownership/lifecycle model; no normative ABI adoption.\n'''
receipts={}
for name in ['WORKLOG.md','DAILY_PROGRESS.md']:
    p=root/name
    before=p.read_bytes()
    with p.open('ab') as f: f.write(entry.encode())
    assert p.read_bytes().startswith(before)
    receipts[name]=dict(prefix_bytes=len(before),prefix_sha256=hashlib.sha256(before).hexdigest())
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),scope='Offline private profile file restore only; old GUI BLOCKED/NOT TESTED',
    source_hashes={n:sha(root/n) for n in baseline},
    evidence_hashes={n:h for n,h in inventory(stage).items() if not n.startswith('before/')},
    append_receipts=receipts,production_files=56,installed_unchanged=True)
p=stage/'final-verification.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for n,h in result['source_hashes'].items(): assert sha(root/n)==h,n
for n,h in result['evidence_hashes'].items(): assert sha(stage/n)==h,n
roundtrip=dict(result='PASS',manifest_sha256=sha(p),source_files=len(result['source_hashes']),evidence_files=len(result['evidence_hashes']))
(stage/'roundtrip-verification.json').write_text(json.dumps(roundtrip,indent=2)+'\n')
print(json.dumps(roundtrip,indent=2))
