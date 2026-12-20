"""Fresh copies of production writer bytes and opt-in test, no publication."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];d=s/'host-v1';d.mkdir();source=d/'source-inputs';source.mkdir();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n in ['initpack.py','pack_disk.py']:shutil.copyfile(r/'system/virt-armv7'/n,source/n)
shutil.copyfile(s/'test_binary_packers.py',source/'test_binary_packers.py');hashes={p.name:sha(p) for p in sorted(source.iterdir())};(d/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=d/'work';shutil.copytree(source,work);tmp=d/'temp';tmp.mkdir();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(tmp)+'/');records=[]
for i in range(1,4):
 cmd=[sys.executable,'-B','-m','unittest','-v','test_binary_packers'];p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,timeout=240);(d/f'stdout-{i}').write_bytes(p.stdout);(d/f'stderr-{i}').write_bytes(p.stderr);records.append(dict(command=cmd,returncode=p.returncode));(d/'commands.json').write_text(json.dumps(records,indent=2)+'\n');assert p.returncode==0 and b'Ran 24 tests' in p.stderr,(p.returncode,p.stderr.decode()[-2000:])
for n,h in hashes.items():assert sha(source/n)==sha(work/n)==h,n
assert not list(tmp.iterdir());(d/'result.json').write_text(json.dumps(dict(result='PASS',tests=24,repeats=3,mini_generated_per_run=512,disk_generated_per_run=256,source_snapshot_unchanged=True,runs=records),indent=2)+'\n');print('PASS24 tests x3;512 MINI+256 MEILFS01 generated cases/run; source copies unchanged')
