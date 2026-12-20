# MEILIS — Stage 0.5: From Power-On to First Pixel

**Stage:** 0.5 — lower-level architecture research  
**Date:** 2026-12-01  
**Status:** research and design space only. No source code, image, compiler, kernel, device profile implementation, build, or experiment is created or authorized here.

## 1. Purpose and non-decisions

This document describes what a MEILIS-owned system would have to establish from power-on to its first interactive application, using ARMv7-A as the initial study target and the Samsung Galaxy S III **GT-I9300** as a conditional hardware example. It does not imply that every stage is reachable on a retail phone: Boot ROM, OEM loaders, signatures, secure-world policy and missing documentation can prevent MEILIS code from running at all.

The product goal remains an independent MEILIS platform. Existing operating systems, public standards, device trees, processor manuals, protocols, research papers and upstream source are study references only. No foreign kernel is selected as the product base; no implementation language, seed compiler, kernel family, boot ABI, driver placement, app ABI or exact reference phone is selected.

### Evidence vocabulary

- **Published fact:** stated in an architecture specification, manufacturer/project document, or source tree.
- **Research result:** what the reviewed sources establish, with their scope limits.
- **Engineering inference:** a consequence of those facts that still needs validation.
- **Hypothesis/target:** an unmeasured working envelope or proposed criterion.
- **Unknown:** not verified for this SKU, revision, firmware, or hardware state.
- **MEILIS result:** none. No MEILIS kernel or physical-device test exists.

## 2. End-to-end sequence: power-on to first application

The sequence is a dependency model, not an assertion that the phone exposes a standard or replaceable boot path. The Linux ARM boot protocol is cited as one example of a published handoff contract; it is **not** adopted as MEILIS's ABI.

