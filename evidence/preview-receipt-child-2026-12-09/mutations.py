"""Mutate fresh copied exact bodies together; equality-only kills do not count."""
import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;o=s/'mutations-v1';o.mkdir(exist_ok=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=s/'host-v1/source-inputs';hashes=json.loads((s/'host-v1/source-hashes.json').read_text())
files=['OS-BUILDER/src-tauri/src/builders/'+n for n in ['virtual_machine.rs','receipt_child_tests.rs']]
mutants=[
 ('skip-owned-cleanup','            let _=child.kill();\n            let _=child.wait();\n            return Err(error);','            return Err(error);','occupied_receipt_file_stops_child'),
 ('kill-success','        std::thread::spawn(move || { let _=child.wait(); });','        let _=child.kill();\n        let _=child.wait();\n        std::thread::spawn(move || { let _=child.wait(); });','successful_receipt_hands_off_live_child'),
 ('wrong-pid','        result["pid"]=child.id().into();','        result["pid"]=0.into();','successful_receipt_hands_off_live_child'),
 ('wrong-session','        result["session"]=session.into();','        result["session"]="wrong-session".into();','successful_receipt_hands_off_live_child'),
 ('lost-metadata','        result["pid"]=child.id().into();','        result["pid"]=child.id().into();\n        result["opaque"]=Value::Null;','successful_receipt_hands_off_live_child'),
 ('wrong-receipt-bytes','f.write_all(result.to_string().as_bytes())','f.write_all(b"{}")','successful_receipt_hands_off_live_child'),
 ('wrong-error-prefix','map_err(message("Ошибка сохранения последней сборки"))','map_err(message("wrong receipt error"))','occupied_receipt_file_stops_child')]
env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),RUSTUP_AUTO_INSTALL='0');records=[]
for name,old,new,test in mutants:
 d=o/name;work=d/'work';shutil.copytree(source,work);temp=d/'temp';temp.mkdir();env['TMPDIR']=str(temp)+'/'
 mutated={}
 for n in files:
  p=work/n;text=p.read_text();assert text.count(old)==1,(name,n);p.write_text(text.replace(old,new));mutated[n]=sha(p)
 cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib',test,'--','--test-threads=1'];(d/'command.json').write_text(json.dumps(dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri'),mutated_sha256=mutated,TMPDIR=env['TMPDIR']),indent=2)+'\n')
 with (d/'stdout').open('xb') as out,(d/'stderr').open('xb') as err:p=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=env,stdout=out,stderr=err,timeout=180)
 text=(d/'stdout').read_text();stderr=(d/'stderr').read_text();compiled='Finished `test`' in stderr and 'error[E' not in stderr;detected='assertion' in text or 'receipt failure left owned preview child running' in text or 'successful handoff killed its owned child' in text
 assert compiled and p.returncode==101 and detected and 'test result: FAILED.' in text,(name,text,stderr)
 records.append(dict(name=name,compiled=compiled,assertion_detected=detected,returncode=p.returncode,test=test));print(name,'PASS',flush=True)
(o/'records.json').write_text(json.dumps(records,indent=2)+'\n');assert all(sha(source/n)==h for n,h in hashes.items());(o/'result.json').write_text(json.dumps(dict(result='PASS',compiled_assertion_mutants=len(records),source_snapshot_unchanged=True),indent=2)+'\n')
