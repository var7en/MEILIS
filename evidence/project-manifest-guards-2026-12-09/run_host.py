"""Copied actual crate only, locked/offline Cargo, no application launch."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1]
name=sys.argv[1];assert name in ['host-baseline-v1','host-final-v1','host-final-v2']
out=stage/name;out.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
names=set(json.loads((stage/'baseline.json').read_text()))
if name!='host-baseline-v1':names.add('OS-BUILDER/src-tauri/src/project_manager/manifest_tests.rs')
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:
    names.update(str(p.relative_to(root)) for p in (root/directory).rglob('*') if p.is_file())
source=out/'source-inputs'
for n in sorted(names):
    dest=source/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,dest)
if name=='host-baseline-v1':
    dest=source/'OS-BUILDER/src-tauri/src/project_manager/manifest_tests.rs';shutil.copyfile(stage/'manifest_tests.rs',dest)
    mod=dest.with_name('mod.rs');mod.write_text(mod.read_text()+'\n#[cfg(test)]\nmod manifest_tests;\n')
hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()}
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
work=out/'work';shutil.copytree(source,work)
temp=out/'temp';temp.mkdir()
env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(stage/'cargo-target'),TMPDIR=str(temp)+'/',PYTHONDONTWRITEBYTECODE='1')
cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib']
if name=='host-baseline-v1':cmd+=['manifest_tests']
cmd+=['--','--test-threads=1']
meta=dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri'),environment={k:env[k] for k in ['PATH','CARGO_NET_OFFLINE','CARGO_TARGET_DIR','TMPDIR','PYTHONDONTWRITEBYTECODE']})
(out/'command.json').write_text(json.dumps(meta,indent=2)+'\n')
with (out/'stdout').open('xb') as stdout,(out/'stderr').open('xb') as stderr:
    r=subprocess.run(cmd,cwd=meta['cwd'],env=env,stdout=stdout,stderr=stderr,timeout=1800)
result=dict(returncode=r.returncode,actual_crate=True,source_files=len(hashes),captured_source_unchanged=all(sha(source/n)==h for n,h in hashes.items()),baseline_only_test_injection=name=='host-baseline-v1')
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));print((out/'stdout').read_text()[-13000:]);print((out/'stderr').read_text()[-3000:])
