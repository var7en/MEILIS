import hashlib,json,os,re,socket,struct,subprocess,sys,time
from pathlib import Path
elf=Path(sys.argv[1]);out=Path(sys.argv[2]);mode=sys.argv[3];root=Path(sys.argv[4]);out.mkdir();sys.path.insert(0,str(root));import image
sha=lambda b:hashlib.sha256(b).hexdigest();data=elf.read_bytes();assert data[:6]==b'\x7fELF\x01\x01'
shoff=struct.unpack_from('<I',data,32)[0];shsize,shnum=struct.unpack_from('<HH',data,46);sections=[struct.unpack_from('<10I',data,shoff+i*shsize) for i in range(shnum)];symbols={}
for section in sections:
 if section[1]!=2:continue
 namesec=sections[section[6]];names=data[namesec[4]:namesec[4]+namesec[5]]
 for pos in range(section[4],section[4]+section[5],section[9]):
  n,addr,size,info,other,ndx=struct.unpack_from('<IIIBBH',data,pos);name=names[n:].split(b'\0',1)[0].decode()
  if name in ['games','history','saved_moves','draft_mode','inverted','menu_open','player','game_mode','nodes','level','visited','seed_state','search_kind']:
   assert name not in symbols and size>0,name;symbols[name]=dict(address=addr,size=size)
assert len(symbols)==13,symbols;(out/'symbols.json').write_text(json.dumps(symbols,indent=2)+'\n')
args=image.qemu_args(elf)+image.display_devices(portrait=True)+['-rtc','base=2026-12-09T12:00:00'];disk=None;disk_records={}
if mode=='disk':
 disk=out/'state.raw';disk.write_bytes(re.search(b'MEILUI01[0-9a-f]{64}',data)[0].ljust(5632,b'\0'));disk_records['initial']=sha(disk.read_bytes());args+=['-drive',f'file={disk},format=raw,if=none,id=ui','-device','virtio-blk-device,drive=ui']
