# MEILIS Kernel — architecture proposal

**Status:** Stage 6.6 design, no implementation.  
**Recommended model:** capability-oriented microkernel core with a measured hybrid fast-path policy; see [`MEILIS_KERNEL_VISION.md`](MEILIS_KERNEL_VISION.md).

## 1. Design principles

- **Mechanism in kernel, policy in services.** The kernel enforces address-space, scheduling, IRQ and capability boundaries; Core services decide service policy.
- **Small privileged trusted computing base (TCB).** No filesystem, package manager, network stack, graphics shell, AI or general hardware database inside the kernel.
- **Capabilities are authority.** Processes receive object handles with explicit rights; no ambient “all devices” or unrestricted physical-memory access.
- **Faults fail closed.** Invalid handles, memory ranges, device messages, firmware tables and protocol versions are rejected without kernel panic where recovery is possible.
- **Portable contracts, separate ports.** ARMv7-A, AArch64 and x86-64 use distinct entry, exception, paging and boot adapters but a common mechanism model.
- **Rust is an aid, not a proof.** Kernel crates use `no_std`; small audited `unsafe` boundaries are expected for CPU instructions, page tables, atomics, DMA and linker/boot interfaces.

## 2. Proposed kernel boundary

```mermaid
flowchart LR
  subgraph U[Unprivileged MEILIS services]
    BM[Bootstrap + service manager]
    DM[Device manager / hardware inventory]
    DR[Driver services]
    FS[Storage and filesystem services]
    NET[Network / power services]
    CORE[MEILIS Core + policy broker]
    UX[Experience / runtime / apps]
  end
  subgraph K[Privileged MEILIS Kernel]
    CAP[Capability and object model]
    PROC[Process / thread / scheduler]
    VM[Virtual memory + physical page primitives]
    IPC[IPC, notifications, shared memory]
    IRQ[Exception / IRQ / timer routing]
    HAL[Arch HAL + minimal boot console]
  end
  BM <--> CAP
  DM <--> IPC
  DR <--> IPC
  FS <--> IPC
  NET <--> IPC
  CORE <--> CAP
  UX <--> IPC
  HAL --> IRQ
  IRQ --> PROC
  PROC <--> VM
  IPC --> CAP
```

Initial privileged kernel surface:

1. CPU bootstrap, per-architecture exception vectors and return paths.
2. Physical-page inventory and allocator primitives; virtual address spaces and page mapping.
3. Thread/process objects, wait/wakeup, preemption and a simple priority/fairness policy.
4. Timer queues and interrupt routing, including safe notification to authorized driver endpoints.
5. IPC endpoints, notifications, bounded message transfer, capability derivation/revocation and shared-memory mappings.
6. Minimal console/debug output and panic/recovery path needed for bring-up.

Not in the initial kernel: general device enumeration policy, filesystems, USB/Wi-Fi stacks, TCP/IP, window manager, package updates, `.meilis` parsing, Mind inference or Connect pairing.

## 2.1 MEILIS component contracts above the kernel

| Component | Placement and kernel boundary |
|---|---|
| **MEILIS Core** | User-space service lifecycle, session state and policy coordination. Uses process, IPC, timer and capability mechanisms; no direct kernel-memory access. |
| **MEILIS Security** | User-visible permissions, consent, audit and trust-policy service. The kernel enforces object capabilities and isolation; the service cannot weaken kernel checks or grant itself authority. |
| **MEILIS Adaptive Core** | Read-only hardware inventory, profile matching and compatibility report service. Driver activation uses a separate verified loader and narrowly delegated capability. |
| **MEILIS Runtime** | Stable high-level MEILIS System Interface and language/runtime glue. Must not expose Linux or a kernel-specific Rust ABI to Experience/apps. |
| **MEILIS Package** | User-space manifest/signature/dependency verification and staged update service. Kernel exposes only the narrow, policy-controlled process/image and storage capabilities needed for activation. It does not parse package repositories or update policy. |
| **MEILIS Experience** | Unprivileged UI/compositor and magnetic canvas. It receives input/display services through authorized APIs; no direct MMIO/IRQ capability. |
| **MEILIS Mind** | Optional, isolated advisory service. It can produce an intent for the Core/Security flow; it cannot load kernel code or grant permissions. |
| **MEILIS Connect** | Optional network-facing service with per-feature consent and revocable network/device handles. Not required for local boot. |

