from pathlib import Path
import json,subprocess,tempfile,sys,os,signal,zipfile,hashlib,time
demo=json.loads(Path("example.json").read_text())
with tempfile.TemporaryDirectory() as tmp:
 folder=Path(tmp)
 with zipfile.ZipFile(demo['bundle']) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={'meilis.elf','OFL-Inter.txt','Start.bat','Start.command','README.txt','start.py'}
    z.extractall(folder)
 assert hashlib.sha256((folder/"meilis.elf").read_bytes()).hexdigest()==demo['sha256']
 log=folder/'log'
 with log.open('w') as f:
    p=subprocess.Popen([sys.executable,'-I','start.py','--check'],cwd=tmp,start_new_session=True,stdout=f,stderr=f,stdin=subprocess.PIPE)
    try:
        for i in range(100):
            if "meilis>" in log.read_text():break
            time.sleep(.05)
        p.stdin.write(b'run hello\n');p.stdin.flush();time.sleep(.3)
        output=log.read_text()
        assert "VIRTUAL BOOT OK" in output and "exit result=451" in output,output
        print(output)
    finally:
        if p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
        p.wait()
 print("PASS standalone ZIP, native image boot and hello 451")
