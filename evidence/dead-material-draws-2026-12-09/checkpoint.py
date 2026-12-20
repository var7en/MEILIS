import hashlib,json,shutil
from pathlib import Path
stage=Path(__file__).resolve().parent;root=stage.parents[1]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def inventory(base):
 assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
 return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
assert not (stage/'checkpoint.json').exists()
prior=root/'evidence/startup-log-guards-2026-12-09';m=json.loads((prior/'final-verification.json').read_text())
assert sha(prior/'final-verification.json')=='475d0f04b22ac5b95240d12a730bebd0853d81b64d40e44509f81b6973c3a004'
assert json.loads((prior/'roundtrip-verification.json').read_text())['result']=='PASS'
for n,h in m['source_hashes'].items():
 assert sha(root/n)==h,n
 p=stage/'before'/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/n,p)
for n,h in m['evidence_hashes'].items():assert sha(prior/n)==h,n
protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 observed=inventory(base);assert observed==json.loads((prior/(name+'-observed.json')).read_text());protected[name]=observed
(stage/'baseline.json').write_text(json.dumps(m['source_hashes'],indent=2)+'\n')
(stage/'checkpoint.json').write_text(json.dumps(dict(result='PASS',prior_manifest_sha256=sha(prior/'final-verification.json'),baseline_paths=len(m['source_hashes']),protected=protected),indent=2)+'\n')
for n in ['rules.h','bot.h','games.h','test_rules.c','test_games.c']:
 p=stage/'headers'/n;p.parent.mkdir(exist_ok=True);shutil.copyfile(root/'system/virt-armv7/ui'/n,p)
print('PASS checkpoint',len(m['source_hashes']),'paths; protected raw hashes only')
