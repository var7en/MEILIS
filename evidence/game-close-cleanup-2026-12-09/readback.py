"""Separate-process final byte/lifecycle readback, never test replay."""
import hashlib,json,struct
from datetime import datetime,timezone
from pathlib import Path
s=Path(__file__).resolve().parent;r=s.parents[1];target=s/'roundtrip-verification.json';assert not target.exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def inventory(base):
 assert base.is_dir() and not any(p.is_symlink() for p in base.rglob('*'))
 return {str(p.relative_to(base)):sha(p) for p in sorted(base.rglob('*')) if p.is_file()}
m=load(s/'final-verification.json');assert m['result']=='PASS' and m['live_runtime_changed'] and not m['independent_review'];assert len(m['source_hashes'])==313 and len(m['frozen_evidence_unchanged'])==21
for n,h in m['source_hashes'].items():assert sha(r/n)==h,n
for n,h in m['evidence_hashes'].items():assert sha(s/n)==h,n
old=load(s/'baseline.json');assert set(m['source_hashes'])==set(old)|set(m['new_source_files']);assert {n for n,h in old.items() if sha(r/n)!=h}==set(m['changed_baseline_files'])
for n,h in old.items():assert sha(s/'before'/n)==h,n
for n,v in load(s/'append-receipts.json').items():
 b=(r/n).read_bytes();assert hashlib.sha256(b[:v['prefix_bytes']]).hexdigest()==v['prefix_sha256'] and len(b)==v['prefix_bytes']+v['appended_bytes'];assert b[:v['prefix_bytes']]==(s/'before'/n).read_bytes()
frozen_files=0
for name,v in m['frozen_evidence_unchanged'].items():
 base=r/'evidence'/name;p=base/('evidence-manifest.json' if name=='controls-navigation-2026-12-08' else 'final-verification.json');assert sha(p)==v['manifest_sha256'],name;fm=load(p);hashes={n:x['sha256'] for n,x in fm.items()} if name=='controls-navigation-2026-12-08' else fm['evidence_hashes']
 for n,h in hashes.items():assert sha(base/n)==h,(name,n)
 frozen_files+=len(hashes)
c=load(s/'checkpoint.json');protected={}
for name,base in [('production',Path.home()/'Library/Application Support/org.meilis.osbuilder'),('installed',Path.home()/'Applications/MEILIS OS Builder.app')]:
 current=inventory(base);assert current==c['protected'][name];protected[name]=len(current)
assert protected==dict(production=56,installed=5)
assert sha(r/'system/virt-armv7/build/meilis.elf')=='944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb'
ptr=load(s/'pointer-v2/result.json');assert sha(s/'pointer-v2/build1/meilis.elf')==sha(s/'pointer-v2/build2/meilis.elf')==ptr['elf_sha256']
guest=load(s/'guest-v1/result.json');assert sha(s/'guest-v1/first/game-cleanup.elf')==sha(s/'guest-v1/repeat/game-cleanup.elf')==guest['elf_sha256']
dedicated=['games','history','saved_moves','draft_mode','inverted','menu_open','player'];shared=['nodes','level','visited','search_kind'];readbacks=0
for mode in ['none','disk']:
 prior=None
 for i in [1,2]:
  base=s/f'pointer-v2/{mode}{i}';v=load(base/'result.json');symbols=load(base/'symbols.json');assert 'seed_state' not in symbols and v['compiler_eliminated_globals']==['seed_state'];raw={}
  for label,hashes in v['snapshots'].items():
   raw[label]={}
   for n,h in hashes.items():
    b=(base/label/(n+'.bin')).read_bytes();assert len(b)==symbols[n]['size'] and hashlib.sha256(b).hexdigest()==h;raw[label][n]=b;readbacks+=1
   assert sha(base/label/'frame.ppm')==v['frames'][label]
  assert raw['initial']==raw['home']==raw['reopened'];assert v['frames']['initial']==v['frames']['reopened']
  def half(d,n,ck):
   b=d[n];assert len(b)%2==0;return b[len(b)//2*ck:len(b)//2*(ck+1)]
  def zero(d,ck):
   for n in dedicated:assert not any(half(d,n,ck)),(label,n,ck)
  def other(before,after,ck):
   for n in dedicated:assert half(before,n,1-ck)==half(after,n,1-ck),n
   assert before['game_mode']==after['game_mode']
  def clean_shared(d):
   for n in shared:assert d[n]==(struct.pack('<i',-1) if n=='search_kind' else bytes(len(d[n]))),n
  assert raw['initial']['search_kind']==struct.pack('<i',1) and any(raw['initial']['nodes'])
  zero(raw['chess-closed'],0);other(raw['initial'],raw['chess-closed'],0)
  for n in shared:assert raw['chess-closed'][n]==raw['initial'][n],n
  assert raw['checkers-open']==raw['checkers-home'];zero(raw['both-closed'],0);zero(raw['both-closed'],1);clean_shared(raw['both-closed'])
  assert any(half(raw['restarted'],'history',0)) and any(half(raw['restarted'],'history',1))
  before=raw['before-remove']
  for ck in [0,1]:
   assert raw[f'confirm-{ck}']==before;after=raw[f'removed-{ck}'];zero(after,ck);other(before,after,ck);clean_shared(after);before=after
  if mode=='disk':assert v['disk_hashes']['initial']==v['disk_hashes']['after_home_close'] and sha(base/'state.raw')==v['disk_hashes']['after_config_actions']
  if prior:assert prior['frames']==v['frames'] and prior['snapshots']==v['snapshots']
  prior=v
result=dict(result='PASS',at_utc=datetime.now(timezone.utc).isoformat(),manifest_sha256=sha(s/'final-verification.json'),source_files=len(m['source_hashes']),evidence_files=len(m['evidence_hashes']),frozen_stages=21,frozen_files=frozen_files,protected=protected,append_only_logs=True,canonical_preserved=True,runtime_changed=True,actual_UI_ram_blobs_rechecked=readbacks,actual_UI_ownership_and_zero_rechecked=True,test_replayed=False,independent_review=False)
with target.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
