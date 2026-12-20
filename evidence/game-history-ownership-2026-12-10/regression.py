"""Fresh full guest regression and embedded57; no canonical publication."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'regression-v1';out.mkdir();source=out/'source-inputs';source.mkdir()
shutil.copytree(r/'system/virt-armv7',source/'system/virt-armv7',ignore=shutil.ignore_patterns('build','__pycache__'))
for n in ['OS-BUILDER/src-tauri/build.rs','OS-BUILDER/tests/test_embedded_sources.py']:
 p=source/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/n,p)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=out/'work';shutil.copytree(source,work);env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0',PATH='/opt/homebrew/bin:'+os.environ['PATH']);records=[]
def run(label,cmd):
 cmd=list(map(str,cmd));p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,text=True,timeout=2400);(out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr);records.append(dict(label=label,command=cmd,returncode=p.returncode));(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n');assert p.returncode==0,(label,p.stdout[-2000:],p.stderr[-2000:]);return p.stdout
log=run('regression',[sys.executable,'-B',work/'system/virt-armv7/image.py','test','--out',out/'regression-build','--scratch',out]);assert 'RESULT: 32/32 QEMU checks plus persistence;' in log and 'PASS reproducible program, initial image and ELF' in log
log=run('embedded',[sys.executable,'-B',work/'OS-BUILDER/tests/test_embedded_sources.py','--out',out/'embedded-build']);assert 'PASS complete local include closure for 57 Builder inputs' in log and 'RESULT: isolated Builder bundled-source compile/ELF/boot PASS; no publication' in log
for n,h in hashes.items():assert sha(source/n)==sha(work/n)==sha(r/n)==h,n
elfs={n:sha(out/n/'meilis.elf') for n in ['regression-build','embedded-build']};assert len(set(elfs.values()))==1
(out/'result.json').write_text(json.dumps(dict(result='PASS',regression_checks=32,persistence=True,reproducibility=True,embedded_files=57,source_snapshot_unchanged=True,fresh_elfs_identical=True,elf_sha256=elfs,runs=records),indent=2)+'\n');print('PASS fresh guest32/32 private persistence/reproducibility/embedded57 compile boot; explicit private outputs')
