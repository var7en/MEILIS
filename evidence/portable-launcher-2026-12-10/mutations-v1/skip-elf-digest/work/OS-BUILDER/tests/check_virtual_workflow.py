"""Exercise discovery, digest rejection and the real portable launcher on private copies only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import select
import signal
import shutil
import subprocess
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('fixture', type=Path)
args = parser.parse_args()
sys.path[:0] = [str(root/'system/virt-armv7'), str(root/'OS-BUILDER/src-tauri/src/builders')]
import image
import phone_project
import virtual_workflow as workflow

elf = args.fixture.resolve()/'meilis.elf'
digest = hashlib.sha256(elf.read_bytes()).hexdigest()
tag = re.search(b'MEILUI01[0-9a-f]{64}', elf.read_bytes())[0].decode()
qemu, checks = workflow.discover()
assert qemu and all(c['ready'] for c in checks), checks
print('PASS local discovery:', json.dumps(checks), flush=True)
with tempfile.TemporaryDirectory(prefix='meilis-workflow-', dir='/private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/opencode') as td:
    work = Path(td)
    install = work/'install'
    install.mkdir()
    assert workflow.installed(install) is None
    target = install/(digest+'.elf')
    shutil.copyfile(elf, target)
    (install/'active').write_text(digest+'\n')
    assert workflow.installed(install)['sha256'] == digest
    target.write_bytes(b'bad')
    assert workflow.installed(install) is None
    target.unlink();target.symlink_to(elf)
    assert workflow.installed(install) is None
    target.unlink();shutil.copyfile(elf, target)
    (install/'active').write_text('../outside')
    assert workflow.installed(install) is None
    print('PASS installed digest, corruption, symlink and malformed marker rejection', flush=True)
    bundle = phone_project.portable(work, elf, digest, tag)
    unpack = work/'portable with spaces, comma'
    with zipfile.ZipFile(bundle) as archive:
        assert archive.getinfo('Start.command').external_attr >> 16 & 0o111
        archive.extractall(unpack)
    assert hashlib.sha256((unpack/'meilis.elf').read_bytes()).hexdigest() == digest
    launcher = unpack/'start.py'
    env = {**os.environ, 'PATH': str(qemu.parent)+':/usr/bin:/bin'}
    proc = subprocess.Popen([sys.executable, '-I', str(launcher), '--check'], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, start_new_session=True)
    output = b''
    try:
        while b'meilis> ' not in output:
            ready, _, _ = select.select([proc.stdout], [], [], 10)
            assert ready, 'console boot timeout'
            chunk = os.read(proc.stdout.fileno(), 65536)
            assert chunk, 'guest exited before boot'
            output += chunk
        proc.stdin.write(b'adaptive\n');proc.stdin.flush()
        while b'service 6 local' not in output:
            ready, _, _ = select.select([proc.stdout], [], [], 10)
            assert ready, 'adaptive reply timeout'
            chunk = os.read(proc.stdout.fileno(), 65536)
            assert chunk, 'guest exited before adaptive reply'
            output += chunk
    finally:
        os.killpg(proc.pid, signal.SIGTERM)
        tail, errors = proc.communicate(timeout=5)
        output += tail
    assert b'MEILIS VIRTUAL BOOT OK' in output, (output, errors)
    assert b'service 6 local' in output, output
    disk = unpack/'desktop.raw'
    assert disk.stat().st_size == 5632
    before = disk.read_bytes()
    (unpack/'meilis.elf').write_bytes(b'corrupt')
    bad = subprocess.run([sys.executable, '-I', str(launcher), '--check'], capture_output=True, env=env, timeout=10)
    assert bad.returncode and 'Образ повреждён' in bad.stderr.decode()
    assert disk.read_bytes() == before
    shutil.copyfile(elf, unpack/'meilis.elf')
    disk.write_bytes(b'not a settings volume')
    bad = subprocess.run([sys.executable, '-I', str(launcher), '--check'], capture_output=True, env=env, timeout=10)
    assert bad.returncode and 'Старые данные оставлены' in bad.stderr.decode()
    assert disk.read_bytes() == b'not a settings volume'
    print('PASS portable archive/permissions/headless boot, spaces+comma path, digest/disk fail-closed', flush=True)
print('RESULT: Builder discovery/installation/portable workflow PASS; no installed app or user storage used')
