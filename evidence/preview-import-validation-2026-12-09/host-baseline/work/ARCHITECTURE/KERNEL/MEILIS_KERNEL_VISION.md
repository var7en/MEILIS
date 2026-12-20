# MEILIS Kernel — vision and strategic direction

**Stage:** 6.6 — research and design  
**Date:** 2026-12-01  
**Status:** architecture recommendation for review; no kernel implementation or final subsystem ADRs.

## 1. Strategic objective

MEILIS OS is to have its own Rust-based operating-system kernel, hereafter **MEILIS Kernel**. Linux is no longer a mandatory foundation for the future product. Linux remains valuable as:

- a build and comparison environment;
- a research and hardware-inventory reference;
- a fallback route for running selected MEILIS user-space components;
- a source of tested ideas and comparative performance measurements.

The primary design constraint is **LEGACY FIRST**: a credible path from ARMv7-A devices of roughly the 2012 generation and 512 MiB RAM, through 768 MiB / 1 GiB ARMv7 classes, to ARM64 and x86-64. Modern platforms must not determine the minimum. “Boots” is not equivalent to “comfortable”: the target includes interactive responsiveness, safe memory pressure behavior and honest per-device compatibility reports. None of those qualities has yet been demonstrated on a MEILIS kernel or physical phone.

This Stage 6.6 recommendation is deliberately more specific than earlier Foundation/Lite notes. Those older documents described Linux + Buildroot as a practical experimental baseline and left kernel choice open. **That was a research/bring-up recommendation, not an adopted long-term constraint; the user's new strategic direction supersedes it.** The previous files remain unchanged as historical evidence.

## 2. Recommended kernel family

Recommend a **capability-oriented, microkernel-first modular hybrid**:

1. Keep the privileged kernel small and mechanism-focused: CPU/exception setup, address spaces and mappings, threads/scheduling, interrupt/timer routing, capability enforcement, IPC, memory allocation primitives, and a narrow boot/device interface.
2. Put policy-heavy and failure-prone components—most device drivers, filesystems, networking, package services, display composition and MEILIS services—in isolated user-space processes by default.
3. Allow a small number of in-kernel fast paths only when repeatable measurements on representative hardware show that IPC/context-switch cost materially harms interaction or power, and a security review finds no safer alternative.
4. Treat “hybrid” as an explicit performance exception mechanism, not permission to move arbitrary OS policy into the kernel.

This is not a claim that a microkernel is automatically faster, smaller or safer. ARMv7 context switches, address-space/TLB changes, memory copies, DMA and driver round-trips must be measured. Shared-memory queues, batching, bounded synchronous calls and careful interrupt deferral are part of the design from the start. Security depends on correct capabilities, memory management, boot trust, unsafe Rust and driver boundaries—not on the architecture label.

## 3. Architecture comparison

Qualitative analysis; no MEILIS kernel exists to benchmark. RAM/boot/performance rankings are hypotheses, not measurements.

