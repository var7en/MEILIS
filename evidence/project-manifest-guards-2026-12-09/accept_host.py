"""One-shot repeated copied-crate acceptance and compiled assertion mutant checks."""
import hashlib,json,os,subprocess
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1];out=stage/'host-final-v2'
assert not (out/'acceptance.json').exists()
meta=json.loads((out/'command.json').read_text());env=dict(os.environ,**meta['environment']);cmd=meta['command'];cwd=Path(meta['cwd'])
path=cwd/'src/project_manager/mod.rs';accepted=path.read_text();records=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert accepted==(root/'OS-BUILDER/src-tauri/src/project_manager/mod.rs').read_text()
assert json.loads((out/'result.json').read_text())['returncode']==0 and '43 passed; 0 failed; 1 ignored' in (out/'stdout').read_text()
def run(name,command):
    with (out/(name+'.stdout')).open('xb') as stdout,(out/(name+'.stderr')).open('xb') as stderr:
        p=subprocess.run(command,cwd=cwd,env=env,stdout=stdout,stderr=stderr,timeout=600)
    text=(out/(name+'.stdout')).read_text();errors=(out/(name+'.stderr')).read_text()
    records.append(dict(label=name,command=command,returncode=p.returncode))
    return p.returncode,text,errors
rc,text,errors=run('repeat',cmd);assert rc==0 and '43 passed; 0 failed; 1 ignored' in text
mutants={
 'no-version-check':[('if manifest.schema_version != PROJECT_MANIFEST_VERSION {','if false {')],
 'accept-version-zero':[('if manifest.schema_version != PROJECT_MANIFEST_VERSION {','if manifest.schema_version > PROJECT_MANIFEST_VERSION {')],
 'accept-future-version':[('if manifest.schema_version != PROJECT_MANIFEST_VERSION {','if manifest.schema_version < PROJECT_MANIFEST_VERSION {')],
 'truncate-at-limit':[('reader.take((PROJECT_MANIFEST_LIMIT + 1) as u64)','reader.take(PROJECT_MANIFEST_LIMIT as u64)')],
 'unbounded-read':[('fn decode_project_manifest(reader: impl Read)','fn decode_project_manifest(mut reader: impl Read)'),('reader.take((PROJECT_MANIFEST_LIMIT + 1) as u64)','reader')],
 'reject-exact-boundary':[('if contents.len() > PROJECT_MANIFEST_LIMIT {','if contents.len() >= PROJECT_MANIFEST_LIMIT {')],
 'skip-size-refusal':[('if contents.len() > PROJECT_MANIFEST_LIMIT {','if false {')],
 'skip-id-check':[('if manifest.id != id {','if false {')],
 'skip-open-name-check':[('if manifest.id != project.id || manifest.name != project.name {','if false {')],
 'update-bypasses-loader':[('let (project_dir, _) = safe_project_dir(projects_root, id)?;','let project_dir = projects_root.join(id.to_string());')],
 'delete-bypasses-loader':[('let (source_dir, _) = safe_project_dir(projects_root, id)?;','let source_dir = projects_root.join(id.to_string());')],
 'follow-manifest-symlink':[('    reject_symlink_or_non_file(path)?;\n    let file = fs::File::open(path)','    let file = fs::File::open(path)')],
}
checks={}
try:
    for name,edits in mutants.items():
        changed=accepted
        for old,new in edits:
            assert changed.count(old)==1,(name,old);changed=changed.replace(old,new,1)
        (out/(name+'.rs')).write_text(changed);path.write_text(changed)
        command=cmd[:5]+['project_manager']+cmd[5:]
        rc,text,errors=run('mutant-'+name,command)
        assert rc==101 and 'test result: FAILED.' in text and 'panicked at' in text and 'error[E' not in errors,(name,rc,text[-3000:],errors[-2000:])
        checks[name]=dict(compiled=True,assertion_failure=True,returncode=rc,source_sha256=hashlib.sha256(changed.encode()).hexdigest())
finally:path.write_text(accepted)
rc,text,errors=run('restored',cmd);assert rc==0 and '43 passed; 0 failed; 1 ignored' in text
rc,text,errors=run('production-lib-check',[cmd[0],'check','--locked','--offline','--lib']);assert rc==0
hashes=json.loads((out/'source-hashes.json').read_text())
for n,h in hashes.items():
    assert sha(out/'source-inputs'/n)==h,n
    assert sha(out/'work'/n)==h,n
    assert sha(root/n)==h,n
result=dict(result='PASS',actual_crate=True,tests_passed_per_full_run=43,ignored_guest_workflows=1,full_runs=3,new_manifest_tests=16,baseline_reproduced_assertions=6,compiled_assertion_mutants=checks,production_lib_check=True,source_files=len(hashes),manifest_limit_bytes=65536,max_observed_reader_bytes=65537,sqlite_schema_changed=False,independent_review=False)
(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');(out/'acceptance.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
