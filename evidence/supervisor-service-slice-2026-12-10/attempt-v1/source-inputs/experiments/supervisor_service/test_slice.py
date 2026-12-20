#!/usr/bin/env python3
"""Build and accept the disposable Stage 07 ARMv7 supervisor lifecycle adapter."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
INPUTS = [
    "test_slice.py", "README.md", "../supervisor_service.c", "../../task.c",
    "../../task_entry.S", "../../task_program.S", "../../task_defs.h",
    "../../kernel.c", "../../early.h", "../../image.py", "../../link.ld",
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise ValueError(f"patch anchor is not unique in {path}: {old[:48]!r}")
    path.write_text(text.replace(old, new))


def patch(source):
    shutil.copy2(HERE.parent / "supervisor_service.c", source / "stage_supervisor_service.c")
    replace_once(source / "task_defs.h", "#define TASK_EXIT_CALL 1\n",
                 "#define TASK_EXIT_CALL 1\n#define TASK_SUPERVISOR_CALL 3\n")
    replace_once(source / "early.h", "bool task_run(struct page_pool *pool, bool check);\n",
                 "bool task_run(struct page_pool *pool, bool check);\n"
                 "bool task_run_supervisor(struct page_pool *pool, uint32_t argument, uint32_t *result);\n"
                 "uint64_t supervisor_svc(uintptr_t request, uint32_t length);\n"
                 "bool supervisor_slice_run(struct page_pool *pool);\n")
    replace_once(source / "task_entry.S", "    cmp r7, #TASK_EXIT_CALL\n    bne bad_call\n    mov r1, r0\n",
                 "    cmp r7, #TASK_EXIT_CALL\n    beq task_exit\n"
                 "    cmp r7, #TASK_SUPERVISOR_CALL\n    bne bad_call\n"
                 "    bl supervisor_svc\n    b task_resume\n"
                 "task_exit:\n    mov r1, r0\n")
    program = '''.global user_supervisor
user_supervisor:
    sub sp, sp, #20
    str r0, [sp, #16]
    mov r1, #1
    str r1, [sp]
    mov r1, #2
    str r1, [sp, #4]
    ldr r1, =0x00010001
    str r1, [sp, #8]
    mov r1, #0
    str r1, [sp, #12]
    ldr r2, [sp, #16]
    cmp r2, #1
    moveq r1, #2
    streq r1, [sp]
    cmp r2, #2
    moveq r1, #9
    streq r1, [sp, #4]
    cmp r2, #5
    moveq r1, #1
    streq r1, [sp, #4]
    cmp r2, #5
    moveq r1, #0
    streq r1, [sp, #8]
    cmp r2, #7
    moveq r1, #3
    streq r1, [sp, #4]
    cmp r2, #8
    moveq r1, #4
    streq r1, [sp, #4]
    cmp r2, #9
    moveq r1, #4
    streq r1, [sp, #4]
    cmp r2, #10
    moveq r1, #2
    streq r1, [sp, #4]
    cmp r2, #11
    moveq r1, #2
    streq r1, [sp, #4]
    cmp r2, #11
    ldreq r1, =0x00010002
    streq r1, [sp, #8]
    cmp r2, #12
    moveq r1, #3
    streq r1, [sp, #4]
    cmp r2, #12
    ldreq r1, =0x00010002
    streq r1, [sp, #8]
    cmp r2, #13
    moveq r1, #4
    streq r1, [sp, #4]
    cmp r2, #14
    moveq r1, #3
    streq r1, [sp, #4]
    cmp r2, #4
    ldreq r0, =TASK_GUARD_VA
    beq supervisor_call
    mov r0, sp
supervisor_call:
    mov r1, #16
    cmp r2, #3
    moveq r1, #12
    mov r7, #TASK_SUPERVISOR_CALL
    svc #0
    mov r7, #TASK_EXIT_CALL
    svc #0
    udf #0

'''
    replace_once(source / "task_program.S", "\n.global user_bad_call", "\n" + program + ".global user_bad_call")
    replace_once(source / "task.c", "user_code_write[], user_kernel_read[];",
                 "user_code_write[], user_kernel_read[], user_supervisor[];")
    replace_once(source / "task.c", "enum image_result task_run_image(struct page_pool *pool,",
                 "bool task_run_supervisor(struct page_pool *pool, uint32_t argument, uint32_t *result)\n"
                 "{\n"
                 "    const uintptr_t code = (uintptr_t)user_image_start;\n"
                 "    uint64_t raw;\n"
                 "    if (!run_mapped(pool, code, (uintptr_t)user_supervisor - code, argument, 20 + argument, &raw))\n"
                 "        return false;\n"
                 "    *result = (uint32_t)raw;\n"
                 "    return true;\n"
                 "}\n\n"
                 "enum image_result task_run_image(struct page_pool *pool,")
    replace_once(source / "kernel.c", "    console_line(\"MEILIS MEMORY MAP RO OK\");\n",
                 "    console_line(\"MEILIS MEMORY MAP RO OK\");\n"
                 "    if (!supervisor_slice_run(&pool))\n"
                 "        fail(\"MEILIS ERROR STAGE07_SUPERVISOR\");\n")
    replace_once(source / "image.py", '"init_image", "block", "diskfs", "ramfb", "keyboard")',
                 '"init_image", "block", "diskfs", "ramfb", "keyboard", "stage_supervisor_service")')
    replace_once(source / "image.py", "        if name==\"init_image\":\n",
                 "        if name == \"stage_supervisor_service\":\n"
                 "            defines.append(\"-DMEILIS_SUPERVISOR_SLICE\")\n"
                 "        if name==\"init_image\":\n")


def main():
    assert __debug__
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = out / "source-inputs"
    shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("build", "__pycache__", "*.pyc"))
    patch(source)
    commands = []

    def run(label, argv, timeout=120):
        argv = [str(item) for item in argv]
        commands.append({"label": label, "argv": argv})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        completed = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        (out / f"{label}.stdout").write_bytes(completed.stdout)
        (out / f"{label}.stderr").write_bytes(completed.stderr)
        if completed.returncode:
            raise AssertionError(f"{label}: exit {completed.returncode}: {completed.stderr.decode(errors='replace')}")
        return completed

    run("py-compile", [sys.executable, "-m", "py_compile", source / "image.py", source / "experiments/supervisor_service/test_slice.py"])
    build = out / "build"
    build.mkdir()
    run("build", [sys.executable, "-c", "from pathlib import Path; import sys; sys.path.insert(0, sys.argv[1]); import image; image.build(Path(sys.argv[2]))", source, build])
    elf = build / "meilis.elf"
    if not elf.is_file():
        raise AssertionError("copied build did not create meilis.elf")
    inspect = run("elf-inspect", [sys.executable, "-c", "from pathlib import Path; import sys; sys.path.insert(0, sys.argv[1]); import image; image.inspect(Path(sys.argv[2]))", source, elf])
    if b"disjoint RX/R/RW" not in inspect.stdout:
        raise AssertionError("ELF inspection did not confirm expected segments")
    qemu = shutil.which("qemu-system-arm")
    if not qemu:
        raise AssertionError("qemu-system-arm is required")
    expected = (b"MEILIS BOOT\r\nMEILIS HANDOFF OK\r\nMEILIS VECTOR OK\r\nMEILIS PAGES OK\r\n"
                b"MEILIS TIMER IRQ OK\r\nMEILIS MMU FAULT OK\r\nMEILIS MEMORY MAP RO OK\r\n"
                b"task check: unsupported call rejected\r\ntask check: unmapped read rejected\r\n"
                b"task check: RX write rejected\r\ntask check: kernel read rejected\r\n"
                b"MEILIS STAGE07 SUPERVISOR SLICE PASS\r\nMEILIS INIT IMAGE OK\r\n"
                b"MEILIS VIRTUAL BOOT OK\r\nmeilis> ")
    argv = [qemu, "-M", "virt-11.1,secure=off,virtualization=off,gic-version=2", "-cpu", "cortex-a15", "-smp", "1", "-m", "512M", "-display", "none", "-serial", "stdio", "-monitor", "none", "-nic", "none", "-no-reboot", "-semihosting-config", "enable=off", "-d", "guest_errors", "-device", f"loader,file={elf},cpu-num=0"]
    logs = []
    for index in (1, 2):
        try:
            run(f"qemu-cold-{index}", argv, timeout=3)
            raise AssertionError("QEMU unexpectedly exited")
        except subprocess.TimeoutExpired as error:
            serial = error.stdout or b""
            stderr = error.stderr or b""
            (out / f"qemu-cold-{index}.stdout").write_bytes(serial)
            (out / f"qemu-cold-{index}.stderr").write_bytes(stderr)
            if stderr or serial != expected:
                raise AssertionError(f"qemu cold {index} transcript mismatch: {serial!r}; stderr={stderr!r}")
            logs.append(serial)
    if logs[0] != logs[1]:
        raise AssertionError("cold QEMU transcripts differ")
    result = {"result": "PASS", "cold_process_runs": 2, "elf_sha256": digest(elf),
              "source_hashes": {name: digest((HERE / name).resolve()) for name in INPUTS},
              "scope": "Disposable copied ARMv7/QEMU Stage 07 supervisor lifecycle adapter.",
              "limitations": "Not a public ABI, Storage service, filesystem, durable recovery proof, independent review or hardware qualification."}
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    (out / "hashes.json").write_text(json.dumps({str(p.relative_to(out)): digest(p) for p in sorted(out.rglob("*")) if p.is_file()}, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
