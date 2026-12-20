"""Unique syntax-valid Python source mutants, detected by unittest assertions."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;d=s/'mutations-v1';d.mkdir();source=s/'host-v2/work/system/virt-armv7';original=(source/'image.py').read_text();assert len(json.loads((s/'host-v2/result.json').read_text())['runs'])==3
mutants=[
 ('skip-file-range','segment[4] > len(contents) - segment[1]','False'),
 ('skip-memory-size','segment[4] > segment[5]','False'),
 ('skip-elf-version','header[3] != 1','False'),
 ('skip-elf-header-size','header[8:11] != (52, 32, 3)','header[9:11] != (32, 3)'),
 ('skip-entry-equality','code[3] == header[4] == 0x40200000','code[3] == 0x40200000'),
 ('skip-segment-permissions','(code[6], initial[6], data[6]) == (5, 4, 6)','True'),
 ('allow-empty-initial','0 < initial[4] == initial[5] <= 16384','0 <= initial[4] == initial[5] <= 16384'),
 ('skip-image-memory-end','data[3] + data[5] <= 0x40300000','True'),
]
records=[];env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
for name,old,new in mutants:
 assert original.count(old)==1,(name,old);text=original.replace(old,new);compile(text,str(source/'image.py'),'exec');out=d/name;out.mkdir();work=out/'work';shutil.copytree(source,work);(work/'image.py').write_text(text)
 cmd=[sys.executable,'-B','-m','unittest','-v','test_image_inspect'];(out/'command.json').write_text(json.dumps(dict(command=cmd,image_sha256=hashlib.sha256(text.encode()).hexdigest()),indent=2)+'\n')
 p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,timeout=120);(out/'stdout').write_bytes(p.stdout);(out/'stderr').write_bytes(p.stderr);err=p.stderr.decode();assert p.returncode==1 and 'AssertionError:' in err and 'FAILED (failures=' in err and 'errors=' not in err,(name,p.returncode,err[-1000:])
 records.append(dict(name=name,returncode=p.returncode,syntax_valid=True,assertion_detected=True,image_sha256=hashlib.sha256(text.encode()).hexdigest()))
(d/'records.json').write_text(json.dumps(records,indent=2)+'\n');(d/'result.json').write_text(json.dumps(dict(result='PASS',syntax_valid_assertion_mutants=len(records)),indent=2)+'\n');print('PASS eight unique syntax-valid assertion mutants')
