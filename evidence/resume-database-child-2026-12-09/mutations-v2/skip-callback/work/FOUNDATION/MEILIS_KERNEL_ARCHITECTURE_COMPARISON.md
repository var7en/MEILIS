# MEILIS — kernel architecture comparison

**Stage:** 0.5 research supporting a future kernel ADR  
**Date:** 2026-12-01  
**Status:** comparison only. No architecture family, driver placement, IPC design or implementation language is approved.

## 1. Constraints the comparison must serve

- Independent MEILIS-owned product architecture and mechanisms; no Linux/Android/foreign kernel as product foundation.
- **LEGACY FIRST:** old ARMv7-A devices, with 512/768 MiB/1 GiB test classes and a real 512-MiB Lite target still to qualify.
- Useful local smartphone workload: boot to Experience, responsive magnetic canvas/touch or alternate input, local storage, settings and a native app; not merely kernel entry.
- Public hardware standards and architecture specifications are allowed; hardware limitations, boot ROMs and vendor firmware cannot be wished away.
- No kernel implementation language is selected. Rust/C/C++/other languages are comparators only.
- QEMU/Linux measurements do not settle MEILIS kernel memory, process overhead, latency, driver compatibility or phone performance.

**Decision question:** which organization of privileged mechanisms, services, drivers and application execution can meet the named workload on real legacy hardware without creating an unsustainable security/maintenance boundary?

## 2. Models and boundaries

“Monolithic”, “microkernel” and “hybrid” label broad design families; actual systems mix techniques. Capability security is an authority model, not a kernel family by itself. A process boundary can isolate CPU-accessible memory but cannot alone confine unrestricted DMA.

| Approach | Privileged core and service placement | Potential strengths for MEILIS | Costs and failure modes for MEILIS |
|---|---|---|---|
| **Monolithic kernel** | Most core services and many drivers execute in one privileged address space; calls may be direct/in-process. | Fewer mandatory process stacks/IPC transitions; direct paths may help old CPU/latency and early bring-up; driver authors can share kernel utilities. | Fault in a driver can corrupt kernel/system; larger TCB, broad internal API and difficult safe restart. Every new board driver becomes privileged unless additional isolation is added. A small monolith can fit RAM, but “fewer crossings” does not guarantee low total memory or power. |
| **Microkernel** | Kernel limits itself to mechanisms such as scheduling, address spaces, IPC, interrupts and capabilities; most policy/drivers live in separate services. | Potentially smaller mechanism TCB; service crash can be contained/restarted; clear ownership/resource grants align with permissioned MEILIS components. | Extra service code, stacks, queues, page tables and IPC/context-switch paths may consume scarce RAM or latency; driver bring-up depends on early IPC/supervisor. DMA/MMIO isolation remains hardware-dependent. |
| **Hybrid / modular kernel** | Selected mechanisms/drivers stay privileged; other services are separate; “hybrid” is not a precise contract. | Allows per-path tuning while preserving service boundaries; can begin with a small boot core and add only measured exceptions; potentially accommodates heterogeneous legacy hardware. | Exceptions can expand into an unbounded monolith; architecture may be harder to reason about and audit than either clear family; performance and fault containment depend on the exact boundary, not the label. |
| **Multiserver OS on a microkernel** | Filesystem, network, process servers and drivers are separate user processes above a small kernel. | Clean failure domains and replaceable servers; file/network policy can be independently versioned and restarted. | Adds more required servers and boot ordering; disk/network services may be memory-heavy; server restart, persistent state and cross-server transactions complicate first usable boot. |
| **Exokernel / library-OS style** | Kernel securely multiplexes/exports low-level resources; applications or library OSes implement abstractions. | Fine-grained hardware/resource control; can permit specialized runtimes and avoid forcing one expensive abstraction into every workload. | General phone OS needs common policy, UI, apps and drivers anyway; duplicated libraries, weaker uniform permissions/updates and per-app resource management can undermine a coherent MEILIS ecosystem. |
| **Unikernel / single-address-space image** | One service/application and its selected libraries are linked into a single image, often with no general multi-process environment. | Small appliance/boot-service footprint may be useful for dedicated recovery or diagnostic image; one image can be tailored to a narrow function. | Poor baseline for interactive multi-app smartphone: one crash affects all, app isolation and dynamic installation are weak, updates produce large whole-image changes; libraries/drivers still need support. |
| **Library OS / hybrid application kernel** | Applications link or select OS abstractions while a smaller host mechanism provides protection/multiplexing. | Can explore profile-specific services or domain-specific runtimes; useful as research for optional compatibility environments. | Multiplicity of app ABI/runtime implementations and duplicated memory; system-wide permissions, shared drivers and coherent Experience become harder. Not a ready answer for phone OS. |

## 3. Comparative fit against MEILIS requirements

This is qualitative design analysis, not a benchmark. “Lower cost” or “faster” below means a plausible structural tendency, not proven Cortex-A9 performance.

