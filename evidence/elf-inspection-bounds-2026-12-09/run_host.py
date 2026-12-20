import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];name=sys.argv[1];d=s/name;d.mkdir();b=json.loads((s/'baseline.json').read_text());assert len(b)==319
hashes={}
for n in b:
 p=r/n;t=d/'source-inputs'/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,t);hashes[n]=hashlib.sha256(p.read_bytes()).hexdigest()
(d/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
work=d/'work';shutil.copytree(d/'source-inputs',work)
t=work/'system/virt-armv7/test_image_inspect.py';shutil.copyfile(s/'test_image_inspect.py',t)
canonical=r/'system/virt-armv7/build/meilis.elf';target=work/'system/virt-armv7/build/meilis.elf';target.parent.mkdir(parents=True,exist_ok=True)
if not target.exists():shutil.copyfile(canonical,target)
assert hashlib.sha256(target.read_bytes()).hexdigest()=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
tmp=d/'temp';tmp.mkdir();env={**os.environ,'TMPDIR':str(tmp),'PYTHONDONTWRITEBYTECODE':'1','RUSTUP_AUTO_INSTALL':'0'}
args=[sys.executable,'-B','-m','unittest','-v','test_image_inspect']
if name.startswith('baseline'):
 args=args[:-1]+['test_image_inspect.InspectTests.'+n for n in ['test_canonical_copy_valid_and_payload_truncation_rejected','test_program_offset_outside_file','test_program_range_past_end','test_file_size_exceeds_memory_size','test_elf_version','test_elf_header_size']]
(d/'command.json').write_text(json.dumps(dict(args=args,cwd=str(t.parent),test_sha256=hashlib.sha256(t.read_bytes()).hexdigest()),indent=2)+'\n');runs=[]
for i in range(1,2 if name.startswith('baseline') else 4):
 p=subprocess.run(args,cwd=t.parent,env=env,capture_output=True,timeout=120)
 (d/f'stdout-{i}').write_bytes(p.stdout);(d/f'stderr-{i}').write_bytes(p.stderr)
 runs.append(dict(returncode=p.returncode,summary=p.stderr.decode()[-400:]))
for n,h in hashes.items():assert hashlib.sha256((d/'source-inputs'/n).read_bytes()).hexdigest()==h,n
assert not list(tmp.iterdir())
(d/'result.json').write_text(json.dumps(dict(runs=runs,source_snapshot_unchanged=True),indent=2)+'\n')
print(json.dumps(dict(stage=name,runs=runs),indent=2));assert all(v['returncode']==(1 if name.startswith('baseline') else 0) for v in runs)
