"""Fresh copied actual Builder crate, locked offline tests and non-test check."""
import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];d=s/'builder-v1';d.mkdir();names=set(json.loads((s/'baseline.json').read_text()))|{'system/virt-armv7/test_image_inspect.py'}
for directory in ['OS-BUILDER/src-tauri/icons','OS-BUILDER/dist']:names.update(str(p.relative_to(r)) for p in (r/directory).rglob('*') if p.is_file())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source=d/'source-inputs';hashes={}
for n in sorted(names):
 t=source/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,t);hashes[n]=sha(t)
(d/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=d/'work';shutil.copytree(source,work);temp=d/'temp';temp.mkdir()
env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),TMPDIR=str(temp)+'/',PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0');records=[]
for action in ['test','check']:
 cmd=[str(Path.home()/'.cargo/bin/cargo'),action,'--locked','--offline','--lib']
 if action=='test':cmd+=['--','--test-threads=1']
 (d/f'{action}-command.json').write_text(json.dumps(dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri')),indent=2)+'\n')
 with (d/f'{action}.stdout').open('xb') as out,(d/f'{action}.stderr').open('xb') as err:p=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=env,stdout=out,stderr=err,timeout=2400)
 assert p.returncode==0,(action,(d/f'{action}.stderr').read_text()[-2000:]);text=(d/f'{action}.stdout').read_text()
 if action=='test':assert '88 passed; 0 failed; 1 ignored' in text
 records.append(dict(action=action,returncode=p.returncode))
for n,h in hashes.items():assert sha(source/n)==h and sha(work/n)==h,n
assert not list(temp.glob('meilis-receipt-child-*'))
(d/'result.json').write_text(json.dumps(dict(result='PASS',actual_crate=True,tests_passed=88,tests_ignored=1,non_test_lib=True,source_snapshot_unchanged=True,runs=records),indent=2)+'\n');print('PASS actual crate88/1 and non-test lib locked offline; no real start/QEMU/GUI/profile')
