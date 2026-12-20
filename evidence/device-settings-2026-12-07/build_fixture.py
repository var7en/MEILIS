"""Build a disposable project ELF without changing the canonical layout or user data."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'system/virt-armv7'),str(root/'OS-BUILDER/src-tauri/src/builders')]
import image
import phone_project

out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=False)
config={'home':'246C8ABE3FG'+'0'*10+'5D27','lines':True,
        'folders':[{'title':'Сервис','items':'1'},{'title':'Папка 2','items':''}],
        'icons':['']*16,'paper':'#ffffff','ink':'#000000','effects':[0]*4}
(out/'config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
with tempfile.TemporaryDirectory(prefix='ui-build-',dir=out.parent) as tmp:
    guest=Path(tmp)/'guest'
    shutil.copytree(image.ROOT,guest,ignore=shutil.ignore_patterns('build','__pycache__'))
    (guest/'ui/layout.h').write_text(phone_project.header(config))
    image.ROOT=guest
    image.build(out,screen_volume=True)
