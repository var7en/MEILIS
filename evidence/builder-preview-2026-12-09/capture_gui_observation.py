"""Capture current Preview launch evidence; no GUI acceptance inferred."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import subprocess

stage = Path(__file__).resolve().parent
capture = stage / 'gui-observation'
capture.mkdir(exist_ok=False)
profile = Path.home() / 'Library/Application Support/org.meilis.osbuilder.preview20261209/virtual-armv7'
names = ['meilis-builder.uVvhmoufu3' + suffix for suffix in ['.launch.log', '.serial.log', '.build.log']]
hashes = {}
for name in names:
    source = profile / name
    assert source.is_file() and not source.is_symlink(), str(source)
    data = source.read_bytes()
    (capture / name).write_bytes(data)
    hashes[name] = hashlib.sha256(data).hexdigest()
processes = subprocess.run(['/bin/ps', '-axo', 'pid,ppid,command'], capture_output=True, text=True, check=True).stdout
lines = [line for line in processes.splitlines() if 'meilis-builder.uVvhmoufu3' in line or 'Preview 20261209.app/Contents/MacOS/meilis-os-builder' in line]
(capture / 'processes.txt').write_text('\n'.join(lines) + '\n')
launch = (capture / names[0]).read_text()
serial = (capture / names[1]).read_text()
assert 'MEILIS FRAME 420x732' in launch
assert 'MEILIS VIRTUAL BOOT OK' in serial
record = dict(observed_at_utc=datetime.now(timezone.utc).isoformat(),
    builder_gui='Observed separate Preview 0.3.2 AX/screenshot; draft Calendar fifth, Lines style; launch button reports guest opened',
    native_launch='MEILIS FRAME 420x732 in captured launch log; live process observed',
    guest_serial_boot='PASS', guest_window_visual='NOT VERIFIED',
    guest_input_organizer_groups_in_packaged_window='NOT VERIFIED',
    computer_use_failure='get_app_state(MEILIS-preview): Apple event error -10005: cgWindowNotFound; PID/path attempts did not resolve app',
    screenshot_limits='Builder screenshots were viewed in tool responses earlier; not archived here; native guest window was not captured',
    source_inspection='preview.m keyDown currently forwards only limited qcodes (1..4, Return, arrows); general physical text/modifier bridge is not qualified',
    captured_log_hashes=hashes,
    limits='Launch/serial/frame-ready markers do not prove visible guest content or input acceptance; copied logs are point-in-time snapshots')
(capture / 'result.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
print('Captured native launch/frame-ready and guest serial boot; guest visual/input acceptance remains NOT VERIFIED')
