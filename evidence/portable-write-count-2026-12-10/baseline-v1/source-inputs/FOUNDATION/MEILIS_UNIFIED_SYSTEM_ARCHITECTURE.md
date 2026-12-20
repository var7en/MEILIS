# MEILIS — unified system architecture

**Stage:** 0.6 architecture decision preparation  
**Date:** 2026-12-01  
**Status:** synthesis and proposed architecture map. No new decision is approved; this document authorizes no implementation.

## 1. Purpose, evidence and decision boundary

This is the product-wide map synthesized from Stages 0–0.5. It is not a replacement for existing ADRs, the Architecture Decision Register, workload document, device research or boot investigation.

Evidence labels:

- **Approved requirement:** exact wording already present in the existing Decision Register or direct user instruction.
- **Documented fact:** supported by an identified source, with its scope preserved.
- **Proposal:** architecture direction prepared for review.
- **Hypothesis:** unmeasured resource, performance or usability estimate.
- **Open/blocking:** needs user choice, source research, an authorized prototype or exact-device evidence.

### Strategic requirements already approved (scope remains limited to their wording)

- MEILIS is an independent product; Linux, Android or another foreign kernel is not its foundation (MAD-001).
- MEILIS owns its kernel/platform direction and investigates its own language/toolchain (MAD-002/MAD-009); this does not select a language, kernel family, seed compiler, schedule or implementation method.
- LEGACY FIRST starts with ARMv7-A / 512, 768 MiB and 1-GiB test classes; ARM64/x86-64 follow. “Comfortable Lite” is not yet demonstrated (MAD-003).
- Lite / Standard / Advanced are configurations in one ecosystem (MAD-004).
- The names Minimal / Standard / Personal and Simple / Kids / Creator / Developer were requested, but their separate semantics/defaults remain proposed (MAD-005/MAD-006).
- Research Android APK/old Windows compatibility is approved as a research objective, not as a Lite requirement or compatibility promise (MAD-016).

## 2. Proposed architecture in one view

```mermaid
flowchart TD
  HW[Hardware: CPU / SoC / RAM / controllers]
  FW[Boot ROM + OEM firmware / trust state]
  PROFILE[Hardware Foundation: signed evidence/profile data]
  BOOT[MEILIS boot stage, only after permitted handoff]
  K[MEILIS Kernel mechanisms and enforcement]
  INIT[Minimal bootstrap supervisor / Core service]
  SEC[Security policy / consent / audit service]
  DF[Driver Framework + per-device driver domains]
  AD[Adaptive Core: deterministic inventory/profile evaluation]
  STORE[Storage controller service + MEILIS filesystem service]
  RT[MEILIS Runtime / stable application and service ABI]
  PKG[Package/update verifier and installer]
  GFX[Display/input services + software renderer]
  EXP[MEILIS Experience: magnetic canvas/session]
  APP[Native MEILIS applications]
  MIND[Optional Mind: advisory intents only]
  CON[Optional Connect: paired-device communication]
  LOC[Optional Locate / GNSS-facing service]
  TOOL[Host build graph + compiler/toolchain]
  BUILDER[Host MEILIS Builder / CLI]
  STUDIO[Host MEILIS Studio]
  STORENET[Optional repository / Store client]

  HW --> FW --> BOOT --> K
  PROFILE --> BOOT
  K --> INIT
  K --> SEC
  K --> DF
  K --> STORE
  PROFILE --> DF
  PROFILE --> AD
  INIT --> SEC
  INIT --> DF
  DF -. evidence .-> AD
  SEC --> RT
  INIT --> RT
  STORE --> RT
  DF --> GFX
  RT --> GFX
  RT --> EXP
  GFX --> EXP
  SEC --> EXP
  PKG --> APP
  RT --> APP
  EXP --> APP
  SEC --> PKG
  STORE --> PKG
  INIT -. scoped intents .-> MIND
  SEC -. gate .-> MIND
  SEC --> CON
  DF --> CON
  SEC --> LOC
  DF --> LOC
  TOOL --> BUILDER
  TOOL --> STUDIO
  BUILDER --> BOOT
  BUILDER --> PKG
  STORENET -. optional .-> PKG
```

**Arrow rule:** solid arrows indicate required startup/artifact dependencies in this proposal; dashed arrows indicate optional status/suggestion/catalog relations. Runtime request/response traffic may be bidirectional without creating a boot cycle. Components are responsibilities, **not** a requirement for twenty separate processes.

## 3. Twenty-layer architecture map

