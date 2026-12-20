import hashlib,json,os,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;out=s/'baseline-v2';assert not out.exists()
cmd=[sys.executable,'-B',str(s/'test_calendar_host.py'),'--source',str(s/'before/system/virt-armv7/ui/tools.h'),'--out',str(out),'--compile-only']
p=subprocess.run(cmd,capture_output=True,timeout=120);assert p.returncode==0,p.stderr.decode()
(out/'driver.stdout').write_bytes(p.stdout);(out/'driver.stderr').write_bytes(p.stderr)
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1');records=[]
for month in range(1,12):
 p=subprocess.run([str(out/'test'),str(month)],cwd=out,env=env,capture_output=True,timeout=60)
 (out/f'month-{month}.stdout').write_bytes(p.stdout);(out/f'month-{month}.stderr').write_bytes(p.stderr)
 assert p.returncode==-6 and b'Assertion failed: (shown_month==before+days(2105,month))' in p.stderr and b'AddressSanitizer' not in p.stderr and b'runtime error:' not in p.stderr,(month,p.returncode,p.stderr.decode())
 records.append(dict(month=month,returncode=p.returncode,assertion='shown_month==before+days(2105,month)'))
(out/'result.json').write_text(json.dumps(dict(result='REPRODUCED',assertion_failures=len(records),records=records,compile_command=cmd),indent=2)+'\n');print('REPRODUCED11 calendar month-navigation assertion failures, January..November2105; no sanitizer errors')
