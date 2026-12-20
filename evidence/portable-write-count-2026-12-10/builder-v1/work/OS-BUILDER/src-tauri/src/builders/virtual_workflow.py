"""Prepare and open the bundled MEILIS virtual system on Apple Silicon."""

import hashlib
import json
import os
from pathlib import Path
import platform
import re
import signal
import stat
import subprocess
import sys
import tempfile

import image


TOOL_DIRS = "/usr/bin:/bin:/usr/sbin:/sbin"
QEMU_CANDIDATES = (
    Path("/opt/homebrew/bin/qemu-system-arm"),
    Path("/usr/local/bin/qemu-system-arm"),
)


def check_command(args, expected=None):
    try:
        answer = subprocess.run(args, capture_output=True, text=True, timeout=8,
                                env={**os.environ, "PATH": TOOL_DIRS}, check=True)
    except (OSError, subprocess.SubprocessError):
        return False
    return expected is None or expected in answer.stdout.split()


def discover():
    supported = platform.system() == "Darwin" and platform.machine() == "arm64"
    qemu = next((path for path in QEMU_CANDIDATES
                 if path.is_file() and check_command([path, "-machine", "help"], "virt-11.1")
                 and check_command([path, "-display", "help"], "cocoa")), None) if supported else None
    checks = [
        ("host", supported, f"{platform.system()} {platform.machine()}"),
        ("python", sys.version_info >= (3, 9), platform.python_version()),
        ("qemu", qemu is not None, str(qemu) if qemu else "QEMU with virt-11.1 and Cocoa"),
        ("clang", supported and check_command(["/usr/bin/xcrun", "--find", "clang"]), "Xcode Command Line Tools"),
    ]
    rustc = Path.home() / ".cargo/bin/rustc"
    linker = None
    if supported and rustc.is_file():
        try:
            info = subprocess.run([rustc, "--print", "sysroot"], capture_output=True,
                                  text=True, timeout=8, check=True,
                                  env={**os.environ, "PATH": TOOL_DIRS, "RUSTUP_AUTO_INSTALL": "0"})
            candidate = Path(info.stdout.strip()) / "lib/rustlib/aarch64-apple-darwin/bin/rust-lld"
            if candidate.is_file() and check_command([candidate, "-flavor", "gnu", "--version"]):
                linker = candidate
        except (OSError, subprocess.SubprocessError):
            pass
    checks.append(("linker", linker is not None, str(linker) if linker else "Local Apple Silicon Rust toolchain"))
    return qemu, [{"key": key, "ready": ready, "detail": detail} for key, ready, detail in checks]


def regular(path):
    return stat.S_ISREG(path.lstat().st_mode)


def installed(root, digest=None):
    active = root / "active"
    try:
        if digest is None:
            if not regular(active) or active.stat().st_size > 100:
                return None
            digest = active.read_text(encoding="ascii").strip()
        if not re.fullmatch(r"[a-f0-9]{64}", digest):
            return None
        artifact = root / (digest + ".elf")
        if not regular(artifact) or artifact.stat().st_size > 4 * 1024 * 1024:
            return None
        if hashlib.sha256(artifact.read_bytes()).hexdigest() != digest:
            return None
    except (OSError, ValueError):
        return None
    return {"artifact": str(artifact), "sha256": digest}


def environment(qemu):
    return {**os.environ, "PATH": f"{qemu.parent}:{TOOL_DIRS}",
            "PYTHONDONTWRITEBYTECODE": "1", "RUSTUP_AUTO_INSTALL": "0"}


def prepare(root, qemu):
    with tempfile.TemporaryDirectory(prefix=".prepare-", dir=root) as work:
        staging = Path(work)
        log_file = staging / "build.log"
        output = staging / "image"
        try:
            with log_file.open("wb") as log:
                child = subprocess.Popen(
                    [sys.executable, "-E", "-s", "-B", image.__file__, "test", "--out", output],
                    env=environment(qemu), stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
                )
                try:
                    result = child.wait(timeout=240)
                except subprocess.TimeoutExpired as error:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait()
                    raise RuntimeError("QEMU build or verification exceeded 4 minutes.") from error
            if result:
                raise RuntimeError(f"Build or QEMU verification failed (exit {result}). See {root / 'build.log'}")
            artifact = output / "meilis.elf"
            digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
            version = root / (digest + ".elf")
            marker = staging / "active"
            marker.write_text(digest + "\n", encoding="ascii")
            os.replace(artifact, version)
            os.replace(marker, root / "active")
        finally:
            if log_file.exists():
                os.replace(log_file, root / "build.log")