| Criterion | Monolithic | Microkernel / multiserver | Bounded hybrid / modular | Exokernel / library OS | Unikernel |
|---|---|---|---|---|---|
| **512-MiB baseline memory** | Fewer protected service stacks can help, but kernel and driver resident sets are shared and may be large. | Per-service stacks/address spaces/queues have real cost; can be limited but must be measured. | Can bound both core and service count; outcome depends on classification. | May avoid common stack duplication but can duplicate library/runtime code per app. | Potentially smallest per-image, but does not support full multi-app experience as a single baseline. |
| **Cold boot / first pixel** | Direct init order may be short if drivers are built in; any early driver dependency can block boot. | Boot coordinator, IPC endpoints and services extend ordering; parallel startup may help but adds complexity. | Minimal serial/recovery core can start first; panel/display services start later and fall back. | Resource discovery/capability negotiation may be lean or complex. | A dedicated image may reach a fixed output quickly; no general desktop workflow. |
| **Responsiveness** | Direct function calls avoid IPC on same kernel path; broad lock/contention risk. | IPC, scheduling, mapping and cache/TLB work can add latency; batching/shared buffers can reduce overhead. | Fast path for demonstrably hot operations possible; hot-path exception must be narrow and tested. | Direct resource/library access may be efficient but app policy/driver interactions vary. | Single task may be responsive; general input/app workload unsupported without more OS machinery. |
| **Fault isolation** | Lowest by default within privilege domain; separate user processes still possible above. | Strong potential process isolation for software faults, if IPC validation and restart are correct. | Depends on explicit boundaries and exceptions; can approach either end. | App-level resource sandbox possible, but common drivers and runtime policy still need secure host mechanisms. | Weak across included components; one fault may require whole-image restart. |
| **Security / TCB** | Broad driver kernel TCB; fewer cross-domain protocols. | Small kernel mechanism TCB is a goal, not automatic: boot, initial server and trusted drivers remain critical. | Security follows measured trust boundary and enforceable policy; needs governance to prevent TCB creep. | Small security kernel possible; library OSes increase application code and policy surface. | Small image does not equal secure system; all linked code is in common image trust domain. |
| **Driver failure / restart** | Generally reboot/recover unless driver has subdriver isolation. | Restart can be a first-class service lifecycle; hardware may need reset/quiescence. | Per-driver placement rules; kernel drivers remain nonrestartable without explicit contained design. | Application/library driver failure may be localized, but shared physical device ownership is complex. | Often whole image restart; unsuitable for independent device service recovery. |
| **IPC / data plane** | Mostly calls/shared kernel state; fewer message formats but more shared mutable state. | IPC is core architecture; typed messages and shared pages for large data are important. | Select control IPC vs. shared buffers per workload and security requirement. | Avoids some generic kernel API but requires per-library interfaces. | IPC can be minimal until multiple tasks are needed; later expansion may erase simplicity. |
| **DMA/MMIO isolation** | Driver is privileged; TCB includes DMA-capable drivers. | User-space driver is not DMA-isolated without IOMMU/SMMU, bounce buffers or trusted classification. | Can keep high-risk/unsandboxable DMA driver in an explicit trusted domain; no magic protection. | Kernel may delegate resource access, but must prevent one app/device from harming another. | Device DMA can still corrupt shared system memory. |
| **Old-device support cost** | Reuse of common kernel mechanisms requires writing board drivers and integrating them into a privileged base. | Each device driver/service protocol must be built and maintained; isolation can reduce crash blast radius. | Profile-specific exceptions can help; risk of a large matrix of driver placement and compatibility logic. | Driver/library combinations can multiply by app and hardware. | One complete image per device/function may be expensive to maintain. |
| **Maintainability / ecosystem** | Coherent internal calls, but extensive kernel code and compatibility hooks. | Clear service contracts; many independently versioned protocols/processes to debug. | Flexible but must maintain a placement rulebook, invariants and conformance suite. | Freedom for specialized apps; weaker unified OS developer contract. | Good for appliances, poor for broad installed-app and long-lived phone ecosystem. |
| **Bring-up complexity** | One debug domain can simplify early trace, while driver failures can destroy all state. | Requires loader, kernel mechanisms, initial server, IPC and service manager before some drivers. | Can stage a small kernel/recovery console then extend; must avoid premature compromise. | Needs secure low-level resource abstraction and library model. | Single static image is simple only for a narrow fixed workload. |

### Non-family dimensions that need separate ADRs

