"""One-shot copied-source reproduction or host regression; no real guest build."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];mode=sys.argv[1];assert mode in ['baseline-v1','host-v1','baseline-v2','host-v2'];d=s/mode;d.mkdir();source=d/'source-inputs';source.mkdir()
names=['OS-BUILDER/src-tauri/src/builders/phone_project.py','OS-BUILDER/src-tauri/src/builders/start_os.py','system/virt-armv7/image.py','system/virt-armv7/initpack.py','system/virt-armv7/pack_disk.py','OS-BUILDER/tests/test_portable_archive.py']
for n in names:
 p=source/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(s/'before'/n if mode.startswith('baseline') else r/n,p)
p=source/'OS-BUILDER/tests/test_project_elf_staging.py';shutil.copyfile(s/'test_project_elf_staging.py',p)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={str(p.relative_to(source)):sha(p) for p in sorted(source.rglob('*')) if p.is_file()};(d/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n');work=d/'work';shutil.copytree(source,work);tmp=d/'temp';tmp.mkdir();records=[]
for i in range(1,2 if mode.startswith('baseline') else 4):
 cmd=[sys.executable,'-B','-m','unittest','discover','-v','-s','OS-BUILDER/tests','-p','test_p*.py'];p=subprocess.run(cmd,cwd=work,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(tmp)+'/'),capture_output=True,timeout=120);(d/f'stdout-{i}').write_bytes(p.stdout);(d/f'stderr-{i}').write_bytes(p.stderr);records.append(dict(command=cmd,returncode=p.returncode));(d/'commands.json').write_text(json.dumps(records,indent=2)+'\n');text=p.stderr.decode();assert 'Ran 28 tests' in text,text
 if mode.startswith('baseline'):assert p.returncode==1 and 'AssertionError:' in text and 'FAILED (failures=' in text and 'errors=' not in text,text
 else:assert p.returncode==0 and text.endswith('\nOK\n'),text
for n,h in hashes.items():assert sha(source/n)==sha(work/n)==h,n
assert not list(tmp.iterdir());(d/'result.json').write_text(json.dumps(dict(result='REPRODUCED_ASSERTION_FAILURE' if mode.startswith('baseline') else 'PASS',tests=28,project_elf_tests=14,previous_zip_tests=14,repeats=len(records),runs=records,source_snapshot_unchanged=True),indent=2)+'\n');print(mode, 'expected assertion failure retained' if mode.startswith('baseline') else 'PASS28 x3')
