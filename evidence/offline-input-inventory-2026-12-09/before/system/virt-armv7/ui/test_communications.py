"""Phone/SMS and settings regression on a disposable QEMU guest, no network/modem."""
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
parser.add_argument('--capture-dir', type=Path, required=True)
parser.add_argument('--scratch', type=Path)
parser.add_argument('--without-volume', action='store_true', help='exercise RAM-only fallback without a settings disk')
args = parser.parse_args()
elf = args.elf.resolve()
config = json.loads(args.config.read_text())
cells = config['home'][1:]
args.capture_dir.mkdir(parents=True, exist_ok=False)
before = hashlib.sha256(elf.read_bytes()).hexdigest()

def coord(app):
    i = cells.index(app)
    return (60 + i % 4 * 120, 680 if i >= 20 else 104 + 112 * (i // 4))

with tempfile.TemporaryDirectory(prefix='meilis-communications-', dir=args.scratch) as tmp:
    disk = Path(tmp) / 'ui.raw'
    tag = re.search(b'MEILUI01[0-9a-f]{64}', elf.read_bytes())[0]
    disk.write_bytes(tag.ljust(5632, b'\0'))
    a, b = socket.socketpair()
    argv = image.qemu_args(elf) + image.display_devices(portrait=True) + [
        '-rtc', 'base=2026-12-07T12:00:00',
        '-chardev', f'socket,id=test,fd={b.fileno()}', '-object', 'monitor-qmp,id=q,chardev=test']
    if not args.without_volume:
        argv += ['-drive', f'file={disk},format=raw,if=none,id=ui', '-device', 'virtio-blk-device,drive=ui']
    with a, b, subprocess.Popen(argv, pass_fds=(b.fileno(),), stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
        try:
            os.set_blocking(p.stdout.fileno(), False)
            a.settimeout(5)
            stream = a.makefile('rb')
            assert 'QMP' in json.loads(stream.readline())
            transcript = []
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
            def adaptive(*markers):
                p.stdin.write(b'adaptive\n'); p.stdin.flush()
                text = read()
                for marker in markers:
                    assert marker in text, (marker, text)
                return text
            adaptive('service 0 unavailable bridge=0', 'service 1 unavailable bridge=0',
                     'service 2 external bridge=1', 'service 3 unavailable bridge=0',
                     'service 4 unavailable bridge=0', 'service 5 external bridge=3',
                     'service 6 session bridge=0' if args.without_volume else 'service 6 local bridge=0',
                     'service 7 local bridge=0', 'service 8 local bridge=0', 'service 9 local bridge=0')
            def tap(x, y):
                for down in (True, False):
                    q('input-send-event', events=[
                        dict(type='abs', data=dict(axis='x', value=round(x*32767/479))),
                        dict(type='abs', data=dict(axis='y', value=round(y*32767/799))),
                        dict(type='btn', data=dict(button='left', down=down))])
                time.sleep(.045)
            def report(want):
                p.stdin.write(b'screen\n'); p.stdin.flush()
                text = read()
                assert re.search(r'view=' + re.escape(want) + r'\r?\n', text), (want, text)
                return text
            def snap(name):
                path = args.capture_dir / (name + '.ppm')
                q('screendump', filename=str(path.resolve()))
                return path.read_bytes()
            home = lambda: tap(240, 785)
            def launch(app):
                home(); tap(*coord(app))
            for style in range(3):
                launch('2'); report('diagnostics')
                # Appearance and materials; menu geometry changes, app geometry must not.
                tap(100, 215); tap(240, 560)
                if style:
                    tap(240, 225)
                snap(f'settings-style-{style}')
                home()
                for section in (1, 2, 3, 5, 6, 7, 8):
                    tap(*coord('2'))
                    x = 130 + (section-1) % 2 * 220 if style == 2 else 240
                    y = 220 + (section-1) // 2 * 136 if style == 2 else 215 + (section-1) * 70
                    tap(x, y); report('diagnostics')
                    snap(f'settings-{style}-{section}')
                    tap(400, 138); report('diagnostics'); home()
                launch('2')
                tap(350 if style == 2 else 240, 220 if style == 2 else 285)
                adaptive('section=2')
                snap(f'quick-functions-{style}')
                tap(240, 220); adaptive('section=11')
                editor = snap(f'quick-functions-editor-{style}')
                tap(400, 138); adaptive('section=2')
                tap(240, 685); adaptive('section=14')
                snap(f'optional-shortcuts-full-{style}')
                tap(400, 138); adaptive('section=2')
                home()
                launch('2')
                tap(350 if style == 2 else 240, 492 if style == 2 else 565)
                tap(240, 690)
                assert snap(f'device-tiles-editor-{style}') == editor, 'system editor differs by entry point'
                tap(400, 138); home()
                launch('2')
                snap(f'settings-main-{style}')
                tap(350 if style == 2 else 240, 628 if style == 2 else 705)
                adaptive('section=12')
                snap(f'adaptive-overview-{style}')
                for service in range(10):
                    tap(240, 217 + service * 46); adaptive('section=13')
                    snap(f'adaptive-service-{style}-{service}')
                    tap(400, 138); adaptive('section=12')
                tap(240, 740); adaptive('section=8')
                snap(f'adaptive-help-{style}')
                tap(240, 402); adaptive('section=12')
                tap(400, 138); adaptive('section=0')
                # Connection details return to their caller, not an unrelated overview.
                x = 130 if style == 2 else 240
                y = 356 if style == 2 else 355
                tap(x, y); adaptive('section=3')
                tap(240, 220); adaptive('section=13')
                tap(400, 138); adaptive('section=3')
                tap(240, 220); adaptive('section=13')
                tap(240, 610); adaptive('section=12')
                tap(400, 138); adaptive('section=13')
                tap(400, 138); adaptive('section=3')
                tap(400, 138); adaptive('section=0')
                # Appearance subpages retain their parent for both header and navigation Back.
                tap(130 if style == 2 else 240, 220); adaptive('section=1')
                tap(240, 560); adaptive('section=10')
                tap(400, 138); adaptive('section=1')
                for nav in (1, 2):
                    tap(240, 705); adaptive('section=15')
                    tap(240, 225 + nav * 80); adaptive('section=15')
                    snap(f'navigation-{style}-{nav}')
                    tap(80 if nav == 1 else 400, 785); adaptive('section=1')
                    tap(240, 560); adaptive('section=10')
                    tap(80 if nav == 1 else 400, 785); adaptive('section=1')
                tap(240, 705); adaptive('section=15')
                tap(240, 225)  # restore gesture navigation
                tap(400, 138); adaptive('section=1')
                home(); launch('2'); adaptive('section=0')
                home()
                launch('E'); report('browser')
                tap(10, 275); adaptive('browser=idle')
                tap(240, 275); adaptive('browser=requested')
                snap(f'browser-requested-{style}')
                launch('5'); report('dial digits=0')
                tap(120, 730); adaptive('communication=need-number')
                snap(f'phone-needs-number-{style}')
                tap(96, 649)  # leading +
                tap(120, 730); adaptive('communication=need-number')
                for _ in range(24):
                    tap(96, 349)
                report('dial digits=20')
                number = snap(f'phone-full-{style}')
                tap(120, 730)
                report('dial digits=20'); adaptive('communication=unavailable')
                assert snap(f'phone-unavailable-{style}') != number
                home(); tap(*coord('5')); report('dial digits=20')
                for _ in range(24):
                    tap(384, 649)
                report('dial digits=0')
                tap(120, 730); report('dial digits=0'); adaptive('communication=need-number')
                tap(96, 349); tap(384, 730); report('sms bytes=0')
                tap(240, 732); adaptive('communication=need-text')
                tap(240, 662); report('sms bytes=1')
                tap(240, 732); adaptive('communication=need-text')
                tap(400, 666); report('sms bytes=0')
                for _ in range(82):
                    tap(30, 435)
                report('sms bytes=160')
                full = snap(f'sms-full-{style}')
                tap(240, 732); report('sms bytes=160'); adaptive('communication=unavailable')
                assert snap(f'sms-unavailable-{style}') != full
                tap(400, 666); report('sms bytes=158')
                tap(240, 662); report('sms bytes=159')
                tap(30, 435); report('sms bytes=159')  # two-byte letter must not truncate
                home(); tap(*coord('D')); report('sms bytes=159')
                tap(240, 155); report('dial digits=1')
                tap(96, 349); report('dial digits=2')
                tap(384, 730); report('sms bytes=159')
                for _ in range(82):
                    tap(400, 666)
                report('sms bytes=0')
                tap(70, 662); tap(70, 662)  # numeric/Latin keyboard
                tap(30, 435); report('sms bytes=1')
                tap(400, 32)  # explicit close, not Home
                report('overview')
                tap(*coord('D')); report('sms bytes=0')
                tap(70, 662)  # return keyboard to lowercase for next style
                tap(400, 32); report('overview')
                print(f'PASS style={style}: settings routes, 20-digit limit, no-modem call, UTF-8 160-byte limit, delete/space, Home retention, recipient roundtrip, explicit close', flush=True)
            (args.capture_dir / 'serial.log').write_text(''.join(transcript))
        finally:
            p.kill(); p.communicate(timeout=5)
assert hashlib.sha256(elf.read_bytes()).hexdigest() == before
print('RESULT: Phone/SMS/settings QEMU PASS; no cellular calls or SMS sent; no ELF published', flush=True)
