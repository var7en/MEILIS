"""Run baseline once or three accepted repetitions on fresh exact-source copies."""
import hashlib,json,os,re,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];mode=sys.argv[1];assert mode in ['baseline-v1','host-v1'];out=s/mode;out.mkdir();source=out/'source-inputs';names=set(json.loads((s/'checkpoint.json').read_text())['source_hashes']);test='OS-BUILDER/tests/test_portable_write_count.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={}
for n in sorted(names|{test}):
 p=s/'test_portable_write_count.py' if n==test else s/'before'/n if mode=='baseline-v1' else r/n
 t=source/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,t);hashes[n]=sha(t)
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=out/'work';shutil.copytree(source,work);tmp=out/'temp';tmp.mkdir();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(tmp)+'/',RUSTUP_AUTO_INSTALL='0');records=[]
suites=[('write-count','OS-BUILDER/tests','test_portable_write_count.py',13)] if mode=='baseline-v1' else [('inventory','OS-BUILDER/tests','test_offline_input_inventory.py',43),('packers','system/virt-armv7','test_binary_packers.py',24),('inspect','system/virt-armv7','test_image_inspect.py',16),('staging','OS-BUILDER/tests','test_p*.py',50)]
for i in range(1,2 if mode=='baseline-v1' else 4):
 for label,directory,pattern,count in suites:
  cmd=[sys.executable,'-B','-m','unittest','discover','-v','-s',directory,'-p',pattern];p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,timeout=180);name=f'{label}-{i}';(out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr);records.append(dict(label=name,command=cmd,returncode=p.returncode,tests=count));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');text=p.stderr.decode();assert f'Ran {count} tests' in text,text[-4000:]
  if mode=='baseline-v1':
   failures=re.findall(r'^FAIL: (test_\w+) ',text,re.M);assert p.returncode==1 and 'FAILED (failures=9)' in text and len(failures)==9 and len(set(failures))==9 and 'errors=' not in text,text
  else:assert p.returncode==0 and text.endswith('\nOK\n'),text[-4000:]
for n,h in hashes.items():assert sha(source/n)==sha(work/n)==h,n
assert not list(tmp.iterdir());result=dict(result='REPRODUCED' if mode=='baseline-v1' else 'PASS',baseline_assertions=9 if mode=='baseline-v1' else 0,new_tests=13,unit_tests_per_run=13 if mode=='baseline-v1' else 133,repeats=1 if mode=='baseline-v1' else 3,source_snapshot_unchanged=True,actual_build_qemu=False,runs=records)
if mode=='baseline-v1':result['failed_test_ids']=failures
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
