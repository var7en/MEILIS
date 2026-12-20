import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/sys.argv[1];out.mkdir();ui=out/'ui';shutil.copytree(r/'system/virt-armv7/ui',ui)
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1');records=[]
def run(label,cmd):
 p=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=600)
 (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr)
 records.append(dict(label=label,command=cmd,returncode=p.returncode));assert p.returncode==0,(label,p.stdout[-2000:],p.stderr[-3000:])
 return p.stdout
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes={str(p.relative_to(ui)):sha(p) for p in ui.rglob('*') if p.is_file()}
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
flags=['/usr/bin/clang','-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-g','-O1']
for name in ['test_dead_material','test_rules','test_games']:
 run(name+'-compile',flags+[str(ui/(name+'.c')),'-o',str(out/name)])
 for n in range(3 if name=='test_dead_material' else 1):run(name+f'-run{n+1}',[str(out/name)])
for name,h in hashes.items():assert sha(ui/name)==h and sha(r/'system/virt-armv7/ui'/name)==h,name
(out/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
(out/'result.json').write_text(json.dumps(dict(result='PASS',asan=True,ubsan=True,leak_detection=False,exact_headers=True,ui_platform_stubs=True,full_runs=3,source_files=len(hashes),old_host_rules_and_games=True),indent=2)+'\n')
print('PASS strict ASan/UBSan: new predicate/bot/controller x3, old rules/games; exact headers')
