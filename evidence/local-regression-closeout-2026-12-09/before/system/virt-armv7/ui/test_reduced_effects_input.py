"""Directed headless QEMU opaque panels; disposable logs/volumes only."""
import argparse
from contextlib import contextmanager
import hashlib,json,os,re,socket,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import image
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('elf',type=Path);p.add_argument('config',type=Path)
p.add_argument('--out',type=Path,required=True);p.add_argument('--without-volume',action='store_true')
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
elf=a.elf.resolve();elf_hash=hashlib.sha256(elf.read_bytes()).hexdigest()
cells=json.loads(a.config.read_text())['home'][1:]
def coord(app):
    i=cells.index(app);return 60+i%4*120,680 if i>=20 else 104+112*(i//4)
@contextmanager
def session(disk,name):
    left,right=socket.socketpair()
    argv=image.qemu_args(elf)+image.display_devices(portrait=True)+['-rtc','base=2026-12-07T12:00:00','-chardev',f'socket,id=test,fd={right.fileno()}','-object','monitor-qmp,id=q,chardev=test']
    if not a.without_volume:argv+=['-drive',f'file={disk},format=raw,if=none,id=ui','-device','virtio-blk-device,drive=ui']
    transcript=[]
    with left,right,subprocess.Popen(argv,pass_fds=(right.fileno(),),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as proc:
        try:
            os.set_blocking(proc.stdout.fileno(),False);left.settimeout(5);stream=left.makefile('rb')
            assert 'QMP' in json.loads(stream.readline())
            def q(cmd,**params):
                left.sendall(json.dumps(dict(execute=cmd,arguments=params)).encode()+b'\n')
                while True:
                    result=json.loads(stream.readline())
                    if 'event' not in result:break
                assert 'return' in result,result
            q('qmp_capabilities')
            def read():
                data=b''
                for _ in range(500):
                    data+=proc.stdout.read() or b''
                    if b'meilis> ' in data:
                        text=data.decode();transcript.append(text);return text
                    time.sleep(.01)
                raise AssertionError(data)
            assert 'VIRTUAL BOOT OK' in read()
            def cmd(command='adaptive',*markers):
                proc.stdin.write(command.encode()+b'\n');proc.stdin.flush();text=read()
                for marker in markers:assert marker in text,(marker,text)
                return text
            def tap(x,y,sx=None,sy=None):
                for down,tx,ty in ((True,x if sx is None else sx,y if sy is None else sy),(False,x,y)):
                    q('input-send-event',events=[dict(type='abs',data=dict(axis='x',value=round(tx*32767/479))),dict(type='abs',data=dict(axis='y',value=round(ty*32767/799))),dict(type='btn',data=dict(button='left',down=down))])
                time.sleep(.07)
            def state(reduced):return cmd('adaptive',f'panel-effects: reduced={int(reduced)} persistence=absent')
            def snap(label,point=None):
                path=(a.out/f'{name}-{label}.ppm').resolve();q('screendump',filename=str(path))
                data=path.read_bytes();head,w,depth,rgb=data.split(b'\n',3)
                assert (head,w,depth)==(b'P6',b'480 800',b'255')
                assert len(rgb)==480*800*3
                if point:
                    x,y=point;assert rgb[(y*480+x)*3:(y*480+x)*3+3]==b'\xff\xff\xff',(label,point)
                return rgb
            yield tap,cmd,state,snap,transcript
        finally:
            (a.out/f'{name}-serial.log').write_text(''.join(transcript))
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            (a.out/f'{name}-stderr.log').write_bytes(proc.stderr.read())
disk=a.out/'scratch-ui.raw'
disk.write_bytes(re.search(b'MEILUI01[0-9a-f]{64}',elf.read_bytes())[0].ljust(5632,b'\0'))
with session(disk,'effects') as (tap,cmd,state,snap,transcript):
    def home():tap(240,785)
    def launch(app):home();tap(*coord(app))
    def styles(style):
        launch('2');tap(130 if style==2 else 240,220);tap(240,560);cmd('adaptive','section=10 ')
    def homes():return re.findall(r'HOME4 ([^\r\n]+)',''.join(transcript))
    state(False)
    for style in range(3):
        styles(style-1 if style else 0)
        if style:tap(240,225)
        cmd('adaptive','section=10 ');state(False)
        baseline=disk.read_bytes();old_homes=list(homes())
        tap(240,650);state(True);snap(f'style-{style}-settings')
        assert disk.read_bytes()==baseline and homes()==old_homes,'toggle wrote settings/serial import record'
        home();tap(240,30);cmd('screen','panel=1');state(True)
        snap(f'style-{style}-shade-opaque',(20,200))
        # Toggle remains effective after Home and is shared by folder rendering.
        launch('8');cmd('screen','panel=3');state(True);snap(f'style-{style}-folder-opaque',(20,300))
        assert disk.read_bytes()==baseline and homes()==old_homes
        launch('2');tap(350 if style==2 else 240,220 if style==2 else 285);tap(240,575)
        cmd('adaptive','section=16 ');tap(100,280);tap(100,430);tap(330,430)
        cmd('adaptive','tile-groups: active=1 open=0 ','owners=11000000 persistence=absent')
        home();tap(240,30);tap(100,535)
        cmd('adaptive','tile-groups: active=1 open=1 ');state(True)
        snap(f'style-{style}-group-opaque',(20,200))
        launch('2');tap(350 if style==2 else 240,220 if style==2 else 285);tap(240,575)
        tap(100,280);tap(100,280);cmd('adaptive','tile-groups: active=0 open=0 ')
        assert disk.read_bytes()==baseline and homes()==old_homes,'group navigation wrote settings'
        home();tap(240,30);tap(330,135);cmd('screen','panel=2');state(True)
        snap(f'style-{style}-appearance-opaque',(20,300))
        tap(330,330);state(False);snap(f'style-{style}-restored')
        assert disk.read_bytes()==baseline and homes()==old_homes
        tap(330,330);state(True);tap(330,330);state(False)
        # Shade Theme still works while rendering is reduced; restore it explicitly.
        tap(330,330);state(True);home();tap(240,30);tap(100,535);tap(100,535);state(True)
        after=homes();assert len(after)==len(old_homes)+2
        assert after[-1].split()[1:5]==['75','80','65','90']
        assert after[-1].split()[15:18]==[str(style),'3','89']
        styles(style);tap(240,650);state(False)
        print(f'PASS style {style}: settings/panel toggles no writes, Home/folder/shared opaque shade, configured effects/material retained, Theme still works',flush=True)
    # Home and Close preserve this system-level RAM setting, not app text.
    tap(240,650);state(True)
    for style in range(3):
        styles(2 if style==0 else style-1);tap(240,225);state(True)
        for mode in range(3):
            launch('2');tap(130 if style==2 else 240,220);tap(240,705)
            cmd('adaptive','section=15 ');tap(240,225+80*mode);state(True)
            baseline=disk.read_bytes();old_homes=list(homes())
            def nav_home():
                if mode:home()
                else:tap(240,660,240,790)
            nav_home();tap(*coord('D'));tap(30,435);cmd('screen','sms bytes=2')
            nav_home();tap(*coord('D'));cmd('screen','sms bytes=2');state(True)
            tap(400 if mode==1 else 80 if mode==2 else 400,785 if mode else 32)
            cmd('screen','view=overview');tap(*coord('D'));cmd('screen','sms bytes=0');state(True)
            assert disk.read_bytes()==baseline and homes()==old_homes,'Home/Close rewrote settings'
            print(f'PASS reduced style {style} nav {mode}: Home retains SMS, Close wipes SMS, global override retained, no writes',flush=True)
    # Leave enabled; a fresh process must reset the RAM-only override.
saved=disk.read_bytes()
with session(disk,'cold-boot') as (tap,cmd,state,snap,transcript):
    state(False);assert disk.read_bytes()==saved,'cold boot wrote disk'
assert hashlib.sha256(elf.read_bytes()).hexdigest()==elf_hash
(a.out/'result.json').write_text(json.dumps(dict(result='PASS',styles=3,reduced_style_navigation_combinations=9,reduced_group_routes=3,with_volume=not a.without_volume,opaque_screenshot_pixels=True,no_toggle_disk_or_HOME4_writes=True,configured_effects_restored=True,cold_boot_reduced=False,elf_sha256=elf_hash),indent=2)+'\n')
print('PASS directed QEMU reduced panel effects; cold boot default/no-write; no production paths or RF',flush=True)
