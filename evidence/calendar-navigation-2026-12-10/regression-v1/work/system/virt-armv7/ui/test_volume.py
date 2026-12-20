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

def run(taps=(),fault=False,capture=None,captures=None):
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
            def screenshot(label):
                if args.capture_dir:q('screendump',filename=str((args.capture_dir/(label+'.ppm')).resolve()))
            for step,point in enumerate(taps):
                for flag,(x,y) in [(True,point[:2]),(False,point[-2:])]:
                    q('input-send-event',events=[
                       dict(type='abs',data=dict(axis='x',value=round(x*32767/479))),
                       dict(type='abs',data=dict(axis='y',value=round(y*32767/799))),
                       dict(type='btn',data=dict(button='left',down=flag))])
                time.sleep(.12)
                if captures and step in captures:screenshot(captures[step])
            if capture and args.capture_dir:q('screendump',filename=str((args.capture_dir/(capture+'.ppm')).resolve()))
            return [s.split() for s in re.findall('HOME[34] (.*)',log.read_text())]
        finally:
            p.kill();p.communicate(timeout=4)

with tempfile.TemporaryDirectory(prefix='meilis-ui-',dir=args.scratch) as folder:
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
    disk.write_bytes(saved)
    observed=[]
    target=6*512
    def check_flush(number,raw):
        if number>2:
            assert raw==observed[1],"writes continued after the failed commit"
            return
        assert raw[:target]==saved[:target],"active bank or header changed"
        payload=raw[target:target+2048]
        assert struct.unpack_from('<I',payload,2044)[0]==3
        if number==1:
            assert raw[target+2048:]==saved[target+2048:],"marker written before first FLUSH"
        else:
            marker=raw[target+2048:]
            assert struct.unpack_from('<II',marker)==(3,zlib.crc32(payload))
            assert struct.unpack_from('<I',marker,508)[0]==zlib.crc32(marker[:508])
        observed.append(raw)
    with second_flush_fault(disk,Path(folder,'f.sock'),check_flush) as address:
        states=run([(60,440,60,104),(300,104,300,440)],fault=address,capture='second-flush-failed')
    assert len(observed)==2 and disk.read_bytes()==observed[1]
    candidate=states[1]
    assert candidate!=new and states[-1]!=candidate
    assert run(capture='second-flush-recovered')==[candidate]
    assert disk.read_bytes()==observed[1],"recovery modified the volume"
    disk.write_bytes(observed[0])
    assert run()==[new] and disk.read_bytes()==observed[0]
    damaged=bytearray(observed[1]);damaged[target+2048+508]^=1;disk.write_bytes(damaged)
    assert run()==[new] and disk.read_bytes()==damaged
    print("PASS second FLUSH EIO: payload/marker order, unchanged active bank, writes stop until reboot")
    print("PASS second FLUSH restart: whole candidate retained, missing/torn marker falls back; no durability claim")
    disk.write_bytes(start)
    states=run([(300,680),(240,498),(240,354),(240,424),(240,494),(240,565),(240,635),
                (240,785),(410,30),(240,30),(390,502),(240,615)])
    assert states[-1][13:15]==['40','40'] and len(states[-1][0])==1601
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
    disk.write_bytes(start)
    states=run([(300,680),(240,560),(240,610),(240,225),(240,310),(342,430),(240,530)],
               captures={1:'device-live',3:'style-apple',6:'glass-matte'})
    assert states[-1][15:]==['1','1','75','123456'] and run()==[states[-1]],states
    def material_run(extra,label):
        return run([(240,30),(380,636),(240,610)]+extra+[(240,530)],capture=label)
    wet=material_run([(240,310)],'glass-wet')[-1]
    assert wet[15:18]==['1','2','75']
    fog=material_run([(240,310)],'glass-fog')[-1]
    assert fog[15:18]==['1','3','75'] and run()==[fog]
    zero=material_run([(40,430)],'glass-zero')[-1]
    assert zero[17]=='0'
    material_run([(442,430),(240,225)],'style-android-shade')
    state=run([(300,680)],capture='style-android-menu')[-1]
    assert state[15:18]==['2','3','100']
    state=run([(240,30),(100,535,240,635),(240,635)],capture='shade-theme')[-1]
    assert state[18]=='523416' and state[0][0]=='1'
    state=run([(240,30),(240,535)],capture='shade-notifications-off')[-1]
    assert state[10:12]==['30','30']
    run([(240,30),(380,535)],capture='wifi-unavailable')
    state=run([(240,30),(240,732),(100,280),(100,432)],capture='shade-tile-editor')[-1]
    assert state[18]=='023416' and run()==[state]
    print("PASS live device panel, Apple/Android layouts, four material modes and 0/75/100 intensity")
    print("PASS system tile drag, theme and notifications, unavailable Wi-Fi route and empty tile persistence")
    if args.capture_dir:
        def region(name):
            frame=(args.capture_dir/(name+'.ppm')).read_bytes().split(b'\n',3)[3]
            return b''.join(frame[(y*480+30)*3:(y*480+450)*3] for y in range(70,100))
        hashes={hashlib.sha256(region(name)).hexdigest() for name in ['glass-matte','glass-wet','glass-fog','glass-zero']}
        assert len(hashes)==4,"material renderer produced identical panel pixels"
        print("PASS framebuffer: matte, wet, fog and zero strength have distinct backdrop pixels")
    snapshot=disk.read_bytes()
    bank=max((1,6),key=lambda sector:struct.unpack_from('<I',snapshot,(sector+4)*512)[0])
    single=bytearray(start);single[bank*512:(bank+5)*512]=snapshot[bank*512:(bank+5)*512]
    def corrected(raw):
        p=bank*512;m=p+2048
        struct.pack_into('<I',raw,m+4,zlib.crc32(raw[p:m]))
        struct.pack_into('<I',raw,m+508,zlib.crc32(raw[m:m+508]))
        return raw
    legacy=bytearray(single)
    for off in [7,30,31,*range(1632,1639)]:legacy[bank*512+off]=0
    disk.write_bytes(corrected(legacy))
    assert run()[0][15:]==['0','0','50','123456']
    for offset,value in [(7,3),(30,4),(31,101),(1638,2),(1632,9),(1632,single[bank*512+1633])]:
        invalid=bytearray(single);invalid[bank*512+offset]=value
        disk.write_bytes(corrected(invalid));assert run()==[] and disk.read_bytes()==invalid
    print("PASS MEILUI01 legacy defaults and CRC-valid invalid controls rejected without writes")
    print("RESULT: MEILUI01 PASS")
