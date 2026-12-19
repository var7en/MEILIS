"""Offline Android shell builder. Only the explicit 'install' path writes to an ADB target."""
import sys,subprocess,re,os,hashlib,zipfile,json,plistlib,tempfile
from pathlib import Path
from phone_project import header

SDK=Path.home()/"Library/Android/sdk"
JDK=Path("/Applications/Android Studio.app/Contents/jbr/Contents/Home")
ADB=SDK/"platform-tools/adb"
HERE=Path(__file__).resolve().parent

def run(*args, timeout=90):
    r=subprocess.run(list(map(str,args)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
    if r.returncode:
        raise ValueError(Path(args[0]).name+": "+(r.stdout+r.stderr).decode(errors="replace")[-1500:])
    return r.stdout.decode().strip()

def parse_devices(output, query):
    found=[]
    for line in output.splitlines():
        parts=line.split()
        if len(parts)<2:continue
        serial,state=parts[:2]
        info=dict(s.split(":",1) for s in parts[2:] if ":" in s)
        t=info.get("transport_id","")
        virtual=bool(re.fullmatch(r"emulator-[0-9]+",serial))
        if not t.isdigit() or (not virtual and "usb" not in info):continue
        model=info.get("model","Android").replace("_"," ")[:60]
        name=("Эмулятор · " if virtual else "")+model
        status="Разблокируйте экран и разрешите отладку по USB для этого Mac." if state=="unauthorized" else "Проверьте кабель и переподключите устройство."
        ok=False
        if state=="device":
            try:
                props=query(t)
                api=int(props["ro.build.version.sdk"])
                abi=props["ro.product.cpu.abilist"].split(",")
                ok=api>=26 and bool(set(abi)&{"arm64-v8a","armeabi-v7a"})
                status=("Android "+props["ro.build.version.release"][:10]+" · "+abi[0]+" · "+props.get("size","")) if ok else "Нужен Android 8 или новее с процессором ARM."
            except (ValueError,KeyError,subprocess.TimeoutExpired):status="Нет ответа. Подключите устройство заново."
        token=hashlib.sha256((serial+"|"+t+"|"+name+"|"+status).encode()).hexdigest()
        found.append(dict(name=name,status=status,token=token,ok=ok,t=t,virtual=virtual))
    return found

def inspect():
    def query(t):
        props=dict(re.findall(r"^\[([^\]]+)\]: \[(.*)\]$",run(ADB,"-t",t,"shell","getprop",timeout=5),re.M))
        sizes=re.findall(r"\d+x\d+",run(ADB,"-t",t,"shell","wm","size",timeout=5))
        if sizes: props["size"]=sizes[-1]
        return props
    devices=parse_devices(run(ADB,"devices","-l",timeout=10),query) if ADB.is_file() else []
    try:
        def walk(nodes):
            for n in nodes:
                name=n.get("USB Product Name","")
                if name.startswith(("iPhone","iPad")):
                    devices.append(dict(name=name,status="Установка MEILIS для iOS ещё недоступна.",ok=False,token="ios"+str(len(devices))))
                walk(n.get("IORegistryEntryChildren",[]))
        walk(plistlib.loads(subprocess.check_output(["/usr/sbin/ioreg","-ar","-c","IOUSBHostDevice"],timeout=4)))
    except (OSError,ValueError,subprocess.SubprocessError):pass
    return devices

def target(token):
    candidates=[x for x in inspect() if x["ok"] and x["token"]==token]
    if len(candidates)!=1:raise ValueError("Устройство изменилось. Выберите его заново.")
    return candidates[0]

def latest(pattern):
    p=sorted(SDK.glob(pattern),key=lambda p:tuple(map(int,re.findall(r"\d+",str(p.relative_to(SDK))))))
    if not p:raise ValueError("В Android Studio установите Android SDK, Build Tools и NDK.")
    return p[-1]

def build(root,config):
    tools=latest("build-tools/*/apksigner").parent
    jar=latest("platforms/*/android.jar")
    cc=latest("ndk/**/prebuilt/darwin-*/bin/aarch64-linux-android26-clang").parent
    if not JDK.is_dir():raise ValueError("Нужна Android Studio в папке «Программы».")
    os.environ["JAVA_HOME"]=str(JDK)
    os.chdir(HERE)
    layout=header(config)
    digest=hashlib.sha256(layout.encode()).hexdigest()
    Path("ui/layout.h").write_text(layout)
    Path("classes").mkdir()
    Path("Main.java").write_text(Path("Main.java").read_text().replace("@CONFIG@",digest))
    run(JDK/"bin/javac","-encoding","UTF-8","-source","8","-target","8","-classpath",jar,"-d","classes","Main.java","Vault.java")
    run(tools/"d8","--min-api","26","--lib",jar,"--output",".",*Path("classes").rglob("*.class"))
    run(tools/"aapt2","link","-I",jar,"--manifest","AndroidManifest.xml","-o","raw.apk")
    with zipfile.ZipFile("raw.apk","a",zipfile.ZIP_DEFLATED) as z:
        z.write("classes.dex")
        for abi,prefix in (("arm64-v8a","aarch64-linux-android"),("armeabi-v7a","armv7a-linux-androideabi")):
            run(cc/(prefix+"26-clang"),"-O2","-fPIC","-fvisibility=hidden","-shared","-Wl,--no-undefined,-z,max-page-size=16384","android.c","-o","libscreen.so")
            z.write("libscreen.so","lib/"+abi+"/libscreen.so")
    run(tools/"zipalign","-f","4","raw.apk","aligned.apk")
    # Private development key; never distributed. Publish atomically without replacing an existing identity.
    key=root/"android-dev.p12"
    if not key.exists():
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            new=Path(tmp)/"dev.p12"
            run(JDK/"bin/keytool","-genkeypair","-keystore",new,"-storepass","meilisdev","-alias","preview","-dname","CN=MEILIS Local Preview","-keyalg","RSA","-keysize","3072","-validity","3650")
            new.chmod(0o600)
            try:os.link(new,key)
            except FileExistsError:pass
    if key.is_symlink() or not key.is_file():raise ValueError("Проверьте локальный ключ сборки.")
    run(tools/"apksigner","sign","--ks",key,"--ks-pass","pass:meilisdev","--out","signed.apk","aligned.apk")
    run(tools/"apksigner","verify","signed.apk")
    data=Path("signed.apk").read_bytes()
    sha=hashlib.sha256(data).hexdigest()
    artifact=root/("MEILIS-"+sha[:16]+".apk")
    with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:f.write(data)
    os.replace(f.name,artifact)
    return dict(artifact=str(artifact),sha256=sha,config=digest)

def main(action,folder,token=""):
    if action=="inspect":return dict(devices=inspect(),adb=ADB.is_file())
    if action not in ("apk","install"):raise ValueError("Неизвестная операция")
    if action=="install":target(token)
    result=build(Path(folder).resolve(),json.loads((HERE/"config.json").read_text()))
    if action=="install":
        d=target(token)
        if "Success" not in run(ADB,"-t",d["t"],"install","-r","signed.apk"):raise ValueError("Android не подтвердил установку.")
        result["installed"]=d["name"]
        try:
            d=target(token)
            output=run(ADB,"-t",d["t"],"shell","am","start","-W","-n","org.meilis.preview/.Main")
            result["launched"]="Status: ok" in output
        except Exception:result["launched"]=False
    return result
if __name__=="__main__":
    try:print(json.dumps(main(*sys.argv[1:])))
    except Exception as e:sys.exit(str(e))
