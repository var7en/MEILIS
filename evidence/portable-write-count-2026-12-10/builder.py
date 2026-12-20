"""Actual copied crate, locked/offline, no GUI/profile or dependency installation."""
import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'builder-v1';out.mkdir();names=set(json.loads((s/'checkpoint.json').read_text())['source_hashes'])|{'OS-BUILDER/tests/test_portable_write_count.py'}
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:names.update(str(p.relative_to(r)) for p in (r/directory).rglob('*') if p.is_file())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source=out/'source-inputs';hashes={}
for n in sorted(names):
 t=source/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,t);hashes[n]=sha(t)
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=out/'work';shutil.copytree(source,work);tmp=out/'temp';tmp.mkdir();env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),TMPDIR=str(tmp)+'/',PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0');records=[]
for action in ['test','check']:
 cmd=[str(Path.home()/'.cargo/bin/cargo'),action,'--locked','--offline','--lib']
 if action=='test':cmd+=['--','--test-threads=1']
 (out/f'{action}-command.json').write_text(json.dumps(dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri')),indent=2)+'\n')
 with (out/f'{action}.stdout').open('xb') as stdout,(out/f'{action}.stderr').open('xb') as stderr:p=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=env,stdout=stdout,stderr=stderr,timeout=2400)
 assert p.returncode==0,(action,(out/f'{action}.stderr').read_text()[-2500:])
 if action=='test':assert '98 passed; 0 failed; 1 ignored' in (out/'test.stdout').read_text()
 records.append(dict(action=action,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
for n,h in hashes.items():assert sha(source/n)==sha(work/n)==h,n
assert not list(tmp.glob('meilis-resume-db-*')) and not list(tmp.glob('meilis-receipt-child-*'))
(out/'result.json').write_text(json.dumps(dict(result='PASS',actual_crate=True,tests_passed=98,tests_ignored=1,repeats=1,non_test_lib=True,source_snapshot_unchanged=True,actual_start_exercised=False,runs=records),indent=2)+'\n');print('PASS fresh actual crate98/1 and locked/offline non-test lib; no GUI/profile')
