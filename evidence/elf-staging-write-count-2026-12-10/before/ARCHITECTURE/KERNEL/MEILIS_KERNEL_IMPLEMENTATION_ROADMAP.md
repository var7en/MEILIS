# MEILIS Kernel — implementation roadmap (not authorization to start)

**Stage 6.6 output:** dependency-aware plan only. Every stage below is future work; no Rust kernel project, code, tests or toolchain setup is created here.

## 1. Dependency graph

```mermaid
flowchart TD
  A[1. Architecture, ABI, threat model, hardware profile] --> B[2. Reproducible build/test harness]
  B --> C[3. Bootable ARMv7 serial prototype]
  C --> D[4. CPU init, vectors and exception handling]
  D --> E[5. Interrupt controller + timer]
  E --> F[6. Physical memory map and page allocator]
  F --> G[7. Virtual memory and isolated address spaces]
  G --> H[8. Kernel allocator and object/capability model]
  H --> I[9. Threads + preemptive scheduler]
  I --> J[10. IPC, notifications and shared memory]
  J --> K[11. Versioned syscalls + bootstrap/service supervisor]
  K --> L[12. Driver framework + safe console/storage]
  L --> M[13. Hardware discovery + signed profiles]
  L --> N[14. Display/input software fallback]
  E --> O[15. Power/timer/suspend model]
  M --> P[16. Adaptive configuration]
  H --> Q[17. Security hardening/assurance gates]
  N --> R[18. ARM64 port]
  K --> S[19. x86-64 UEFI port]
  P --> T[20. Physical Legacy device bring-up, separately approved]
  Q --> T
```

Do not implement scheduler/IPC before correct exceptions, timers, memory ownership and testable boot. Do not start a phone flash experiment just because a QEMU milestone passes.

## 2. Stages, tools and acceptance

| # / stage | Goal and prerequisites/tools | Expected result and tests / completion criteria | Main risk |
|---|---|---|---|
| **1. Kernel Architecture** | This Stage 6.6 research; ARM/Rust/OS architecture references; user review of interfaces and risk decisions. | Approve ADRs for kernel model, boot ABI, memory envelope, capability model, hardware profile and test matrix. No code. | Prematurely freezing details from untested hypotheses. |
| **2. Build/test harness** | After architecture sign-off: pinned Rust/LLVM/linker/objcopy and QEMU setup after separate dependency approval; scripted deterministic build, ELF/map inspection and logs. | Reproducible cross-target build with recorded inputs/hashes; CI smoke and failure code. | Missing or changing bare-metal target/toolchain; provenance drift. |
| **3. Bootable ARMv7 prototype** | QEMU `vexpress-a9` is a virtual board; boot/serial profile and minimal linker/entry code. Prior ARMv7 marker is not a kernel. | Own kernel enters, validates handoff and prints serial marker; repeatable reset/exit; no Linux/Buildroot modifications. | Board boot ABI confused with real phone boot chain. |
| **4. CPU Initialization** | ARMv7-A architecture manual; QEMU; CPU ID/feature tests; per-core boot contract. | Validate CPU mode, vectors, caches/MMU/interrupt state and optional VFP gating; unsupported CPU refuses cleanly. | Undefined behavior from incorrect mode/cache/barrier setup. |
| **5. Exception Handling** | Vector table and exception-state design; test harness for SVC, abort, undefined instruction and fatal panic. | Recoverable user faults are isolated; kernel faults produce bounded diagnostic/panic path; register state validated. | Silent corruption, recursive faults, privilege escalation. |
| **6. Interrupt Manager** | Known QEMU board interrupt controller docs and safe IRQ model; interrupts masked during boot. | Timer/UART IRQ route, spurious and storm handling; unauthorized IRQ cannot wake/modify unrelated domain. | Board-specific IRQ assumptions or unbounded top half. |
| **7. Physical Memory Manager** | Validated boot memory map, reservation parser, page size and allocator design. | Range-overflow/overlap tests; allocations never include reserved memory; 512-MiB simulation and exhaustion tests. | Incorrect RAM map destroys kernel/init data. |
| **8. Virtual Memory Manager** | MMU/page table rules, per-process isolation, TLB and cache operations. | Map/unmap/protection/fault tests; no user mapping of kernel/other process; randomized fuzz of mapping requests. | ARMv7 page table/TLB mistakes and cache aliasing. |
| **9. Kernel Allocator + object model** | Physical/virtual allocator stable; object/capability lifetime design. | Allocation failure is recoverable; no use-after-free/double-revoke under stress; memory budgets instrumented. | Fragmentation, allocation in interrupt context, handle reuse. |
| **10. Thread Manager + Scheduler** | Timer IRQ, stacks, context save/restore, synchronization order. | Preemption/wakeup/yield, priority inversion, starvation and timer accuracy tests; UP first, SMP later. | Race conditions, poor interactive latency on slow A7. |
| **11. IPC** | Address spaces, scheduler, capabilities, message format. | Call/reply, notifications, timeout/cancel and shared-memory ownership tests; fuzz invalid handles/messages; latency measured. | Deadlock, confused deputy, too much copy/switch cost. |
| **12. System Call Interface** | Syscall register ABI per ISA; threat model and versioning. | Invalid pointers/rights return errors; documented stable calls; compatibility tests across user runtime builds. | ABI freezes implementation prematurely or leaks kernel internals. |
| **13. Driver Framework** | IPC/capability/resource model; one safe UART/timer driver and QEMU virtual block/console candidates. | Driver process crash/restart, IRQ revocation, DMA policy and dependency-order tests. | IOMMU absence, hardware side effects, driver service memory growth. |
| **14. Timer / Power Management** | Timer architecture, event model, board clock/PMIC documentation; no power claims from QEMU. | Monotonic clock/wakeup accuracy, idle wakeup count; suspend/resume only on a named supported board. | Broken wake source, battery drain, state loss. |
| **15. Storage** | Driver framework and memory ownership; virtual storage first. | Read/write, corruption, power-fail injection, recovery and `.meilis` data preservation. | Flash wear, undocumented eMMC/boot partitions, data loss. |
| **16. Hardware Discovery** | FDT/ACPI validators, bus enumeration contracts and signed profile format. | Fuzzed malformed tables, deterministic inventory, provenance and unknown-device safe behavior. | Trusting malformed tables or matching by weak ID only. |
| **17. Display and Input** | Verified display/input profile; software fallback; separate graphics memory envelope. | Canvas input-to-frame latency, touch/keyboard path, memory-pressure degradation, console fallback. | No display controller driver, old GPU buffer/DMA behavior. |
| **18. Adaptive Configuration** | Qualified profile database, measurement pipeline and deterministic policy. | Correct profile match, resource configuration, degraded mode and clear compatibility report; no AI dependency. | Incorrect automatic choice hides device incompatibility. |
| **19. Security Isolation** | Kernel mechanisms stable; capability, driver, app and update threat models. | Negative permission tests, fuzzing, fault injection, external review; proof scope written precisely. | Mistaking Rust or process separation for complete security. |
| **20. ARM64 Port** | ARMv8-A/AArch64 manual, QEMU `virt`, AArch64 toolchain/firmware interface. | Independent AArch64 boot/exception/VM tests and same ABI-level service tests. | Reusing AArch32 code where execution semantics differ. |
| **21. x86-64 Port** | UEFI/ACPI/PCI/APIC profile and x86_64 target. | UEFI entry, memory map, interrupt/timer/storage/display and system ABI conformance. | Scope expansion and platform firmware matrix. |
| **22. Physical Legacy bring-up** | Exact user-approved test-only phone, verified restore route, known battery/storage condition, image signing/recovery plan. | Serial/recovery boot first; then one feature at a time; no personal data; explicit works/partial/broken matrix. | Locked bootloader, irreversible brick, proprietary firmware and unsafe battery. |