| # / stage | What the hardware does | What software must do; public evidence | MEILIS-owned work if reachable | Hardware dependencies and unknowns |
|---|---|---|---|---|
| 1. Power and reset | Battery/USB supplies the board; PMIC regulators and reset lines bring SoC, DRAM, display and peripherals into defined states. Reset source may be power key, watchdog or reset line. | GT-I9300 device-tree material describes PMIC/regulator relationships and power-key/wake inputs. It is not a full board schematic or a power-sequencing specification. [H1,H2] | Eventually own any post-firmware power policy that the platform exposes; never attempt undocumented rail sequencing. | **Unknown:** exact POR/reset-vector behavior, rail order/timing, brown-out limits, secure-state fuses, board revision, battery/PMIC health and which rails ROM enables. |
| 2. CPU reset state | A CPU begins at an implementation-defined reset entry/state and fetches instructions from the SoC boot source. | ARM manuals define architectural state and exception semantics, not the Samsung board's reset address, ROM contents or all reset register values. [A1,A2] | A reachable MEILIS loader must identify CPU mode/features, normalize only documented state and prevent entry with assumptions about caches/MMU/interrupts. | **Unknown:** GT-I9300 reset vector, reset-time security state, core count released at reset, cache state, pin straps and whether any inaccessible ROM stage can be replaced. |
| 3. SoC internal boot controller / Boot ROM | Boot logic chooses a source or recovery mode and authenticates/loads early code according to fuses/vendor policy. | Public documentation establishes that existing phone Boot ROM/OEM stages are upstream of an OS loader; Samsung Download Mode is a recovery path, not proof of arbitrary code execution. [H3,H4] | MEILIS cannot own mask ROM. It can only define its trust/handoff boundary after firmware authorizes a stage. | **Unknown:** GT-I9300 Boot ROM implementation, exact authentication sequence, signing keys, anti-rollback and complete stage map. No public Samsung SoC ROM specification was found. |
| 4. Primary/vendor loader | Early code may select boot/recovery/download mode, authenticate later stages, configure clocks and load a vendor image. | Historical LineageOS material documents Download Mode/recovery steps for exact GT-I9300/GT-I9300T; the device is no longer maintained. It is a historical third-party workflow, not an OEM unbrick promise. [H3] | No bypass. A later MEILIS-owned stage must be accepted by the installed chain or this device is unsupported. | **Unknown:** exact names, versions, binary provenance, signatures, unlock state and state transitions for a particular retail GT-I9300. |
| 5. Secondary loader and image selection | A later loader may initialize DRAM, verify a boot image, read partition metadata, prepare a device tree/command line and transfer control. | Generic ARM Linux documents RAM setup, CPU state, boot-data placement, interrupt state and DMA quiescence. It describes Linux's protocol, not the Samsung loader contract or a mandatory MEILIS design. [H5] | If permitted, MEILIS could own an independent second-stage verifier, image/profile selection, recovery policy and a versioned handoff record. | **Unknown:** whether the GT-I9300 chain can chain-load a MEILIS stage; Android boot-image/partition details differ by bootloader revision; no unit-specific restore route exists. |
| 6. DRAM preparation and reservations | Memory controller/PHY training makes external RAM usable; firmware may reserve secure-world, GPU, video, DMA, modem or crash-log areas. | The upstream GT-I9300 DTS declares a 1-GiB-class RAM range. A DTB is a description, not proof of actual memory training, free RAM, or all reservations on the unit. [H1,H6] | Validate the actual handoff map, arithmetic, alignment, overlaps, reserved regions and trust/provenance before allocator use. | **Unknown:** actual DRAM organization/timings/training code, firmware carve-outs, secure memory, GPU allocations and usable RAM per firmware/board revision. |
| 7. Boot data and initial kernel transfer | Loader places image and optional metadata in RAM, quiesces bus masters as required, configures CPU state and jumps to an entry. | Linux's AArch32 boot protocol is one concrete example (DTB/ATAG, registers, mode, caches/MMU and DMA state). A MEILIS contract is not yet designed. [H5] | Define an architecture-specific MEILIS handoff only after supported firmware paths are known; validate every pointer, length, range and CPU feature. | **Unknown:** actual GT-I9300 entry state and loader-provided metadata; framebuffer may or may not be retained; it cannot be assumed from Android boot. |
| 8. Kernel entry and minimal CPU setup | CPU is executing MEILIS code. Memory attributes, exception vectors, stack, per-core state and access permissions are not yet a MEILIS guarantee. | ARMv7-A defines AArch32 execution, exception modes, CP15/MMU/cache controls and synchronization instructions. Cortex-A9/Exynos details must be read from their own references, not generalized from ARMv7 alone. [A1,A2] | Establish known exception/vector state; validate CPU IDs/features; ensure privileged and device access boundaries; produce a failure path before enabling complex services. | **Unknown:** allowed initial CPU mode, TrustZone monitor state, cache/TLB state, ROM-secured resources, actual Cortex-A9 revision and enabled optional extensions. |
| 9. Exception and interrupt foundation | CPU exceptions include reset, undefined instruction, SVC, prefetch/data abort, IRQ and FIQ; external sources route through SoC interrupt hardware. | The Exynos4 DTS describes a Cortex-A9 GIC and Samsung interrupt combiner. The GT-I9300 inherits this SoC description. [H7,H8] | Own exception entry/return, fault classification, nested/priority policy, interrupt mask/unmask, storm containment and panic/recovery logging. | **Unknown:** exact GIC integration/revision, secure interrupt ownership, wake routing, priority configuration and physical IRQ wiring per board revision. |
| 10. Timer and early scheduling | SoC timer/counter provides deadlines and interrupts; CPU core and SoC clock/power gates affect availability. | Exynos4412 DTS declares the Samsung MCT timer with clock and interrupt relationships. It is distinct from assuming an ARM architected Generic Timer exists on Cortex-A9. [H8] | Own monotonic time, overflow-safe conversion, one-shot deadlines, scheduler wakeups and suspend/resume time policy. | **Unknown:** actual frequency/calibration, reset value, clock changes, suspend continuity, per-core timer behavior and safe wake sources on the phone. |
| 11. Physical and virtual memory | DRAM is physical storage; the MMU translates virtual addresses and applies permissions/cache attributes through page tables and TLBs. | ARMv7-A specifies the MMU translation regimes; page size/features depend on supported regime and implementation. Device Tree's RAM range is not a memory manager. [A1,H6] | Own boot reservations, physical-page allocator, page tables, address spaces, TLB maintenance, kernel/user separation, heap/stack/mapping policy and OOM behavior. | **Unknown:** LPAE support must be probed/documented and is not needed to address 1 GiB; secure carve-outs and DMA windows are not known from nominal RAM. |
| 12. SMP and concurrency | GT-I9300 has a four-core Cortex-A9 family SoC; A9 shared-coherency logic and interrupt topology govern core coordination. | Exynos DTS describes CPU nodes, SCU and PL310. This identifies software-visible relationships, not a proof all cores can safely be started from a custom loader. [H7,H8] | Start conservatively, define per-core stacks/state, atomic and lock rules, cross-core TLB invalidation, scheduler handoff and memory-ordering invariants before SMP. | **Unknown:** secondary-core release protocol and SRAM use, firmware setup, coherency enablement, bootloader-held cores, thermals and actual multicore stability. |
| 13. Minimal kernel services | CPU is executing the kernel; no process, filesystem or device class is available automatically. | Existing docs describe candidate mechanisms (memory, scheduler, IPC, capabilities, IRQ/timer) but no implementation is present. The architecture family remains open. [P1,P2] | Implement only the mechanisms needed to safely start a diagnostic/recovery domain; do not make UI, filesystem policy or AI a kernel dependency. | **Unknown:** RAM/latency cost and best kernel organization until a defined MEILIS workload and comparable evidence exist. |
| 14. Device discovery and driver activation | Devices are fixed or attached to buses; they require clocks, regulators, reset, MMIO, IRQ and often DMA. | GT-I9300 Linux DTS encodes selected `compatible`, `reg`, IRQ, clock, GPIO, regulator and bus relationships. These are public clues, not complete Exynos manuals or verified MEILIS drivers. [H1,H2,H7,H8] | Build a strict profile/inventory parser, resource-conflict checks, driver lifecycle/health, least-authority access and unsupported/unknown states. | **Unknown:** complete controller set, undocumented GPIO wiring, bootloader state, firmware, licensing, DMA confinement and access to proprietary interfaces. |
| 15. Storage and system services | eMMC/microSD controllers transfer data; flash translation and power loss are handled inside device/controller. | DTS describes an 8-bit non-removable MMC host and separate SD slots in the shared Midas board description. Stage 6.4 storage was only an in-RAM Linux initramfs. [H2,H8,S1] | Own block/queue contract, error propagation, persistent filesystem, mount/recovery and read-only boot/system policy; Core starts local services without network/Mind. | **Unknown:** GT-I9300 eMMC health/partition layout, flush/cache behavior, wear, speed, boot partition write protection and exact microSD topology on the physical unit. |
| 16. Display controller and panel power-up | Display engine scans a DMA buffer; MIPI DSI carries pixels/control to an AMOLED panel, which needs correct regulators, reset, clocks, command sequence and timing. | Shared DTS identifies Exynos FIMD, MIPI-DSI, `samsung,s6e8aa0`, a 720×1280 mode, and supply/reset dependencies. Linux panel/display drivers are implementation references only. [H2,H8,H9,H10] | Create a safe display adapter, initialize only documented registers/sequences, allocate and map a scanout buffer, define pixel format/stride and synchronize update/tear-free policy. | **Unknown:** the exact GT-I9300 panel revision/firmware/initialization and whether bootloader leaves a usable framebuffer; no display-on guarantee. |
| 17. First pixel and software renderer | Scanout engine reads framebuffer memory and emits panel timing; CPU can fill a basic image without Mali if the display path is initialized. | Exynos FIMD source shows framebuffer address/pitch and vblank coordination in Linux. It is a reference implementation, not an MEILIS API or complete hardware programming manual. [H9] | First render should be a bounded static test pattern; then a software 2D renderer with clipping, damage regions, bounded caches and measured buffers. | **Unknown:** DMA addressability, cache coherency, alignment/stride requirements, pixel formats supported on this exact path and first-frame timing. |
| 18. Touch input | Melfas controller reports touch events over I²C and an interrupt line; power rails and coordinate orientation matter. | Board DTS declares `melfas,mms114`, I²C address/IRQ, 720×1280 coordinate dimensions and supplies; an upstream driver documents packet handling. [H2,H11] | Own I²C, IRQ, controller protocol, calibration/orientation, timestamped event API and failure/fallback path. | **Unknown:** physical revision, calibration, firmware, coordinate transform, wake gesture, electrical timing and actual touch quality. |
| 19. Experience, canvas and first native app | Display scanout and touch/input are now available; storage/clock/session services provide state and app resources. | The Stage 0.3 workload requires a magnetic canvas, touch or alternate navigation, local storage and an app, but those are acceptance proposals, not existing OS behavior. [P3] | Own compositor/session, accessible canvas, local workspace persistence, package/image loader, stable app ABI, permissions and first diagnostic/calculator-like app. | **Unknown:** memory/latency/power under interactive workload, app ABI/toolchain design, font/rendering costs, and whether a phone capability-limited profile meets “Comfortable Lite.” |
| 20. Comfortable Lite qualification | Whole device runs under realistic input, display, storage and thermal conditions. | Prior targets (30 fps, touch-to-visible latency, memory envelopes) are hypotheses. No MEILIS kernel/device data exists; QEMU cannot model phone panel, touch, eMMC, radio, power or thermal behavior. [P3,S2,S3] | Measure repeated cold/warm boots, first frame, input-to-frame p50/p95/p99, frame drops, resident/high-water RAM, OOM/recovery, storage durability, power and feature status. | **Unknown:** all target-specific performance and quality thresholds until user reviews workload and exact hardware is available with separate permission. |

