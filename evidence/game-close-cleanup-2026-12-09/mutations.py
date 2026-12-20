import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'mutations-v1';out.mkdir();source=out/'source-inputs';shutil.copytree(r/'system/virt-armv7/ui',source)
text=(source/'games.h').read_text();records=[];env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1')
cases=[
 ('board-not-cleared','clear_game_bytes(&games[ck],sizeof games[ck]);','games[ck].side=0;'),
 ('history-not-cleared','clear_game_bytes(history[ck],sizeof history[ck]);',';'),
 ('draft-retained','saved_moves[ck]=draft_mode[ck]=0;','saved_moves[ck]=0;'),
 ('player-retained','player[ck]=0;inverted[ck]=menu_open[ck]=false;','inverted[ck]=menu_open[ck]=false;'),
 ('inversion-retained','player[ck]=0;inverted[ck]=menu_open[ck]=false;','player[ck]=0;menu_open[ck]=false;'),
 ('nodes-retained','clear_game_bytes(nodes,sizeof nodes);',';'),
 ('always-cancel-other','if(search_kind<0||search_kind==(int)ck){','if(true){'),
 ('idle-retained','if(search_kind<0||search_kind==(int)ck){','if(search_kind==(int)ck){'),
 ('counters-retained','level=0;visited=seed_state=0;search_kind=-1;','search_kind=-1;'),
 ('last-byte-retained','for(unsigned i=0;i<size;i++)bytes[i]=0;','for(unsigned i=0;i+1<size;i++)bytes[i]=0;'),
 ('settings-cleared','saved_moves[ck]=draft_mode[ck]=0;','saved_moves[ck]=draft_mode[ck]=game_mode[ck]=0;'),
 ('other-history-cleared','clear_game_bytes(history[ck],sizeof history[ck]);','clear_game_bytes(history,sizeof history);')]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();hashes={p.name:sha(p) for p in sorted(source.iterdir()) if p.is_file()};(out/'source-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
for name,old,new in cases:
 d=out/name;shutil.copytree(source,d);assert text.count(old)==1;(d/'games.h').write_text(text.replace(old,new));binary=d/'test'
 cmd=['/usr/bin/clang','-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-O1','-g',str(d/'test_game_cleanup.c'),'-o',str(binary)]
 p=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=120);(d/'compile.stdout').write_text(p.stdout);(d/'compile.stderr').write_text(p.stderr);assert p.returncode==0,(name,p.stderr)
 p=subprocess.run([str(binary)],capture_output=True,text=True,env=env,timeout=120);(d/'test.stdout').write_text(p.stdout);(d/'test.stderr').write_text(p.stderr);assert p.returncode!=0 and 'Assertion failed:' in p.stderr,(name,p.returncode,p.stderr)
 records.append(dict(name=name,old=old,new=new,compiled=True,returncode=p.returncode,assertion_detected=True));(out/'records.json').write_text(json.dumps(records,indent=2)+'\n')
for n,h in hashes.items():assert sha(source/n)==h and sha(r/'system/virt-armv7/ui'/n)==h
(out/'result.json').write_text(json.dumps(dict(result='PASS',compiled_assertion_mutants=len(records),source_hashes=hashes),indent=2)+'\n');print('PASS12 compiled assertion mutants; originals unchanged')
