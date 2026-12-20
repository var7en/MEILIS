"""Fresh actual-crate test adapter; only start/unpack/managed-root are fixture backends."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];mode=sys.argv[1];assert mode in ['baseline-v1','host-v1'];out=s/mode;out.mkdir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def method(text,name):
 start=text.index('    '+name+'(');rest=text[start:];return rest[:rest.index('\n    }\n')+6]
vm='OS-BUILDER/src-tauri/src/builders/virtual_machine.rs';test='OS-BUILDER/src-tauri/src/builders/resume_child_tests.rs'
text=(r/vm).read_text();methods=[method(text,'fn open_saved')]
if '    fn open_saved_then(' in text:methods.append(method(text,'fn open_saved_then'))
methods.append(method(text,'pub fn resume'));adapter=(s/'resume_child_tests.template').read_text().replace('// EXACT_PRODUCTION_METHODS','\n\n'.join(methods))
(out/'resume_child_tests.rs').write_text(adapter)
names=set(json.loads((s/'baseline.json').read_text()))
if mode=='host-v1':names.add(test);assert (r/test).read_text()==adapter
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:names.update(str(p.relative_to(r)) for p in (r/directory).rglob('*') if p.is_file())
source=out/'source-inputs';hashes={}
for n in sorted(names):
 t=source/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,t);hashes[n]=sha(t)
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=out/'work';shutil.copytree(source,work)
if mode=='baseline-v1':
 p=work/vm;p.write_text(p.read_text()+'\n#[cfg(all(test, unix))]\n#[path = "resume_child_tests.rs"]\nmod resume_child_tests;\n');(work/test).write_text(adapter)
 (out/'adaptation.json').write_text(json.dumps(dict(only_mod_declaration_and_test_added=True,original_methods_unchanged=True),indent=2)+'\n')
tmp=out/'temp';tmp.mkdir();env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),TMPDIR=str(tmp)+'/',PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0');records=[]
for i in range(1,2 if mode=='baseline-v1' else 4):
 cmd=[str(Path.home()/'.cargo/bin/cargo'),'test','--locked','--offline','--lib']
 if mode=='baseline-v1':cmd+=['resume_child_tests']
 cmd+=['--','--test-threads=1'];(out/f'command-{i}.json').write_text(json.dumps(dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri')),indent=2)+'\n')
 with (out/f'stdout-{i}').open('xb') as stdout,(out/f'stderr-{i}').open('xb') as stderr:p=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=env,stdout=stdout,stderr=stderr,timeout=2400)
 log=(out/f'stdout-{i}').read_text();err=(out/f'stderr-{i}').read_text();records.append(dict(returncode=p.returncode,summary=[l for l in log.splitlines() if l.startswith('test result:')]))
 (out/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
 expected='5 passed; 5 failed' if mode=='baseline-v1' else '98 passed; 0 failed; 1 ignored'
 assert (p.returncode==101 if mode=='baseline-v1' else p.returncode==0) and expected in log and 'error[E' not in err,(mode,log[-6000:],err[-2500:])
 if mode=='baseline-v1':assert log.count('resume database error left owned direct child running')==5
if mode=='host-v1':
 cmd=[str(Path.home()/'.cargo/bin/cargo'),'check','--locked','--offline','--lib']
 with (out/'check.stdout').open('xb') as stdout,(out/'check.stderr').open('xb') as stderr:p=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=env,stdout=stdout,stderr=stderr,timeout=2400)
 assert p.returncode==0,(out/'check.stderr').read_text()[-2500:]
for n,h in hashes.items():
 assert sha(source/n)==h,n
 if mode!='baseline-v1' or n!=vm:assert sha(work/n)==h,n
assert not list(tmp.glob('meilis-resume-db-*')) and not list(tmp.glob('meilis-receipt-child-*'))
result=dict(result='REPRODUCED' if mode=='baseline-v1' else 'PASS',actual_crate=True,exact_body_adapter=True,real_start_exercised=False,baseline_assertions=5 if mode=='baseline-v1' else 0,new_tests=10,tests_passed=5 if mode=='baseline-v1' else 98,tests_ignored=0 if mode=='baseline-v1' else 1,repeats=len(records),non_test_lib=mode=='host-v1',source_snapshot_unchanged=True,runs=records)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