### The first-pixel boundary

“First pixel” is intentionally not equated with “bootloader displayed a logo.” A valid MEILIS first-pixel result requires a named framebuffer owner, verified memory range, known format/pitch, panel-ready state, a reproducible test pattern and evidence that the image is produced by MEILIS code. A bootloader-retained logo, even if observed later, is not that result.

Four graphics steps remain distinct:

1. **Try retained bootloader scanout only if documented.** Handoff must explicitly describe buffer address/size/stride/format and panel state; memory must not be overwritten; cache/DMA ownership and lifetime must be known. No such usable GT-I9300 handoff record was found. It is a possible acceleration for bring-up, not a supported assumption.
2. **Own display-controller + panel initialization.** Research indicates FIMD → MIPI-DSI → S6E8AA0 panel; the panel's reset/regulator/command sequencing and clock mode are dependencies. Exact GT-I9300 silicon/panel documentation and a permissible code-loading route remain gates. [H2,H8–H10]
3. **Own software 2D before GPU.** Draw a small solid/checker pattern and later glyphs/canvas into a selected scanout buffer. The MEILIS renderer owns pixels; no 3D acceleration is required. Buffering and presentation timing are separate hardware work.
4. **Consider Mali-400 MP4 only as a later optional accelerator.** Mesa's Lima documentation says Mali-400/Utgard is supported by its Linux driver and separately warns that Mali is not the display controller. This demonstrates public study material for Linux, not a MEILIS driver, firmware permission, or performance claim. [H12]

Payload-only memory arithmetic at 720×1280 is 1,843,200 bytes (about 1.758 MiB) for 16-bit pixels or 3,686,400 bytes (about 3.516 MiB) for 32-bit pixels. Two buffers double and three buffers triple those payloads. Real allocation must account for stride/alignment, page granularity, surfaces, compositor work, DMA restrictions and firmware carve-outs. The panel path's accepted formats and alignment need exact-source confirmation; the arithmetic is not a measured memory budget.

## 3. ARMv7-A research — architecture-wide facts vs. target-specific facts

### 3.1 ARMv7-A/AArch32 fundamentals (not all equal across cores)

