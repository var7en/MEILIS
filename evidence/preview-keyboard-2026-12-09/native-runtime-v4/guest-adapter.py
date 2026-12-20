"""Raw virtio keyboard + on-screen editor/focus regression on a disposable guest."""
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import image

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('elf', type=Path)
parser.add_argument('config', type=Path)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=False)
elf = args.elf.resolve()
before = hashlib.sha256(elf.read_bytes()).hexdigest()
cells = list(json.loads(args.config.read_text())['home'][1:])
transcript = []
with tempfile.TemporaryDirectory(prefix='input-guest-', dir=args.out) as tmp:
    disk = Path(tmp) / 'ui.raw'
    disk.write_bytes(re.search(b'MEILUI01[0-9a-f]{64}', elf.read_bytes())[0].ljust(5632, b'\0'))
    a, b = socket.socketpair()
    argv = image.qemu_args(elf) + image.display_devices(portrait=True) + [
        '-rtc', 'base=2026-12-07T12:00:00',
        '-drive', f'file={disk},format=raw,if=none,id=ui', '-device', 'virtio-blk-device,drive=ui',
        '-chardev', f'socket,id=test,fd={b.fileno()}', '-object', 'monitor-qmp,id=q,chardev=test']
    with a, b, subprocess.Popen(argv, pass_fds=(b.fileno(),), stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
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
            def serial(command, *markers):
                p.stdin.write(command.encode()+b'\n'); p.stdin.flush()
                text = read()
                for marker in markers:
                    assert marker in text, (marker, text)
                return text
            def state(focus, length=0, cursor=None, anchor=None, layout=None):
                text = serial('adaptive', f'input: focus={focus} bytes={length} ')
                if cursor is not None:
                    assert f' cursor={cursor} ' in text, text
                if anchor is not None:
                    assert f' anchor={anchor} ' in text, text
                if layout:
                    assert f' layout={layout} ' in text, text
                return text
            def tap(x, y, sx=None, sy=None):
                for down, tx, ty in ((True, x if sx is None else sx, y if sy is None else sy), (False, x, y)):
                    q('input-send-event', events=[
                        dict(type='abs', data=dict(axis='x', value=round(tx*32767/479))),
                        dict(type='abs', data=dict(axis='y', value=round(ty*32767/799))),
                        dict(type='btn', data=dict(button='left', down=down))])
                time.sleep(.05)
            def event(code, down):
                native_bridge_event(q,code,down)
                time.sleep(.025)
            def key(code):
                event(code, True); event(code, False)
            def chord(mod, code):
                event(mod, True); key(code); event(mod, False)
            def snap(name):
                q('screendump', filename=str((args.out / (name+'.ppm')).resolve()))
            def home():
                tap(240, 785)
            def coord(app):
                i = cells.index(app)
                return 60+i%4*120, 680 if i>=20 else 104+112*(i//4)
            def launch(app):
                home(); tap(*coord(app))
            launch('5'); state(1)
            key('1'); state(1, 1, 1, 1)
            serial('screen', 'view=dial digits=1')
            key('ret'); serial('adaptive', 'communication=idle')
            chord('ctrl', 'a'); key('backspace'); state(1)
            tap(96, 649); key('1'); state(1, 2)
            key('home'); key('2'); state(1, 2, 0, 0)
            key('delete'); state(1, 1, 0)
            chord('ctrl', 'a')
            for _ in range(25): key('1')
            state(1, 20); snap('number-limit-cursor')
            home(); state(0)
            tap(*coord('5'))
            state(1, 20)
            tap(60, 280); state(1, 20, 19, 19)
            tap(94, 280); state(1, 20, 19, 19)  # Gap is not a button.
            tap(130, 280); state(1, 20, 20, 20)
            tap(240, 280); state(1, 20, 20, 0)
            tap(96, 349); state(1, 1, 1, 1)
            tap(400, 32); launch('5'); state(1)
            launch('D'); state(2, layout='ru')
            key('q'); state(2, 2, 2, 2)
            key('q'); state(2, 4)
            key('left'); state(2, 4, 2, 2)
            key('backspace'); state(2, 2, 0, 0)
            chord('shift', 'right'); state(2, 2, 2, 0)
            key('a'); state(2, 2, 2, 2)
            chord('ctrl', 'spc'); state(2, 2, layout='en')
            key('q'); state(2, 3)
            chord('ctrl', 'a'); state(2, 3, 3, 0); snap('mixed-selection')
            key('backspace'); state(2)
            chord('ctrl', 'spc')
            chord('shift', '3'); state(2, 3, 3, 3); snap('three-byte-fallback')
            key('backspace'); state(2)
            event('ctrl', True); event('ctrl_r', True); event('ctrl', False)
            key('spc'); event('ctrl_r', False); state(2, layout='en')
            key('caps_lock'); key('q'); state(2, 1)
            event('shift', True); event('shift_r', True); event('shift', False)
            key('q'); event('shift_r', False); state(2, 2)
            key('caps_lock'); chord('ctrl', 'a'); key('backspace'); state(2)
            event('shift', True); home(); launch('D'); state(2)
            key('q'); state(2)  # Old-focus modifier cannot affect a new field generation.
            event('shift', False); key('q'); state(2, 1)
            chord('ctrl', 'a'); key('backspace'); chord('ctrl', 'spc'); state(2, layout='ru')
            event('q', True); state(2, 2)
            home(); state(0)
            launch('D'); state(2, 2)
            event('q', True); state(2, 2)
            event('q', False); key('q'); state(2, 4)
            # A system overlay invalidates ownership even when the same field resumes.
            event('q', True); state(2, 6)
            tap(240, 170, 240, 20); state(0)
            key('esc'); state(2, 6)
            event('q', True); state(2, 6)
            event('q', False); key('q'); state(2, 8)
            key('ret'); serial('adaptive', 'communication=idle')
            tap(240, 155); state(1)
            key('1'); state(1, 1)
            tap(384, 730); state(2, 8)
            tap(240, 350); state(2, 8, 8, 0)
            tap(30, 435); state(2, 2)
            tap(400, 32); launch('D'); state(2)
            launch('5'); state(1)  # SMS explicit Close wipes shared recipient too.
            launch('C'); state(0)
            tap(335, 468); state(3)
            key('q'); state(3, 2)
            key('esc'); state(0)
            tap(335, 468); state(3, 2)
            home(); launch('C'); tap(335, 468); state(3, 2)
            tap(400, 32); launch('C'); tap(335, 468); state(3)
            key('q'); snap('reminder-input')
            tap(240, 730); state(0)
            serial('adaptive', 'communication=idle')
            def remove_restore(app, page, row):
                launch('7')
                for _ in range(page): tap(240, 680)
                tap(340, 240+row*90); tap(340, 240+row*90)
                cells[cells.index(app)] = '0'
                state(0)
                tap(340, 240+row*90)
                cells[cells.index('0')] = app
            launch('5'); key('1'); state(1, 1)
            launch('D'); key('q'); state(2, 2)
            remove_restore('D', 1, 3)
            launch('D'); state(2)
            launch('5'); state(1)
            key('1'); remove_restore('5', 0, 3)
            launch('5'); state(1)
            launch('C'); tap(335, 468); state(3, 2)
            chord('ctrl', 'a'); key('backspace'); key('q'); state(3, 2)
            remove_restore('C', 1, 2)
            launch('C'); tap(335, 468); state(3)
            home(); key('2'); serial('screen', 'view=diagnostics')
            key('1'); serial('screen', 'view=overview')
            launch('D'); state(2, layout='ru')
            event('q', True); state(2, 2)
            home(); launch('D'); state(2, 2)
            native_bridge_action(q, 'down', code=12, repeat=True); state(2, 2)
            native_bridge_action(q, 'app-blur'); state(2, 2)
            native_bridge_action(q, 'down', code=12, repeat=True); state(2, 2)
            native_bridge_action(q, 'down', code=12, flags=1<<17); state(2, 2)
            key('q'); state(2, 4)
            event('ctrl', True); home(); launch('D'); state(2, 4)
            key('q'); state(2, 4)
            native_bridge_action(q, 'window-blur'); key('q'); state(2, 6)
            key('ret'); serial('adaptive', 'communication=idle')
            print('PASS native bridge actual guest host-focus cleanup, repeat/inherited-modifier rejection, old-focus Ctrl ownership and Enter no-send', flush=True)
            print('PASS QEMU raw input: focused digits, limits, UTF-8 editing/selection, EN/RU, 3-byte fallback, Enter no-send, held-key Home/overlay ownership, recipient roundtrip, Close wipes, reminder Home/Back/Close, legacy navigation', flush=True)
        finally:
            (args.out / 'serial.log').write_text('\n'.join(transcript))
            p.terminate()
            try: p.wait(timeout=5)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
            (args.out / 'stderr.log').write_bytes(p.stderr.read())
assert hashlib.sha256(elf.read_bytes()).hexdigest() == before
(args.out / 'result.json').write_text(json.dumps(dict(result='PASS', elf_sha256=before), indent=2)+'\n')