def launch(root, qemu, mode, digest=None, session=None):
    current = installed(root,digest)
    if not current:
        raise RuntimeError("A verified MEILIS image is required.")
    artifact = Path(current["artifact"])
    image.inspect(artifact)
    # Use a relative argument to avoid QEMU key/value escaping on paths with spaces or commas.
    argv = image.qemu_args(Path(artifact.name))
    if session:
        spec=json.loads((image.ROOT/"saved").read_text())
        bank,tag=spec["bank"],spec["tag"]
        if not re.fullmatch(r'meilis-builder[.A-Za-z0-9_-]{1,80}',bank) or not re.fullmatch(r'MEILUI01[a-f0-9]{64}',tag):
            raise ValueError("Неверный формат хранилища")
        state=root/(bank+".raw")
        if session==bank:
            with state.open("xb") as f:f.write(tag.encode().ljust(11*512,b"\0"))
        if not regular(state) or state.stat().st_nlink!=1 or state.stat().st_size!=11*512 or state.read_bytes()[:512]!=tag.encode().ljust(512,b"\0"):
            raise ValueError("Не удалось открыть диск настроек. Старая запись оставлена без изменений.")
        disk={"driver":"raw","node-name":"screen","cache":{"no-flush":False},"file":{"driver":"file","filename":state.name}}
        argv += ["-blockdev",json.dumps(disk,separators=(",",":")),"-device","virtio-blk-device,drive=screen"]

    if mode == "launch-headless":
        serial = "verification"
    else:
        portrait = mode == "launch-portrait"
        serial = (session or "portrait") if portrait else "desktop"
        argv[argv.index("-display") + 1] = "cocoa,show-cursor=on,zoom-to-fit=on,full-screen=off"
        argv += ["-name", "MEILIS - Portrait" if portrait else "MEILIS - Desktop"]
        argv += ["-rtc","base=localtime"] + image.display_devices(portrait=portrait)
    argv[argv.index("-serial") + 1] = f"file:{serial}.serial.log"
    if mode=="launch-portrait":
        helper=image.ROOT/"MEILIS-preview"
        subprocess.run(["/usr/bin/clang","-fobjc-arc","-O2","-framework","Cocoa",
                         str(image.ROOT/"preview.m"),"-o",helper],check=True,timeout=15)
        argv[argv.index("-display")+1]="none"
        os.chdir(root)
        # Keep the window alive when a short-lived CLI launcher exits.
        if os.getpid()!=os.getpgrp():
            os.setsid()
        os.execve(helper,[str(helper),str(qemu),*argv[1:]],environment(qemu))
    os.chdir(root)
    os.execve(qemu, argv, environment(qemu))


def main():
    action, workspace = sys.argv[1:]
    root = Path(workspace)
    qemu, checks = discover()
    if action in ("project","project-open"):
        session=image.ROOT.name
        if not re.fullmatch(r"[\w.-]+",session):
            raise ValueError("Некорректная сессия")
        if not all(check["ready"] for check in checks):
            raise RuntimeError("Нужны инструменты: "+", ".join(c["detail"] for c in checks if not c["ready"]))
        if action=="project-open":
            launch(root,qemu,"launch-portrait",(image.ROOT/"digest").read_text(),session)
        import phone_project
        os.environ.update(environment(qemu))
        print(json.dumps(phone_project.prepare(root,json.loads((image.ROOT/"project.json").read_text()),session)))
        return
    if action == "prepare":
        if not all(check["ready"] for check in checks):
            raise RuntimeError("Required build tools: " + ", ".join(
                check["detail"] for check in checks if not check["ready"]
            ))
        prepare(root, qemu)
    elif action in ("launch", "launch-portrait", "launch-headless"):
        if not qemu:
            raise RuntimeError("A compatible QEMU with Cocoa is required.")
        launch(root, qemu, action)
    elif action != "inspect":
        raise ValueError("Unknown virtual workflow action.")
    print(json.dumps({"checks": checks, "installed": installed(root),
                      "logPath": str(root / "build.log") if (root / "build.log").is_file() else None}))


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