The table gives proposed ownership and boundaries. It does not dictate one process per subsystem or choose where every driver executes. “Lite” means relevance to the **local** workload; full-smartphone functions are separately qualified.

| Layer | Purpose and ownership boundary | Dependencies / interfaces | RAM, performance and security considerations | Lite and deferral |
|---|---|---|---|---|
| **1. Hardware Platform** | Existing SoC, CPU, DRAM, display, input, storage, radio, PMIC and firmware; not designed by MEILIS in this stage. Hardware Foundation owns evidence/schema, not the hardware. | Firmware handoff, FDT/DTB or other allowed discovery, exact SKU/revision and bus/device identifiers. | Physical RAM is not OS-usable RAM; DMA, carve-outs, weak ordering, firmware blobs, thermal and power are device-specific trust/performance inputs. | ARMv7 phone is the pressure target. Qualify per exact board/SKU/features; other hardware can be deferred. |
| **2. Boot Architecture** | MEILIS may own an allowed second-stage verifier, image/profile selection, handoff and recovery policy. It cannot replace immutable ROM or bypass OEM signature policy. | Requires an actual permitted OEM/UEFI/ROM boundary, verified memory/resource description and recovery contract. Supplies CPU state, RAM map, profile and boot reason to Kernel. | Boot work must be bounded and auditable; signing status may be verified, unverified or blocked. A “signed” image is not trusted unless the key chain is known. | Boot permission and a diagnostic path are required. Exact GT-I9300 loader/recovery remains unknown; A/B rollback cannot be assumed. |
| **3. Kernel** | Proposed machine-mechanism and enforcement boundary: exception entry, execution domains/threads, memory mappings, scheduler primitives, IPC, IRQ/timer delivery and capability checks. Not filesystem policy, Store, AI or UI. | Depends on permitted boot handoff and architecture profile; exports versioned mechanism interfaces to bootstrap/Core, Security and drivers. | Kernel bytes, metadata, page tables, stacks and interrupt paths must fit strict budgets; safety depends on correctness, not a “microkernel” name. | Minimum mechanism kernel is required. Kernel family (monolithic/microkernel/hybrid/other) remains unchosen. |
| **4. Memory Management** | Kernel subsystem for physical pages, virtual address spaces, mapping rights, heap/stack primitives, shared pages, reclaim and counters; not a separate always-on daemon. | Boot reservations + CPU MMU/cache model + capability and process objects; serves Kernel, drivers, Runtime and apps. | Bounded allocator metadata, guarded stacks, DMA zones/buffers, page-table cost and OOM reserve; QEMU RAM is not phone carve-out evidence. | Core pages/mappings/protection required for first isolated service. Demand paging, swap, compression and advanced allocators may be deferred. |
| **5. Interrupts and Timers** | Kernel/architecture mechanism for exceptions, IRQ routing, monotonic time, deadlines and wake events; device-specific controller adapters are separate. | CPU exception model + GIC/combiner and timer source; delivers authorized events to scheduler/drivers/services. | Hard IRQ path must be bounded; no unbounded allocation/blocking; interrupt storms/wakeups affect latency and battery. | One timer and basic IRQ path required for stable kernel/services. Tickless power policy, sophisticated deadline scheduling and SMP routing need evidence. |
| **6. Process and Thread Model** | Kernel defines protection domain, execution context, scheduling, lifecycle and resource quotas; Core supervises service/session policy. Process model and app semantics are not yet fixed. | MMU/address spaces, timer, IPC, capability table, image loader and exit/reap path. | Thread stacks, process metadata, context-switch cost, concurrency and scheduler queues consume RAM/latency. | At least one controlled service/app domain and failure handling are needed for Minimal Experience. Rich multitasking can be deferred. |
| **7. IPC and Communication** | Kernel provides bounded local message/event/shared-memory mechanisms; service contracts specify schemas, timeout, cancellation, backpressure and recovery. Connect is a separate network-facing product service. | Process/thread and capability mechanisms; Core, Security, drivers, Runtime, Experience and apps use separate versioned protocols. | Small control messages can be copied/batched; bulk frame/storage data may use explicit shared buffers. Every zero-copy path adds ownership, cache/TLB/DMA complexity. | Local IPC needed for isolated services. Cross-device Connect, remote RPC and complex service mesh are optional/later. |
| **8. Driver Architecture** | Driver Framework owns profile match, grants, lifecycle, health/restart and status. A driver may be kernel-resident or isolated according to evidence; no blanket placement rule. | Kernel resource capabilities, exact profile, clocks/reset/regulators, IRQ and DMA model; returns tested device-class interface to clients. | Extra processes/buffers cost RAM; unconfined DMA defeats CPU address-space isolation; firmware/license and crash recovery matter. | Only boot-critical and local Experience/storage drivers are required early. Radio/camera/GPU acceleration can be optional per profile. |
| **9. Storage and Filesystem** | Storage driver exposes a bounded logical block/device interface; MEILIS filesystem, mount/recovery and transaction policy are separate services/components. | Driver Framework + DMA-safe buffers + power-loss contract + Security/permissions + Package/update lifecycle. | eMMC FTL hides physical NAND geometry; cache flush, wear, bounded recovery and metadata RAM must be tested. | Local workspace, settings and app data require persistence for Level B/C. Journaling/COW format, encryption, A/B slots and write policies remain proposals. |
| **10. Security and Capabilities** | Kernel enforces unforgeable, scoped resource authority; Security service owns identity, user consent, policy, trust reporting and audit. Security cannot weaken kernel checks. | Boot trust status, initial bounded policy, Kernel objects, Core, Runtime, Package and UI/consent path. | Capability tables, logs and parser budgets count toward Lite; locked/unverified firmware limits trust claims; DMA is a hardware-specific exception. | Least authority, no ambient app device access and explicit reporting are base requirements. Key hierarchy, exact rights and verified-update scheme need separate ADRs. |
| **11. System Services** | Core is proposed as the user-space bootstrap supervisor: service lifecycle, sessions, configuration, health and orchestration. Security, Driver Framework, storage and other services remain separately owned responsibilities. | Starts after Kernel with an initial authority set; starts Security before granting sensitive capabilities, then qualified core services by dependency order. | Bounded restart loops, logging quotas and service budgets; no network, Store or AI prerequisite. | A minimal supervisor, status/recovery and local service set are required. Optional daemons and large policy systems can be deferred. |
| **12. Runtime and Application ABI** | Runtime offers stable high-level MEILIS APIs and app loader contract above syscalls/services; it must not expose kernel pointers, compiler layouts or Linux syscall assumptions. | Versioned Kernel syscall/mechanism surface, Core, Security, filesystem, graphics/input and Package service. | Native AOT per ISA vs. portable bytecode are open; avoid mandatory JIT/large VM in Lite until measured. | Runtime loader, app lifecycle and minimal libraries are needed for a native app. Advanced compatibility layers are separate projects. |
| **13. Graphics and Input** | MEILIS display/input contracts, scanout service, renderer/compositor and timestamped touch/key events. Display controller, panel, touch and optional GPU adapters are hardware-specific. | Kernel memory/IRQ/DMA grants + FIMD/panel/touch drivers + Core session + Runtime. | Framebuffer format/pitch, stride, buffer count, DMA coherency and font/cache costs must fit Lite; software 2D fallback avoids GPU dependency. | Display plus touch or alternate input is essential for the local Experience gate. Multiwindow effects and GPU backend can be deferred. |
| **14. MEILIS Experience** | User-facing magnetic canvas, session/window policy, accessibility, settings and workspace interaction; no direct MMIO or raw kernel authority. | Runtime, Core session, Security consent UI, Display/Input and local workspace storage. | Canvas state, compositor surfaces and foreground app compete for RAM; reduce effects/buffers rather than silently drop core interaction. | Defining part of Minimal Experience and Comfortable Lite. Cloud/Mind, advanced effects and multiple apps are optional. |
| **15. MEILIS Mind** | Optional advisory service: explain, summarize and propose typed intents; no direct privilege-grant, signing, kernel-code, boot or flash authority. | Explicitly scoped diagnostic/context data from Core/Security; all actions pass ordinary policy and user-confirmation paths. | Model memory/CPU/network cost is outside baseline Lite; service must be disabled without breaking local work. | Not a boot, permission, recovery or Experience dependency. Defer implementation until authority and privacy policy exist. |
| **16. MEILIS Adaptive Core** | Deterministic evaluator of validated inventory/profile evidence and fallback recommendations; not an AI driver generator or privilege-granting component. | Hardware Foundation schemas, boot-provided facts and optional Driver Framework health results; reports to Core/Builder. | Small/offline data and rules preferred; bad profile data must not grant executable authority. | Compatibility status/fallback is useful. Advanced automatic matching/catalog updates can be deferred; driver activation remains a separate verified action. |
| **17. MEILIS Connect** | Optional paired-device communication, notifications and transfer, with per-peer and per-feature consent/revocation. | Security identity/policy, Core session and qualified network/device services. | Radio/background scan, encryption and buffers cost CPU/RAM/power; failures must not block local operation. | Not required for local Lite boot/workspace. Defer network/discovery and phone integrations. |
| **18. MEILIS Builder** | Host-first orchestrator/CLI and UI for target profiles, source graph, build/test/sign artifacts and provenance. Not the kernel and not an autonomous flasher. | Compiler/toolchain, SDK schemas, profile catalog, build runner, test harness and separate signing workflow. | Host resource use does not consume phone RAM; target artifact size/provenance still matters. | Useful for development, not required on-device or at boot. Build engine ownership remains open. |
| **19. MEILIS Studio** | Host-first editor/debug/test UX for MEL, packages and profiles. Current Rust/egui UI is only a desktop prototype. | SDK, compiler diagnostics, Builder, symbols/debug protocol and emulator/device test adapters. | No phone runtime budget in host-first model; on-device IDE would be a later feature. | Not required for Lite. Defer until APIs/tooling stabilize. |
| **20. MEILIS Store** | Optional repository/catalog client, publisher metadata, consent and update discovery; Package/Security services decide validity and installation. | Network or local repository, signatures/keys, Package verifier, policy, update/recovery and governance. | Index/cache/network work is optional; no mandatory background service. | Not a boot or offline-install dependency. Defer public Store, moderation, payment and publisher governance until late. |

