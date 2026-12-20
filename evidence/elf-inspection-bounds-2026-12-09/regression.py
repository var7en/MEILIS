"""Fresh copied-source regression, explicit private output only."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'regression-v2';out.mkdir();source=out/'source-inputs';source.mkdir()
shutil.copytree(r/'system/virt-armv7',source/'system/virt-armv7',ignore=shutil.ignore_patterns('build','__pycache__'))
for n in ['OS-BUILDER/src-tauri/build.rs','OS-BUILDER/tests/test_embedded_sources.py']:
 p=source/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,p)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
work=out/'work';shutil.copytree(source,work);env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0',PATH='/opt/homebrew/bin:'+os.environ['PATH']);records=[]
def run(label,cmd):
 cmd=list(map(str,cmd));p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,text=True,timeout=2400)
 (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr);records.append(dict(label=label,command=cmd,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');assert p.returncode==0,(label,p.stdout[-2000:],p.stderr[-2000:]);return p.stdout
log=run('regression',[sys.executable,'-B',work/'system/virt-armv7/image.py','test','--out',out/'regression-build','--scratch',out])
assert 'RESULT: 32/32 QEMU checks plus persistence;' in log and 'PASS reproducible program, initial image and ELF' in log
log=run('builder-embedded',[sys.executable,'-B',work/'OS-BUILDER/tests/test_embedded_sources.py','--out',out/'embedded-build'])
assert 'PASS complete local include closure for 57 Builder inputs' in log and 'RESULT: isolated Builder bundled-source compile/ELF/boot PASS; no publication' in log
for n,h in hashes.items():assert sha(source/n)==h and sha(work/n)==h and sha(r/n)==h,n
elfs={n:sha(out/n/'meilis.elf') for n in ['regression-build','embedded-build']};assert len(set(elfs.values()))==1
before=out/'before-work';shutil.copytree(source,before);helper=before/'system/virt-armv7/image.py';helper.write_bytes((s/'before/system/virt-armv7/image.py').read_bytes());before_out=out/'before-build';before_out.mkdir()
run('before-build',[sys.executable,'-B','-c','import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import image; image.build(Path(sys.argv[2]))',helper.parent,before_out])
elfs['before-build']=sha(before_out/'meilis.elf');assert len(set(elfs.values()))==1
for n,h in hashes.items():assert sha(before/n)==(sha(s/'before'/n) if n=='system/virt-armv7/image.py' else h),n
(out/'result.json').write_text(json.dumps(dict(result='PASS',source_files=len(hashes),regression_checks=32,scratch_persistence=True,reproducibility=True,builder_embedded_files=57,exact_sources_unchanged=True,before_after_guest_identical=True,elf_sha256=elfs),indent=2)+'\n');print('PASS copied-source32/32 persistence/reproducibility/Builder57 compile boot/before-after guest identical; canonical preserved separately')
