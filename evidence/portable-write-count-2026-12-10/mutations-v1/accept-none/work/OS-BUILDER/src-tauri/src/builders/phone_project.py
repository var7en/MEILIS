"""Build a specific project in the private, unpacked Builder source tree."""
from pathlib import Path
import re
import hashlib
import os
import tempfile
from contextlib import redirect_stdout
import image

def header(config):
    home = config["home"]
    cols,rows=config.get("grid",[4,6])
    nav=config.get("nav",0)
    if any(type(i)!=int for i in (cols,rows,nav)) or not(1<=cols<=40 and 1<=rows<=40 and 16<=cols*rows and 0<=nav<=2):raise ValueError("Invalid grid")
    if len(home)!=1+cols*rows or not re.fullmatch("[012][0-9A-G]+", home):
        raise ValueError("Invalid home grid")
    ids = home[1:].replace("0","")
    if "7" not in ids or "2" not in ids or len(set(ids))!=len(ids):
        raise ValueError("Invalid apps")
    lines = [f"enum{{COLS={cols},ROWS={rows},CELLS={cols*rows}}};static unsigned nav={nav};","static unsigned char slots[1600]={"+",".join(str(int(c,36)) for c in home[1:])+"};",
             "static bool dark="+str(int(home[0]=="1"))+";",
             "static bool automatic="+str(int(home[0]=="2"))+";",
             "static bool outline="+str(int(config["lines"] is True))+";"]
    for key in ("paper","ink"):
        color=config[key]
        if not re.fullmatch("#[0-9a-f]{6}",color):
            raise ValueError("Invalid color")
        lines.append(f"static const uint32_t {key}=0x{color[1:]}u;")
    effects=config["effects"]
    if len(effects)!=4 or any(type(x)!=int or not 0<=x<=100 for x in effects):
        raise ValueError("Invalid effects")
    lines.append("static unsigned char effects[4]={"+",".join(map(str,effects))+"};")
    folders=config["folders"]
    if len(folders)!=2: raise ValueError("Invalid folder count")
    for idx,folder in enumerate(folders):
        if not re.fullmatch("[А-Яа-яЁёA-Za-z0-9 -]{1,8}",folder["title"]):
            raise ValueError("Invalid title")
        if not re.fullmatch("[13456A-G]{0,5}",folder["items"]) or (folder["items"] and str(idx+8) not in ids):
            raise ValueError("Invalid folder")
        ids+=folder["items"]
    if len(set(ids))!=len(ids): raise ValueError("Duplicate icon")
    def strings(key): return ",".join('"'+f[key]+'"' for f in folders)
    lines.append("static char members[2][6]={"+strings("items")+"};")
    lines.append("static const char *const folder_names[2]={"+strings("title")+"};")
    q=config.get("quick","2700")
    if not re.fullmatch("[0-7A-G]{4}",q) or len(q.replace("0",""))!=len(set(q)-{"0"}):raise ValueError("Invalid shortcuts")
    lines.append('static char quick[5]="'+q+'";')
    n=config.get("notices",[31,31])
    if len(n)!=2 or any(type(x)!=int or not 0<=x<128 for x in n):raise ValueError("Invalid notifications")
    lines.append("static unsigned char notices[2]={"+",".join(map(str,n))+"};")
    photo=config.get("photo","")
    if photo:
        if not re.fullmatch("[0-9a-f]{144000}",photo):raise ValueError("Invalid wallpaper")
        lines.append("static const uint32_t photo[]={"+",".join("0x"+photo[i:i+6] for i in range(0,len(photo),6))+"};")
    lines.append("static const uint32_t *wallpaper="+("photo" if photo else "0")+";")
    lines.append("static bool wall_on="+str(int(config.get("wall_on") is True))+";")
    device=config.get('controls',{'style':0,'material':0,'strength':50,'tiles':[1,2,3,4,5,6]})
    if set(device)!={'style','material','strength','tiles'}:raise ValueError('Invalid device controls')
    values=[device['style'],device['material'],device['strength']]
    tiles=device['tiles']
    if any(type(v)!=int or not 0<=v<=limit for v,limit in zip(values,[2,3,100])):raise ValueError('Invalid device style')
    if type(tiles)!=list or len(tiles)!=6 or any(type(v)!=int or not 0<=v<=8 for v in tiles) or len([v for v in tiles if v])!=len(set(tiles)-{0}):raise ValueError('Invalid system tiles')
    lines.append('static unsigned char ui_style='+str(values[0])+',material='+str(values[1])+',material_strength='+str(values[2])+';')
    lines.append('static unsigned char system_tiles[6]={'+','.join(map(str,tiles))+'};')
    icons=config["icons"]
    if len(icons)!=16:
        raise ValueError("Invalid icons")
    names=[]
    for i,icon in enumerate(icons):
        names.append(f"art_{i}" if icon else "0")
        if not icon:
            continue
        if not re.fullmatch("[0-9a-f]{32768}",icon):
            raise ValueError("Invalid pixels")
        lines.append("static const uint8_t "+names[-1]+"[]={"+",".join(map(str,bytes.fromhex(icon)))+"};")
    lines.append("static const uint8_t *const custom_icons[16]={"+",".join(names)+"};")
    layout="\n".join(lines)+"\n"
    tag="MEILUI01"+hashlib.sha256(layout.encode()).hexdigest()
    return layout+'#ifdef MEILIS_SCREEN_VOLUME\nstatic const char volume_tag[]="'+tag+'";\n#endif\n' 