- ARMv7-A is an architecture profile, not a single CPU. AArch32 code can use A32 and T32 execution states when implemented; ARMv7-A processors with MMUs support privileged and unprivileged execution.
- **Privilege and exception modes:** User mode is unprivileged; privileged execution includes modes such as System, Supervisor, Abort, Undefined, IRQ and FIQ. Monitor mode requires Security Extensions; Hyp mode requires Virtualization Extensions. Do not assume either optional extension on an arbitrary ARMv7 chip.
- **Exception handling:** vector entry captures state in banked registers/SPSR; return must restore the correct CPSR/state and instruction address for the exception class. Undefined, SVC, prefetch abort, data abort, IRQ and FIQ need separate diagnosis and safe nesting/stack rules.
- **MMU / page tables / TLB:** define a translation regime, mapping granularity, permissions, memory attributes, ASIDs if supported, context switch protocol and TLB invalidation. Common short-descriptor ARMv7 mappings include sections and second-level pages; LPAE/extended page tables are optional and must be probed/documented, never presumed from “ARMv7”.
- **Physical vs virtual:** boot firmware supplies physical ranges and reservations; MEILIS must not equate physical RAM with a process's virtual address space. A 32-bit virtual address space is bounded to 4 GiB per address space before kernel/device reservations and layout policy.
- **Caches:** instruction/data cache coherency, line size, shareability and cache-maintenance operations are CPU-specific. Establish safe cache attributes before enabling MMU/caches; never treat MMIO as normal cacheable RAM.
- **Barriers and atomics:** ARM's weakly ordered memory model requires correct ordering for shared data, page-table updates, locks and device descriptors. Cortex-A9 supports exclusive access primitives such as LDREX/STREX; architecture-specific barriers and cache/TLB maintenance must follow the exact manual and memory type. Do not hand-code “volatile” as a substitute for ordering, atomicity or DMA ownership.
- **SMP:** define atomic operations, acquire/release/full ordering, per-core exception stacks, inter-processor interrupts, shared page-table/TLB rules, cache coherency and secondary-core startup. The UP case can be a controlled early milestone, not proof of multi-core correctness.
- **DMA/MMIO:** virtual CPU address, CPU physical address and bus/DMA address may differ. Device drivers need explicit, bounded DMA mappings or bounce buffers, cache synchronization and rights. A process boundary by itself does not contain a bus master. [A1,A2,H7,H8,D1,D2]
- **Loading convention:** a processor architecture manual describes CPU behavior; each firmware/board boot ABI determines initial register/memory state. FDT, ATAG, UEFI and Android image wrappers are not interchangeable. Any MEILIS contract must separately specify entry, CPU mode, cache/MMU state, RAM map, reserved ranges, FDT/boot config and recovery. [H5,H13]

### 3.2 Cortex-A9 and Exynos 4412: narrower evidence

| Topic | Cortex-A9 core / MPCore | Exynos 4412 + GT-I9300 evidence | Still open |
|---|---|---|---|
| CPU/ISA | ARMv7-A/AArch32 Cortex-A9 implementation. Optional architecture extensions must be determined from exact core revision/features. [A1,A2] | Upstream Exynos4412 DTS declares four Cortex-A9 cores; GT-I9300 device page identifies Exynos 4412 and 4× Cortex-A9 at 1.4 GHz. [H1,H7] | Silicon revision, enabled features, actual frequency/OPP on each device, firmware/core start state. |
| MMU/cache/SMP | Cortex-A9 architecture manual covers MMU, private L1, exclusive operations and cache behavior. A9 MPCore includes shared coherency mechanisms in supported configurations. [A2] | Exynos SoC DTS declares a Cortex-A9 SCU, PL310 L2 cache controller and CPU nodes. [H7,H8] | Exact ROM/loader initialization, cache/SMP state at kernel entry, cache ways/reservations, coherency with each DMA master. |
| Interrupts | ARM CPU exception modes are architecture facts; interrupt controller is a separate integration. [A1,A2] | SoC DTS declares `arm,cortex-a9-gic` and Samsung Exynos interrupt combiner. [H8] | Exact GIC revision/secure routing, board IRQ map, wake IRQs and any vendor-private source. |
| Timers | A Cortex-A9's presence does **not** justify assuming the architected Generic Timer used by later ARM systems. [A2] | Exynos4412 DT declares Samsung MCT timer and clock/interrupt associations. [H8] | Frequency and reset/suspend behavior on exact board; CPU-private timer availability/configuration and chosen clock source. |
| DRAM | Memory controller/PHY and training belong to the SoC/platform/firmware, not merely the CPU core. | GT-I9300 DTS declares a memory region of roughly 1 GiB beginning at its documented base. [H1] | Physical rank/width/timings, secure/GPU/modem reservations and usable pages after bootloader handoff. |
| GPU/display | GPU execution and display scanout are separate bus masters. | Board/SoC DTS describes Mali-compatible G3D, FIMD, MIPI DSI, S6E8AA0 panel and Melfas MMS114 touch; LineageOS lists Mali-400 MP4 for GT-I9300. [H2,H8,H9] | Exact Mali core configuration/register documentation, DMA/IOMMU boundary, proprietary firmware, panel revision and display-start sequence. |

**Do not generalize from ARMv7 to Exynos:** general ARM rules identify instruction/memory-management concepts; Exynos DT/source supplies candidate controller identities and wiring; neither proves GT-I9300 firmware state, physical debug accessibility, actual RAM map or MEILIS compatibility.

## 4. MEILIS memory model to investigate

The first design must separate **mechanisms** from **policy**. It needs physical page/frame inventory and allocation, virtual mappings/address spaces, object permissions, kernel heaps, per-process heaps/stacks, shared memory, memory-mapped files/devices, reclaim, limits and failure handling. Page allocator family, slab/arena strategy, demand paging, compression/swap and kernel layout are not selected here.

