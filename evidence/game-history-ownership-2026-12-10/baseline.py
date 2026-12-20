import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;out=s/'baseline-v1';out.mkdir()
ui=s/'before/system/virt-armv7/ui';work=out/'work';work.mkdir()
for name in ['games.h','rules.h','bot.h','pieces.h']:shutil.copy2(ui/name,work/name)
shutil.copy2(s/'test_game_history.c',work/'test_game_history.c')
cmd=['clang','-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-fno-omit-frame-pointer',str(work/'test_game_history.c'),'-o',str(out/'test')]
p=subprocess.run(cmd,capture_output=True,timeout=120);(out/'compile.stdout').write_bytes(p.stdout);(out/'compile.stderr').write_bytes(p.stderr);assert p.returncode==0,p.stderr.decode()
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1');results=[]
for n in range(4):
 p=subprocess.run([str(out/'test'),str(n)],capture_output=True,env=env,timeout=30);(out/f'{n}.stdout').write_bytes(p.stdout);(out/f'{n}.stderr').write_bytes(p.stderr)
 assert p.returncode!=0 and b'search_kind==old_owner' in p.stderr and b'ERROR: AddressSanitizer' not in p.stderr and b'runtime error:' not in p.stderr,(n,p.returncode,p.stderr)
 results.append(dict(case=n,returncode=p.returncode,assertion='search_kind==old_owner',target='Checkers' if n&1 else 'Chess',inverted=bool(n&2)))
result=dict(result='REPRODUCED',assertion_failures=4,records=results,compile=cmd,source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in work.iterdir()})
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('REPRODUCED4 foreign-owner search cancellation assertions, both games/orientations; no sanitizer error')
