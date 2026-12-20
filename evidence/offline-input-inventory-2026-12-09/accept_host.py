"""One-shot isolated source-input inventory tests, CLI readback and sensitivity samples."""
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

stage = Path(__file__).resolve().parent
root = stage.parents[1]
out = stage/'host-v3'
out.mkdir(exist_ok=False)
source = out/'source-inputs'
index = 'OS-BUILDER/src-tauri/build.rs'
tool = 'OS-BUILDER/scripts/offline_input_inventory.py'
test = 'OS-BUILDER/tests/test_offline_input_inventory.py'
text = (root/index).read_text()
body = text.split('let files = [', 1)[1].split('];', 1)[0]
names = [index, tool, test]+['system/virt-armv7/'+n for n in re.findall(r'"([^"]+)"', body)]
assert len(names) == 60
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for name in names:
    target = source/name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root/name, target)
for name in [tool, test]:
    ast.parse((source/name).read_text(), filename=name)
commands = []
env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
env.pop('MEILIS_INVENTORY_TEST_MODULE', None)


def run(label, args, expected=0, extra=None):
    argv = list(map(str, [sys.executable, '-B', *args]))
    result = subprocess.run(argv, capture_output=True, timeout=60, env={**env, **(extra or {})})
    (out/(label+'.stdout')).write_bytes(result.stdout)
    (out/(label+'.stderr')).write_bytes(result.stderr)
    commands.append(dict(label=label, argv=argv, returncode=result.returncode))
    (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
    assert result.returncode == expected, (label, result.returncode, result.stderr.decode(errors='replace'))
    return result


for i in [1, 2]:
    result = run('tests-'+str(i), [source/test])
    assert b'\nOK\n' in result.stderr
first = run('snapshot-1', [source/tool, '--root', source, 'snapshot'])
second = run('snapshot-2', [source/tool, '--root', source, 'snapshot'])
assert first.stdout == second.stdout and not first.stderr and not second.stderr
baseline = out/'local-snapshot.json'
baseline.write_bytes(first.stdout)
digest = sha(baseline)
result = run('check', [source/tool, '--root', source, 'check', '--baseline', baseline, '--baseline-sha256', digest])
assert json.loads(result.stdout)['result'] == 'MATCH'
mutations = {
    'allow-symlinks': (' | os.O_NOFOLLOW', ''),
    'allow-hardlinks': (' or before.st_nlink != 1', ''),
    'unreviewed-generator': ("if hashlib.sha256(shape.encode('utf-8')).hexdigest() != INDEX_SHAPE_SHA256:", 'if False:'),
    'ignore-baseline-pin': ('if hashlib.sha256(data).hexdigest() != digest:', 'if False:'),
    'duplicate-json': ('if key in value:', 'if False:'),
    'false-compatibility': ("compatibility='not-tested', licensing=", "compatibility='qualified', licensing="),
    'no-total-limit': ('if total > MAX_TOTAL:', 'if False:'),
    'fake-content-hash': ('sha256=hashlib.sha256(data).hexdigest()', "sha256='0'*64"),
}
mutant_results = {}
original = (source/tool).read_text()
for name, (old, new) in mutations.items():
    assert old in original
    path = out/(name+'.py')
    path.write_text(original.replace(old, new))
    ast.parse(path.read_text())
    result = run('mutant-'+name, [source/test], expected=1, extra={'MEILIS_INVENTORY_TEST_MODULE': str(path)})
    assert b'FAILED (failures=' in result.stderr and b'ERROR:' not in result.stderr
    mutant_results[name] = dict(parsed=True, returncode=1, assertion_failures=True)
for name in names:
    assert sha(root/name) == sha(source/name), name
value = json.loads(first.stdout)
result = dict(result='PASS', source_hashes={n: sha(source/n) for n in names},
              indexed_inputs=len(value['entries']), tests_per_run=len(re.findall(r'^test_', (out/'tests-1.stderr').read_text(), re.M)),
              repeated_test_runs=2, deterministic_snapshot=True, explicit_local_pin_match=True,
              mutation_checks=mutant_results,
              scope='Read-only byte inventory of existing literal build.rs list, trusted quiescent POSIX root; no tool execution/network/install/feature-tested compatibility/signature/licence assessment')
(out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
(out/'hashes.json').write_text(json.dumps({str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}, indent=2)+'\n')
print(json.dumps({k: v for k, v in result.items() if k != 'source_hashes'}, indent=2))
