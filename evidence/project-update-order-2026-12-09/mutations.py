"""Compiled, assertion-detected ordering/rollback mutants; fresh directories."""
import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'mutations-v1';out.mkdir(exist_ok=False)
source=s/'host-v1/source-inputs';hashes=json.loads((s/'host-v1/source-hashes.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert all(sha(source/n)==h for n,h in hashes.items())
n='OS-BUILDER/src-tauri/src/project_manager/mod.rs';text=(source/n).read_text();begin=text.index('pub fn update(');end=text.index('\npub fn delete(',begin);body=text[begin:end]
write='    write_project_files(&project_dir, &manifest)?;\n'
start='    let transaction = connection\n'
log='    record_operation(\n        &transaction,\n        "project.update",\n        &input.name,\n    )?;\n'
commit='    transaction\n        .commit()\n        .map_err(|error| format!("Could not commit project update: {error}"))?;\n'
assert body.count(write)==body.count(start)==body.count(log)==body.count(commit)==1
m=[]
def move_write_before(marker):
 t=body.replace(write,'');assert t.count(marker)==1;return t.replace(marker,write+marker)
m.append(('write-before-transaction',move_write_before(start),'active_transaction_preserves_files','rejected update changed project files'))
m.append(('write-before-metadata',move_write_before('    let changed = transaction\n'),'query_only_preserves_files','rejected update changed project files'))
m.append(('write-before-log',move_write_before(log),'log_rejection_preserves_files_and_rolls_back_row','rejected update changed project files'))
m.append(('ignore-row-count',body.replace('if changed != 1 {','if changed > 1 {'),'update_ignore_preserves_files','SQLite rejection must be returned'))
m.append(('skip-operation-log',body.replace(log,''),'log_rejection_preserves_files_and_rolls_back_row','SQLite rejection must be returned'))
m.append(('skip-file-write',body.replace(write,''),'success_commits_row_files_and_one_log','assertion'))
m.append(('drop-instead-of-commit',body.replace(commit,'    drop(transaction);\n'),'success_commits_row_files_and_one_log','assertion'))
m.append(('early-commit',body.replace(commit,'').replace(write,commit+write),'file_guard_failure_rolls_back_staged_database','rejected update changed logical database'))
records=[]
for name,mutated,test,expected in m:
 assert mutated!=body;folder=out/name;folder.mkdir();work=folder/'work';shutil.copytree(source,work);p=work/n;p.write_text(text[:begin]+mutated+text[end:]);shutil.copyfile(p,folder/'mutated-mod.rs');temp=folder/'temp';temp.mkdir()
 env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),TMPDIR=str(temp)+'/',RUSTUP_AUTO_INSTALL='0')
 cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib','project_manager::update_tests::'+test,'--','--exact','--test-threads=1'];meta=dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri'),environment={k:env[k] for k in ['CARGO_NET_OFFLINE','CARGO_TARGET_DIR','TMPDIR','RUSTUP_AUTO_INSTALL']});(folder/'command.json').write_text(json.dumps(meta,indent=2)+'\n')
 with (folder/'stdout').open('xb') as stdout,(folder/'stderr').open('xb') as stderr:p=subprocess.run(cmd,cwd=meta['cwd'],env=env,stdout=stdout,stderr=stderr,timeout=1800)
 stdout=(folder/'stdout').read_text();stderr=(folder/'stderr').read_text();compiled='could not compile' not in stderr and 'Finished `test`' in stderr;detected=p.returncode==101 and 'test result: FAILED. 0 passed; 1 failed;' in stdout and expected in stdout
 record=dict(name=name,test=test,compiled=compiled,assertion_detected=detected,returncode=p.returncode,expected=expected,mutated_sha256=sha(folder/'mutated-mod.rs'));records.append(record);print(json.dumps(record),flush=True)
 (out/'records.json').write_text(json.dumps(records,indent=2)+'\n');assert compiled and detected,record
assert all(sha(source/n)==h for n,h in hashes.items())
(out/'result.json').write_text(json.dumps(dict(result='PASS',compiled_assertion_mutants=len(records),source_snapshot_unchanged=True),indent=2)+'\n')
