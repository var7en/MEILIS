"""Independent post-run readback, not a rerun of the regression campaign."""
import hashlib,json,re
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];run=s/'regression-v1';out=s/'regression-readback-v1';out.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
commands=json.loads((run/'commands.json').read_text());assert len(commands)==2 and all(c['returncode']==0 for c in commands)
a=(run/'regression.stdout').read_text();b=(run/'builder-embedded.stdout').read_text()
assert 'RESULT: 32/32 QEMU checks plus persistence;' in a and 'PASS reproducible program, initial image and ELF' in a
assert 'PASS complete local include closure for 57 Builder inputs' in b and 'RESULT: isolated Builder bundled-source compile/ELF/boot PASS; no publication' in b
hashes=json.loads((run/'source-hashes.json').read_text())
for n,h in hashes.items():assert sha(run/'source-inputs'/n)==h and sha(run/'work'/n)==h and sha(r/n)==h,n
names=re.findall(r'"([^"]+)"',(run/'source-inputs/OS-BUILDER/src-tauri/build.rs').read_text().split('let files = [',1)[1].split('];',1)[0]);assert len(names)==len(set(names))==57
assert sha(run/'embedded-build/meilis.elf')==sha(run/'regression-build/meilis.elf')
result=dict(result='PASS',source_files=len(hashes),regression_checks=32,scratch_persistence=True,reproducibility=True,builder_embedded_files=57,exact_sources_unchanged=True,execution_returncodes=[c['returncode'] for c in commands],original_runner_report='FAILED after both successful executions: expected absent phrase 57 embedded source files; postcheck uses actual established PASS markers, no test rerun',artifact_sha256=sha(run/'regression-build/meilis.elf'))
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
