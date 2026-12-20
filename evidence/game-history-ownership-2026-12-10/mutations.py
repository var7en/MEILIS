import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;out=s/'mutations-v1';out.mkdir();base=s/'host-v1/work'
original=(base/'games.h').read_text()
variants=[
 ('cancel-foreign','if(search_kind==(int)draughts)search_kind=-1;','search_kind=-1;'),
 ('never-cancel','if(search_kind==(int)draughts)search_kind=-1;','if(false)search_kind=-1;'),
 ('inverted-owner','if(search_kind==(int)draughts)search_kind=-1;','if(search_kind!=(int)draughts)search_kind=-1;'),
 ('chess-only-owner','if(search_kind==(int)draughts)search_kind=-1;','if(search_kind==0)search_kind=-1;'),
 ('no-selection-reset','            b->selected=b->promote=-1;','            b->promote=-1;'),
 ('undo-oldest','&history[draughts][--saved_moves[draughts]]','&history[draughts][saved_moves[draughts]--?0:0]'),
 ('no-eviction-shift','for(unsigned i=1;i<64;i++)copy_board(&history[ck][i-1],&history[ck][i]);','for(unsigned i=1;i<1;i++)copy_board(&history[ck][i-1],&history[ck][i]);'),
 ('drop-two-on-full','        saved_moves[ck]--;','        saved_moves[ck]-=2;'),
 ('capture-chain-new-entry','    if(b->chain>=0)return;','    if(false)return;'),
 ('duplicate-human-entry','        remember_move(draughts,b);','        remember_move(draughts,b);remember_move(draughts,b);'),
]
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1');records=[];seen=set()
for label,old,new in variants:
 assert original.count(old)==1,(label,original.count(old));mutated=original.replace(old,new);digest=hashlib.sha256(mutated.encode()).hexdigest();assert digest not in seen;seen.add(digest)
 d=out/label;shutil.copytree(base,d/'work');(d/'work/games.h').write_text(mutated)
 cmd=['clang','-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-fno-omit-frame-pointer',str(d/'work/test_game_history.c'),'-o',str(d/'test')]
 p=subprocess.run(cmd,capture_output=True,timeout=120);(d/'compile.stdout').write_bytes(p.stdout);(d/'compile.stderr').write_bytes(p.stderr);assert p.returncode==0,(label,p.stderr.decode())
 p=subprocess.run([str(d/'test')],capture_output=True,env=env,timeout=120);(d/'stdout').write_bytes(p.stdout);(d/'stderr').write_bytes(p.stderr)
 assert p.returncode!=0 and b'Assertion failed:' in p.stderr and b'ERROR: AddressSanitizer' not in p.stderr and b'runtime error:' not in p.stderr,(label,p.returncode,p.stderr.decode())
 records.append(dict(label=label,sha256=digest,compiled=True,assertion_detected=True,returncode=p.returncode,stderr=p.stderr.decode()))
 (out/'progress.json').write_text(json.dumps(records,indent=2)+'\n')
(out/'result.json').write_text(json.dumps(dict(result='PASS',unique_compiled_mutants=len(records),assertion_detected=len(records),records=records),indent=2)+'\n');print('PASS10 unique compiled behavioral mutants; assertion failures, no sanitizer failures')
