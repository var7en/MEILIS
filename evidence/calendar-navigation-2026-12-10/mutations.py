"""Assertion-detected exact-source calendar mutations; private variants only."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];out=s/'mutations-v1';out.mkdir();source=(r/'system/virt-armv7/ui/tools.h').read_text()
fixed='if(x>370&&(first.y<2105||(first.y==2105&&first.m<12)))shown_month+=count;'
variants=[
 ('old-year-cap',fixed,'if(x>370&&first.y<2105)shown_month+=count;'),
 ('no-end-cap',fixed,'if(x>370)shown_month+=count;'),
 ('inclusive-year-cap',fixed,'if(x>370&&first.y<=2105)shown_month+=count;'),
 ('november-stop',fixed,'if(x>370&&(first.y<2105||(first.y==2105&&first.m<11)))shown_month+=count;'),
 ('skip-forward-day',fixed,'if(x>370&&(first.y<2105||(first.y==2105&&first.m<12)))shown_month+=count+1;'),
 ('backward-off-by-one','shown_month-=from_day(shown_month-1).d;','shown_month-=from_day(shown_month-1).d-1;'),
 ('gregorian-century','(year%100 || !(year%400))','true'),
 ('weekday-offset','unsigned pos=(shown_month+3)%7+i;','unsigned pos=(shown_month+4)%7+i;'),
 ('selection-stale-past','day=value;past=false;return;','day=value;return;'),
 ('forward-clears-reminder',fixed,'if(x>370&&(first.y<2105||(first.y==2105&&first.m<12))){shown_month+=count;due_min[1]=0;}'),
]
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1');records=[]
for label,old,new in variants:
 assert source.count(old)==1,label
 d=out/label;d.mkdir();mutant=source.replace(old,new);p=d/'tools.h';p.write_text(mutant)
 cmd=[sys.executable,'-B',str(r/'system/virt-armv7/ui/test_calendar_host.py'),'--source',str(p),'--out',str(d/'run'),'--compile-only']
 built=subprocess.run(cmd,capture_output=True,timeout=120);(d/'driver.stdout').write_bytes(built.stdout);(d/'driver.stderr').write_bytes(built.stderr);assert built.returncode==0,(label,built.stderr.decode())
 run=subprocess.run([str(d/'run/test')],cwd=d/'run',capture_output=True,env=env,timeout=300);(d/'stdout').write_bytes(run.stdout);(d/'stderr').write_bytes(run.stderr)
 assert run.returncode==-6 and b'Assertion failed:' in run.stderr and b'AddressSanitizer' not in run.stderr and b'runtime error:' not in run.stderr,(label,run.returncode,run.stderr.decode())
 records.append(dict(label=label,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),compiled=True,assertion_detected=True,returncode=run.returncode))
 (out/'records.json').write_text(json.dumps(records,indent=2)+'\n')
assert len({v['sha256'] for v in records})==len(variants)==10
(out/'result.json').write_text(json.dumps(dict(result='PASS',unique_compiled_mutants=10,assertion_detected=10,records=records),indent=2)+'\n');print('PASS10 unique calendar compiled behavioral mutants, assertion-detected without sanitizer errors')
