"""Fresh compiled mutants; adapters are kept in exact method-body sync."""
import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'mutations-v2';out.mkdir();base=s/'host-v1';assert json.loads((base/'result.json').read_text())['result']=='PASS';source=out/'source-inputs';shutil.copytree(base/'source-inputs',source);hashes=json.loads((base/'source-hashes.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in hashes.items():assert sha(source/n)==h
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');vm='OS-BUILDER/src-tauri/src/builders/virtual_machine.rs';original=(source/vm).read_text()
variants=[
 ('skip-callback','.and_then(|_|after_save(result));','.and_then(|_|Ok(()));'),
 ('swallow-callback-error','.and_then(|_|after_save(result));','.and_then(|_|after_save(result).or(Ok(())));'),
 ('skip-error-cleanup','            let _=child.kill();\n            let _=child.wait();\n            return Err(error);','            return Err(error);'),
 ('kill-success','        std::thread::spawn(move || { let _=child.wait(); });','        let _=child.kill();\n        let _=child.wait();\n        std::thread::spawn(move || { let _=child.wait(); });'),
 ('wrong-prior-session','rusqlite::params![last["session"].as_str(),previous]','rusqlite::params![last["session"].as_str(),last["session"].as_str()]'),
 ('mask-original-error','            return Err(error);','            return Err("masked database error".to_owned());'),
 ('overwrite-bank','        let previous=last["session"].as_str().ok_or("Нет сессии")?.to_string();','        last["bank"]=last["session"].clone();\n        let previous=last["session"].as_str().ok_or("Нет сессии")?.to_string();'),
 ('reject-project-success','Self::open_saved_then(source,root,result,|_|Ok(()))','Self::open_saved_then(source,root,result,|_|Err("rejected successful project".to_owned()))'),
]
def method(text,name):
 start=text.index('    '+name+'(');rest=text[start:];return rest[:rest.index('\n    }\n')+6]
env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0');records=[];mutant_hashes=set()
for label,old,new in variants:
 scope_name='pub fn resume' if label in ['wrong-prior-session','overwrite-bank'] else 'fn open_saved' if label=='reject-project-success' else 'fn open_saved_then'
 scope=method(original,scope_name);assert scope.count(old)==1,(label,scope.count(old));mutated=original.replace(scope,scope.replace(old,new));digest=hashlib.sha256(mutated.encode()).hexdigest();assert digest not in mutant_hashes;mutant_hashes.add(digest)
 d=out/label;d.mkdir();work=d/'work';shutil.copytree(source,work);(work/vm).write_text(mutated)
 for filename,methods in [('receipt_child_tests.rs',['fn open_saved','fn open_saved_then']),('resume_child_tests.rs',['fn open_saved','fn open_saved_then','pub fn resume'])]:
  p=work/Path(vm).with_name(filename);text=p.read_text()
  for name in methods:
   a=method(text,name);b=method(mutated,name);assert text.count(a)==1;text=text.replace(a,b)
  p.write_text(text)
 tmp=d/'temp';tmp.mkdir();local=dict(env,TMPDIR=str(tmp)+'/');cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib','child_tests','--','--test-threads=1'];(d/'command.json').write_text(json.dumps(dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri')),indent=2)+'\n')
 with (d/'stdout').open('xb') as stdout,(d/'stderr').open('xb') as stderr:p=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=local,stdout=stdout,stderr=stderr,timeout=1200)
 log=(d/'stdout').read_text();err=(d/'stderr').read_text();failed=[l for l in log.splitlines() if l.startswith('test ') and l.endswith(' ... FAILED')]
 assert p.returncode==101 and 'running 18 tests' in log and 'test result: FAILED.' in log and 'error[E' not in err and failed,(label,log[-5000:],err[-2000:])
 assert not any('adapter_' in l for l in failed),(label,failed)
 assert not list(tmp.glob('meilis-resume-db-*')) and not list(tmp.glob('meilis-receipt-child-*'))
 records.append(dict(label=label,sha256=digest,compiled=True,test_detected=True,returncode=p.returncode,failed_tests=failed,oracle='explicit assertion or Result expectation panic; no compile failure'))
 (out/'progress.json').write_text(json.dumps(records,indent=2)+'\n')
for n,h in hashes.items():assert sha(source/n)==h
(out/'result.json').write_text(json.dumps(dict(result='PASS',unique_compiled_mutants=len(records),test_detected=8,adapter_mismatch_failures=0,records=records),indent=2)+'\n');print('PASS8 unique compiled test-detected mutants; exact adapters; no compile failures')
