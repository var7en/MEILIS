"""One-shot repeats/mutations on captured actual crate; no runtime app launch."""
import hashlib,json,os,subprocess
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1];out=stage/'host-final-v1'
assert not (out/'acceptance.json').exists()
meta=json.loads((out/'command.json').read_text());env=dict(os.environ,**meta['environment']);cmd=meta['command'];cwd=Path(meta['cwd'])
path=cwd/'src/builders/virtual_machine.rs';accepted=path.read_text();records=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert accepted==(root/'OS-BUILDER/src-tauri/src/builders/virtual_machine.rs').read_text()
assert json.loads((out/'result.json').read_text())['returncode']==0 and '68 passed; 0 failed; 1 ignored' in (out/'stdout').read_text()
def run(name,command):
    with (out/(name+'.stdout')).open('xb') as stdout,(out/(name+'.stderr')).open('xb') as stderr:
        p=subprocess.run(command,cwd=cwd,env=env,stdout=stdout,stderr=stderr,timeout=600)
    text=(out/(name+'.stdout')).read_text();errors=(out/(name+'.stderr')).read_text()
    records.append(dict(label=name,command=command,returncode=p.returncode));return p.returncode,text,errors
rc,text,errors=run('repeat',cmd);assert rc==0 and '68 passed; 0 failed; 1 ignored' in text
mutants={
 'truncate-at-limit':[('reader.take((STARTUP_LOG_LIMIT + 1) as u64)','reader.take(STARTUP_LOG_LIMIT as u64)')],
 'unbounded-read':[('fn read_startup_bytes(reader: impl Read)','fn read_startup_bytes(mut reader: impl Read)'),('reader.take((STARTUP_LOG_LIMIT + 1) as u64)','reader')],
 'reject-exact-limit':[('if bytes.len() > STARTUP_LOG_LIMIT {','if bytes.len() >= STARTUP_LOG_LIMIT {')],
 'skip-size-refusal':[('if bytes.len() > STARTUP_LOG_LIMIT {','if false {')],
 'follow-static-symlink':[('''    if !metadata.is_file() || metadata.file_type().is_symlink() {
        return Err("The startup log must be a normal file, not a link.".to_owned());''','''    if false {
        return Err("The startup log must be a normal file, not a link.".to_owned());''')],
 'swallow-read-error':[('.read_to_end(&mut bytes).map_err(message("Could not read the startup log"))?;','.read_to_end(&mut bytes).unwrap_or(0);')],
 'reject-missing-log':[('Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(Vec::new()),','Err(error) if error.kind() == io::ErrorKind::NotFound => return Err("missing".to_owned()),')],
 'skip-frame':[('std::str::from_utf8(&launch).unwrap_or("").contains("MEILIS FRAME")','true')],
 'skip-boot':[('frame && serial.contains("MEILIS VIRTUAL BOOT OK") && serial.contains("meilis> ")','frame && serial.contains("meilis> ")')],
 'skip-prompt':[('frame && serial.contains("MEILIS VIRTUAL BOOT OK") && serial.contains("meilis> ")','frame && serial.contains("MEILIS VIRTUAL BOOT OK")')],
 'lossy-ready':[('let serial = std::str::from_utf8(&serial).unwrap_or("");','let serial = String::from_utf8_lossy(&serial);')],
 'return-before-cleanup':[('Err(error) => break Err(error),','Err(error) => return Err(error),')],
}
checks={}
try:
    for name,edits in mutants.items():
        changed=accepted
        for old,new in edits:
            assert changed.count(old)==1,(name,old);changed=changed.replace(old,new,1)
        (out/(name+'.rs')).write_text(changed);path.write_text(changed)
        command=cmd[:5]+['startup_tests']+cmd[5:]
        if name=='follow-static-symlink':command+=['--skip','startup_rejects_static_fifo_without_opening']
        rc,text,errors=run('mutant-'+name,command)
        assert rc==101 and 'test result: FAILED.' in text and 'panicked at' in text and 'error[E' not in errors,(name,rc,text[-3000:],errors[-2000:])
        checks[name]=dict(compiled=True,assertion_failure=True,returncode=rc,source_sha256=hashlib.sha256(changed.encode()).hexdigest())
finally:path.write_text(accepted)
rc,text,errors=run('restored',cmd);assert rc==0 and '68 passed; 0 failed; 1 ignored' in text
rc,text,errors=run('production-lib-check',[cmd[0],'check','--locked','--offline','--lib']);assert rc==0
hashes=json.loads((out/'source-hashes.json').read_text())
for n,h in hashes.items():
    assert sha(out/'source-inputs'/n)==h,n
    assert sha(out/'work'/n)==h,n
    assert sha(root/n)==h,n
result=dict(result='PASS',actual_crate=True,tests_passed_per_full_run=68,ignored_guest_workflows=1,full_runs=3,new_startup_tests=10,baseline_assertion_failures=6,compiled_assertion_mutants=checks,production_lib_check=True,source_files=len(hashes),log_limit_bytes=2000000,max_observed_reader_bytes=2000001,sqlite_schema_changed=False,independent_review=False,ordering_check='source structural test of existing owned-child kill/wait/error order, no start/SourceDirectory/workflow/QEMU executed',fifo_baseline_and_bypass_mutant='skipped to avoid known original/mutated blocking open; final static FIFO test executed')
(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');(out/'acceptance.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
