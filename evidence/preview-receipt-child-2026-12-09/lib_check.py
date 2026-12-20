import hashlib,json,os,subprocess
from pathlib import Path
s=Path(__file__).resolve().parent;o=s/'lib-check-v1';o.mkdir(exist_ok=False);work=s/'host-v1/work';env=dict(os.environ,PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_NET_OFFLINE='true',CARGO_TARGET_DIR=str(s/'cargo-target'),RUSTUP_AUTO_INSTALL='0');cmd=[str(Path.home()/'.cargo/bin/cargo'),'check','--locked','--offline','--lib'];(o/'command.json').write_text(json.dumps(dict(command=cmd,cwd=str(work/'OS-BUILDER/src-tauri')),indent=2)+'\n')
with (o/'stdout').open('xb') as out,(o/'stderr').open('xb') as err:p=subprocess.run(cmd,cwd=work/'OS-BUILDER/src-tauri',env=env,stdout=out,stderr=err,timeout=1800)
assert p.returncode==0,(o/'stderr').read_text();(o/'result.json').write_text(json.dumps(dict(result='PASS',returncode=p.returncode,non_test_lib=True),indent=2)+'\n');print('PASS non-test locked offline lib check')
