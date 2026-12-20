#!/usr/bin/env python3
"""Build and accept the disposable Stage 04 ARMv7 Kernel/Core/Security test slice."""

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
    "test_slice.py", "README.md", "../kernel_service.c", "../../task.c",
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
    shutil.copy2(HERE.parent / "kernel_service.c", source / "stage_kernel_service.c")
    replace_once(source / "task_defs.h", "#define TASK_EXIT_CALL 1\n",
                 "#define TASK_EXIT_CALL 1\n#define TASK_CONTROL_CALL 2\n")
    replace_once(source / "early.h", "bool task_run(struct page_pool *pool, bool check);\n",
                 "bool task_run(struct page_pool *pool, bool check);\n"
                 "bool task_run_service(struct page_pool *pool, uint32_t argument, uint32_t *result);\n"
                 "uint64_t service_svc(uintptr_t request, uint32_t length);\n"
                 "bool service_slice_run(struct page_pool *pool);\n")
    replace_once(source / "task_entry.S", "    cmp r7, #TASK_EXIT_CALL\n    bne bad_call\n    mov r1, r0\n",
                 "    cmp r7, #TASK_EXIT_CALL\n    beq task_exit\n"
                 "    cmp r7, #TASK_CONTROL_CALL\n    bne bad_call\n"
                 "    bl service_svc\n    b task_resume\n"
                 "task_exit:\n    mov r1, r0\n")
    replace_once(source / "task_program.S", "    udf #0\n\n.global user_bad_call",
                 "    udf #0\n\n"
                 ".global user_service\n"
                 "user_service:\n"
                 "    sub sp, sp, #20\n"
                 "    str r0, [sp, #16]\n"
                 "    mov r1, #1\n"
                 "    str r1, [sp]\n"
                 "    mov r1, #2\n"
                 "    str r1, [sp, #4]\n"
                 "    ldr r1, =0x00010001\n"
                 "    str r1, [sp, #8]\n"
                 "    mov r1, #0\n"
                 "    str r1, [sp, #12]\n"
                 "    ldr r2, [sp, #16]\n"
                 "    cmp r2, #1\n"
                 "    moveq r1, #2\n"
                 "    streq r1, [sp]\n"
                 "    cmp r2, #2\n"
                 "    moveq r1, #9\n"
                 "    streq r1, [sp, #4]\n"
                 "    cmp r2, #5\n"
                 "    moveq r1, #1\n"
                 "    streq r1, [sp, #4]\n"
                 "    cmp r2, #5\n"
                 "    moveq r1, #0\n"
                 "    streq r1, [sp, #8]\n"
                 "    cmp r2, #4\n"
                 "    ldreq r0, =TASK_GUARD_VA\n"
                 "    beq service_call\n"
                 "    mov r0, sp\n"
                 "service_call:\n"
                 "    mov r1, #16\n"
                 "    cmp r2, #3\n"
                 "    moveq r1, #12\n"
                 "    mov r7, #TASK_CONTROL_CALL\n"
                 "    svc #0\n"
                 "    ldr r2, [sp, #16]\n"
                 "    cmp r2, #6\n"
                 "    bne service_finish\n"
                 "    cmp r0, #0\n"
                 "    bne service_finish\n"
                 "    ldr r1, [sp, #12]\n"
                 "    ldr r2, =0x534c4943\n"
                 "    cmp r1, r2\n"
                 "    mvnne r0, #0\n"
                 "service_finish:\n"
                 "    mov r7, #TASK_EXIT_CALL\n"
                 "    svc #0\n"
                 "    udf #0\n\n.global user_bad_call")
    replace_once(source / "task.c",
                 "user_code_write[], user_kernel_read[];",
                 "user_code_write[], user_kernel_read[], user_service[];")
    replace_once(source / "task.c", "enum image_result task_run_image(struct page_pool *pool,",
                 "bool task_run_service(struct page_pool *pool, uint32_t argument, uint32_t *result)\n"
                 "{\n"
                 "    const uintptr_t code = (uintptr_t)user_image_start;\n"
                 "    uint64_t raw;\n"
                 "    if (!run_mapped(pool, code, (uintptr_t)user_service - code, argument,\n"
                 "                    20 + argument, &raw) || (uint32_t)raw != TASK_OK)\n"
                 "        return false;\n"
                 "    *result = (uint32_t)(raw >> 32);\n"
                 "    if (argument == 6 && *result != 0x534c4943u)\n"
                 "        return false;\n"
                 "    *result = (uint32_t)raw;\n"
                 "    return true;\n"
                 "}\n\n"
                 "enum image_result task_run_image(struct page_pool *pool,")
    replace_once(source / "kernel.c", "    console_line(\"MEILIS MEMORY MAP RO OK\");\n",
                 "    console_line(\"MEILIS MEMORY MAP RO OK\");\n"
                 "    if (!service_slice_run(&pool))\n"
                 "        fail(\"MEILIS ERROR STAGE04_SERVICE\");\n")
    replace_once(source / "image.py", '"init_image", "block", "diskfs", "ramfb", "keyboard")',
                 '"init_image", "block", "diskfs", "ramfb", "keyboard", "stage_kernel_service")')
    replace_once(source / "image.py", "        if name==\"init_image\":\n",
                 "        if name == \"stage_kernel_service\":\n"
                 "            defines.append(\"-DMEILIS_SERVICE_SLICE\")\n"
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

    def run(label, argv, timeout=120, expect_zero=True):
        argv = [str(item) for item in argv]
        commands.append({"label": label, "argv": argv})
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        completed = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
        (out / f"{label}.stdout").write_bytes(completed.stdout)
        (out / f"{label}.stderr").write_bytes(completed.stderr)
        if expect_zero and completed.returncode:
            raise AssertionError(f"{label}: exit {completed.returncode}: {completed.stderr.decode(errors='replace')}")
        return completed

    run("py-compile", [sys.executable, "-m", "py_compile", source / "image.py", source / "experiments/kernel_service/test_slice.py"])
    build = out / "build"
    build.mkdir()
    run("build", [sys.executable, "-c",
                  "from pathlib import Path; import sys; sys.path.insert(0, sys.argv[1]); import image; image.build(Path(sys.argv[2]))",
                  source, build])
    elf = build / "meilis.elf"
    if not elf.is_file():
        raise AssertionError("copied build did not create meilis.elf")
    inspect = run("elf-inspect", [sys.executable, "-c",
                                   "from pathlib import Path; import sys; sys.path.insert(0, sys.argv[1]); import image; image.inspect(Path(sys.argv[2]))",
                                   source, elf])
    if b"disjoint RX/R/RW" not in inspect.stdout:
        raise AssertionError("ELF inspection did not confirm expected segments")
    qemu = shutil.which("qemu-system-arm")
    if not qemu:
        raise AssertionError("qemu-system-arm is required")
    expected = (b"MEILIS BOOT\r\nMEILIS HANDOFF OK\r\nMEILIS VECTOR OK\r\nMEILIS PAGES OK\r\n"
                b"MEILIS TIMER IRQ OK\r\nMEILIS MMU FAULT OK\r\nMEILIS MEMORY MAP RO OK\r\n"
                b"task check: unsupported call rejected\r\ntask check: unmapped read rejected\r\n"
                b"task check: RX write rejected\r\ntask check: kernel read rejected\r\n"
                b"MEILIS STAGE04 SERVICE SLICE PASS\r\nMEILIS INIT IMAGE OK\r\n"
                b"MEILIS VIRTUAL BOOT OK\r\nmeilis> ")
    argv = [qemu, "-M", "virt-11.1,secure=off,virtualization=off,gic-version=2", "-cpu", "cortex-a15",
            "-smp", "1", "-m", "512M", "-display", "none", "-serial", "stdio", "-monitor", "none",
            "-nic", "none", "-no-reboot", "-semihosting-config", "enable=off", "-d", "guest_errors",
            "-device", f"loader,file={elf},cpu-num=0"]
    logs = []
    for index in (1, 2):
        try:
            result = run(f"qemu-cold-{index}", argv, timeout=3)
            raise AssertionError(f"QEMU unexpectedly exited {result.returncode}")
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
    result = {
        "result": "PASS", "cold_process_runs": 2, "elf_sha256": digest(elf),
        "source_hashes": {name: digest((HERE / name).resolve()) for name in INPUTS},
        "scope": "Disposable copied ARMv7/QEMU Stage 04 directed Kernel/Core/Security adapter.",
        "limitations": "Not a production syscall ABI, process model, Security service, storage service, durable recovery proof, independent review or hardware qualification.",
    }
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    (out / "hashes.json").write_text(json.dumps({str(p.relative_to(out)): digest(p) for p in sorted(out.rglob("*")) if p.is_file()}, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
