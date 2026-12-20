#!/usr/bin/env python3
"""Exercise the copied graphical N-01 path with real ramfb/QMP input only."""
import argparse
import hashlib
import json
from pathlib import Path
import socket
import struct
import subprocess
import sys
import time
import zlib

ROOT = Path(__file__).resolve().parents[2]
SECTOR, BANK, CAPACITY = 512, 1536, 262

def payload(title=b'', body=b'', revision=0):
    return struct.pack('<8sIIQQQII', b'MEILNT01', 1, bool(revision), bool(revision),
                       revision, 2 if revision else 1, len(title), len(body)) + title + body

def bank(data):
    entry = struct.pack('<16sIIII', b'note.bin', 2, len(data), zlib.crc32(data), 0).ljust(512, b'\0')
    header = struct.pack('<8sIIII', b'MEILFS01', 0, 1, 3, zlib.crc32(entry))
    return (header + struct.pack('<I', zlib.crc32(header))).ljust(512, b'\0') + entry + data.ljust(512, b'\0')

def descriptor(generation, volume):
    record = struct.pack('<8sQII', b'MEILTX01', generation, len(volume), zlib.crc32(volume))
    return (record + struct.pack('<I', zlib.crc32(record))).ljust(512, b'\0')

def seed(path):
    volume = bank(payload()); raw = bytearray(CAPACITY * SECTOR)
    raw[:SECTOR] = descriptor(1, volume); raw[2 * SECTOR:2 * SECTOR + BANK] = volume
    path.write_bytes(raw)

def exact_disk(path, title, body, revision):
    raw = path.read_bytes(); valid = []
    assert len(raw) == CAPACITY * SECTOR
    for slot in range(2):
        record = raw[slot * SECTOR:(slot + 1) * SECTOR]
        if not any(record): continue
        magic, generation, length, crc = struct.unpack_from('<8sQII', record)
        assert magic == b'MEILTX01' and 0 < generation <= 0xffffffff and length == BANK
        assert struct.unpack_from('<I', record, 24)[0] == zlib.crc32(record[:24]) and not any(record[28:])
        start = (2 + slot * 130) * SECTOR; volume = raw[start:start + BANK]
        assert zlib.crc32(volume) == crc and volume == bank(volume[1024:1024 + struct.unpack_from('<I', volume, 532)[0]])
        valid.append((generation, volume[1024:1024 + struct.unpack_from('<I', volume, 532)[0]]))
    assert max(valid)[1] == payload(title, body, revision), valid

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

class Screen:
    def __init__(self, image, elf, disk, out, fail_flush=False):
        sys.path.insert(0, str(image.parent)); import image as api
        self.api, self.out, self.width, self.height = api, out, 480, 800
        qmp, guest = socket.socketpair(); self.qmp = qmp; self.qmp.settimeout(5); self.replies = qmp.makefile('rb')
        argv = api.qemu_args(elf, disk, scratch_write=True, fail_flush=fail_flush)
        argv += api.display_devices(True, True, True)
        argv += ['-chardev', f'socket,id=screenqmp,fd={guest.fileno()}', '-object', 'monitor-qmp,id=screen-monitor,chardev=screenqmp']
        self.proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     pass_fds=(guest.fileno(),)); guest.close()
        hello = json.loads(self.replies.readline()); assert 'QMP' in hello
        self.qmp_send('qmp_capabilities'); self.serial = self.read_boot()
    def qmp_send(self, command, **arguments):
        self.qmp.sendall((json.dumps({'execute':command,'arguments':arguments})+'\n').encode())
        while True:
            response=json.loads(self.replies.readline())
            if 'event' not in response: break
        assert 'return' in response, response
    def read_boot(self):
        data=b''; deadline=time.monotonic()+8
        while b'meilis> ' not in data:
            assert time.monotonic()<deadline, data
            block=self.proc.stdout.read1(4096)
            assert block, (self.proc.poll(), self.proc.stderr.read())
            data+=block
        return data.decode('utf8')
    def tap(self,x,y):
        for down in (True,False):
            self.qmp_send('input-send-event',events=[
                {'type':'abs','data':{'axis':'x','value':round(x*32767/(self.width-1))}},
                {'type':'abs','data':{'axis':'y','value':round(y*32767/(self.height-1))}},
                {'type':'btn','data':{'down':down,'button':'left'}}])
        time.sleep(0.04)
    def capture(self,name):
        path=self.out/name; self.qmp_send('screendump',filename=str(path),format='ppm')
        blob=path.read_bytes(); header=b'P6\n480 800\n255\n'
        assert blob.startswith(header) and len(blob)==len(header)+480*800*3
        return digest(path)
    def close(self,name):
        self.out.joinpath(name+'.serial.log').write_text(self.serial)
        self.proc.terminate(); self.proc.wait(timeout=5); self.qmp.close()

