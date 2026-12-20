"""Probe sandbox rules on disposable sentinels; never probe protected user data."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

stage = Path(__file__).resolve().parent
assert (stage/'restore-result.json').exists()
assert not (stage/'isolation-result.json').exists()
probe = stage/'sandbox-probe'
probe.mkdir()
protected = probe/'protected'
protected.mkdir()
sentinel = protected/'sentinel'
sentinel.write_bytes(b'MEILIS disposable sandbox sentinel\n')
original = hashlib.sha256(sentinel.read_bytes()).hexdigest()
allowed = probe/'allowed'
allowed.mkdir()
home = Path.home()
production = home/'Library/Application Support/org.meilis.osbuilder'
def quoted(path): return json.dumps(str(path))
def policy(denied):
    return '\n'.join(['(version 1)', '(allow default)', '(deny network*)',
        '(deny file* (subpath '+quoted(denied)+'))',
        '(deny file-write* (require-all (subpath '+quoted(home)+') (require-not (subpath '+quoted(stage)+'))))'])+'\n'
(stage/'gui-isolation.sb').write_text(policy(production))
(probe/'probe.sb').write_text(policy(protected))
program = '''import errno, pathlib, sys
p=pathlib.Path(sys.argv[1]); allowed=pathlib.Path(sys.argv[2])
for mode in ['rb','wb']:
    try:
        with p.open(mode): pass
    except PermissionError as e:
        assert e.errno in [errno.EPERM,errno.EACCES]
    else: raise AssertionError('sandbox allowed '+mode)
(allowed/'ok').write_bytes(b'private write works')
assert (allowed/'ok').read_bytes()==b'private write works'
print('PASS sentinel read/write denied; private read/write allowed')
'''
p = subprocess.run(['/usr/bin/sandbox-exec','-f',str(probe/'probe.sb'),sys.executable,'-c',program,str(sentinel),str(allowed)],capture_output=True,text=True,timeout=20)
(probe/'stdout.log').write_text(p.stdout)
(probe/'stderr.log').write_text(p.stderr)
assert p.returncode == 0, (p.returncode,p.stdout,p.stderr)
assert hashlib.sha256(sentinel.read_bytes()).hexdigest()==original
result = dict(at_utc=datetime.now(timezone.utc).isoformat(), sentinel_probe='PASS',
    gui_launched=False, old_bundle_copied=False, old_gui_acceptance='BLOCKED/NOT TESTED',
    reason='UI state tool can launch/relaunch an app via LaunchServices, outside sandbox-exec. A sandbox applied only to a shell-launched process would not protect later tool-triggered relaunch. No invariant sandboxed GUI entrypoint established; stop before old GUI launch.',
    limitation='Disposable sentinel validates matching deny rule only, not macOS app sandbox/security qualification or old binary path resolution.',
    file_restore='PASS separately in restore-result.json')
(stage/'isolation-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
