import json,os,subprocess,sys
from pathlib import Path
s=Path(__file__).resolve().parent;o=s/sys.argv[1];o.mkdir();env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='halt_on_error=1')
cmd=['/usr/bin/clang','-std=c11','-Wall','-Wextra','-Werror','-Wno-unused-function','-fsanitize=address,undefined','-g','-I',str(s/'headers'),str(s/'baseline.c'),'-o',str(o/'baseline')]
p=subprocess.run(cmd,capture_output=True,text=True);(o/'compile.stdout').write_text(p.stdout);(o/'compile.stderr').write_text(p.stderr);assert p.returncode==0
runs=[]
for kind in range(4):
 p=subprocess.run([str(o/'baseline'),str(kind)],env=env,capture_output=True,text=True)
 (o/f'{kind}.stdout').write_text(p.stdout);(o/f'{kind}.stderr').write_text(p.stderr)
 assert p.returncode!=0 and 'Assertion failed' in p.stderr and 'actual_end=0' in p.stderr and 'AddressSanitizer' not in p.stderr and 'runtime error:' not in p.stderr
 runs.append(dict(kind=kind,returncode=p.returncode,compiled=True,assertion_failure=True))
(o/'result.json').write_text(json.dumps(dict(result='EXPECTED_FAILURES',command=cmd,runs=runs),indent=2)+'\n');print('PASS four compiled baseline assertion failures: end=0, expected=3')
