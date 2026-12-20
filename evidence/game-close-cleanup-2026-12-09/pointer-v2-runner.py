"""Version2 retains failed runner, changes only output and revised RAM observer."""
from pathlib import Path
p=Path(__file__).resolve().parent/'pointer.py';text=p.read_text()
for old,new in [("out=s/'pointer-v1'","out=s/'pointer-v2'"),("s/'pointer-worker.py'","s/'pointer-v2-worker.py'")]:
 assert text.count(old)==1;text=text.replace(old,new)
exec(compile(text,str(Path(__file__).resolve()),'exec'))
