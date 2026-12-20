"""Compile/link the Android companion's shared renderer without install or ADB."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=False)
root = Path(__file__).resolve().parents[2]
builders = root / 'OS-BUILDER/src-tauri/src/builders'
sys.path.insert(0, str(builders))
sys.path.insert(0, str(root / 'system/virt-armv7'))
import android_pack
import phone_project

stage = args.out / 'source'
shutil.copytree(root / 'system/virt-armv7', stage, ignore=shutil.ignore_patterns('build', '__pycache__'))
shutil.copy2(builders / 'android.c', stage / 'android.c')
config = json.loads((root / 'evidence/controls-navigation-2026-12-08/fixture/config.json').read_text())
(stage / 'ui/layout.h').write_text(phone_project.header(config))
cc = android_pack.latest('ndk/**/prebuilt/darwin-*/bin/aarch64-linux-android26-clang').parent
result = {'scope': 'native compile/link only; no APK install, runtime or physical qualification', 'artifacts': {}}
for abi, prefix in [('arm64-v8a', 'aarch64-linux-android'), ('armeabi-v7a', 'armv7a-linux-androideabi')]:
    target = (args.out / (abi + '.so')).resolve()
    command = [str(cc / (prefix + '26-clang')), '-O2', '-fPIC', '-fvisibility=hidden', '-shared',
               '-Wl,--no-undefined,-z,max-page-size=16384', 'android.c', '-o', str(target)]
    print(command, flush=True)
    subprocess.run(command, cwd=stage, check=True)
    result['artifacts'][abi] = hashlib.sha256(target.read_bytes()).hexdigest()
(args.out / 'result.json').write_text(json.dumps(result, indent=2)+'\n')
print('PASS Android companion native compile/link ARM64 and ARMv7; runtime NOT TESTED', flush=True)