def prepare(root, config, session):
    (image.ROOT/"ui/layout.h").write_text(header(config))
    with tempfile.TemporaryDirectory(prefix="build-", dir=image.ROOT) as tmp:
        work=Path(tmp)
        with (root/(session+".build.log")).open("x") as log, redirect_stdout(log):
            elf=image.build(work,screen_volume=True)
            if not image.screen_roundtrip(elf,work,"portrait-test",config):
                raise RuntimeError("Проверка экрана в QEMU не пройдена")
        digest=hashlib.sha256(elf.read_bytes()).hexdigest()
        path=root/(digest+".elf")
        pending=None
        try:
            with tempfile.NamedTemporaryFile(dir=root,delete=False) as temp:
                pending=Path(temp.name)
                data=elf.read_bytes()
                if temp.write(data)!=len(data):raise OSError("Incomplete ELF staging write")
            os.replace(temp.name,path)
            pending=None
        finally:
            if pending is not None:
                try:pending.unlink(missing_ok=True)
                except OSError:pass
        tag=re.search(r'MEILUI01[a-f0-9]{64}',header(config))[0]
        bundle=portable(root,elf,digest,tag)
        return {"bundle":str(bundle),"sha256":digest,"artifact":str(path),"session":session,"bank":session,"tag":tag}

class _ZipStagingWriter:
    def __init__(self, file):
        self.file=file

    def __getattr__(self, name):
        return getattr(self.file,name)

    def write(self, data):
        count=self.file.write(data)
        if count is not None and count!=len(data):raise OSError("Incomplete ZIP staging write")
        return count


def portable(root,elf,digest,tag):
    import json,zipfile
    args=image.qemu_args(Path("meilis.elf"))+image.display_devices(portrait=True)
    script=(Path(__file__).parent/"start_os.py").read_text().replace("@DIGEST@",digest).replace("@TAG@",tag).replace("@ARGS@",json.dumps(args))
    bundle=root/("MEILIS-OS-"+digest[:16]+".zip")
    pending=None
    try:
        with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:
            pending=Path(f.name)
            with zipfile.ZipFile(_ZipStagingWriter(f),"w",compression=zipfile.ZIP_DEFLATED) as z:
                z.write(elf,"meilis.elf")
                z.writestr("start.py",script)
                z.writestr("Start.bat",'@echo off\r\npy -3 "%~dp0start.py"\r\nif errorlevel 1 pause\r\n')
                sh=zipfile.ZipInfo("Start.command")
                sh.external_attr=0o100755<<16
                z.writestr(sh,'#!/bin/sh\ncd "$(dirname "$0")" || exit 1\nexec python3 -I start.py\n')
                z.writestr("README.txt","Собственная MEILIS OS. Распакуйте в отдельную папку. Нужны Python 3 и QEMU с virt-11.1. На Mac откройте Start.command, на Linux — python3 start.py, на Windows — Start.bat. Файл desktop.raw хранит раскладку. Браузер, сигнал Mac и просмотр внешних файлов доступны только через окно Builder. Прошивка телефонов исключена.")
                if (image.ROOT/"ui/OFL-Inter.txt").is_file():z.write(image.ROOT/"ui/OFL-Inter.txt","OFL-Inter.txt")
        os.replace(f.name,bundle)
        pending=None
    finally:
        if pending is not None:
            try:pending.unlink(missing_ok=True)
            except OSError:pass
    return bundle
