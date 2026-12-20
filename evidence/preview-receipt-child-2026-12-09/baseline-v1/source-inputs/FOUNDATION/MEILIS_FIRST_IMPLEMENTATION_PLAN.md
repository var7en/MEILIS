# MEILIS ZERO — first implementation plan proposal

**Status:** proposed first experiment only; not executed and not authorization to create code in Stage 0.1.

## 1. Recommendation: one narrow vertical slice

Recommend the first technical experiment after user approval be **MEL-0 → ARMv7-A kernel-entry probe** on QEMU `vexpress-a9`, assigned 512 MiB. It should connect the riskiest early layers—source contract, temporary seed compiler path, target artifact and boot handoff—without attempting a complete kernel, filesystem, graphics stack or phone port.

This tests the **feasibility of the proposed bootstrap/entry path**, not that the Resource Authority Kernel is the final architecture, not that the compiler is correct, not 512-MiB comfort, and not that any physical phone is supported.

## 2. Scope for the experiment (future)

### Input subset

After the user approves a small MEL-0 and temporary bootstrap policy, compile one freestanding module using only:

- fixed-width integer values and static constants;
- one or two direct function calls and a bounded conditional;
- explicit error/return path;
- no heap, generics, exceptions, async runtime, packages, filesystems or driver framework.

The test binary can call a documented boot-console intrinsic supplied by a minimal architecture shim. That intrinsic is a test-only interface and must not silently become the final language ABI.

### Execution path

1. Read-only re-inventory available host compiler/assembler/linker and QEMU; the old `legacy-first` report found Apple Clang ARMv7 assembly support but no general-purpose linker/objcopy in PATH. Re-check rather than assume that inventory is current.
2. Select a temporary compiler-seed implementation language/toolchain **only after a separate decision**. It is not the final MEILIS Language and is not shipped with MEILIS OS.
3. Generate an ARMv7-A A32 image for Cortex-A9 using a temporary assembler/linker if already available and approved. If no suitable linker is present, stop and request a toolchain decision; do not install one autonomously.
4. Boot the new probe in an isolated future test directory on QEMU `vexpress-a9` / `cortex-a9` with 512 MiB and a serial output path. Do not edit the existing `experiments/legacy-first/` or Linux Boot experiment.
5. Validate only the defined handoff record: magic/version/length, memory range, reserved areas, entry state and profile ID; print a stable serial marker and exit/stop through a documented test harness.
6. Rebuild with identical inputs and compare artifact hashes; test malformed/overlapping memory-map records are rejected.

QEMU must use a supported and documented loader/boot path. If the chosen raw-image test bypasses ROM/UEFI/OEM loader behavior, the log must say so. No semihosting marker is counted as a real phone UART result.

## 3. Completion criteria

- 10 consecutive clean boots on the same recorded QEMU/board/CPU configuration;
- exact stable artifact hash for identical sources, inputs, host tools and flags;
- MEL source reaches target machine code through the documented seed path;
- serial marker and error path both verified;
- malformed/overflow/overlap handoff inputs rejected without arbitrary memory access;
- timing and host environment recorded, with explicit note that QEMU timing is not phone performance;
- no Linux image, Buildroot config, existing QEMU experiment or physical device changed.

If linker/toolchain provenance or boot handoff remains uncertain, the stage fails closed and records the blocker rather than improvising an unreviewed alternate path.

## 4. Why this is the smallest useful vertical slice

The existing ARMv7 test proves a tiny assembly marker executes through QEMU system emulation, but it does not compile MEILIS Language, validate a platform handoff, load a kernel image or exercise a MEILIS-owned boot contract. The proposed slice adds only those missing connections. It postpones VM, scheduler, IPC, drivers, filesystem and UI until their dependencies and invariants are reviewed.

The next experiment after success would separately test exception vectors, timer/IRQ entry and a bounded physical-page allocator. An architecture decision on driver placement requires a later workload/IPC/DMA experiment and cannot be inferred from this marker test.

## 5. Dependencies and tools (not actions now)

Required design approvals:

1. MEL-0 source subset and language ABI boundary.
2. Temporary host seed compiler/toolchain policy.
3. ARMv7-A boot/entry contract and test-only console interface.
4. QEMU image loader and logging procedure.
5. Separate authorization to create a new experiment directory/artifacts.

Potential tools to inventory when authorized: existing Clang, target assembler/linker, ELF inspector, QEMU `qemu-system-arm`, serial log capture and checksum utilities. No downloads, installs or system configuration changes are part of this plan.

## 6. Sources and existing baselines

- [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md): QEMU ARMv7 marker limits and tool inventory.
- [`experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md): Buildroot ARMv7 Linux build, not a MEILIS compiler/kernel.
- [`experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md): Linux/QEMU measurements only.
- [`MEILIS_COMPILER_DESIGN.md`](MEILIS_COMPILER_DESIGN.md), [`MEILIS_BOOT_DESIGN.md`](MEILIS_BOOT_DESIGN.md), [`MEILIS_TECHNOLOGY_DECISIONS.md`](MEILIS_TECHNOLOGY_DECISIONS.md).