These are component responsibilities and boundaries, not claims that the named services already exist in MEILIS Kernel.

## 3. Subsystem responsibility and interface inventory

The RAM column is a design limit proposal, not a present measurement. Detailed class budgets live in [`MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md`](MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md).

| Subsystem | Purpose / interface | Dependencies | Privilege | RAM/performance design | ARMv7-A considerations |
|---|---|---|---|---|---|
| **Memory Manager** | Own physical pages, address spaces, mappings, protection and page-fault handling; internal kernel APIs + capability-gated map calls. | Boot memory map, MMU, allocator, synchronization. | Kernel mechanism; user processes only receive authorized mappings. | Bounded metadata; page tables and page allocator measured separately. No demand paging requirement for first boot. | 32-bit VA constrains layout; MMU is part of A-profile but exact features/page sizes must be probed; LPAE optional. |
| **Process Scheduler** | Choose runnable thread, priorities, timeslice/fairness, yield and blocking; `schedule`, wake and timer interfaces. | Timer, interrupt control, thread state, synchronization. | Kernel. | Short critical sections, bounded latency; no complex scheduler policy before measurements. | Start UP, then Cortex-A SMP; avoid assuming all A7/A9/A15 boards expose same core count. |
| **Thread Manager** | Create/destroy thread objects, kernel/user stacks, register context, lifecycle and exit/reap. | Memory Manager, scheduler, syscall path. | Kernel validates; service manager has process capabilities. | Per-thread stack is a first-class RAM budget; avoid oversized default stacks. | AArch32 context includes banked mode/status and VFP state policy; do not save NEON state on every switch unless enabled/owned. |
| **Interrupt Manager** | Mask/ack, route IRQ to authorized endpoint, defer long work and handle spurious interrupts. | GIC/interrupt-controller driver, capabilities, scheduler. | Minimal controller core in kernel; device IRQ authority is explicitly granted. | IRQ top half must be bounded and allocation-free; count wakeups and storm recovery. | GIC versions and legacy interrupt controllers vary; use platform driver, not fixed IRQ numbers in generic kernel. |
| **Exception Handler** | Handle synchronous faults, page faults, SVC/syscall and fatal kernel exceptions. | Arch vectors, process/thread state, VM, diagnostics. | Kernel. | Fast path for syscall/fault; bounded panic path. | AArch32 exception modes/vector placement and CPU revision matter; Cortex-A7/A9/A15 are not a single board profile. |
| **IPC** | Capability-protected synchronous messages, notifications, reply tokens and shared memory. | Scheduler, VM, capabilities. | Kernel transport mechanism; endpoint policy stays in services. | Fixed maximum inline payload; large data via explicitly mapped shared pages; batch events. | Minimize privilege switches and page-table churn; benchmark on physical A9-class CPU. |
| **System Calls** | Stable low-level syscall ABI for process/memory/IPC/time/capability operations. | Exception handler, all core object managers. | Kernel boundary. | Keep calls few and versioned; trace cost without enabling heavy logging in production. | `svc`/exception entry and register ABI differ by ISA; no Linux syscall ABI promise. |
| **Driver Framework** | Device objects, resource grants, IRQ/DMA ownership, driver lifecycle and failure reporting. | Discovery service, capability model, IPC, memory. | Mostly user-space; narrow kernel hooks. | Each driver service has a budget and restart limit; see driver document. | DMA/cache coherence and lack of IOMMU on some phones are major isolation constraints. |
| **Hardware Discovery** | Parse firmware handoff and enumerate known buses/devices; publish immutable inventory with provenance. | Boot handoff parser, DTB/ACPI, bus drivers. | Trusted parser kernel at boot or isolated discovery service; no arbitrary probing. | Small bounded structures; store profile digest/status, not duplicate firmware blobs. | FDT is common on ARM bring-up; ACPI may appear on UEFI ARM64/x86. |
| **Power Manager** | Coordinate device power states, suspend/resume and wake sources via per-device service contracts. | Timers, interrupt routing, driver services, policy daemon. | Policy in service; CPU/system transition hooks in arch/platform layer. | Event-driven; avoid polling; battery/power accounting measured on real hardware only. | Suspend state, PMIC, clocks and wake IRQs are highly board-specific. |
| **Storage Interface** | Block/flash device contract and request queue; filesystem implementation is a user service. | Driver framework, DMA/page mappings, IPC, timer. | Block driver service; kernel only enforces resource boundaries. | Batching, bounded queue memory and recovery from timeout; no filesystem in kernel v0. | eMMC, NAND, SD and vendor flash interfaces differ; boot storage may be inaccessible from unlocked userland. |
| **Timer Manager** | Monotonic time, one-shot/periodic deadlines, watchdog hooks and scheduler wakeups. | Architected/SoC timer, IRQ manager, scheduler. | Kernel interface; hardware driver may be isolated if safe. | Prefer one-shot tickless timers; minimize wakeups/clock reads. | Generic timer is not universal across all ARMv7 boards; timer frequency and counter width need discovery. |
| **Synchronization Primitives** | Locks, wait queues, atomics, barriers, interrupt-safe critical sections and priority inheritance where justified. | CPU memory model, scheduler, interrupt state. | Kernel internal; safe wrappers required. | Lock order documented; measure contention and worst-case hold time. | ARM weak memory ordering requires correct barriers/cache maintenance; do not infer x86 behavior. |

