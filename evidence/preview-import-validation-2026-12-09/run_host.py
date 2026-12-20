"""Fresh copy, offline Cargo test runner; never executes the application or ignored workflows."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

stage=Path(__file__).resolve().parent
root=stage.parents[1]
name=sys.argv[1]
assert name in ['host-baseline','host-final-v1','host-final-v2']
out=stage/name
out.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
baseline=json.loads((stage/'baseline.json').read_text())
names=set(baseline)|{'OS-BUILDER/src-tauri/src/builders/phone_import_tests.rs'}
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:
    names.update(str(p.relative_to(root)) for p in (root/directory).rglob('*') if p.is_file())
source=out/'source-inputs'
for n in sorted(names):
    dest=source/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/n,dest)
hashes={n:sha(source/n) for n in sorted(names)}
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
work=out/'work'
shutil.copytree(source,work)
temp=out/'temp';temp.mkdir()
env=os.environ.copy()
env.update(PATH=str(Path.home()/'.cargo/bin')+':'+env.get('PATH',''),CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(stage/'cargo-target'),TMPDIR=str(temp)+'/',PYTHONDONTWRITEBYTECODE='1')
cargo=str(Path.home()/'.cargo/bin/cargo')
cmd=[cargo,'test','--locked','--offline','--lib']
if name=='host-baseline':cmd+=['import_tests']
cmd+=['--','--test-threads=1']
(out/'command.json').write_text(json.dumps(dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri'),environment={k:env[k] for k in ['PATH','CARGO_NET_OFFLINE','CARGO_TARGET_DIR','TMPDIR','PYTHONDONTWRITEBYTECODE']}),indent=2)+'\n')
with (out/'stdout').open('wb') as stdout,(out/'stderr').open('wb') as stderr:
    run=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=env,stdout=stdout,stderr=stderr,timeout=900)
result=dict(returncode=run.returncode,source_files=len(hashes),source_bytes_unchanged=all(sha(source/n)==h for n,h in hashes.items()),scope='Copied actual crate, offline host unit tests; no ignored guest/GUI/workflows')
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
print((out/'stdout').read_text()[-7000:])
print((out/'stderr').read_text()[-3000:])
