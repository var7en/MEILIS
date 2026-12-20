"""Exercise real board actions and computer replies in the Games profile."""
import json,socket,subprocess,time,sys,re,tempfile,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import image
elf=Path(sys.argv[1]).resolve()
folder=Path(sys.argv[2]).resolve()
folder.mkdir(exist_ok=True)
tag=re.search(b'MEILUI01[0-9a-f]{64}',elf.read_bytes())[0]
def boot(reload):
    a,b=socket.socketpair()
    args=image.qemu_args(elf)+image.display_devices(portrait=True)+[
        "-rtc","base=2026-12-05T21:00:00","-drive",f"file={disk},format=raw,if=none,id=ui","-device","virtio-blk-device,drive=ui",
        "-chardev",f"socket,id=test,fd={b.fileno()}","-object","monitor-qmp,id=q,chardev=test"]
    with a,b,subprocess.Popen(args,pass_fds=(b.fileno(),),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
        try:
            os.set_blocking(p.stdout.fileno(),False)
            a.settimeout(5);stream=a.makefile('rb')
            assert 'QMP' in json.loads(stream.readline())
            def q(cmd,**params):
                a.sendall(json.dumps(dict(execute=cmd,arguments=params)).encode()+b'\n')
                while True:
                    r=json.loads(stream.readline())
                    if 'event' not in r:break
                assert 'return' in r,r
            q('qmp_capabilities')
            def read():
                buf=b''
                for _ in range(200):
                    buf+=p.stdout.read() or b''
                    if b'meilis> ' in buf:return buf.decode()
                    time.sleep(.01)
                raise AssertionError(buf)
            assert 'VIRTUAL BOOT OK' in read()
            def tap(x,y):
                for flag in [True,False]:
                    q('input-send-event',events=[
                       dict(type='abs',data=dict(axis='x',value=round(x*32767/479))),
                       dict(type='abs',data=dict(axis='y',value=round(y*32767/799))),
                       dict(type='btn',data=dict(button='left',down=flag))])
                time.sleep(.06)
            def report(want):
                start=time.monotonic()
                while time.monotonic()-start<18:
                    p.stdin.write(b'screen\n');p.stdin.flush();r=read()
                    if 'view='+want+'\r' in r:return
                    time.sleep(.1)
                raise AssertionError((want,r))
            def snap(name):
                path=folder/(name+'.ppm');q('screendump',filename=str(path));return path.read_bytes()
            home=lambda:tap(240,784)
            if reload:
                tap(60,329);report('sokoban solved');home()
                tap(180,329);report('sudoku playing')
                tap(64,191)
                assert snap("sudoku-reloaded")== (folder/"sudoku.ppm").read_bytes()
                home();tap(60,216);tap(240,666)
                report('chess moves=1') # remembered strong bot, user plays black
                print("PASS reload solved warehouse, Sudoku digit, bot and side")
                return
            for ck,game in enumerate(['chess','checkers']):
                tap(60+ck*120,216)
                snap(game+'-menu')
                tap(240,665)
                if ck:tap(51,487);tap(105,433)
                else:tap(267,541);tap(267,433)
                report(game+' moves=2');snap(game+'-reply')
                tap(120,728);report(game+' moves=0')
                tap(330,725);tap(240,224);tap(240,366)
                if ck:tap(335,444)
                tap(240,666)
                report(game+' moves=1');snap(game+'-black')
                print("PASS",game,"easy reply, undo, strong opening for black",flush=True)
                home()
            tap(60,329);report("sokoban playing");snap("sokoban")
            tap(350,655);tap(380,728);tap(350,655);tap(350,655);report("sokoban solved")
            home();tap(180,329);tap(64,191);tap(380,650);report("sudoku playing");snap("sudoku")
        finally:p.kill();p.communicate(timeout=5)
with tempfile.TemporaryDirectory() as temp:
    disk=Path(temp)/'state.raw';disk.write_bytes(tag.ljust(5632,b'\0'))
    boot(False);boot(True)
print("RESULT: MEILIS GAMES PASS")
