"""Close only identity-matched, agent-owned Preview processes; do not relaunch via AX."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess

stage = Path(__file__).resolve().parent
assert (stage/'checkpoint.json').exists()
assert not (stage/'cleanup-request.json').exists()
def command(pid):
    p = subprocess.run(['ps', '-p', str(pid), '-o', 'command='], capture_output=True, text=True)
    return p.stdout.strip()
targets = {
    58753: str(stage.parent/'builder-preview-2026-12-09/MEILIS OS Builder Preview 20261209.app/Contents/MacOS/meilis-os-builder'),
    53900: '/private/var/folders/9b/zvmyvhpx4qn2l5679mdc8xlr0000gn/T/meilis-builder.uVvhmoufu3/MEILIS-preview ',
}
result = {'at_utc': datetime.now(timezone.utc).isoformat(), 'actions': [],
          'reason': 'Own disposable test draft, Undo disabled; AX close/quit result starts a fresh PID. No user project edits made or discarded. GUI state tools are not used for post-quit verification.'}
for pid, prefix in targets.items():
    cmd = command(pid)
    if cmd:
        assert cmd == prefix or cmd.startswith(prefix), (pid, cmd)
        os.kill(pid, signal.SIGTERM)
    result['actions'].append({'pid': pid, 'command': cmd, 'signal': 'SIGTERM' if cmd else 'already absent'})
(stage/'cleanup-request.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