| Criterion | Microkernel | Monolithic kernel | Hybrid / MEILIS recommendation |
|---|---|---|---|
| Performance | More IPC, privilege transitions and possible TLB/cache disruption; fast paths/shared memory can reduce cost. | Direct calls and shared kernel state can be efficient; long privileged paths and contention remain possible. | Kernel fast mechanisms + batched IPC; move a path into kernel only after target-device evidence. |
| RAM | Small kernel image is possible, but separate driver/server stacks, heaps and duplicated buffers consume RAM. | Shared address space and fewer service processes can lower overhead; broad kernel features/drivers also consume memory. | Budget both kernel and user drivers; group related low-risk functions where isolation remains adequate; avoid duplicate buffers. |
| Boot speed | Small kernel can reach a basic service state early; many services may extend full boot. | Fewer early process handoffs can simplify boot; large initialization and probe paths can delay readiness. | Stage boot: kernel/recovery console first, then boot-critical services, then optional hardware and UI. |
| Security | Small privileged TCB and restartable services are advantages if capability and IPC policy are sound. | Drivers/services share the privileged kernel fault domain; mature hardening can reduce but not remove that exposure. | Small capability kernel; user-space drivers by default; DMA/IOMMU limitations explicitly gate isolation claims. |
| Energy | IPC and wakeups can cost power; service isolation may allow selective suspend. | Fewer crossings can reduce overhead; a large kernel can perform costly probing or keep devices active. | Event-driven, batched services; power policy and wakeup cost measured on real hardware. |
| Development | Requires careful kernel/user protocols, bootstrapping and service orchestration. | Conventional call paths can ease early integration but broaden privileged code and coupling. | Higher initial interface work; phased growth, explicit ABIs and isolated device bring-up. |
| ARMv7 | MMU-capable Cortex-A7/A9/A15 can support process isolation; 32-bit address-space and board variation are constraints. | Broad Linux reference experience exists, but not inherited by a new kernel. | ARMv7-A is the first native port; define A32/Thumb, VFP/NEON and LPAE feature profiles rather than assume uniform hardware. |
| ARM64 | Clean privilege levels and larger VA help; device firmware and platform drivers remain substantial. | Linux has extensive ARM64 support, but MEILIS must implement its own path. | Reuse architecture-neutral contracts; separate AArch64 entry, paging, exceptions and platform adapters. |
| x86-64 | Well-understood privilege separation; legacy BIOS/UEFI and interrupt-controller variants add boot/platform work. | Large ecosystem; not inherited by a new kernel. | Bring up first under a virtual UEFI/PC profile after ARMv7 architecture settles; keep x86 ABI separate. |
| Scale | Service boundaries can be composed for systems from small devices to multiprocessors. | Scales well in production systems, but global interfaces and driver coupling can complicate change. | One conceptual kernel, architecture ports and signed board profiles; optional services scale by capability/workload. |
| Drivers | User-space placement can limit faults; IPC, DMA and restart/recovery design are demanding. | Broad direct hardware access and mature subsystem model; driver faults are kernel faults. | User-space by default; minimal trusted architecture/boot code in kernel; measured, reviewed exceptions only. |
| Portability | Small kernel mechanisms can be reused; user services still need portable contracts. | Device support is often tied to OS-specific kernel APIs and in-kernel drivers. | Stable MEILIS user/system ABI above architecture-specific HAL/BSP and per-device profiles. |

## 4. Engineering references—not templates

- **seL4:** a capability-based microkernel with manual, tutorials, supported-platform and verified-configuration material. Its proof claims are tied to listed configurations and properties; the current verified-configurations page explicitly says proofs do not cover kernel startup or device address translation/IOMMU. It demonstrates that verification is possible when scope is narrow and exact, not that MEILIS inherits those proofs or phone support.
- **Redox OS:** a Rust, microkernel-based OS with user-space drivers and scheme/resource IPC. Its own book labels itself work-in-progress; its memory chapter currently says TODO, its boot overview notes a stale diagram, and its driver page describes the design but not MEILIS-scale hardware coverage. It is the closest Rust OS design study, not a ready-made MEILIS kernel.
- **MINIX 3:** a useful historical reference for a small microkernel, user-space servers/drivers and recovery/reincarnation ideas. The official document index points to a 2006 OS-design book and a wiki; the developer-guide URL checked for this study returned “page does not exist.” Treat current support/performance details as unverified, not as a current implementation benchmark.
- **Linux:** the comparison baseline for mature process/VM/driver/power/display/network mechanisms, broad device-tree examples and real-world failure modes. Its built-in device model and kernel drivers are not MEILIS’s required architecture.

No code, API, source tree, subsystem layout or license from these projects is adopted by this recommendation. Any future code reuse needs an independent license, provenance, security and technical review.

## 5. Product and compatibility boundaries

