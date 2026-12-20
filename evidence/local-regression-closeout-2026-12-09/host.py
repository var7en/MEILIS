"""Fresh copied pure Python regressions and synthetic native driver; no installed GUI."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'host-v1';out.mkdir();source=out/'source-inputs';hashes=json.loads((s/'baseline.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in hashes.items():
 assert sha(r/n)==h,n;t=source/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,t)
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=out/'work';shutil.copytree(source,work);tmp=out/'temp';tmp.mkdir();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0',TMPDIR=str(tmp)+'/',PATH='/opt/homebrew/bin:'+os.environ['PATH']);records=[]
suites=[('inventory','OS-BUILDER/tests','test_offline_input_inventory.py',43),('packers','system/virt-armv7','test_binary_packers.py',24),('inspect','system/virt-armv7','test_image_inspect.py',16),('staging','OS-BUILDER/tests','test_p*.py',28)]
for i in range(1,4):
 for label,directory,pattern,count in suites:
  cmd=[sys.executable,'-B','-m','unittest','discover','-v','-s',directory,'-p',pattern];p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,timeout=180);name=f'{label}-{i}';(out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr);records.append(dict(label=name,command=cmd,returncode=p.returncode,tests=count));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');text=p.stderr.decode();assert p.returncode==0 and f'Ran {count} tests' in text and text.endswith('\nOK\n'),(name,text[-2500:])
cmd=[sys.executable,'-B',str(work/'OS-BUILDER/tests/test_native_preview.py'),'--out',str(out/'native')];p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,timeout=180);(out/'native.stdout').write_bytes(p.stdout);(out/'native.stderr').write_bytes(p.stderr);records.append(dict(label='native',command=cmd,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');assert p.returncode==0,(p.stdout[-1500:],p.stderr[-1500:]);native=json.loads((out/'native/result.json').read_text());assert native['result']=='PASS' and native['mappings']==67 and not native['guest_test']
for n,h in hashes.items():assert sha(source/n)==sha(work/n)==h,n
assert not list(tmp.iterdir());(out/'result.json').write_text(json.dumps(dict(result='PASS',unit_tests_per_run=111,repeats=3,inventory=43,packers=24,inspect=16,staging=28,native_synthetic_mappings=67,physical_tested=False,source_snapshot_unchanged=True,runs=records),indent=2)+'\n');print('PASS111 unit tests x3/native67 strict compile synthetic only; no installed GUI')
