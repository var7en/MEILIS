import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/sys.argv[1];out.mkdir();work=out/'work';work.mkdir()
ui=r/'system/virt-armv7/ui'
names=['games.h','rules.h','bot.h','pieces.h','puzzles.h','levels.h','test_rules.c','test_games.c','test_dead_material.c','test_game_cleanup.c','test_chess_special.c']
for n in names:shutil.copy2(ui/n,work/n)
shutil.copy2(s/'test_game_history.c',work/'test_game_history.c')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={p.name:sha(p) for p in work.iterdir()}
(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1');records=[]
for name in ['test_game_history','test_rules','test_games','test_dead_material','test_game_cleanup','test_chess_special']:
 cmd=['clang','-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-fno-omit-frame-pointer',str(work/(name+'.c')),'-o',str(out/name)]
 p=subprocess.run(cmd,capture_output=True,timeout=120);(out/(name+'-compile.stdout')).write_bytes(p.stdout);(out/(name+'-compile.stderr')).write_bytes(p.stderr);assert p.returncode==0,(name,p.stderr.decode())
 for run in range(3):
  p=subprocess.run([str(out/name)],capture_output=True,env=env,timeout=300);(out/f'{name}-{run}.stdout').write_bytes(p.stdout);(out/f'{name}-{run}.stderr').write_bytes(p.stderr)
  assert p.returncode==0 and b'PASS' in p.stdout and not p.stderr,(name,run,p.returncode,p.stdout.decode(),p.stderr.decode())
  records.append(dict(test=name,run=run,returncode=p.returncode,output=p.stdout.decode()))
 assert all(sha(work/n)==h for n,h in hashes.items())
 result=dict(result='RUNNING',records=records,source_hashes=hashes);(out/'progress.json').write_text(json.dumps(result,indent=2)+'\n')
result.update(result='PASS',source_unchanged=True,tests=6,repeats=3,sanitizers='ASan/UBSan; leak detection disabled')
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
