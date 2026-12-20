import hashlib,json,os,shutil,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'mutations-v2';out.mkdir();ui=out/'ui';shutil.copytree(s/'host-final-v2/ui',ui)
files={n:(ui/n).read_text() for n in ['rules.h','bot.h','games.h']}
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1');records=[]
mutants={
 'no-draw':('rules.h','knights+bishops<=1||(!knights&&bishops>0)','knights+bishops<0||(!knights&&bishops<0)'),
 'mixed-bishop-colors':('rules.h','if(color>=0&&square!=color)return false;','if(false&&color>=0&&square!=color)return false;'),
 'two-knights':('rules.h','knights+bishops<=1','knights+bishops<=2'),
 'bishop-and-knight':('rules.h','(!knights&&bishops>0)','(bishops>0)'),
 'missing-black-king':('rules.h','kings[0]==1&&kings[1]==1','kings[1]==1'),
 'heavy-piece-ignored':('rules.h','}else return false;','}else continue;'),
 'wrong-square-color':('rules.h','int square=(i/8+i%8)%2;','int square=(i%8)%2;'),
 'missing-finish-hook':('rules.h','if(!draughts&&dead_material(b))','if(false&&!draughts&&dead_material(b))'),
 'bot-counts-draw-as-win':('bot.h','||n->b.end==CHESS_DEAD_MATERIAL',''),
 'ui-calls-draw-stalemate':('games.h','?"Ничья: нет материала"','?"Пат. Ничья"'),
}
flags=['/usr/bin/clang','-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-O1','-g']
try:
 for label,(file,old,new) in mutants.items():
  text=files[file];assert text.count(old)==1,(label,old)
  changed=text.replace(old,new);(ui/file).write_text(changed);(out/(label+'.source')).write_text(changed)
  cmd=flags+[str(ui/'test_dead_material.c'),'-o',str(out/label)]
  p=subprocess.run(cmd,capture_output=True,text=True);(out/(label+'.compile.stderr')).write_text(p.stderr);assert p.returncode==0,(label,p.stderr)
  p=subprocess.run([str(out/label)],env=env,capture_output=True,text=True,timeout=120)
  (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr)
  assert p.returncode!=0 and 'Assertion failed' in p.stderr and 'AddressSanitizer' not in p.stderr and 'runtime error:' not in p.stderr,(label,p.returncode,p.stderr)
  records.append(dict(label=label,compiled=True,assertion_failure=True,returncode=p.returncode))
  (ui/file).write_text(text)
finally:
 for n,t in files.items():(ui/n).write_text(t)
p=subprocess.run(flags+[str(ui/'test_dead_material.c'),'-o',str(out/'restored')],capture_output=True,text=True);assert p.returncode==0,p.stderr
p=subprocess.run([str(out/'restored')],env=env,capture_output=True,text=True,timeout=120);(out/'restored.stdout').write_text(p.stdout);(out/'restored.stderr').write_text(p.stderr);assert p.returncode==0,p.stderr
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in json.loads((s/'host-final-v2/source-hashes.json').read_text()).items():assert sha(ui/n)==h and sha(r/'system/virt-armv7/ui'/n)==h,n
(out/'result.json').write_text(json.dumps(dict(result='PASS',compiled_assertion_mutants=records,restored=True,actual_headers=True),indent=2)+'\n');print('PASS 10 compiled assertion mutants; accepted source restored and retested')