| Capability | Required property to specify | Open implementation questions |
|---|---|---|
| Physical allocator | Reserve boot image, stacks, DTB/config, secure/carve-out, DMA-constrained ranges; detect overflow/overlap; track free/used pages and high-water marks. | Bitmap, free lists, buddy-like grouping, zones or staged combination; metadata cost and fragmentation trade-offs. |
| Virtual memory | Map/unmap with permissions and memory attributes; user/kernel separation; validate page-fault source and access; invalidate TLB safely. | Page table format, address-space layout, ASID use, guard regions, shared kernel mappings, optional LPAE. |
| Heap / object memory | Bounded kernel object allocators and app/service heaps layered over pages; no unbounded allocation in IRQ/critical paths. | Size classes, arenas/regions, quotas, fragmentation telemetry and emergency-reserve policy. |
| Stack | Distinct kernel/exception/user stacks; bounds, guard/unmapped pages where possible, stack sizing and overflow detection. | Exact sizes by tier and task; exception-stack/core count impacts. |
| Mapping | Explicit file, device and shared-buffer mappings with capability checks, alignment/offset/length validation and revocation. | Demand vs eager mapping; writeback, cache coherency and mapping lifetime across driver restart. |
| Protection | Per-address-space access rights, execute policy, no user access to kernel/device mappings by default, safe copy/validation at syscall boundary. | MMU feature baseline, W^X policy, code/data loading, secure boot verification and per-device DMA limits. |
| Process sharing | Capability-granted shared pages or copies; page ownership, transfer, revoke, pinning and accounting. | IPC fast path, shared buffer sizes, TLB/cache impact and memory-pressure behavior. |
| Pressure / OOM | Tiered budgets, reclaimable cache rules, protected core/recovery reserve, deterministic app/service degradation and diagnosable failure. | Whether any paging/compression is worth CPU/flash cost; who may be killed/restarted; no accepted numerical targets yet. |

### Existing RAM budget hypotheses (not measurements)

The Stage 0.3 workload document repartitioned the earlier hardware-budget proposal and split canvas state from the foreground app. These are disjoint planning buckets that sum to nominal installed RAM; their reserved-memory assumptions have not been tested on a phone. Stage 6.4 is a **Linux/QEMU** guest only: QEMU assigned 512 MiB, Linux reported `MemTotal=505,016 KiB` and 30-second-idle `MemAvailable=483,996–484,032 KiB` (~472.65–472.69 MiB) after minimal services/root shell, without MEILIS graphics or workload. It cannot validate these budgets. [P3,S3]

| Planning bucket, MiB | 512 MiB Lite | 768 MiB Standard test | 1,024 MiB Standard test |
|---|---:|---:|---:|
| Illustrative unavailable firmware/device carve-outs | 64 | 64 | 96 |
| Kernel core | 16 | 20 | 24 |
| Essential in-kernel driver space | 8 | 12 | 16 |
| User-space driver services | 32 | 40 | 56 |
| Mandatory system services | 32 | 40 | 56 |
| Graphics/input and compositor buffers | 40 | 48 | 64 |
| Experience workspace/canvas state | 24 | 32 | 48 |
| One foreground app working set | 72 | 128 | 232 |
| Reclaimable cache / IPC buffers | 48 | 80 | 128 |
| Emergency recovery/safety reserve | 96 | 96 | 128 |
| Elastic uncommitted headroom | 80 | 208 | 176 |
| **Total (planning arithmetic)** | **512** | **768** | **1,024** |

**Interpretation:** if actual secure/GPU/modem/device reservations exceed the placeholder, do not silently consume the 96-MiB emergency reserve or claim the profile still fits. Account for shared pages only once. Measure boot peak, steady state, peak interaction, app launch, driver restart and memory-pressure recovery on named builds/device profiles.

## 5. Process, thread, scheduling and service model

No conventional Unix process ABI is assumed. The kernel still needs a way to represent isolated execution domains and schedulable contexts.

- **Process/domain candidate:** address space + capability/object table + resource budget + lifecycle/parent policy.
- **Thread candidate:** CPU register context, stack, state (ready/running/blocked), priority/affinity and deadline/wakeup state. Whether applications use one or multiple threads is a Runtime decision.
- **Scheduler mechanisms:** dispatch, preemption, timer-based wakeup, blocking, priority, starvation control, bounded critical sections and optional per-core queues for SMP. Interactive input/rendering may need latency classes, but exact weights remain unmeasured.
- **Synchronization:** atomic primitives and memory-order rules, spin/interrupt masking for short kernel critical sections, sleeping locks/wait queues where appropriate, deadlock and priority-inversion analysis.
- **IPC:** bounded request/reply/event messages, timeouts/cancellation/backpressure and capability checks; bulk data may use explicit shared pages/buffers rather than one message per pixel/sector.
- **Syscalls:** minimal versioned MEILIS operations for object handles, memory, thread/process lifecycle, IPC, timer and device resources. Register/trap ABI, error namespace and data layout remain open; no Linux syscall clone is selected.
- **Failure/restart:** exceptions/page faults become structured process/service failure where safe; revoke resources, notify dependants, apply finite restart policy and protect user data/recovery.
- **Authority/resource accounting:** limit CPU time, memory, handles, queues, DMA grants and persistent storage; policy service does not replace kernel enforcement.

### Minimum Engineering Boot mechanisms vs. later work

| Needed before an isolated first service | Can be deferred until evidence/use case requires |
|---|---|
| Defined entry/handoff validation, exception vector and serial/recovery diagnostics (if physical serial exists) | Full user app ecosystem, rich syscall set, JIT, multi-user sessions |
| Physical page inventory/allocator, minimum MMU mapping/protection, kernel stack | Demand paging, swap, memory compression, huge pages |
| One clock/timer source, basic interrupt controller and preempt/block decision | Tickless power optimization and deep idle policy |
| A minimal schedulable context/thread model and service supervisor | Sophisticated real-time scheduling, NUMA, load balancing |
| IPC/resource authority adequate for the first driver and Core | General cross-device RPC, network stack, optional service mesh |
| Failure codes, watchdog/recovery handoff and reserved emergency memory | Full package manager, Store, Mind, Android/Windows compatibility |

These are investigation priorities, not permission to implement. One can validate earlier CPU/exception/memory concepts in QEMU only if a later separate experiment is authorized. The current QEMU marker did not test any of these mechanisms.

