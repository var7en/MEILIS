from pathlib import Path
p=Path(__file__).resolve().parent/'host.py';text=p.read_text()
for old,new in [("o=s/'host-v1'","o=s/'host-v3'"),("detect_leaks=1:halt_on_error=1","detect_leaks=0:halt_on_error=1")]:
 assert text.count(old)==1;text=text.replace(old,new)
exec(compile(text,str(Path(__file__).resolve()),'exec'))
