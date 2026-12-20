import sys,shutil,tempfile,os
from pathlib import Path
src=Path('system/virt-armv7').resolve()
sys.path[:0]=[str(src),'OS-BUILDER/src-tauri/src/builders']
import image,phone_project
cfg={'home':'246C8ABE3FG'+'0'*10+'5D27','lines':True,'folders':[{'title':'Сервис','items':'1'},{'title':'Папка 2','items':''}],
     'icons':['']*16,'paper':'#ffffff','ink':'#000000','effects':[0]*4}
out=Path('v3frames').resolve()
with tempfile.TemporaryDirectory() as tmp:
    guest=Path(tmp)/"guest"
    shutil.copytree(src,guest)
    (guest/'ui/layout.h').write_text(phone_project.header(cfg))
    image.ROOT=guest
    elf=image.build(out,screen_volume=True)
    assert image.screen_roundtrip(elf,out,'portrait-test',cfg)
    for start,label in [('06','morning'),('19','evening')]:
        where=out/label
        where.mkdir(exist_ok=True)
        assert image.screen_roundtrip(elf,where,'portrait-test',cfg,'2026-12-05T'+start+':59:55')