## 6. Driver architecture research

Potential driver boundary independent of kernel family:

1. Discover resources only through validated handoff, device tree or explicitly enumerated bus—not speculative MMIO reads.
2. Match exact profile, controller/revision, interface version, dependencies, firmware hash and power requirements.
3. Grant only bounded MMIO ranges, IRQ, clock/regulator, DMA buffers and device identity; record whether DMA is isolated, bounced or trusted.
4. Start/stop with dependency ordering and timeout; publish `identified / driver available / boot tested / feature tested / qualified / partial / unsupported / unknown`.
5. On fault, revoke IRQ/MMIO/buffer rights, quiesce hardware if documented, restart dependants only under bounded policy, and preserve a safe fallback.
6. Never allow a driver to silently change boot partitions or download firmware without explicit policy and user authorization.

The specific placement of a driver (kernel mechanism vs. isolated service) must be based on latency, isolation, memory, DMA/IOMMU and restart safety. A driver process is not protected from unrestricted DMA merely because its CPU address space is separate. Linux MMIO/DMA documentation is a conceptual reference for distinguishing addresses and ordering, not a MEILIS API contract. [D1,D2]

## 7. Language, compiler and toolchain work without a language decision

A custom language is a long-term product goal to research, not a prerequisite for understanding hardware or producing a first pixel. Necessary research topics:

- define language purpose and smallest freestanding subset, syntax/semantics, type/layout rules, errors, memory/effect/concurrency model and an independent external ABI;
- define compiler phases (front end, type/effect checking, typed IR, optimization, target lowering, code generation, assembler/object writing, linker/image layout);
- define how debug symbols/maps, disassembly, tests, fuzzing, diagnostics and reproducible build provenance are represented;
- specify artifact/object/image format and relocations independently from compiler-internal data layout;
- separate host compiler/build runner from target artifacts; eventual self-hosting does not prove compiler correctness or supply-chain trust.

| Bootstrap strategy to study | Benefits | Costs / risks | Not decided here |
|---|---|---|---|
| Own every tool from the first source language onward | Long-term ownership and less permanent external tooling. | A compiler needs a means to be translated; handwritten assembly bootstrap and object/linker complexity can become a project of its own. | Whether a handcrafted seed is acceptable or practical. |
| Own MEL compiler, temporary host seed | Lets a host tool compile a small MEL subset while running on developer hardware. | Temporary compiler/language is in the trust chain; requires explicit provenance, deterministic tests and replacement boundary. | Seed language, compiler, assembler and linker remain unselected. |
| Stage ownership: MEL spec/IR first, temporary backend/assembler, then own codegen/linker | Allows incremental validation and independently testable stages. | Temporary tools can become permanent by inertia; cross-checking and dual build paths cost time. | Replacement order and milestone criteria remain open. |
| Reference interpreter/bytecode before native codegen | Can serve as semantic oracle and test frontend. | Adds interpreter/VM and still needs native code generation for bare-metal kernel execution. | Bytecode, VM and native ABI are open. |

No C, Rust, LLVM, GCC, assembler, linker, IR, build engine or source syntax is selected. Existing toolchains may be studied as comparators; any later temporary bootstrap would require a separately reviewed trust and authorization decision. [P4]

## 8. Dependency graph and product gates

```mermaid
flowchart TD
  PWR[Power / reset / board state] --> ROM[SoC Boot ROM]
  ROM --> OEM[OEM / vendor chain and policy]
  OEM -->|only if permitted| MBL[MEILIS-owned loader stage]
  MBL --> MAP[Validated CPU state + RAM/reservation + board facts]
  MAP --> CPU[Exceptions / MMU / cache / vectors]
  CPU --> MEM[Physical allocator + virtual mappings]
  CPU --> IRQ[Interrupt controller + timer]
  MEM --> PROC[Threads / scheduler / domains]
  IRQ --> PROC
  PROC --> IPC[Syscalls / IPC / capabilities]
  IPC --> SUP[MEILIS Core bootstrap / service supervisor]
  MAP --> DF[Hardware profile + driver framework]
  IPC --> DF
  DF --> STO[Storage and filesystem]
  DF --> DISP[Display controller + panel path]
  DF --> TOUCH[Touch input path]
  DISP --> RENDER[Framebuffer + software 2D renderer]
  TOUCH --> UX[Experience / magnetic canvas]
  RENDER --> UX
  STO --> UX
  UX --> APP[First native app]
  TOOL[Language/compiler/build tooling research] -. produces target artifacts after separate approval .-> MBL
  TOOL -.-> CPU
```

| Qualification level | Minimum dependency result | What must not be claimed |
|---|---|---|
| **Engineering Boot** | Permitted code entry; validated handoff; controlled exceptions/diagnostics; minimally usable memory/clock/IRQ route. Console is conditional on a real serial or other output path. | Not a product UI, phone support, filesystem durability or Comfortable Lite. |
| **Minimal Experience** | Display scanout and input or alternate navigation; own software first-pixel path; Core/session; local storage/workspace; canvas; one native application; recoverable error path. | Not full-smartphone qualification and not a performance claim outside tested device/profile. |
| **Comfortable Lite** | Accepted workload remains responsive under pressure, saves/reopens local data, recovers from service/app failures, meets reviewed memory/frame/input/power goals on an exact 512-MiB device. | Not implied by 1-GiB GT-I9300, QEMU `-m 512M`, Android operation or a community Linux status table. |

Boot/toolchain/CPU-memory design, threat model, language spec, workload, hardware-profile catalog and graphics API can be researched in parallel. Physical boot, panel/touch, eMMC, power and radios require exact device, independent restore evidence and separate user approval.

