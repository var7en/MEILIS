import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];o=s/'host-v1';o.mkdir(exist_ok=False);src=o/'source';src.mkdir();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files={}
for n in ['rules.h','bot.h','pieces.h','games.h']:
 p=s/'before/system/virt-armv7/ui'/n;assert sha(p)==sha(r/'system/virt-armv7/ui'/n);shutil.copyfile(p,src/n);files[n]=sha(p)
shutil.copyfile(s/'test_chess_special.c',src/'test_chess_special.c');files['test_chess_special.c']=sha(src/'test_chess_special.c');(o/'source-hashes.json').write_text(json.dumps(files,indent=2)+'\n')
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=1:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1');records=[]
def run(name,cmd):
 with (o/(name+'.stdout')).open('xb') as stdout,(o/(name+'.stderr')).open('xb') as stderr:p=subprocess.run(cmd,cwd=src,env=env,stdout=stdout,stderr=stderr,timeout=180)
 record=dict(name=name,command=cmd,returncode=p.returncode,stdout=(o/(name+'.stdout')).read_text(),stderr=(o/(name+'.stderr')).read_text());records.append(record);(o/'records.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps(record),flush=True);return p.returncode
for case in range(1,5):
 exe=o/f'case-{case}';cmd=['clang','-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-fno-omit-frame-pointer',f'-DSPECIAL_CASE={case}','test_chess_special.c','-o',str(exe)]
 if run(f'compile-{case}',cmd)!=0:break
 run(f'case-{case}',[str(exe)])
if all(v['returncode']==0 for v in records) and len(records)==8:
 exe=o/'all';assert run('compile-all',[x for x in cmd if not x.startswith('-DSPECIAL_CASE=')][:-1]+[str(exe)])==0
 for repeat in range(1,4):run(f'all-{repeat}',[str(exe)])
result=dict(result='PASS' if all(v['returncode']==0 for v in records) and len(records)==12 else 'FAIL',records=len(records),source_unchanged=all(sha(src/n)==h for n,h in files.items()))
(o/'result.json').write_text(json.dumps(result,indent=2)+'\n');assert result['result']=='PASS' and result['source_unchanged'],result
