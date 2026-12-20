import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;o=s/'mutations-v1';o.mkdir(exist_ok=False);source=s/'host-v3/source';hashes=json.loads((s/'host-v3/source-hashes.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert all(sha(source/n)==h for n,h in hashes.items())
m=[
 ('castle-rights','rules.h','if(b->moved[f]||b->moved[rook]||b->sq[rook]!=s*ROOK)return false;','if(b->sq[rook]!=s*ROOK)return false;',1),
 ('castle-transit-check','rules.h','if(threatened(b,f,s)||threatened(b,f+d,s))return false;','if(threatened(b,f,s))return false;',1),
 ('castle-rook-stays','rules.h','b->sq[r]=0;b->sq[t-d]=ROOK*s;b->moved[r]=b->moved[t-d]=1;','b->moved[r]=b->moved[t-d]=1;',1),
 ('ep-victim-stays','rules.h','if(k==PAWN&&t==b->pass&&f%8!=t%8)b->sq[t+8*s]=0;','if(k==PAWN&&t==b->pass&&f%8!=t%8)b->sq[t+8*s]=-s*PAWN;',2),
 ('ep-probe-not-restored','rules.h','if(ep>=0)b->sq[ep]=-s*PAWN;','if(ep>=0)b->sq[ep]=0;',2),
 ('ep-self-check-skipped','rules.h','bool ok=!check(b,s);','bool ok=ep>=0||!check(b,s);',2),
 ('ep-never-expires','rules.h','b->pass=k==PAWN&&magnitude(t-f)==16?(t+f)/2:-1;','b->pass=k==PAWN&&magnitude(t-f)==16?(t+f)/2:b->pass;',2),
 ('promotion-always-queen','rules.h','?promote*s:piece;','?(promote?QUEEN:QUEEN)*s:piece;',3),
 ('controller-no-history','games.h','        remember_move(draughts,b);','        (void)b;',4),
 ('controller-wrong-promotion','games.h','static const int promotions[]={QUEEN,ROOK,BISHOP,KNIGHT};','static const int promotions[]={KNIGHT,ROOK,BISHOP,QUEEN};',4),
 ('undo-does-not-restore','games.h','copy_board(b,&history[draughts][--saved_moves[draughts]]);','--saved_moves[draughts];',4),
]
records=[]
for name,file,old,new,case in m:
 d=o/name;shutil.copytree(source,d);p=d/file;text=p.read_text();assert text.count(old)==1;(d/('original-'+file)).write_text(text);p.write_text(text.replace(old,new));exe=d/'test';cmd=['clang','-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-fno-omit-frame-pointer',f'-DSPECIAL_CASE={case}',str(d/'test_chess_special.c'),'-o',str(exe)]
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1');c=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=180);(d/'compile.stdout').write_text(c.stdout);(d/'compile.stderr').write_text(c.stderr);assert c.returncode==0,(name,c.stderr)
 p=subprocess.run([str(exe)],capture_output=True,text=True,env=env,timeout=180);(d/'run.stdout').write_text(p.stdout);(d/'run.stderr').write_text(p.stderr)
 record=dict(name=name,file=file,case=case,compile_command=cmd,compiled=True,returncode=p.returncode,assertion_detected=p.returncode!=0 and 'Assertion failed:' in p.stderr and 'AddressSanitizer:' not in p.stderr and 'runtime error:' not in p.stderr,mutated_sha256=sha(d/file));records.append(record);(o/'records.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps(record),flush=True);assert record['assertion_detected'],record
assert all(sha(source/n)==h for n,h in hashes.items());(o/'result.json').write_text(json.dumps(dict(result='PASS',compiled_assertion_mutants=len(records),source_snapshot_unchanged=True),indent=2)+'\n')