## 9. Proposed engineering checkpoints (criteria only; nothing implemented)

| Checkpoint | Success evidence | QEMU vs. physical | Metrics / failure gate |
|---|---|---|---|
| 0. Handoff/source contract | Written, versioned assumptions and rejected/unknown fields; no code. | Desk review and source links. | Coverage of CPU state, map, reservations, entry, error/recovery. |
| 1. Own-code entry | MEILIS image enters from a declared test loader path and validates input. | QEMU can test one chosen virtual machine; not Samsung ROM. | Repeated boot count, artifact identity, handoff checksum/version, failure logs. |
| 2. Own exceptions | Distinct undefined/SVC/abort/IRQ fault reports and safe return where defined. | QEMU functional exception tests; physical CPU-state still differs. | Correct vector/state, fault cause/address, no corrupted return state. |
| 3. Timer and IRQ | Monotonic counter and timer interrupt trigger bounded callbacks. | QEMU timer functional path; phone requires Exynos MCT/GIC. | Drift/overflow, interrupt latency distribution, spurious/storm counts. |
| 4. Physical memory base | Validated RAM map, reservations, allocate/free/reuse with invariants. | QEMU configurable RAM supports functional pressure; phone must measure carve-outs. | Free/used/reserved bytes, allocator fragmentation, high-water and failed allocation behavior. |
| 5. Virtual mappings | User/kernel permission faults, map/unmap, TLB invalidation and guard-page checks. | QEMU tests logic; A9 physical validation later. | Fault classification, stale mapping count, TLB correctness, context-switch cost. |
| 6. Scheduler/context switch | Two independently bounded contexts yield/preempt/block/wake correctly. | QEMU can test model behavior, not phone responsiveness. | Switch/wakeup p50/p95/p99, starvation, stack usage, lock hold time. |
| 7. First safe driver | One documented low-risk driver exposes a diagnostic interface; no arbitrary MMIO or DMA. | QEMU virtual serial/block devices only test adapters; physical component requires the target. | Startup/timeout/restart, IRQ count, authority surface, memory cost. |
| 8. Storage | Read/write or read-only behavior through a test block device with error injection, then exact phone eMMC only after approval. | QEMU virtual block supports fault injection; not flash FTL/wear. | Throughput/latency, checksum, ordering, recovery time, writes and memory. |
| 9. First pixel | MEILIS fills and presents a known pattern through a documented buffer/panel route. | QEMU virtual display tests renderer only; cannot validate GT-I9300 AMOLED or boot framebuffer. | Format/stride, first-frame time, tearing/vblank, buffer allocation, dropped updates. |
| 10. Touch | Real digitizer events map to calibrated coordinates and enter Experience. | QEMU synthetic events only; exact physical touchscreen required. | Missed/duplicate events, coordinates, input-to-visible p50/p95/p99, wake behavior. |
| 11. First native app | Loader starts a signed/test app in its address space with scoped capabilities; app failure leaves shell/recovery. | QEMU tests process ABI; phone tests memory and input/storage integration. | Cold/warm launch, RSS/peak, fault containment, permission denials, recovery. |
| 12. Comfortable Lite | Stage 0.3 local workload passes reviewed gates on named 512-MiB unit/build. | Physical device required. | RAM high-water/reserve, cold/warm boot, frame pacing, touch latency, storage durability, battery current/thermal. |

Checkpoints define evidence, not permission to start any experiment. The existing ARMv7 marker is below checkpoint 1 for an own kernel; it did not test kernel mechanisms. The Linux/QEMU Stage 6.4 values belong to a different guest and do not satisfy any MEILIS checkpoint. [S1–S3]

## 10. Inherited ambiguities and open research decisions

| Item | Why it remains open |
|---|---|
| Core vs. Kernel ownership | Stage 0.1 review records a naming/TCB ambiguity in an earlier `FOUNDATION_RESEARCH.md` sketch; `MEILIS_COMPONENT_BOUNDARIES.md` later describes Kernel mechanisms and Core supervisor. No old file is rewritten here. |
| Comfortable Lite phone functions | Stage 0.3 says calls/SMS/cellular/audio/Wi-Fi/Bluetooth are mandatory for the **full-smartphone** claim, while capability-limited local Lite may still be useful. Product acceptance boundary still needs user decision. |
| RAM accounting | Stage 0.1 and Stage 0.3 budget tables partition some memory categories differently. Stage 0.3 separates workspace from app, and both are hypotheses. No table is a measurement. |
| First handset | Stage 0.4 recommends GT-I9300 conditionally, but ADR-025 remains BLOCKED for selecting/flashing an exact physical unit. Recommendation is not approval. |
| Stage 6.5 and status headers | Existing Stage 0 vision says Stage 6.5 was not found and states Stage 6.6 is latest in that snapshot; Worklog later appends Stages 0–0.4. Worklog header still says 2026-11-30/current architecture work. These are dated/stale summaries, not evidence that Stage 6.5 exists. |
| Boot and toolchain choices | ADRs for boot, kernel family, driver placement, compiler seed and app ABI remain proposed/blocked. Stage 0.5 research does not promote them to decisions. |

## 11. Sources

Labels used above:

