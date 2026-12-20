"""Launch a uniquely identified disposable native helper; no installed packages changed."""
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
stage=Path(__file__).resolve().parent
root=stage.parents[1]
sys.path.insert(0,str(root/'system/virt-armv7'))
import image
out=stage/'window-v2'
out.mkdir(exist_ok=False)
app=out/'MEILIS Keyboard Test 20261209.app'
binary=app/'Contents/MacOS/MEILIS-keyboard-test'
binary.parent.mkdir(parents=True)
with (app/'Contents/Info.plist').open('wb') as f:plistlib.dump(dict(CFBundleExecutable=binary.name,CFBundleIdentifier='org.meilis.keyboardtest20261209',CFBundleName='MEILIS Keyboard Test 20261209',CFBundlePackageType='APPL',CFBundleVersion='1',NSHighResolutionCapable=True),f)
command=['/usr/bin/clang','-fobjc-arc','-O2','-framework','Cocoa','-Wall','-Wextra','-Werror','-Wno-unused-parameter',str(root/'OS-BUILDER/src-tauri/src/builders/preview.m'),'-o',str(binary)]
p=subprocess.run(command,capture_output=True,text=True)
(out/'compile.log').write_text(json.dumps(command)+'\n'+p.stdout+p.stderr+f'\nexit={p.returncode}\n');assert p.returncode==0
fixture=root/'evidence/tile-groups-2026-12-09/fixture-v3/meilis.elf'
elf=out/'meilis.elf';shutil.copy2(fixture,elf)
argv=image.qemu_args(elf)+['-rtc','base=localtime']+image.display_devices(portrait=True)
argv[0]='/opt/homebrew/bin/qemu-system-arm'
assert Path(argv[0]).is_file()
argv[argv.index('-serial')+1]='file:'+str(out/'guest.serial.log')
command=[str(binary),*map(str,argv)]
with (out/'native.log').open('wb') as log:
    child=subprocess.Popen(command,cwd=out,stdout=log,stderr=log,start_new_session=True)
record=dict(pid=child.pid,command=command,bundle_id='org.meilis.keyboardtest20261209',elf_sha256=hashlib.sha256(elf.read_bytes()).hexdigest(),scope='Unique disposable native test bundle; no production data/volumes, no install or package replacement')
(out/'launch.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
