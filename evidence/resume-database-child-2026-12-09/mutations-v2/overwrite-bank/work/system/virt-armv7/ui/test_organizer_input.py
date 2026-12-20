"""Exercise the shared RAM organizer through QEMU pointer and raw keyboard input."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import image
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('elf',type=Path)
parser.add_argument('config',type=Path)
parser.add_argument('--out',type=Path,required=True)
parser.add_argument('--without-volume',action='store_true')
args=parser.parse_args()
args.out.mkdir(parents=True,exist_ok=False)
elf=args.elf.resolve()
before=hashlib.sha256(elf.read_bytes()).hexdigest()
cells=list(json.loads(args.config.read_text())['home'][1:])
transcript=[]
with tempfile.TemporaryDirectory(prefix='organizer-guest-',dir=args.out) as td:
    disk=Path(td)/'ui.raw'
    disk.write_bytes(re.search(b'MEILUI01[0-9a-f]{64}',elf.read_bytes())[0].ljust(5632,b'\0'))
    a,b=socket.socketpair()
    disk_before=disk.read_bytes()
    argv=image.qemu_args(elf)+image.display_devices(portrait=True)+[
        '-rtc','base=2026-12-07T12:00:00','-chardev',f'socket,id=test,fd={b.fileno()}',
        '-object','monitor-qmp,id=q,chardev=test']
    if not args.without_volume:
        argv+=['-drive',f'file={disk},format=raw,if=none,id=ui','-device','virtio-blk-device,drive=ui']
    with a,b,subprocess.Popen(argv,pass_fds=(b.fileno(),),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
        try:
            os.set_blocking(p.stdout.fileno(),False);a.settimeout(5);stream=a.makefile('rb')
            assert 'QMP' in json.loads(stream.readline())
            def q(cmd,**params):
                a.sendall(json.dumps(dict(execute=cmd,arguments=params)).encode()+b'\n')
                while True:
                    result=json.loads(stream.readline())
                    if 'event' not in result:break
                assert 'return' in result,result
            q('qmp_capabilities')
            def read():
                data=b''
                for _ in range(500):
                    data+=p.stdout.read() or b''
                    if b'meilis> ' in data:
                        text=data.decode();transcript.append(text);return text
                    time.sleep(.01)
                raise AssertionError(data)
            assert 'VIRTUAL BOOT OK' in read()
            def serial(command,*markers):
                p.stdin.write(command.encode()+b'\n');p.stdin.flush();text=read()
                for marker in markers:assert marker in text,(marker,text)
                return text
            def tap(x,y,sx=None,sy=None):
                for down,tx,ty in ((True,x if sx is None else sx,y if sy is None else sy),(False,x,y)):
                    q('input-send-event',events=[dict(type='abs',data=dict(axis='x',value=round(tx*32767/479))),
                        dict(type='abs',data=dict(axis='y',value=round(ty*32767/799))),dict(type='btn',data=dict(button='left',down=down))])
                time.sleep(.05)
            def event(code,down):
                q('input-send-event',events=[dict(type='key',data=dict(down=down,key=dict(type='qcode',data=code)))])
                time.sleep(.025)
            def key(code):event(code,True);event(code,False)
            def chord(mod,code):event(mod,True);key(code);event(mod,False)
            def home():tap(240,785)
            def coord(app):
                i=cells.index(app);return 60+i%4*120,680 if i>=20 else 104+112*(i//4)
            def launch(app):home();tap(*coord(app))
            def state(kind,count,composing=0,focus=0,length=0,**extra):
                text=serial('adaptive',f'input: focus={focus} bytes={length} ',
                    f'organizer: active=1 composing={composing} kind={kind} count={count} ',
                    'delivery=absent persistence=absent')
                for name,value in extra.items():assert f' {name}={value}' in text,text
                return text
            def tab(kind):tap(75+110*kind,173)
            def add(kind,count):tap(220,665);state(kind,count,1)
            def field(which,kind,count,length=0):
                tap(210,170 if which==4 else 260);state(kind,count,1,which,length)
            def done():tap(220,725)
            def save():tap(350,725)
            def back():tap(110,300,2,300)
            def snap(name):q('screendump',filename=str((args.out/(name+'.ppm')).resolve()))
            launch('6');tap(220,428);state(3,0)
            tab(0);add(0,0);save();state(0,0,1,result=1)
            field(4,0,0);key('q');state(0,0,1,4,2);key('ret');state(0,0,1,4,2)
            home();serial('adaptive','input: focus=0 bytes=0 ')
            tap(*coord('C'));state(0,0,1,4,2)
            event('shift',True);home();tap(*coord('6'));key('q');state(0,0,1,4,2)
            event('shift',False);key('q');state(0,0,1,4,4)
            tap(240,150,240,8);serial('adaptive','input: focus=0 ');key('esc')
            state(0,0,1,4,4)
            chord('ctrl','a');chord('ctrl','spc')
            for _ in range(64):key('a')
            state(0,0,1,4,64);key('a');state(0,0,1,4,64);snap('title-limit')
            done();field(5,0,0)
            for _ in range(256):key('w')
            key('w');state(0,0,1,5,256);snap('body-limit-scroll')
            key('home');key('delete');state(0,0,1,5,255)
            chord('ctrl','a');key('q');state(0,0,1,5,1)
            done();save();state(0,1);snap('shared-note-list')
            launch('C');state(0,1);tap(200,240);field(4,0,1,64)
            chord('ctrl','a');key('u');key('p');key('d');done();save();state(0,1)
            tap(200,240);field(4,0,1,3);back();field(5,0,1,1)
            back();state(0,1,1);back();state(0,1)
            tab(1);add(1,0);field(4,1,0);key('t');done();tap(180,375);save();state(1,1)
            tap(180,240);state(1,1,1,completed=1);tap(100,610);state(1,1,1)
            tap(100,610);state(1,0)
            tab(2);add(2,0)
            text=state(2,0,1);due=int(re.search(r' due=(\d+)',text)[1])
            tap(220,437);state(2,0,1,due=due+86400)
            tap(390,495);state(2,0,1,due=due+86460)
            field(4,2,0);key('e');done();snap('event-utc-controls');save();state(2,1)
            tab(3)
            for count in range(2):
                add(3,count);field(4,3,count);key('s');done();save();state(3,count+1)
            snap('multiple-alarms-no-delivery')
            tab(0)
            for count in range(1,16):
                add(0,count);field(4,0,count);key('n');done();save();state(0,count+1)
            add(0,16);field(4,0,16);key('x');done();save();state(0,16,1,result=4)
            back();state(0,16);tap(400,665);state(0,16,page=1)
            tap(400,665);tap(400,665);state(0,16,page=3);snap('paged-notes')
            tap(200,240);tap(100,610);tap(100,610);state(0,15,page=2)
            assert disk.read_bytes()==disk_before,'Organizer modified settings volume'
            # Close from Calendar wipes the one shared store, not merely this tab.
            tap(400,32);launch('6');tap(220,428);state(3,0);tab(0);state(0,0);tab(2);state(2,0)
            # Back cancels an unsaved record; no accidental save on Enter.
            add(2,0);field(4,2,0);key('q');back();back();state(2,0)
            back();serial('screen','view=watch');tap(220,428);state(3,0)
            # Removing either entry wipes shared data and draft; restore keeps it empty.
            tab(0);add(0,0);field(4,0,0);key('a');done();save();state(0,1)
            launch('7');tap(340,330);tap(340,330);cells[cells.index('6')]='0'
            tap(340,330);cells[cells.index('0')]='6'
            launch('C');tap(100,468);state(2,0);tab(0);state(0,0)
            # Leave a committed RAM record for a separate-process cold boot below.
            add(0,0);field(4,0,0);key('r');done();save();state(0,1)
        finally:
            (args.out/'serial.log').write_text('\n'.join(transcript));p.terminate()
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill();p.wait()
            (args.out/'stderr.log').write_bytes(p.stderr.read())
    a,b=socket.socketpair()
    argv[argv.index('-chardev')+1]=f'socket,id=test,fd={b.fileno()}'
    cold_disk_before=disk.read_bytes()
    with a,b,subprocess.Popen(argv,pass_fds=(b.fileno(),),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
        try:
            os.set_blocking(p.stdout.fileno(),False);a.settimeout(5);stream=a.makefile('rb')
            assert 'QMP' in json.loads(stream.readline())
            q('qmp_capabilities');assert 'VIRTUAL BOOT OK' in read()
            launch('C');tap(100,468);state(2,0)
            for kind in range(4):tab(kind);state(kind,0)
            assert disk.read_bytes()==cold_disk_before,'Cold boot modified settings volume'
            print('PASS QEMU organizer: shared Clock/Calendar store, four kind entries, raw UTF-8 title/body limits, cursor/selection, held modifier focus, Home/overlay, CRUD/update/quotas/pages/UTC/task completion/delete confirmation, Back cancel, Close/remove full reset; unchanged settings volume during organizer operations and separate-process cold boot empty; no delivery/persistence',flush=True)
        finally:
            (args.out/'serial.log').write_text('\n'.join(transcript));p.terminate()
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill();p.wait()
            (args.out/'cold-stderr.log').write_bytes(p.stderr.read())
assert hashlib.sha256(elf.read_bytes()).hexdigest()==before
(args.out/'result.json').write_text(json.dumps(dict(result='PASS',elf_sha256=before),indent=2)+'\n')