- **A1** — Armv7-A/R Architecture Reference Manual. **A2** — Cortex-A9 and Cortex-A9 MPCore technical references.
- **H1** — LineageOS GT-I9300 specifications plus exact `exynos4412-i9300.dts`. **H2** — shared Galaxy S III DTSI. **H3** — historical LineageOS install/Download Mode page. **H4** — Android OEM bootloader lock/unlock.
- **H5** — Linux ARM boot protocol (Linux-specific). **H6** — Devicetree Specification. **H7** — Exynos4412 SoC DTSI. **H8** — Exynos4/Exynos4x12 common DTS.
- **H9** — Linux Exynos FIMD driver. **H10** — Linux S6E8AA0 panel driver. **H11** — Linux Melfas MMS114 driver. **H12** — Mesa Lima. **H13** — AOSP verified-boot/UEFI references.
- **D1** — Linux DMA mapping/address guide. **D2** — Linux MMIO/device-I/O guide.
- **P1** — `MEILIS_KERNEL_DESIGN.md`. **P2** — `MEILIS_COMPONENT_BOUNDARIES.md`. **P3** — `MEILIS_LITE_PRODUCT_WORKLOAD.md`. **P4** — `MEILIS_COMPILER_DESIGN.md`.
- **S1** — Stage 5.9 Linux build report. **S2** — Stage 6.3 QEMU performance audit. **S3** — Stage 6.4 Linux/QEMU runtime report. **Q1** — existing ARMv7 QEMU marker README.

### Architecture and CPU

- [Arm Architecture Reference Manual: ARMv7-A/R (DDI 0406)](https://developer.arm.com/documentation/ddi0406/latest/)
- [Arm Cortex-A9 Technical Reference Manual (DDI 0388)](https://developer.arm.com/documentation/ddi0388/latest/)
- [Arm Cortex-A9 MPCore Technical Reference Manual (DDI 0407)](https://developer.arm.com/documentation/ddi0407/latest/)
- [Arm Generic Interrupt Controller Architecture Specification (IHI 0048)](https://developer.arm.com/documentation/ihi0048/latest/)
- [Linux ARM booting protocol](https://docs.kernel.org/arch/arm/booting.html) — Linux-only example contract.
- [AOSP bootloader locking / verified boot](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking) and [UEFI specifications](https://uefi.org/specifications/) — different firmware/product interfaces; neither assumed present on GT-I9300.
- [Linux ARM memory barriers](https://docs.kernel.org/core-api/wrappers/memory-barriers.html) — explanatory comparator, not the ARM specification.
- [Linux ARM kernel-mode NEON restrictions](https://docs.kernel.org/arch/arm/kernel_mode_neon.html) — Linux-specific context-switch/interrupt warning for optional vector-unit use.
- [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/) — firmware hardware-description format, not a required MEILIS architecture.
- [Linux MMIO/device I/O guide](https://docs.kernel.org/driver-api/device-io.html) and [DMA mapping guide](https://docs.kernel.org/core-api/dma-api-howto.html) — CPU/physical/bus address distinctions and ordering as comparative reference only.

### GT-I9300 hardware description and driver clues

- [GT-I9300 Exynos4412 DTS](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-i9300.dts)
- [Shared Galaxy S III DTSI](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-galaxy-s3.dtsi) and [shared Midas DTSI](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-midas.dtsi)
- [Exynos4 common DTS](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4.dtsi), [Exynos4x12 DTS](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4x12.dtsi), and [Exynos4412 DTS](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412.dtsi) — declarations for SCU, GIC, cache controller, MCT, storage/display/GPU and SoC buses. Linux code/source as research evidence, not a MEILIS dependency.
- [Linux Melfas MMS114 driver](https://github.com/torvalds/linux/blob/master/drivers/input/touchscreen/mms114.c)
- [Linux Exynos FIMD DRM driver](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/exynos/exynos_drm_fimd.c)
- [Linux Samsung S6E8AA0 panel driver](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/panel/panel-samsung-s6e8aa0.c)
- [LineageOS GT-I9300 device details](https://wiki.lineageos.org/devices/i9300/) — published model specifications and unmaintained status.
- [Mesa Lima](https://docs.mesa3d.org/drivers/lima.html) — Mali-400 Linux graphics status; GPU and display-controller distinction.
- [U-Boot U8500 `stemmy` board page](https://docs.u-boot.org/en/v2026.04/board/ste/stemmy.html) — comparison for Ace 2 boot/debug; **not** an Exynos GT-I9300 boot method.

### MEILIS and project evidence

- [`MEILIS_BOOT_DESIGN.md`](MEILIS_BOOT_DESIGN.md), [`MEILIS_KERNEL_DESIGN.md`](MEILIS_KERNEL_DESIGN.md), [`MEILIS_GRAPHICS_DESIGN.md`](MEILIS_GRAPHICS_DESIGN.md), [`MEILIS_COMPILER_DESIGN.md`](MEILIS_COMPILER_DESIGN.md)
- [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md), [`MEILIS_LITE_PRODUCT_WORKLOAD.md`](MEILIS_LITE_PRODUCT_WORKLOAD.md), [`MEILIS_LEGACY_DEVICE_PLATFORM_RESEARCH.md`](MEILIS_LEGACY_DEVICE_PLATFORM_RESEARCH.md)
- [`MEILIS_ARCHITECTURE_DECISION_REVIEW.md`](MEILIS_ARCHITECTURE_DECISION_REVIEW.md), [`MEILIS_ARCHITECTURE_DECISION_REGISTER.md`](MEILIS_ARCHITECTURE_DECISION_REGISTER.md) — proposals/statuses only; not changed.
- [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md) — legacy device/boot notes and limitations.
- [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md) — ARMv7 semihosting marker, not kernel or phone.
- [`STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md), [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md) — Linux/Buildroot/QEMU evidence, not MEILIS.

Arm developer pages may require interactive access to their PDF/manual assets; exact Cortex-A9 and Exynos4412 implementation details must be rechecked against the appropriate manual revision before any future code or device action.
