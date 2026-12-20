import hashlib,json,shutil
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(base):
 assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
 return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
assert not (s/'checkpoint.json').exists()
p=r/'evidence/dead-material-draws-2026-12-09';assert sha(p/'final-verification.json')=='bd967553679b80dba9ea98119ec3b781f0979a32a38b4b43a66ec89f9dad5a4c'
m=json.loads((p/'final-verification.json').read_text());assert json.loads((p/'roundtrip-verification.json').read_text())['result']=='PASS'
for n,h in m['source_hashes'].items():
 assert sha(r/n)==h,n
 t=s/'before'/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,t)
for n,h in m['evidence_hashes'].items():assert sha(p/n)==h,n
old=json.loads((p/'checkpoint.json').read_text());protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 protected[name]=inventory(base);assert protected[name]==old['protected'][name],name
(s/'baseline.json').write_text(json.dumps(m['source_hashes'],indent=2)+'\n');(s/'checkpoint.json').write_text(json.dumps(dict(result='PASS',prior_manifest_sha256=sha(p/'final-verification.json'),protected=protected,baseline_paths=len(m['source_hashes'])),indent=2)+'\n');print('PASS checkpoint 311 paths, frozen predecessor, raw protected inventories')
