"""One-shot final native bridge matrix; independent disposable outputs."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
stage=Path(__file__).resolve().parent
root=stage.parents[1]
out=stage/'matrix-v5'
out.mkdir(exist_ok=False)
fixture=root/'evidence/tile-groups-2026-12-09/fixture-v3'
def run(spec):
    suite,without=spec
    name=suite+('-no-volume' if without else '')
    argv=[sys.executable,str(root/'OS-BUILDER/tests/test_native_preview.py'),'--suite',suite,'--out',str(out/name),'--elf',str(fixture/'meilis.elf'),'--config',str(fixture/'config.json')]
    if without:argv.append('--without-volume')
    p=subprocess.run(argv,cwd=root,capture_output=True,text=True,timeout=240)
    (out/(name+'.log')).write_text(json.dumps(argv)+'\n'+p.stdout+p.stderr+f'\nexit={p.returncode}\n')
    return dict(name=name,exit=p.returncode)
with ThreadPoolExecutor(max_workers=3) as pool:
    results=list(pool.map(run,[('runtime',False),('organizer',False),('groups',False),('organizer',True),('groups',True)]))
record=dict(result='PASS' if all(r['exit']==0 for r in results) else 'FAIL',runs=results)
(out/'result.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
assert record['result']=='PASS'
