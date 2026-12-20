"""New-stage copied actual-crate runner. Baseline never invokes original startup."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1]
name=sys.argv[1];assert name in ['host-baseline-v1','host-final-v1'];out=stage/name;out.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
names=set(json.loads((stage/'baseline.json').read_text()))
if name!='host-baseline-v1':names.add('OS-BUILDER/src-tauri/src/builders/startup_tests.rs')
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:
    names.update(str(p.relative_to(root)) for p in (root/directory).rglob('*') if p.is_file())
source=out/'source-inputs'
for n in sorted(names):
    dest=source/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,dest)
if name=='host-baseline-v1':
    dest=source/'OS-BUILDER/src-tauri/src/builders/startup_tests.rs';shutil.copyfile(stage/'startup_tests.rs',dest)
    mod=dest.with_name('virtual_machine.rs');text=mod.read_text()
    expressions=['fs::read(&launch_log).unwrap_or_default()', 'fs::read_to_string(&serial_log).unwrap_or_default()', 'fs::read_to_string(&launch_log).unwrap_or_default()']
    assert all(e in text for e in expressions)
    helper='''
const STARTUP_LOG_LIMIT: usize = 2_000_000;
fn read_startup_log(path: &Path) -> Result<Vec<u8>, String> {
    Ok(fs::read(path).unwrap_or_default())
}
fn read_startup_bytes(mut reader: impl Read) -> Result<Vec<u8>, String> {
    let mut bytes = Vec::new();
    reader.read_to_end(&mut bytes).map_err(message("Could not read the startup log"))?;
    Ok(bytes)
}
fn startup_logs_ready(serial_log: &Path, launch_log: &Path, portrait: bool) -> Result<bool, String> {
    let serial = fs::read_to_string(&serial_log).unwrap_or_default();
    Ok((!portrait || fs::read_to_string(&launch_log).unwrap_or_default().contains("MEILIS FRAME")) && serial.contains("MEILIS VIRTUAL BOOT OK") && serial.contains("meilis> "))
}
#[cfg(test)]
#[path = "startup_tests.rs"]
mod startup_tests;
'''
    mod.write_text(text+helper)
    (out/'baseline-extraction.json').write_text(json.dumps(dict(original_expressions=expressions,injected_helper=helper,start_unchanged=True,no_original_start_invoked=True,reader_shim='unbounded read_to_end equivalent, not an original callable function',fifo_skipped_to_avoid_original_blocking_open=True),indent=2)+'\n')
hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
work=out/'work';shutil.copytree(source,work);temp=out/'temp';temp.mkdir()
env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(stage/'cargo-target'),TMPDIR=str(temp)+'/',PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0')
cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib']
if name=='host-baseline-v1':cmd+=['startup_tests']
cmd+=['--','--test-threads=1']
if name=='host-baseline-v1':cmd+=['--skip','startup_rejects_static_fifo_without_opening']
meta=dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri'),environment={k:env[k] for k in ['PATH','CARGO_NET_OFFLINE','CARGO_TARGET_DIR','TMPDIR','PYTHONDONTWRITEBYTECODE','RUSTUP_AUTO_INSTALL']});(out/'command.json').write_text(json.dumps(meta,indent=2)+'\n')
with (out/'stdout').open('xb') as stdout,(out/'stderr').open('xb') as stderr:r=subprocess.run(cmd,cwd=meta['cwd'],env=env,stdout=stdout,stderr=stderr,timeout=1800)
result=dict(returncode=r.returncode,actual_crate=True,source_files=len(hashes),captured_source_unchanged=all(sha(source/n)==h for n,h in hashes.items()),baseline_extraction_only=name=='host-baseline-v1');(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));print((out/'stdout').read_text()[-16000:]);print((out/'stderr').read_text()[-4000:])