### Package boundary (cross-cutting, not a twenty-first process requirement)

The **Package** responsibility validates app/system manifests, target ABI/profile, signatures, declared capabilities, payload hashes and update transactions. It is separate from Store. `.meilis` may remain a workspace/document suffix, become a typed container, or use distinct package suffixes; no option is approved. In every option, a workspace is data-only and opening it must not install or execute code. APK compatibility remains an independent, optional research direction, not a Lite dependency.

## 4. Core vs. Kernel: proposed clarification, not a silent repair

**Historical ambiguity:** top-level Worklog describes MEILIS Core broadly as processes/resources/services; Stage 0 material and later component diagrams assign MMU, scheduling, IPC and device enforcement to Kernel while describing Core as bootstrap/orchestration. Stage 0.1 calls this conflict C-06 and proposes a clarification; the old records were not updated and the decision is not in `APPROVED` status.

**Proposed boundary to take to a new ADR:**

- **Kernel:** privileged machine mechanisms and unforgeable enforcement: CPU/exception, physical/virtual memory primitives, thread/scheduling mechanisms, IRQ/timer routing, IPC transport, capability checks and narrow recovery/debug interface.
- **Core:** the first user-space supervisor/service: start/stop/health of services, sessions, configuration and coordination. It has no direct arbitrary physical-memory/MMIO rights and is not the page allocator or scheduler.
- **Security:** user-facing policy, consent, identity, trust report and audit above kernel enforcement. It may request/delegate rights only within its boot-seeded authority.
- **Core as umbrella term:** if the product uses “MEILIS Core” to mean the entire system foundation, documentation must further distinguish “Kernel mechanisms” from “Core supervisor/services”; it must not put both in one undifferentiated TCB box.

