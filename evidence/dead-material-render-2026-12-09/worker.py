"""Disposable QMP scenario plus independent atlas-pixel status oracle."""
import hashlib,json,os,re,socket,subprocess,sys,time
from pathlib import Path
elf=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();mode=sys.argv[3];out.mkdir();root=Path(sys.argv[4]).resolve();sys.path.insert(0,str(root));import image
sha=lambda b:hashlib.sha256(b).hexdigest()
font=(root/'ui/font_atlas.h').read_text();head=font.split('};',1)[0];glyphs=[list(map(int,g)) for g in re.findall(r'\{\s*(\d+),\s*(-?\d+),\s*(-?\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\}',head)];assert len(glyphs)==644
coverage=bytes(int(v,16) for v in re.findall(r'0x([0-9a-fA-F]{2})',font.split('ui_coverage[] = {',1)[1]))
W,H=480,800;band=(24,120,456,180);qrecords=[];frames={};serial=bytearray()
def crop(rgb,box):
 x,y,xx,yy=box;return b''.join(rgb[(r*W+x)*3:(r*W+xx)*3] for r in range(y,yy))
def oracle(message):
 x=24;top=band[1];bw=band[2]-band[0];bh=band[3]-top;rgb=bytearray(b'\xff'*(bw*bh*3))
 for ch in message:
  cp=ord(ch);idx=95+cp-1040 if 1040<=cp<=1103 else 159 if cp==1025 else 160 if cp==1105 else (cp if 32<=cp<=126 else 63)-32
  offset,left,dy,width,height,advance=glyphs[322+idx]
  for row in range(height):
   for col in range(width):
    pixel=row*width+col;packed=coverage[offset+pixel//2];alpha=(packed&15) if pixel&1 else packed>>4
    if not alpha:continue
    alpha+=alpha==15;xx=x+left+col;yy=160+dy+row;assert band[0]<=xx<band[2] and top<=yy<band[3]
    i=((yy-top)*bw+xx-band[0])*3
    for c in range(3):rgb[i+c]=(rgb[i+c]*(16-alpha)+8)//16
  x+=advance
 return bytes(rgb)
want={m:oracle(m) for m in ['Ход белых','Ничья: нет материала','Пат. Ничья','Победа белых','Победа чёрных']};assert len({sha(b) for b in want.values()})==5
args=image.qemu_args(elf)+image.display_devices(portrait=True)+['-rtc','base=2026-12-09T12:00:00']
disk=None;before_disk=None
if mode=='disk':
 disk=out/'state.raw';before_disk=re.search(b'MEILUI01[0-9a-f]{64}',elf.read_bytes())[0].ljust(5632,b'\0');disk.write_bytes(before_disk)
 args+=['-drive',f'file={disk},format=raw,if=none,id=ui','-device','virtio-blk-device,drive=ui']
a,b=socket.socketpair();args+=['-chardev',f'socket,id=test,fd={b.fileno()}','-object','monitor-qmp,id=q,chardev=test'];(out/'command.json').write_text(json.dumps(args,indent=2)+'\n')
with a,b,subprocess.Popen(args,pass_fds=(b.fileno(),),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
 try:
  os.set_blocking(p.stdout.fileno(),False);a.settimeout(10);stream=a.makefile('rb');assert 'QMP' in json.loads(stream.readline())
  def q(cmd,**params):
   a.sendall(json.dumps(dict(execute=cmd,arguments=params)).encode()+b'\n')
   while True:
    line=stream.readline();assert line,'QMP closed';response=json.loads(line)
    if 'event' not in response:break
   qrecords.append(dict(execute=cmd,arguments=params,response=response));assert 'return' in response,response;return response['return']
  q('qmp_capabilities')
  def prompt():
   buf=bytearray();deadline=time.monotonic()+12
   while time.monotonic()<deadline:
    data=p.stdout.read() or b'';buf.extend(data);serial.extend(data)
    if b'meilis> ' in buf:return bytes(buf)
    assert p.poll() is None,p.returncode;time.sleep(.01)
   raise AssertionError(('serial timeout',bytes(buf)))
  assert b'MEILIS VIRTUAL BOOT OK' in prompt()
  def report(view,moves=None):
   p.stdin.write(b'screen\n');p.stdin.flush();reply=prompt();assert ('view='+view).encode() in reply,reply
   if moves is not None:assert ('moves='+str(moves)+'\r').encode() in reply,reply
   return reply
  def tap(x,y):
   for down in [True,False]:
    q('input-send-event',events=[dict(type='abs',data=dict(axis='x',value=round(x*32767/479))),dict(type='abs',data=dict(axis='y',value=round(y*32767/799))),dict(type='btn',data=dict(button='left',down=down))]);time.sleep(.04)
   time.sleep(.08)
  def snap(name,message=None):
   path=out/(name+'.ppm');q('screendump',filename=str(path));data=path.read_bytes();header=re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s',data);assert header and tuple(map(int,header.groups()))==(W,H,255)
   rgb=data[header.end():];assert len(rgb)==W*H*3;frames[name]=dict(ppm_sha256=sha(data),rgb_sha256=sha(rgb),board_sha256=sha(crop(rgb,(24,190,456,622))),band_sha256=sha(crop(rgb,band)))
   if message is not None:
    expected=want[message];actual=crop(rgb,band);(out/(name+'-expected-status.rgb')).write_bytes(expected)
    assert actual==expected,('status pixel mismatch',name,message,sha(actual),sha(expected),sum(a!=b for a,b in zip(actual,expected)))
   return rgb
  report('chess',0);initial=snap('before','Ход белых')
  tap(267,595);tap(213,595);report('chess',1);draw=snap('draw','Ничья: нет материала');assert crop(draw,(24,190,456,622))!=crop(initial,(24,190,456,622))
  for x,y in [(267,217),(213,217),(159,595),(213,541)]:tap(x,y)
  report('chess',1);blocked=snap('blocked','Ничья: нет материала');assert blocked==draw
  tap(240,785);report('overview');snap('home');tap(60,216);report('chess',1);retained=snap('reopened','Ничья: нет материала');assert retained==draw
  tap(120,728);report('chess',0);undo=snap('undo','Ход белых');assert undo==initial
  tap(267,595);tap(213,595);report('chess',1);assert snap('redraw','Ничья: нет материала')==draw
  tap(400,32);report('overview');tap(60,216);report('chess',1);snap('closed-menu')
  # Menu must be visible; the board/status crop cannot survive Close/reopen.
  assert frames['closed-menu']['board_sha256']!=frames['draw']['board_sha256']
  if disk:assert disk.read_bytes()==before_disk
  (out/'result.json').write_text(json.dumps(dict(result='PASS',mode=mode,real_ramfb=True,stubs=False,test_setup_injected=True,status_band=band,pixel_oracles={m:sha(v) for m,v in want.items()},frames=frames,terminal_blocked=True,home_retained=True,undo_restored=True,close_reopened_menu=True,disk_unchanged=(disk is None or disk.read_bytes()==before_disk)),ensure_ascii=False,indent=2)+'\n');print('PASS real ramfb status pixels, terminal blocking, Home retention, Undo and Close/menu:',mode)
 finally:
  p.kill();rest,err=p.communicate(timeout=10);serial.extend(rest or b'');(out/'serial.log').write_bytes(serial);(out/'qemu.stderr').write_bytes(err or b'');(out/'qmp.json').write_text(json.dumps(qrecords,indent=2)+'\n');(out/'frames.json').write_text(json.dumps(frames,indent=2)+'\n')
