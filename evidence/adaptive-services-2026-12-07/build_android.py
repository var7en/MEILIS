"""Compile the optional companion in isolation; no device access or installation."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
builders = root / 'OS-BUILDER/src-tauri/src/builders'
sys.path[:0] = [str(root / 'system/virt-armv7'), str(builders)]
import android_pack

evidence = Path(__file__).resolve().parent
out = evidence / 'android-release'
out.mkdir(exist_ok=False)
config = json.loads((evidence / 'device-release/config.json').read_text())
config['controls'] = {'style': 2, 'material': 3, 'strength': 75, 'tiles': [8, 7, 6, 5, 2, 1]}
with tempfile.TemporaryDirectory(prefix='android-isolated-', dir=evidence) as tmp:
    work = Path(tmp)
    shutil.copytree(root / 'system/virt-armv7', work, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('build', '__pycache__'))
    for name in ('android.c', 'Main.java', 'Vault.java', 'AndroidManifest.xml'):
        shutil.copyfile(builders / name, work / name)
    android_pack.HERE = work
    result = android_pack.build(out, config)
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