This separation prevents a boot dependency cycle: Kernel starts a minimal supervisor with a small immutable bootstrap capability set; the supervisor starts Security and essential services in fail-closed order. It does not force the kernel family or deployment process count.

## 5. Device tiers and compatible platform model

| Axis | Meaning | Must not be conflated with |
|---|---|---|
| **Lite / Standard / Advanced** | Resource/capability tiers in one ecosystem. Lite pressure begins at ARMv7-A/512 MiB; 768 MiB and 1 GiB are additional test classes. Values are not qualification results. | Install presets, a user identity, an ISA or a promise all devices have the same capabilities. |
| **Minimal / Standard / Personal** | Proposed initial installation presets/app defaults; semantics/defaults are not yet approved. | RAM tier or irreversible post-install restrictions. |
| **Simple / Kids / Creator / Developer** | Historical desktop prototype presentation templates, not system security classes. | Parental controls, authority escalation or hardware features. |
| **Target profile** | Exact ISA, board/SKU/revision, boot/trust state, RAM map, drivers, firmware and per-feature test evidence. | Brand name or processor family alone. |

One product may share source and versioned service contracts while shipping separate ISA images, boot adapters and signed board profiles. The architecture must not promise one universal binary or infer Lite qualification from a 1-GiB GT-I9300 or a 512-MiB QEMU machine.

## 6. Contradictions and harmonization required