def open_note(screen):
    # Store in the default fifth-row slot -> catalog page 2 -> add Calendar -> its new tile.
    screen.tap(180,680); screen.tap(240,680); screen.tap(346,390); screen.tap(240,785)
    screen.tap(60,216); screen.tap(110,468); screen.tap(75,175)

def key(screen, row, column): screen.tap(10 + column * 42 + 19, 412 + row * 55 + 24)
def enter_word(screen):
    # "темт" through the on-screen JCUKEN keyboard: row/column positions.
    for row, column in ((2,5),(0,4),(2,3),(2,5)): key(screen,row,column)

def write_note(screen, title=True, body=True):
    if title:
        screen.tap(240,175); enter_word(screen); screen.tap(240,730)
    if body:
        screen.tap(240,260); enter_word(screen); screen.tap(240,730)

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--stage',type=Path,required=True); parser.add_argument('--out',type=Path,required=True); args=parser.parse_args()
    stage=args.stage.resolve(); out=args.out.resolve(); out.mkdir(parents=True,exist_ok=False)
    result={'result':'INCOMPLETE','scope':'private copied graphical N-01 only','stage':str(stage)}
    elf=stage/'build/meilis.elf'; source=stage/'source/image.py'
    assert elf.is_file() and source.is_file() and json.loads((stage/'result.json').read_text())['result']=='BUILT'
    disk=out/'main'/'namespace-transaction.raw'; disk.parent.mkdir(); seed(disk)
    first=Screen(source,elf,disk,out); open_note(first); result['opened_sha256']=first.capture('01-opened.ppm')
    write_note(first); result['dirty_sha256']=first.capture('02-dirty.ppm')
    first.tap(120,730); result['dirty_close_prompt_sha256']=first.capture('03-dirty-close-prompt.ppm')
    first.tap(90,730); result['dirty_close_cancelled_sha256']=first.capture('04-dirty-close-cancelled.ppm')
    first.tap(350,730)
    result['saved_sha256']=first.capture('05-saved.ppm'); first.tap(120,730); first.close('first-process')
    exact_disk(disk,'темт'.encode(),'темт'.encode(),1)
    cold=Screen(source,elf,disk,out); open_note(cold); result['cold_sha256']=cold.capture('06-cold-reopen.ppm')
    write_note(cold, title=False, body=True); cold.tap(350,730); result['revision2_sha256']=cold.capture('07-revision2.ppm'); cold.tap(120,730); cold.close('second-process')
    exact_disk(disk,'темт'.encode(),('темттемт').encode(),2)
    failure=out/'rejected'/'namespace-transaction.raw'; failure.parent.mkdir(); seed(failure); rejected_before=failure.read_bytes()
    bad=Screen(source,elf,failure,out); open_note(bad); bad.tap(350,730); result['rejected_sha256']=bad.capture('08-save-rejected.ppm'); bad.close('rejected-process')
    assert failure.read_bytes() == rejected_before
    uncertain=out/'uncertain'/'namespace-transaction.raw'; uncertain.parent.mkdir(); seed(uncertain)
    bad=Screen(source,elf,uncertain,out,True); open_note(bad); write_note(bad,title=True,body=False); bad.tap(350,730)
    result['uncertain_sha256']=bad.capture('09-save-uncertain.ppm'); bad.close('uncertain-process')
    result.update(result='PASS',elf_sha256=digest(elf),disk_sha256=digest(disk),final_id=1,final_revision=2,
                  final_title_utf8='темт',final_body_utf8='темттемт')
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
