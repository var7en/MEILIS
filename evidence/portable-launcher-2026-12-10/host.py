"""One-shot copied-source tests, raw output retained for every invocation."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];o=s/'host-v1';o.mkdir();c=json.loads((s/'checkpoint.json').read_text());names=set(c['source_hashes'])|{'OS-BUILDER/tests/test_portable_launcher.py'};hashes={}
for n in sorted(names):
 p=r/n;data=p.read_bytes();hashes[n]=hashlib.sha256(data).hexdigest()
 for d in ['source-inputs','work']:
  q=o/d/n;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
(o/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');tmp=o/'temp';tmp.mkdir();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(tmp)+'/');runs=[]
for repeat in range(1,4):
 cmd=[sys.executable,'-B','-m','unittest','discover','-v','-s','OS-BUILDER/tests','-p','test_portable_launcher.py'];p=subprocess.run(cmd,cwd=o/'work',env=env,capture_output=True,timeout=180);label='launcher-'+str(repeat);(o/(label+'.stdout')).write_bytes(p.stdout);(o/(label+'.stderr')).write_bytes(p.stderr);runs.append(dict(label=label,command=cmd,returncode=p.returncode,tests=27));(o/'commands.json').write_text(json.dumps(runs,indent=2)+'\n');assert p.returncode==0 and 'Ran 27 tests' in p.stderr.decode(),p.stderr.decode();assert not list(tmp.iterdir())
for pattern,count in [('test_portable_archive.py',14),('test_portable_write_count.py',13),('test_project_elf_staging.py',14),('test_project_elf_write_count.py',9),('test_offline_input_inventory.py',43)]:
 cmd=[sys.executable,'-B','-m','unittest','discover','-v','-s','OS-BUILDER/tests','-p',pattern];p=subprocess.run(cmd,cwd=o/'work',env=env,capture_output=True,timeout=180);label=pattern[:-3];(o/(label+'.stdout')).write_bytes(p.stdout);(o/(label+'.stderr')).write_bytes(p.stderr);runs.append(dict(label=label,command=cmd,returncode=p.returncode,tests=count));(o/'commands.json').write_text(json.dumps(runs,indent=2)+'\n');assert p.returncode==0 and f'Ran {count} tests' in p.stderr.decode(),p.stderr.decode();assert not list(tmp.iterdir())
for n,h in hashes.items():
 for d in ['source-inputs','work']:assert hashlib.sha256((o/d/n).read_bytes()).hexdigest()==h,n
result=dict(result='PASS',launcher_tests=27,launcher_repeats=3,selected_prior_regression_tests=93,runtime_modified=False,real_qemu=False,real_child_fake_qemu_cases_per_run=4,runs=runs)
(o/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
