"""QMP + PL011 crash recovery checks. Input: the Lines project ELF. Uses temp files only."""
import sys,os,json,subprocess,tempfile,socket,re,time,struct,zlib,argparse,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import image
from experiments.fault_backend import second_flush_fault
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('elf',type=Path)
parser.add_argument('--scratch',type=Path,help='parent for disposable disks and Unix sockets')
parser.add_argument('--capture-dir',type=Path,help='new directory for fault screenshots')
args=parser.parse_args()
elf=args.elf.resolve()
tag=re.search(b'MEILUI01[0-9a-f]{64}',elf.read_bytes())[0]
if args.capture_dir:args.capture_dir.mkdir(parents=True,exist_ok=False)

def run(taps=(),fault=False,capture=None):
    backend={"driver":"raw","file":{"driver":"file","filename":str(disk)},"cache":{"no-flush":False}}
    if isinstance(fault,Path):
        backend={"driver":"nbd","server":{"type":"unix","path":str(fault)}}
    elif fault:
        backend={"driver":"blkdebug","image":backend,"inject-error":[{"event":"none","iotype":"flush","errno":5,"once":True}]}
    backend["node-name"]="ui"
    a,b=socket.socketpair()
    argv=image.qemu_args(elf)+image.display_devices(portrait=True)+[
        "-rtc","base=2026-12-05T12:00:00","-blockdev",json.dumps(backend),
        "-device","virtio-blk-device,drive=ui",
        "-chardev",f"socket,id=test,fd={b.fileno()}","-object","monitor-qmp,id=q, chardev=test".replace(" ","")]
    argv[argv.index("-serial")+1]="file:"+str(log)
    log.write_text("")
    with a,b,subprocess.Popen(argv,pass_fds=(b.fileno(),),stderr=subprocess.PIPE) as p:
        try:
            a.settimeout(4);stream=a.makefile('rb')
            assert 'QMP' in json.loads(stream.readline())
            def q(cmd,**args):
                a.sendall(json.dumps(dict(execute=cmd,arguments=args)).encode()+b'\n')
                while True:
                    r=json.loads(stream.readline())
                    if 'event' not in r:break
                assert 'return' in r,r
            q('qmp_capabilities')
            for i in range(80):
                if 'meilis>' in log.read_text():break
                time.sleep(.05)
            assert 'VIRTUAL BOOT OK' in log.read_text()
            for point in taps:
                for flag,(x,y) in [(True,point[:2]),(False,point[-2:])]:
                    q('input-send-event',events=[
                       dict(type='abs',data=dict(axis='x',value=round(x*32767/479))),
                       dict(type='abs',data=dict(axis='y',value=round(y*32767/799))),
                       dict(type='btn',data=dict(button='left',down=flag))])
                time.sleep(.12)
            return [s.split() for s in re.findall('HOME3 (.*)',log.read_text())]
        finally:
            p.kill();p.communicate(timeout=4)

with tempfile.TemporaryDirectory() as folder:
    log=Path(folder,'log');disk=Path(folder,'ui.raw')
    start=tag.ljust(5632,b'\0')
    disk.write_bytes(start)
    changes=[(60,104,60,440),(180,104,180,440)]
    old,new=run(changes)
    assert old!=new and run()==[new]
    saved=disk.read_bytes()
    print("PASS two commits, abrupt stop and cold boot")
    for off in (512,5*512+508):
        damaged=bytearray(saved);damaged[off]^=1;disk.write_bytes(damaged)
        assert run()==[old]
    print("PASS corrupt payload and corrupt marker recover previous layout")
    damaged=bytearray(saved);damaged[512+32]=255
    struct.pack_into("<I",damaged,5*512+4,zlib.crc32(damaged[512:2560]))
    struct.pack_into("<I",damaged,5*512+508,zlib.crc32(damaged[2560:3068]))
    disk.write_bytes(damaged);assert run()==[old]
    print("PASS valid checksum with illegal icon rejected")
    for wrong in (b'MEILFS01'+saved[8:],saved[:8]+b'Z'+saved[9:],saved[:1024],tag.ljust(512,b'\0')+b'x'*5120):
        disk.write_bytes(wrong)
        run(changes[:1]);assert disk.read_bytes()==wrong
    print("PASS wrong format, different layout tag, short disk, both banks invalid remain unchanged")
    disk.write_bytes(saved)
    run([(60,440,60,104)],fault=True)
    assert run()==[new]
    print("PASS first FLUSH failure did not publish candidate")
    disk.write_bytes(start)
    states=run([(300,680),(240,498),(240,354),(240,424),(240,494),(240,565),(240,635),
                (240,785),(410,30),(240,30),(390,502),(240,615)])
    assert states[-1][-2:]==['40','40'] and len(states[-1][0])==1601
    assert states[-1][10]=='97' and run()==[states[-1]],states[-1][10:]
    print("PASS 40 x 40 and notification options survive reboot")
    disk.write_bytes(start)
    run([(300,680),(240,638),(240,448)])
    snap=disk.read_bytes()
    assert snap[6*512+6]==1
    run([(300,680),(240,638),(240,524)])
    assert disk.read_bytes()[512+6]==3
    print("PASS program quarantine mask restored and extended after cold boot")
    disk.write_bytes(start)
    run([(180,329),(85,726)]+[(406,200)]*7+[(396,278)])
    assert disk.read_bytes()[6*512+1641]==87
    run([(180,329),(85,726),(300,278)])
    assert disk.read_bytes()[512+1641]==86
    print("PASS Sudoku levels 88 and 87, last page and cold restore")
    print("RESULT: MEILUI01 PASS")