The user’s suggested order is reorganized to place exception/interrupt/timer prerequisites before robust memory/scheduler/IPC work; hardware discovery can begin as a constrained boot-table parser but full adaptive policy waits until driver identity and tests exist. Phase numbers in this table describe dependency order and need not equal external Stage numbering.

## 3. Knowledge areas and evidence needed

- ARMv7-A exception/MMU/IRQ/cache/DMA and ARM64/x86-64 differences;
- Rust `no_std`, target triples, linker scripts, atomics, `unsafe` contracts and panic handling;
- scheduler, VM, capability systems, IPC, boot protocols, memory-map parsing;
- board support, electrical/firmware documentation, device-tree/ACPI, drivers and recovery;
- model-based testing, fuzzing, emulation, on-device timing/power measurement and security review.

Prior to step 3, the historical environment report found Apple Clang capable of assembling a tiny freestanding ARMv7 test, but no general-purpose linker/objcopy toolchain in its PATH. Stage 5.9’s Buildroot Linux cross-toolchain does not automatically provide a Rust bare-metal kernel toolchain. Re-inventory only when authorized; install nothing in Stage 6.6.

## 4. Stop gates

- No implementation until the user reviews and approves the kernel model, minimum feature set, licensing/reuse policy and first target profile.
- No new dependency/toolchain install until explicitly approved and provenance/disk requirements documented.
- No physical unlock/flash/bootloader modification until the exact device and stock restoration process are separately approved.
- No “supported phone” claim until repeated feature tests, recovery, memory pressure, power/suspend and security limitations are recorded for that exact SKU.

## 5. References

- [ARM Architecture Reference Manual (A/R profile)](https://developer.arm.com/documentation/ddi0406/latest/)
- [ARM Cortex-A9 Technical Reference Manual](https://developer.arm.com/documentation/ddi0388/latest/)
- [Rust Embedded — no_std](https://docs.rust-embedded.org/book/intro/no-std.html)
- [Rust target tier policy](https://doc.rust-lang.org/rustc/target-tier-policy.html)
- [QEMU Arm system emulator](https://www.qemu.org/docs/master/system/target-arm.html)
- [QEMU x86 system emulator](https://www.qemu.org/docs/master/system/target-i386.html)
- Project experiment boundaries: [`experiments/legacy-first/README.md`](../../experiments/legacy-first/README.md), [`experiments/linux-boot/README.md`](../../experiments/linux-boot/README.md).
