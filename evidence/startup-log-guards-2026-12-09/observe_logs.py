"""Observe prior evidence log sizes only, not a live-launch qualification."""
import hashlib,json
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1];output=stage/'prior-log-observation.json';assert not output.exists()
logs={}
for p in sorted((root/'evidence').rglob('*.log')):
    if stage in p.parents or p.is_symlink() or not p.is_file() or not ('serial' in p.name or 'launch' in p.name):continue
    data=p.read_bytes();logs[str(p.relative_to(root))]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
assert logs and max(v['bytes'] for v in logs.values())<=2_000_000
result=dict(result='PASS',scope='observational historical evidence only; not all future logs, live start or package acceptance',observed_logs=len(logs),largest_bytes=max(v['bytes'] for v in logs.values()),logs=logs)
with output.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='logs'},indent=2))
