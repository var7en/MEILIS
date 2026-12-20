# MEILIS Kernel — design proposal from first principles

**Status:** architecture study; kernel style and implementation language not selected.

## 1. Kernel responsibilities

MEILIS Kernel is the owner of machine execution and enforced resource boundaries. It is not the entire operating system. Kernel mechanisms should be the minimum that all MEILIS services require:

- early CPU/platform bootstrap, exception entry/return and panic recovery;
- physical memory inventory, page allocation and isolated virtual address spaces;
- process/thread lifecycle, scheduling, synchronization and monotonic timers;
- interrupt routing and safe device-resource capabilities;
- IPC, notification, controlled shared memory and system-call entry;
- object capability lifecycle/revocation and security checks;
- architecture HAL interfaces and narrowly scoped boot/console primitives.

Filesystems, package solving, AI, window management, full network stacks and system policy are outside the kernel candidate. Hardware drivers are classified individually in [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md) and [`MEILIS_ADAPTIVE_SYSTEM.md`](MEILIS_ADAPTIVE_SYSTEM.md).

## 2. Candidate kernel models

| Model | Memory / performance | Isolation / safety | Porting and maintenance | MEILIS assessment |
|---|---|---|---|---|
| Monolithic | Direct calls and shared state can be efficient; optional subsystems and drivers still cost memory and boot time. | Driver bug may compromise whole privileged kernel; fewer process boundaries. | Extensive privileged APIs and driver integration; device enablement can be direct but tightly coupled. | Candidate for performance paths but broad TCB is a concern for a new platform. |
| Microkernel | IPC, thread stacks, scheduling and address-space costs; shared buffers/batching can reduce data copy. | Strong potential separation if capabilities, IRQ/DMA and kernel APIs are correct. | More services, protocols and recovery logic; porting requires disciplined abstractions. | Strong security/failure-containment fit; ARMv7 latency/RAM must be demonstrated. |
| Hybrid/modular | Allows direct internal paths plus service separation; uncontrolled exceptions can increase complexity. | Depends on explicit boundary; “hybrid” alone is not a security guarantee. | Flexible but risks becoming a monolith without objective placement rules. | Candidate only with measurable criteria and a strict exception process. |

### Stage 0 recommendation

Research a **MEILIS Resource Authority Kernel (working name)**: the kernel validates unforgeable rights to memory, CPU time, IPC endpoints, interrupts and device resources. System policy is implemented by replaceable MEILIS services. Device drivers default to service domains when the hardware permits isolation. A fast path may be implemented in the kernel only if it can be specified, tested, benchmarked and threat-modelled better there.

This recommendation is intentionally *not* “choose microkernel because it is safer” or “choose monolithic because it is simpler.” It identifies concrete mechanisms and boundaries, then schedules architecture experiments before an ADR.

## 3. Subsystem catalog

All memory values and performance requirements are provisional and allocated in [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md); Stage 6.4 Linux numbers do not estimate them.