| Conflict | Existing evidence | Stage 0.6 treatment |
|---|---|---|
| **Core vs. Kernel boundary (C-06)** | Broad Worklog phrase vs. mechanism Kernel/service Core split in Foundation and Stage 6.6. | Preserve the conflict; propose a precise boundary and a new ADR. Do not alter old prose/status. |
| **Stage 6.6 Rust/microkernel-first recommendation** | Stage 6.6 K-DEC-001/003 records own Rust-based kernel direction and recommends microkernel-first hybrid; Stage 0.0/0.1 later reopens language/family. | Historical candidate superseded as a selection by Stage 0 instructions; Rust and microkernel remain comparators. |
| **`.meilis`** | Earlier workspace/document intent vs app Package/System request; MAD-007 BLOCKED, MAD-017 PROPOSED, ADR-015/016 PROPOSED. | Keep workspace safe/data-only; package trust/installation is separate; suffix/container choice unresolved. |
| **Profiles** | Resource tiers and install/persona labels overlap on “Standard”; MAD-006 and ADR-017 PROPOSED. | Treat as separate axes in this proposed map, not an approved schema; preserve historical prototype names. |
| **Lite phone features** | Stage 0.3 distinguishes local capability-limited Lite from “full smartphone” calls/SMS/cellular/audio/Wi-Fi/Bluetooth bar. | Do not say radios are boot dependencies; product acceptance definition still needs user decision. |
| **Resource budgets** | Hardware Foundation and Stage 0.3 partition categories differently; both are hypotheses. | Keep both as planning history; choose one disjoint accounting model only after measurements and review. |
| **First physical handset** | Stage 0.4 recommends GT-I9300 conditionally for research; ADR-025 and MAD-018 remain BLOCKED. | A conditional candidate recommendation is not selection, purchase, ownership, boot access or authorization. |
| **Stage 6.5/status text** | Stage 6.5 report not found; Stage 0 snapshots and Worklog header carry stale “latest”/date statements. | Treat dates and “latest” language as snapshots; do not infer missing results. |
| **Linux/Buildroot and old Lite roadmap** | Stage 5.9–6.4 are Linux/QEMU research; older Lite docs recommend Linux for experimental enablement. | Preserve them as historical engineering evidence only, not the MEILIS product foundation. |

## 7. Development sequence as a dependency proposal

No dates or implementation authorization are implied. Exact criteria remain subject to the readiness analysis and subsequent user approvals.

1. **Resolve product scope:** confirm local Lite workload vs. full-smartphone bar; confirm profile axes and `.meilis` role; preserve existing approvals.
2. **Resolve boundary and trust vocabulary:** Kernel/Core/Security ownership; boot trust states; capability roots, driver/DMA class and recovery semantics.
3. **Choose evidence plan:** approved virtual board/handoff, exact architecture feature baseline, and precise conditions before any physical handset work.
4. **Specify stable contracts:** boot record, kernel object/capability API, syscall/IPC, driver resource, storage, Runtime/app ABI and package trust; version and conformance rules.
5. **Authorize toolchain/bootstrap research separately:** language scope and tool trust/replacement model first; no seed choice in this stage.
6. **Build/validate own kernel vertical slice only after approval:** handoff/entry, exceptions, timer, memory/MMU, scheduler/IPC, one controlled driver; QEMU supports logic/functional testing but not GT-I9300 compatibility.
7. **Qualify hardware layers incrementally:** boot/recovery gate → console → storage → display/first pixel → touch → audio/radio/power, each with exact SKU, logs and safety gate.
8. **Build user platform:** minimal supervisor/Security/Runtime, graphics/input, Experience, local storage, package/app lifecycle and first native application.
9. **Qualify Comfortable Lite:** exact 512-MiB physical unit, reviewed workload, reserve/latency/data-recovery/power criteria. A 768-MiB/1-GiB test supplements, not replaces, this gate.
10. **Develop ecosystem tools:** host Builder/Studio and local Package pipeline can mature with the ABI; Store/governance late; Mind/Connect and APK/Windows compatibility remain optional.

## 8. Sources and project records

- [`WORKLOG.md`](../WORKLOG.md) and [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md).
- All Stage 0–0.5 architecture, product, device, memory, boot and decision documents under this directory.
- [`ARCHITECTURE/KERNEL/MEILIS_KERNEL_DECISIONS.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_DECISIONS.md), [`MEILIS_KERNEL_ARCHITECTURE.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_ARCHITECTURE.md), [`MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md), [`MEILIS_KERNEL_RISK_REGISTER.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_RISK_REGISTER.md) — Stage 6.6 proposals and risks; Rust/microkernel recommendation remains superseded as a selection.
- [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md), [`STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md), [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md).

