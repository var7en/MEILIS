"""System controls/navigation compatibility on disposable QEMU volumes, no radio/network."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import struct
import subprocess
import sys
import tempfile
import time
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import image

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('elf', type=Path)
parser.add_argument('config', type=Path)
parser.add_argument('--legacy-elf', type=Path, required=True)
parser.add_argument('--capture-dir', type=Path, required=True)
parser.add_argument('--scratch', type=Path)
args = parser.parse_args()
args.capture_dir.mkdir(parents=True, exist_ok=False)
cells = json.loads(args.config.read_text())['home'][1:]
elf, legacy = args.elf.resolve(), args.legacy_elf.resolve()
hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in (elf, legacy)}
tag = lambda p: re.search(b'MEILUI01[0-9a-f]{64}', p.read_bytes())[0]
assert tag(elf) == tag(legacy), 'layout/tag changed: cannot claim in-place compatibility'

def coord(app):
    i = cells.index(app)
    return (60 + i % 4 * 120, 680 if i >= 20 else 104 + 112 * (i // 4))

@contextmanager
def session(binary, disk, name):
    a, b = socket.socketpair()
    argv = image.qemu_args(binary) + image.display_devices(portrait=True) + [
        '-rtc', 'base=2026-12-07T12:00:00',
        '-drive', f'file={disk},format=raw,if=none,id=ui', '-device', 'virtio-blk-device,drive=ui',
        '-chardev', f'socket,id=test,fd={b.fileno()}', '-object', 'monitor-qmp,id=q,chardev=test']
    with a, b, subprocess.Popen(argv, pass_fds=(b.fileno(),), stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
        transcript = []
        try:
            os.set_blocking(p.stdout.fileno(), False)
            a.settimeout(5)
            stream = a.makefile('rb')
            assert 'QMP' in json.loads(stream.readline())
            def q(cmd, **params):
                a.sendall(json.dumps(dict(execute=cmd, arguments=params)).encode() + b'\n')
                while True:
                    result = json.loads(stream.readline())
                    if 'event' not in result:
                        break
                assert 'return' in result, result
            q('qmp_capabilities')
            def read():
                data = b''
                for _ in range(500):
                    data += p.stdout.read() or b''
                    if b'meilis> ' in data:
                        text = data.decode()
                        transcript.append(text)
                        return text
                    time.sleep(.01)
                raise AssertionError(data)
            assert 'VIRTUAL BOOT OK' in read()
            def command(cmd='adaptive'):
                p.stdin.write(cmd.encode() + b'\n'); p.stdin.flush()
                return read()
            def gesture(sx, sy, x, y):
                for down, px, py in ((True, sx, sy), (False, x, y)):
                    q('input-send-event', events=[
                        dict(type='abs', data=dict(axis='x', value=round(px*32767/479))),
                        dict(type='abs', data=dict(axis='y', value=round(py*32767/799))),
                        dict(type='btn', data=dict(button='left', down=down))])
                time.sleep(.08)
            def tap(x, y):
                gesture(x, y, x, y)
            def section(n):
                text = command()
                assert f'section={n} ' in text, text
            def state():
                command()
                found = re.findall(r'HOME4 ([^\r\n]+)', ''.join(transcript))
                assert found, transcript
                return found[-1].split()
            def snap(label):
                q('screendump', filename=str((args.capture_dir / f'{name}-{label}.ppm').resolve()))
            yield tap, gesture, command, section, state, snap
        finally:
            p.kill(); _, errors = p.communicate(timeout=5)
            (args.capture_dir / f'{name}-serial.log').write_text(''.join(transcript))
            (args.capture_dir / f'{name}-stderr.log').write_bytes(errors)

def payload(disk):
    raw = disk.read_bytes()
    records = []
    for sector in (1, 6):
        data = raw[sector*512:(sector+4)*512]
        marker = raw[(sector+4)*512:(sector+5)*512]
        seq, crc = struct.unpack_from('<II', marker)
        if seq and crc == zlib.crc32(data) and struct.unpack_from('<I', marker, 508)[0] == zlib.crc32(marker[:508]):
            assert struct.unpack_from('<I', data, 2044)[0] == seq
            records.append((seq, data))
    assert records, 'no valid committed record'
    return max(records)[1]

with tempfile.TemporaryDirectory(prefix='meilis-controls-', dir=args.scratch) as tmp:
    disk = Path(tmp) / 'ui.raw'
    disk.write_bytes(tag(elf).ljust(5632, b'\0'))
    with session(legacy, disk, 'legacy') as (tap, drag, cmd, section, state, snap):
        tap(*coord('2')); tap(240, 215); tap(240, 705)  # old cycle -> nav=1
        tap(240, 785); tap(*coord('2')); tap(240, 285)
        tap(320, 280)  # old optional shortcuts: remove Settings, retain Store
        tap(240, 785); tap(240, 30)
        drag(100, 535, 240, 535)
        old = state()
        assert old[8] == '0700' and old[12] == '1' and old[18] == '213456', old
    saved = disk.read_bytes()
    for style in range(3):
        disk.write_bytes(saved)
        with session(elf, disk, f'style-{style}') as (tap, drag, cmd, section, state, snap):
            assert state() == old, 'legacy settings not restored exactly'
            assert disk.read_bytes() == saved, 'boot rewrote existing volume'
            tap(*coord('2')); tap(240, 215); tap(240, 560)
            for _ in range(style):
                tap(240, 225)
            tap(240, 785); tap(*coord('2'))
            tap(350 if style == 2 else 240, 220 if style == 2 else 285)
            section(2); snap('functions')
            unedited = disk.read_bytes()
            tap(240, 685); section(14); snap('shortcuts')
            tap(400, 138); section(2)
            tap(240, 220); section(11)
            assert disk.read_bytes() == unedited, 'opening controls changed settings'
            tap(100, 280); tap(100, 432)  # hide first tile
            assert state()[18] == '013456', state()
            tap(100, 494)  # restore Notifications (id=2)
            assert state()[18] == '213456', state()
            tap(400, 138); section(2)
            tap(240, 305)  # open shade, editing is optional
            drag(100, 535, 240, 535)
            assert state()[18] == '123456', state()
            tap(380, 535); section(13); snap('wifi-unavailable')
            assert 'service 3 unavailable bridge=0' in cmd()
            before = disk.read_bytes()
            tap(400, 138); section(0)
            tap(240, 785); tap(240, 30); tap(100, 635); section(13); snap('bluetooth-unavailable')
            assert 'service 4 unavailable bridge=0' in cmd()
            assert disk.read_bytes() == before, 'unavailable radio route changed stored state'
            tap(240, 785); tap(240, 30); tap(100, 535)
            themed = state()
            assert themed[0][0] == '1' and themed[8] == old[8], themed
            tap(240, 535)
            final = state()
            assert final[10:12] == ['30', '30'] and final[8] == '0700', final
            data = payload(disk)
            assert data[3] == 1 and data[4:6] == bytes([30, 30])
            assert data[12:16] == b'0700' and data[1632:1638] == bytes([1, 2, 3, 4, 5, 6])
            snap('theme-notifications')
        committed = disk.read_bytes()
        with session(elf, disk, f'reboot-{style}') as (_, _, _, _, state, _):
            assert state() == final, 'cold boot did not restore final state'
            assert disk.read_bytes() == committed, 'restore mutated disk'
        print(f'PASS style={style}: old settings/shortcuts/nav retained, no-write routes, hide/restore/drag, real local toggles, unavailable radio details, CRC and cold boot', flush=True)
        for mode in range(3):
            disk.write_bytes(committed)
            with session(elf, disk, f'nav-set-{style}-{mode}') as (tap, _, _, section, state, snap):
                tap(*coord('2')); tap(130 if style == 2 else 240, 220)
                tap(240, 705); section(15)
                before = disk.read_bytes()
                tap(470, 225)  # outside a mode button must not change settings
                assert disk.read_bytes() == before
                tap(240, 225 + mode * 80)
                expected = state()
                assert expected[12] == str(mode) and payload(disk)[3] == mode
                snap('selected')
            selected = disk.read_bytes()
            with session(elf, disk, f'nav-boot-{style}-{mode}') as (tap, drag, cmd, section, state, snap):
                assert state() == expected and disk.read_bytes() == selected
                tap(*coord('2')); tap(130 if style == 2 else 240, 220)
                tap(240, 705); section(15)
                if mode:
                    tap(80 if mode == 1 else 400, 785)
                else:
                    drag(8, 400, 140, 400)
                section(1)
                if mode:
                    tap(240, 785)
                else:
                    drag(240, 790, 240, 660)
                assert 'view=overview' in cmd('screen')
                tap(*coord('D')); tap(30, 435)
                assert 'sms bytes=2' in cmd('screen')
                if mode:
                    tap(240, 785)
                else:
                    drag(240, 790, 240, 660)
                assert 'view=overview' in cmd('screen')
                tap(*coord('D'))
                assert 'sms bytes=2' in cmd('screen'), 'Home cleared session text'
                tap(400 if mode == 1 else 80 if mode == 2 else 400, 785 if mode else 32)
                assert 'view=overview' in cmd('screen')
                tap(*coord('D'))
                assert 'sms bytes=0' in cmd('screen'), 'Close retained session text'
                assert disk.read_bytes() == selected, 'navigation actions rewrote settings'
            print(f'PASS style={style} nav={mode}: explicit selection, persisted cold boot, Back/Home, session retention and Close reset', flush=True)
assert all(hashlib.sha256(p.read_bytes()).hexdigest() == digest for p, digest in hashes.items())
print('RESULT: controls legacy/new QEMU PASS; only disposable volumes; no ELF published', flush=True)