| Subsystem | Purpose / internal design candidate | Interfaces / dependencies | Privilege and RAM/performance | ARMv7-A concerns |
|---|---|---|---|---|
| **Physical Memory Manager** | Validate RAM/reservations; page-frame allocator; reserve early boot and DMA ranges. | Loader memory map, allocator APIs, page metadata; prerequisite to VM. | Kernel; metadata bounded by pages/segments; allocation fast path bounded, reclaim slow path deferred. | 32-bit physical/virtual limits, optional LPAE, firmware carve-outs and DMA windows. |
| **Virtual Memory Manager** | Per-domain page tables, mapping rights, page-fault dispatch, kernel/user separation. | Physical pages, MMU HAL, capability map objects, TLB maintenance. | Kernel; page tables charged to kernel/working set; map/unmap and fault latency tracked. | ARM short-descriptor/LPAE differences, TLB shootdown, cache aliasing, alignment. |
| **Allocator** | Small kernel-object/metadata heaps over page allocator; avoid general heap in interrupt context. | Physical allocator, locks/interrupt rules, allocation flags. | Kernel; fragmentation and high-water marks reported; predictable emergency reserve. | Atomic operations and memory barriers depend on CPU features. |
| **Process Manager** | Address-space/domain lifetime, parent-child authority, exit/reap and boot domains. | VM, scheduler, capability space, image loader. | Kernel mechanism; process metadata/stack budget explicit; creation not used in IRQ path. | AArch32 user/kernel mode transition, ABI alignment and VFP ownership. |
| **Thread Manager** | Kernel thread objects, context, wait states, TLS contract and kernel stacks. | Scheduler, timers, sync primitives, process domain. | Kernel; stack sizes fixed/profiled; context save cost measured. | Banked registers, CP15 state, FIQ/IRQ stacks and optional VFP/NEON save. |
| **Scheduler** | Run queues, priority classes, CPU affinity, wake-up and preemption. | Timer manager, thread states, synchronization and CPU topology. | Kernel; small core; p99 dispatch/wakeup goals are in performance doc. | Start UP; SMP, cache coherency and GIC topology later. |
| **Synchronization** | Locks, atomics, wait queues, barriers, interrupt-safe ownership. | Scheduler, CPU memory-order primitives, interrupt manager. | Kernel; bounded lock hold times, no sleeping lock in IRQ context. | ARM weak memory ordering and `DMB/DSB/ISB` semantics must be correct. |
| **Interrupt Manager** | Vector dispatch, source masking, event delivery and storm containment. | Architecture vectors, controller adapter, capability model, scheduler. | Minimal kernel path, no allocation in hard IRQ; user handlers scheduled outside IRQ. | GIC/legacy controller variants, IRQ/FIQ rules and per-board wiring. |
| **Exception Handler** | SVC/syscall, abort/page fault, undefined instruction and fatal kernel error. | CPU init, VM, process/thread register state, logging. | Kernel; fast syscall path and bounded panic logger; no unwinding across boundary. | A32/Thumb exception return, vector base and fault registers. |
| **IPC** | Capability endpoint calls, asynchronous events, bounded messages, shared-page transfer. | Process/thread, scheduler, VM, object authority. | Kernel mechanism + user policy; fixed queue caps; batching and zero-copy only when safe. | Cross-domain TLB/cache costs may be visible on old ARMv7; benchmark on silicon. |
| **System Calls** | Small versioned architecture-specific entry ABI. | Exception vectors, all kernel objects, user copy/check layer. | Kernel; limit call count, reject invalid pointers/rights; no Linux ABI emulation assumed. | `SVC` entry and register conventions differ per AArch32/AArch64/x86-64. |
| **Driver Boundary** | Create device/resource object and allow a driver service to access limited MMIO/IRQ/DMA. | Hardware discovery, capabilities, IPC, memory and power. | Driver user-space by default; DMA exceptions require IOMMU/bounce-buffer/trust classification. | Old devices may lack SMMU; cache maintenance and IRQ numbers are board-specific. |
| **Timer Manager** | Monotonic time, one-shot deadlines, scheduler tick and watchdog integration. | Architected/SoC timer, IRQ, scheduler, power manager. | Kernel timekeeping + service timers; tickless/event-driven target to reduce wakeups. | Counter availability/frequency/width varies by CPU/board; overflow-safe conversion. |
| **Power Manager** | Coordinate CPU/device power transitions through services and platform adapters. | Timers, interrupt wake sources, driver lifecycle, battery/PMIC service. | Kernel only performs minimal transition hooks; policy stays in Core/Adaptive services. | Clock/PMIC/suspend/resume and battery path are device-specific. |
| **Storage interface** | Permissioned block/flash requests; FS is separate. | Driver framework, DMA/page ownership, event queues, filesystem service. | Kernel enforces mappings/IO caps; bounded queues, batching, writeback policy measured. | eMMC/NAND/SD and boot partitions vary; old storage latency/wear need physical tests. |

## 4. Cross-component protocol and fault model

Use versioned, fixed-width messages and opaque handles across service/process boundaries. Do not expose kernel pointers, compiler-internal object layouts or raw bus addresses. Driver crash must revoke device authority and return dependent services to a declared degraded/recovery state. Kernel panic recovery cannot replace a filesystem transaction or boot-slot rollback mechanism.

## 5. Initial architecture experiment gates

Before an implementation decision:

1. Compare same workload design under in-process, syscall/monolithic-style and IPC/service-domain call paths.
2. Model memory costs from kernel metadata, process stacks, driver queues and graphics buffers.
3. Define security tests for cross-domain memory, stale capabilities, IRQ delivery, service crash and DMA.
4. Decide if the extra process boundary fits 512 MiB and touch-latency target on Cortex-A9/A7-class hardware.
5. Document exceptions, evidence, TCB growth and fallback in an ADR.

## 6. References

- [ARM Architecture Reference Manual: ARMv7-A/R](https://developer.arm.com/documentation/ddi0406/latest/)
- [seL4 manual, capabilities and platform verification](https://docs.sel4.systems/projects/sel4/)
- [Redox system design and drivers](https://doc.redox-os.org/book/system-design.html)
- [MINIX 3 documentation index](https://www.minix3.org/doc/) (the public developer guide link checked for this review was absent; historical source only)
- [Linux ARM boot protocol](https://docs.kernel.org/arch/arm/booting.html), [Linux driver model](https://docs.kernel.org/driver-api/driver-model/overview.html) as reference contracts, not kernel design dependencies.