- **Capability/resource-authority model:** who can map pages, invoke endpoints, receive IRQ events, access MMIO, start drivers and consume CPU/storage. It can sit above more than one kernel family.
- **Driver placement:** choose per driver using latency, code size, fault domain, DMA/IOMMU, recoverability and firmware; not “everything in kernel” or “everything in userspace” by ideology.
- **Service granularity:** process-per-driver, shared driver host, server groups or kernel-resident fast path change memory/fault domains regardless of family label.
- **IPC data plane:** small bounded control messages vs. shared memory/rings/buffers; any shared page requires ownership, cache/TLB/DMA and revocation rules.
- **SMP scheduling:** per-core vs. global run queues, affinity and load balancing; not settled by kernel family.
- **Boot trust:** all approaches still depend on ROM/OEM loader permissions and board-specific DRAM/power initialization.

## 4. How to compare without picking a winner

Before any future architecture ADR, define a representative workload and same contract for each design:

1. Entry → recovery-console readiness.
2. One timer wake and one IRQ delivery.
3. Page allocation/mapping and protection-fault detection.
4. One in-process service call vs. isolated request/reply vs. shared-buffer handoff.
5. One driver request with bounded data payload and timeout/crash case.
6. Software-rendered canvas invalidation to present, with touch-to-visible path on hardware.
7. Process/service restart while preserving workspace storage.
8. Resident/peak memory by kernel, page tables, stacks, drivers, services, graphics buffers and foreground app.

For each design record identical build/profile, cold/warm samples, p50/p95/p99 latency, CPU time, wakeups, memory high-water, queue sizes, code/data footprint, failure recovery and privileged code size. Use QEMU first for functional invariants and repeatability; never interpret QEMU TCG timing as physical Cortex-A9 speed or power. Physical tests require a separately approved exact device and a recovery plan.

### Decision matrix, not a recommendation

| Unknown to resolve | Evidence required before ADR can responsibly choose |
|---|---|
| Can isolated services meet first-pixel/input latency on 512 MiB? | Same software renderer/input workload; IPC and process-stack memory measured on Cortex-A9/representative 512-MiB device. |
| Can old DMA-capable peripherals be safely isolated? | Per-controller DMA addressability, IOMMU/SysMMU requester coverage, cache coherency and fallback on GT-I9300 (and target Lite phone). |
| Which drivers must be privileged? | Exact driver inventory with latency, MMIO, IRQ, DMA, recovery and trust evidence. |
| How much does process-based failure recovery cost? | Controlled driver/service crash/restart under memory pressure and display/storage workload. |
| Is a hybrid boundary stable? | Written criteria for the few privileged exceptions, review and removal path; avoid using “hybrid” as an untestable catch-all. |
| Which family best supports long-term unified app/runtime? | Stable application ABI, permission model, update/recovery and per-ISA testing, not only a boot demo. |

**No winner is declared.** The Stage 0.2 ADR-001/002 and Decision Register MAD-012/013 remain the authoritative status record and are not changed by this comparison.

## 5. Sources

### Architecture research and comparators

- [Armv7-A/R Architecture Reference Manual](https://developer.arm.com/documentation/ddi0406/latest/)
- [seL4 project manual, design and verified-configuration scope](https://docs.sel4.systems/projects/sel4/) and [verified configurations](https://docs.sel4.systems/projects/sel4/verified-configurations.html) — evidence for a specific kernel/configuration only, not a universal proof claim.
- [MINIX 3 documentation](https://www.minix3.org/doc/) — microkernel/multiserver comparator; some historical/manual links may be stale.
- [Redox OS design book](https://doc.redox-os.org/book/) and [drivers](https://doc.redox-os.org/book/drivers.html) — Rust OS/user-space driver example; not a MEILIS base.
- [Exokernel paper, “Exokernel: An Operating System Architecture for Application-Level Resource Management”](https://dl.acm.org/doi/10.1145/224056.224076) — research proposal/comparator.
- [MirageOS unikernel documentation](https://mirage.io/docs) — single-purpose/library-OS comparison, not a mobile product recommendation.
- [Barrelfish papers and project](https://barrelfish.org/publications.html) — multikernel research relevant to explicit message passing across cores; quad Cortex-A9 fit is unproven and likely not first-slice work.

### Hardware/software boundaries

- [Exynos4412 GT-I9300 DTS](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-i9300.dts), [Galaxy S III DTSI](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-galaxy-s3.dtsi), [Midas DTSI](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-midas.dtsi), [Exynos4412 SoC DTSI](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412.dtsi) — upstream Linux hardware-description evidence, not a complete datasheet/MEILIS implementation.
- [Linux DMA mapping guide](https://docs.kernel.org/core-api/dma-api-howto.html), [Linux MMIO guide](https://docs.kernel.org/driver-api/device-io.html) — conceptual distinctions for CPU virtual, physical, bus/DMA and device-ordering concerns.
- [`MEILIS_ARCHITECTURE_DECISION_REVIEW.md` ADR-001/002](MEILIS_ARCHITECTURE_DECISION_REVIEW.md) and [`MEILIS_KERNEL_DESIGN.md`](MEILIS_KERNEL_DESIGN.md) — current proposals/status only.

