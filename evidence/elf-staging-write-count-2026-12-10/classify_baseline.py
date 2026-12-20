"""Classify retained baseline execution without rerunning the one-shot tests."""
import hashlib,json,re
from pathlib import Path
s=Path(__file__).resolve().parent;d=s/'baseline-v1';assert not (d/'result.json').exists();err=(d/'write-count-1.stderr').read_text();raw=(d/'write-count-1.stdout').read_text();runs=json.loads((d/'commands.json').read_text());reports=[json.loads(line) for line in raw.splitlines() if line.startswith('{')]
assert len(runs)==1 and runs[0]['returncode']==1 and 'Ran 9 tests' in err and 'FAILED (failures=8)' in err and 'errors=' not in err
assert err.count('AssertionError: 1 != 0 : incomplete staging write')==8 and len(reports)==8
assert all(x['replace_calls']==x['portable_calls']==1 and x['published_bytes']==x['actual']<x['source_bytes'] and x['error_type']=='NoneType' for x in reports)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in json.loads((d/'source-hashes.json').read_text()).items():assert sha(d/'source-inputs'/n)==sha(d/'work'/n)==h
assert not list((d/'temp').iterdir());result=dict(result='REPRODUCED',baseline_assertions=8,new_tests=9,unit_tests_per_run=9,repeats=1,source_snapshot_unchanged=True,actual_build_qemu=False,runner_postcheck_failed=True,postcheck_limit='runner counted assertion text twice because traceback includes source; raw test result and byte reports independently classified, no test replay',reports=reports,runs=runs)
(d/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('REPRODUCED8 behavioral assertion failures; actual truncated files published; one control PASS; raw runner postcheck failure retained; no replay')