## 4. Execution model and IPC choices

Propose three basic IPC forms, all capability-checked:

- **Call/reply:** short bounded control request with a reply capability and timeout/cancellation policy.
- **Notification/event:** coalescing event bitset or small queue for IRQ, service health and state changes; prevent unbounded event accumulation.
- **Shared-memory channel:** explicit page grants for framebuffers, storage/network buffers and larger messages; mapping lifetime, cache attributes, ownership and revocation are specified.

Avoid one syscall/IPC transaction per pixel, packet fragment or storage sector. Drivers batch work and transfer buffer ownership by capability. User-facing protocols are separately versioned; a Rust `trait`, `repr(Rust)` type or compiler layout is never the cross-process ABI.

## 5. Port and bootstrap strategy

- **ARMv7-A first:** start uniprocessor on QEMU `vexpress-a9` because the existing experiment gives a known ARMv7-A/Cortex-A9 virtual board and serial path. This tests instruction/exception/boot logic only; it is not a phone model or graphics test.
- **Board port next:** define one explicitly supported board profile only after boot-chain and recovery evidence. Keep SoC/platform data outside generic scheduler/VM logic.
- **ARM64:** add an AArch64 port with separate exception-level, translation-table and boot entry code; do not assume the AArch32 handoff.
- **x86-64:** add a UEFI/PC profile once architecture-neutral objects, IPC and tests stabilize; separate APIC/IOAPIC/HPET or other timer/interrupt adapters.
- Multi-core bring-up is sequenced after UP correctness, locking model and race tests. Do not equate `-smp 1` success with SMP readiness.

## 6. Architecture-neutral MEILIS system ABI

Propose a narrow **MEILIS System Interface (MSI)** with opaque handles and versioned request schemas for: process/session lifecycle, memory objects, IPC, monotonic time, event delivery, storage, display, input, power and permissioned device access. Native MEILIS Kernel implements the mechanism; a Linux adapter may map compatible service APIs to Linux facilities. The contract is source/API portability, not a promise of one binary across ARMv7, ARM64, x86-64 or Linux.

High-level Experience preserves the magnetic canvas and `.meilis` workspace format independently of kernel syscalls. Mind is optional and must send intents through the same user-confirmed policy boundary.

## 7. Sources

- [seL4 manual and API](https://docs.sel4.systems/projects/sel4/manual.html), [verified configuration scope](https://docs.sel4.systems/projects/sel4/verified-configurations.html)
- [Redox OS kernel](https://doc.redox-os.org/book/kernel.html), [IPC and service design](https://doc.redox-os.org/book/communication.html)
- [Linux scheduler reference](https://docs.kernel.org/scheduler/sched-design-CFS.html), [locking concepts](https://docs.kernel.org/locking/locktypes.html)
- [Rust Embedded — `no_std`](https://docs.rust-embedded.org/book/intro/no-std.html), [Rust target support](https://doc.rust-lang.org/rustc/platform-support.html)
- [`FOUNDATION_RESEARCH.md` §3 and §5](../../FOUNDATION_RESEARCH.md)