```mermaid
flowchart TB
  F[Boot ROM / firmware / existing bootloader]
  B[MEILIS boot stage + verified platform handoff]
  K[MEILIS Kernel: mechanisms, capabilities, VM, scheduler, IPC, IRQ/timers]
  D[User-space drivers and device services]
  C[MEILIS Core: service lifecycle + permission broker]
  SEC[MEILIS Security: policy, consent and audit]
  ADAPT[Adaptive Core: inventory and profile status]
  PKG[MEILIS Package: verify, stage and update]
  R[MEILIS Runtime / stable system ABI]
  E[MEILIS Experience: magnetic canvas]
  A[MEILIS Apps + .meilis workspace data]
  M[Optional MEILIS Mind]
  N[Optional MEILIS Connect]
  L[Linux host adapter / fallback runtime]
  F --> B --> K
  K <--> D
  K <--> C
  C <--> R
  C <--> SEC
  C <--> ADAPT
  C <--> PKG
  R --> E
  R --> A
  PKG --> A
  C -. opt-in, policy-mediated .-> M
  C -. opt-in, permission-scoped .-> N
  L -. same high-level contract where feasible .-> R
```

High-level components must depend on versioned MEILIS contracts, not kernel structs, Linux syscalls, device-tree node layout or a Rust compiler’s internal ABI. **MEILIS Core** coordinates service lifecycle; **MEILIS Security** owns user consent/policy/audit interfaces while the kernel enforces capabilities; **Adaptive Core** publishes read-only inventory and profile status; **MEILIS Package** verifies and stages signed artifacts through a narrow update capability; **Runtime** exposes stable service contracts; **Experience** owns the magnetic canvas; **Connect** is network-facing and optional; **Mind** is advisory and optional. None receives arbitrary kernel privilege by name alone. Linux can host selected portable services through a compatibility adapter, but full Linux binary compatibility is not a goal and must not be promised. `.meilis` remains a user workspace/document format; Mind is never required for kernel boot, hardware discovery or base system operation.

## 6. LEGACY FIRST guardrails

- First architectural acceptance profile: ARMv7-A, one Cortex-A7/A9/A15-class CPU, 512 MiB installed RAM; additionally test 768 MiB and 1 GiB. CPU names are not interchangeable feature guarantees.
- Physical 512-MiB RAM usability, driver availability, display/touch, storage and battery behavior require exact-device testing. QEMU VExpress and the prior 62-byte ARMv7 smoke test do not emulate a 2012 phone.
- Software rendering and console recovery remain requirements. GPU acceleration, Wi-Fi, camera, cellular, suspend and proprietary firmware are separate optional capabilities.
- Android-style user experience or Android app compatibility does not follow from ARMv7 or Android hardware.
- No device purchase, unlock, flash or boot-chain modification is authorized by this architecture study.

## 7. Source and project evidence

- [seL4 documentation](https://docs.sel4.systems/projects/sel4/), [manual](https://docs.sel4.systems/projects/sel4/manual.html), [verified configurations](https://docs.sel4.systems/projects/sel4/verified-configurations.html)
- [Redox OS book](https://doc.redox-os.org/book/), [drivers](https://doc.redox-os.org/book/drivers.html), [boot process](https://doc.redox-os.org/book/boot-process.html), [security](https://doc.redox-os.org/book/security.html)
- [MINIX 3 documentation index](https://www.minix3.org/doc/)
- [Linux Rust support overview](https://docs.kernel.org/rust/general-information.html)
- [Rust Embedded — no_std](https://docs.rust-embedded.org/book/intro/no-std.html), [Rust target support](https://doc.rust-lang.org/rustc/platform-support.html)
- Project baseline: [`FOUNDATION_RESEARCH.md`](../../FOUNDATION_RESEARCH.md), [`MEILIS_LITE_ARCHITECTURE.md`](../MEILIS_LITE_ARCHITECTURE.md), [`STAGE_5_9_FIRST_BUILD.md`](../../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md).
