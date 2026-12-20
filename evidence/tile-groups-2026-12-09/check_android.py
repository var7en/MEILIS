"""Isolated Android native-only checks; never APK, install, ADB, or runtime."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys

stage=Path(__file__).resolve().parent
root=stage.parents[1]
out=stage/'android-native-v2'
out.mkdir(exist_ok=False)
builders=root/'OS-BUILDER/src-tauri/src/builders'
sys.path.insert(0,str(builders))
sys.path.insert(0,str(root/'system/virt-armv7'))
import android_pack
import phone_project
source=out/'source'
shutil.copytree(root/'system/virt-armv7',source,ignore=shutil.ignore_patterns('build','__pycache__'))
config=json.loads((stage/'fixture-v2/config.json').read_text())
(source/'ui/layout.h').write_text(phone_project.header(config))
shutil.copy2(builders/'android.c',source/'android.c')
ndk=android_pack.latest('ndk/**/prebuilt/darwin-*/bin/aarch64-linux-android26-clang').parent
for abi,target in [('arm64-v8a','aarch64-linux-android26'),('armeabi-v7a','armv7a-linux-androideabi26')]:
    command=[str(ndk/f'{target}-clang'),'-O2','-fPIC','-fvisibility=hidden','-shared','-Wl,--no-undefined,-z,max-page-size=16384','android.c','-o',str(out/f'{abi}.so')]
    print(command,flush=True)
    subprocess.run(command,cwd=source,check=True)
manifest={str(p.relative_to(source)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(source.rglob('*')) if p.is_file()}
(out/'source-hashes.json').write_text(json.dumps(manifest,indent=2)+'\n')
(out/'result.json').write_text(json.dumps({'result':'PASS','scope':'native compile/link only; runtime NOT TESTED','abis':['arm64-v8a','armeabi-v7a']},indent=2)+'\n')
print('PASS Android companion native compile/link ARM64 and ARMv7; APK/install/ADB/runtime NOT TESTED',flush=True)
