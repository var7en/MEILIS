"""Copied actual crate, baseline mechanically extracted original read expression only."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1]
name=sys.argv[1];assert name in ['host-baseline-v1','host-final-v1','host-final-v2'];out=stage/name;out.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
names=set(json.loads((stage/'baseline.json').read_text()))
if name!='host-baseline-v1':names.add('OS-BUILDER/src-tauri/src/builders/resume_tests.rs')
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:
    names.update(str(p.relative_to(root)) for p in (root/directory).rglob('*') if p.is_file())
source=out/'source-inputs'
for n in sorted(names):
    dest=source/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,dest)
if name=='host-baseline-v1':
    dest=source/'OS-BUILDER/src-tauri/src/builders/resume_tests.rs';shutil.copyfile(stage/'resume_tests.rs',dest)
    mod=dest.with_name('virtual_machine.rs');text=mod.read_text()
    original='''        let file=fs::read(root.join("last-screen.json")).map_err(|_|"Сначала соберите экран в конструкторе MEILIS.".to_string())?;
        let mut last:Value=serde_json::from_slice(&file).map_err(message("Ошибка снимка"))?;'''
    assert text.count(original)==1
    helper='''\nfn read_resume_receipt(path: &Path) -> Result<Value, String> {
    let file=fs::read(path).map_err(|_|"Сначала соберите экран в конструкторе MEILIS.".to_string())?;
    serde_json::from_slice(&file).map_err(message("Ошибка снимка"))
}
#[cfg(test)]
#[path = "resume_tests.rs"]
mod resume_tests;
'''
    mod.write_text(text+helper)
    (out/'baseline-extraction.json').write_text(json.dumps(dict(original_expression=original,injected_helper=helper,resume_unchanged=True,extraction_only_not_runtime_launch=True),ensure_ascii=False,indent=2)+'\n')
hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
work=out/'work';shutil.copytree(source,work);temp=out/'temp';temp.mkdir()
env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(stage/'cargo-target'),TMPDIR=str(temp)+'/',PYTHONDONTWRITEBYTECODE='1')
cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib']
if name=='host-baseline-v1':cmd+=['resume_tests']
cmd+=['--','--test-threads=1'];meta=dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri'),environment={k:env[k] for k in ['PATH','CARGO_NET_OFFLINE','CARGO_TARGET_DIR','TMPDIR','PYTHONDONTWRITEBYTECODE']});(out/'command.json').write_text(json.dumps(meta,indent=2)+'\n')
with (out/'stdout').open('xb') as stdout,(out/'stderr').open('xb') as stderr:r=subprocess.run(cmd,cwd=meta['cwd'],env=env,stdout=stdout,stderr=stderr,timeout=1800)
result=dict(returncode=r.returncode,actual_crate=True,source_files=len(hashes),captured_source_unchanged=all(sha(source/n)==h for n,h in hashes.items()),baseline_extraction_only=name=='host-baseline-v1');(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));print((out/'stdout').read_text()[-14000:]);print((out/'stderr').read_text()[-4000:])
