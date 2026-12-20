"""Launch only the verified ARMv7 image and its private MEILUI01 file in QEMU."""
from pathlib import Path
import os,shutil,subprocess,hashlib,sys,json
root=Path(__file__).resolve().parent
os.chdir(root)
qemu=shutil.which("qemu-system-arm")
if not qemu and sys.platform=="darwin":qemu="/opt/homebrew/bin/qemu-system-arm"
if not qemu or not Path(qemu).is_file():sys.exit("Для запуска нужен QEMU с машиной virt-11.1.")
elf=Path("meilis.elf")
if hashlib.sha256(elf.read_bytes()).hexdigest()!="@DIGEST@":sys.exit("Образ повреждён.")
tag=b"@TAG@".ljust(512,b"\0")
disk=Path("desktop.raw")
if not disk.exists():
    with disk.open("xb") as f:f.write(tag+b"\0"*5120)
if disk.is_symlink() or not disk.is_file() or disk.stat().st_nlink!=1 or disk.stat().st_size!=5632 or disk.read_bytes()[:512]!=tag:
    sys.exit("Не подходит файл настроек. Старые данные оставлены на месте.")
args=json.loads('@ARGS@')
args[0]="qemu-system-arm"
args[args.index("-serial")+1]="stdio"
if "--check" not in sys.argv:
    args[args.index("-display")+1]="cocoa,show-cursor=on" if sys.platform=="darwin" else "default,show-cursor=on"
args+=["-rtc","base=localtime","-drive","file=desktop.raw,format=raw,if=none,id=ui,cache=writeback",
       "-device","virtio-blk-device,drive=ui"]
sys.exit(subprocess.call(args))
