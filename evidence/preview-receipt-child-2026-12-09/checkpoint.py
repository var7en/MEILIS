import hashlib,json,shutil
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];assert not (s/'checkpoint.json').exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=r/'evidence/chess-special-transitions-2026-12-09';assert sha(p/'final-verification.json')=='34bb684349061c195a0e31bab167c92c1c6f7f20cdba776d7dfa5d2608277b88';m=json.loads((p/'final-verification.json').read_text());assert json.loads((p/'roundtrip-verification.json').read_text())['result']=='PASS'
for n,h in m['source_hashes'].items():
 assert sha(r/n)==h,n;t=s/'before'/n;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(r/n,t)
for n,h in m['evidence_hashes'].items():assert sha(p/n)==h
old=json.loads((p/'checkpoint.json').read_text());protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 assert not any(x.is_symlink() for x in base.rglob('*'));protected[name]={str(x.relative_to(base)):sha(x) for x in sorted(base.rglob('*')) if x.is_file()};assert protected[name]==old['protected'][name]
(s/'baseline.json').write_text(json.dumps(m['source_hashes'],indent=2)+'\n');(s/'checkpoint.json').write_text(json.dumps(dict(result='PASS',prior_manifest_sha256=sha(p/'final-verification.json'),protected=protected,baseline_paths=len(m['source_hashes'])),indent=2)+'\n');print('PASS checkpoint317/raw protected56+5/prior frozen special transitions')
