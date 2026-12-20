import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/sys.argv[1];out.mkdir();ui=out/'ui';shutil.copytree(r/'system/virt-armv7/ui',ui)
shutil.copyfile(s/'test_game_cleanup.c',ui/'test_game_cleanup.c')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(out/'source-hashes.json').write_text(json.dumps({str(p.relative_to(ui)):sha(p) for p in sorted(ui.rglob('*')) if p.is_file()},indent=2)+'\n')
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1');records=[]
flags=['/usr/bin/clang','-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-g','-O1']
def run(label,cmd):
 p=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,env=env,timeout=600)
 (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr)
 records.append(dict(label=label,command=list(map(str,cmd)),returncode=p.returncode));(out/'records.json').write_text(json.dumps(records,indent=2)+'\n');return p
baseline=sys.argv[1].startswith('baseline')
if baseline:
 for i in range(1,6):
  binary=out/f'case-{i}';p=run(f'compile-{i}',flags+[f'-DCLEANUP_CASE={i}',str(ui/'test_game_cleanup.c'),'-o',str(binary)]);assert p.returncode==0,p.stderr
  p=run(f'case-{i}',[binary]);assert p.returncode!=0 and 'Assertion failed:' in p.stderr,(i,p.returncode,p.stderr)
 result=dict(result='EXPECTED_BASELINE_FAILURE',reproduced=5)
else:
 for name in ['test_game_cleanup','test_dead_material','test_rules','test_games']:
  binary=out/name;p=run(name+'-compile',flags+[str(ui/(name+'.c')),'-o',str(binary)]);assert p.returncode==0,p.stderr
  for i in range(3):
   p=run(name+f'-{i+1}',[binary]);assert p.returncode==0,(name,p.stderr,p.stdout)
 result=dict(result='PASS',suites=4,repeats=3)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