a,b=socket.socketpair();args+=['-chardev',f'socket,id=test,fd={b.fileno()}','-object','monitor-qmp,id=q,chardev=test'];(out/'command.json').write_text(json.dumps(args,indent=2)+'\n');serial=bytearray();qrecords=[];frames={};snapshots={}
with a,b,subprocess.Popen(args,pass_fds=(b.fileno(),),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
 try:
  os.set_blocking(p.stdout.fileno(),False);a.settimeout(15);stream=a.makefile('rb');assert 'QMP' in json.loads(stream.readline())
  def q(cmd,**params):
   a.sendall(json.dumps(dict(execute=cmd,arguments=params)).encode()+b'\n')
   while True:
    line=stream.readline();assert line;response=json.loads(line)
    if 'event' not in response:break
   qrecords.append(dict(execute=cmd,arguments=params,response=response));assert 'return' in response,response;return response['return']
  q('qmp_capabilities')
  def prompt():
   buf=bytearray();deadline=time.monotonic()+12
   while time.monotonic()<deadline:
    d=p.stdout.read() or b'';buf.extend(d);serial.extend(d)
    if b'meilis> ' in buf:return bytes(buf)
    assert p.poll() is None,p.returncode;time.sleep(.01)
   raise AssertionError(('timeout',buf))
  assert b'MEILIS VIRTUAL BOOT OK' in prompt()
  def report(view):
   p.stdin.write(b'screen\n');p.stdin.flush();reply=prompt();assert ('view='+view).encode() in reply,reply
  def tap(x,y):
   for down in [True,False]:
    q('input-send-event',events=[dict(type='abs',data=dict(axis='x',value=round(x*32767/479))),dict(type='abs',data=dict(axis='y',value=round(y*32767/799))),dict(type='btn',data=dict(button='left',down=down))]);time.sleep(.04)
   time.sleep(.08)
  def capture(label):
   q('stop');d=out/label;d.mkdir();raw={}
   try:
    for name,spec in symbols.items():
     path=d/(name+'.bin');q('pmemsave',val=spec['address'],size=spec['size'],filename=str(path));raw[name]=path.read_bytes();assert len(raw[name])==spec['size']
    path=d/'frame.ppm';q('screendump',filename=str(path));frames[label]=sha(path.read_bytes())
   finally:q('cont')
   snapshots[label]={k:sha(v) for k,v in raw.items()};return raw
  dedicated=['games','history','saved_moves','draft_mode','inverted','menu_open','player']
  shared=['nodes','level','visited','seed_state','search_kind']
  def half(raw,name,ck):
   d=raw[name];assert len(d)%2==0;return d[len(d)//2*ck:len(d)//2*(ck+1)]
  def cleared(raw,ck):
   for n in dedicated:assert not any(half(raw,n,ck)),(n,ck)
  def unchanged_other(before,after,ck):
   for n in dedicated:assert half(before,n,1-ck)==half(after,n,1-ck),(n,ck)
   assert before['game_mode']==after['game_mode']
  def search_zero(raw):
   for n in shared:
    assert raw[n]==(b'\xff'*len(raw[n]) if n=='search_kind' else bytes(len(raw[n]))),n
  report('chess');initial=capture('initial');assert any(initial['history']) and any(initial['nodes']);assert initial['search_kind']==struct.pack('<i',1)
  tap(240,785);report('overview');home=capture('home');assert home==initial
  tap(60,216);report('chess');reopen=capture('reopened');assert reopen==initial and frames['reopened']==frames['initial']
  tap(400,32);report('overview');closed=capture('chess-closed');cleared(closed,0);unchanged_other(initial,closed,0)
  for n in shared:assert closed[n]==initial[n],n
  tap(180,216);report('checkers');checker=capture('checkers-open');unchanged_other(closed,checker,0)
  tap(240,785);report('overview');assert capture('checkers-home')==checker
  tap(180,216);report('checkers');tap(400,32);report('overview');both=capture('both-closed');cleared(both,0);cleared(both,1);search_zero(both)
  if disk:disk_records['after_home_close']=sha(disk.read_bytes());assert disk_records['after_home_close']==disk_records['initial']
  # Start and make actual moves in both games before testing catalogue removal.
  for ck,x in [(0,60),(1,180)]:
   tap(x,216);report('checkers' if ck else 'chess');tap(240,666);report('checkers' if ck else 'chess')
   if ck:tap(51,487);tap(105,433)
   else:tap(267,541);tap(267,433)
   tap(240,785);report('overview')
  restarted=capture('restarted');assert any(half(restarted,'games',0)) and any(half(restarted,'games',1));assert any(half(restarted,'history',0)) and any(half(restarted,'history',1))
  tap(180,696);report('store');tap(240,677);report('store')
  before_remove=capture('before-remove')
  for ck,y in [(0,240),(1,330)]:
   tap(346,y);report('store');confirm=capture('confirm-'+str(ck));assert confirm==before_remove
   tap(346,y);report('store');removed=capture('removed-'+str(ck));cleared(removed,ck);unchanged_other(before_remove,removed,ck);search_zero(removed);before_remove=removed
  if disk:disk_records['after_config_actions']=sha(disk.read_bytes())
  (out/'result.json').write_text(json.dumps(dict(result='PASS',mode=mode,frames=frames,snapshots=snapshots,home_exact=True,close_target_full_zero=True,other_game_preserved=True,other_search_preserved=True,owner_close_search_zero=True,remove_confirmation_preserves=True,remove_target_zero=True,disk_hashes=disk_records,disk_scope='Home/Close exact bytes only; new-game/remove intentionally save configuration',QMP_physical_RAM_read_only=True),indent=2)+'\n');print('PASS actual Home/Close/catalogue confirmation/remove + full dedicated/shared RAM:',mode)
 finally:
  p.kill();rest,err=p.communicate(timeout=10);serial.extend(rest or b'');(out/'serial.log').write_bytes(serial);(out/'qemu.stderr').write_bytes(err or b'');(out/'qmp.json').write_text(json.dumps(qrecords,indent=2)+'\n')
