"""Fresh copied embedded57 include closure/compile/ELF/boot, private output only."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'embedded-v1';out.mkdir();source=out/'source-inputs';source.mkdir()
shutil.copytree(r/'system/virt-armv7',source/'system/virt-armv7',ignore=shutil.ignore_patterns('build','__pycache__'))
for n in ['OS-BUILDER/src-tauri/build.rs','OS-BUILDER/tests/test_embedded_sources.py']:
 p=source/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,p)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=out/'work';shutil.copytree(source,work)
cmd=[sys.executable,'-B',str(work/'OS-BUILDER/tests/test_embedded_sources.py'),'--out',str(out/'build')];p=subprocess.run(cmd,cwd=work,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',RUSTUP_AUTO_INSTALL='0',PATH='/opt/homebrew/bin:'+os.environ['PATH']),capture_output=True,timeout=2400);(out/'stdout').write_bytes(p.stdout);(out/'stderr').write_bytes(p.stderr);(out/'command.json').write_text(json.dumps(dict(command=cmd,returncode=p.returncode),indent=2)+'\n');assert p.returncode==0,(p.stdout[-2000:],p.stderr[-2000:]);assert b'PASS complete local include closure for 57 Builder inputs' in p.stdout and b'RESULT: isolated Builder bundled-source compile/ELF/boot PASS; no publication' in p.stdout
for n,h in hashes.items():assert sha(source/n)==sha(work/n)==sha(r/n)==h,n
(out/'result.json').write_text(json.dumps(dict(result='PASS',builder_embedded_files=57,compile_elf_boot=True,source_snapshot_unchanged=True,elf_sha256=sha(out/'build/meilis.elf')),indent=2)+'\n');print('PASS embedded57 closure compile ELF boot; private output; no guest change')
