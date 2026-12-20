# MEILIS — Stage 0.7 open technical questions

**Stage:** 0.7 — architecture decision workshop  
**Date:** 2026-12-01  
**Status:** research backlog and dependency map. No experiment, prototype, device action or implementation is authorized here.

## 1. Priority key

- **P0 — before implementation authorization:** unclear ownership, boot/trust or product requirement could invalidate downstream work.
- **P1 — before a technical choice/support claim:** needs further design, exact-source research, approved prototype or physical evidence.
- **P2 — later product/platform expansion:** not required for an initial local Engineering Boot or Minimal Experience.

The “possible evidence” column is a future method suggestion, not permission to run it. QEMU evidence is functional for the selected virtual model; it does not prove a phone’s boot chain, memory map, panel, power or compatibility.

## 2. P0 — product definition, authority and ownership

| ID | Open question | Why unresolved / affected decisions | Evidence or decision needed | Gate |
|---|---|---|---|---|
| **OTQ-01** | Is Comfortable Lite a local canvas/files/settings/native-app workload, or must every Lite device also pass calls/SMS/cellular/audio/Wi-Fi/Bluetooth? | Stage 0.3 separates local and full-smartphone outcomes; product phrasing and service budgets can imply either. | User defines labels and mandatory outcomes; later feature-by-feature device tests. | User direction now; physical qualification later. |
| **OTQ-02** | Are Lite/Standard/Advanced, Minimal/Standard/Personal and Simple/Kids/Creator/Developer three independently editable axes? | Names are recorded, semantics/defaults/migration and “Standard” collision are not. | User choice of terminology; later schema, defaults, first-run and migration review. | User direction now; schema before implementation. |
| **OTQ-03** | Does “Core” name the whole system foundation, or only a user-space supervisor above Kernel mechanisms? | Worklog, `FOUNDATION_RESEARCH.md` §5, C-06, later Kernel and Stage 0.6 diagrams differ. | Normative ownership glossary, TCB table and acyclic startup graph. | P0 before any service/Kernel ABI. |
| **OTQ-04** | Who starts Security and supplies its first bounded authority? | Stage 0.1/0.6 diagrams draw both Kernel and Core as Security dependencies; no bootstrap root/launch contract exists. | Choose and specify initial authority source, process creation owner, fail-closed behavior and recovery path. | P0 before Security/capability ABI. |
| **OTQ-05** | What evidence is enough to call boot `verified`, `permitted-but-unverified` or `blocked`? | MEILIS image signing cannot authenticate an unknown OEM chain; signed profile provenance and rollback state are open. | Define trust roots, claims, provenance, key custody/revocation and permitted feature restrictions. | P0 before boot/security claims; exact trust requires target research. |
| **OTQ-06** | What is the initial TCB if the device has vendor firmware, proprietary drivers and no DMA isolation? | Process boundaries do not constrain all bus masters; legacy phones may lack usable IOMMU coverage. | Decide whether to accept explicitly trusted components or mark features/device unsupported; inventory per requester and reset path. | P0 for any driver/security claim; physical/source evidence P1. |
| **OTQ-07** | What data may Mind and Connect receive, and for how long? | Advisory authority is required, but diagnostic context, personal information, cloud transport, retention and user revocation are not specified. | Data classes, opt-in, purpose, retention, local/offline behavior, audit and revocation policy. | P0 before any real Mind/Connect integration; both optional meanwhile. |
| **OTQ-08** | What does “from scratch” prohibit, and which temporary host tools may be allowed? | Own language/compiler goals coexist with replaceable bootstrap proposals; no seed choice or approval exists. | Separate research aids, temporary build inputs and shipped dependencies; define provenance/removal policy. | P0 before toolchain setup or build. |

## 3. P1 — boot, CPU, kernel and memory evidence

| ID | Open question | Why unresolved / affected decisions | Evidence or decision needed | Gate |
|---|---|---|---|---|
| **OTQ-09** | Which exact ARMv7-A minimum is required (A32/T32, VFP/NEON, LPAE, CPU revision, SMP)? | ARMv7-A is a family; Cortex-A7/A9/A15 and firmware states differ. | Product feature baseline plus vendor/Arm sources; later a per-device feature probe and conformance tests. | P1 before codegen, entry contract or supported-board profile. |
| **OTQ-10** | Which boot route can a real target actually load: second stage, UEFI/protocol adapter, vendor chain-load, direct handoff, or recovery/removable path? | No GT-I9300 MEILIS handoff or exact restore is documented; UEFI is not assumed on phones. | Per-exact-SKU bootloader state, image acceptance, memory map, secure policy and independent stock restore evidence. | P1 before boot ABI choice; physical action needs separate approval. |
| **OTQ-11** | What boot record fields and trust semantics are essential? | Entry CPU state, RAM map, FDT/config pointers, reserved ranges, cache/MMU/DMA state and failure behavior are not a MEILIS ABI. | Versioned record specification, invalid/unknown-version policy and threat review. | P1 before a boot implementation. |
| **OTQ-12** | Which interrupts/timer and CPU start state can the target guarantee? | Exynos4412 DTS identifies GIC/combiner and MCT clues, not firmware state or physical behavior. | Exact controller/manual and allowed boot state; later functional and physical interrupt/timer tests. | P1 before scheduler/driver contract; physical timing later. |
| **OTQ-13** | What is the initial memory map on each tier/device? | Installed RAM, secure/GPU/modem reservations, loader images and DMA windows are not known from nominal RAM. | Validated handoff or exact-device map; maintain unavailable-reservation evidence separately from MEILIS-owned pages. | P1 before allocator budget/support statement. |
| **OTQ-14** | What exclusive physical-memory ledger should every component report? | Existing tables differ and mix graphics, DMA, IPC/shared memory and reclaimable cache. | Define exactly-once page ownership, pinned/shared/reclaimable/free/reserved tags; reconcile existing envelope without double counting. | P0 for numeric caps; measured counters require later approved implementation. |
| **OTQ-15** | Which allocator, mapping, page size, address-space layout and paging/reclaim policy meet the target? | No implementation choice; LPAE optional; swap/compression/paging cost unknown. | Target CPU/MMU facts, workload/page-table model, memory pressure/recovery evidence. | P1 before freezing memory design; no numbers inferred from Linux/QEMU. |
| **OTQ-16** | How many processes/threads are needed initially, and which services may share a domain? | Twenty architecture responsibilities do not imply twenty processes; stacks/page tables/IPC have cost. | Define failure domains and same-workload memory/restart trade-off, including service count and bounded stacks. | P1 before process/driver architecture decision. |
| **OTQ-17** | What process/thread quotas and scheduling guarantees are needed for interactive Experience? | p99 targets are hypotheses; power/fairness/starvation behavior is not measured. | Workload, priority/CPU-budget policy, lock/priority-inversion model and later repeatable benchmarks. | P1 before scheduler policy or responsiveness claim. |
| **OTQ-18** | What is the IPC contract and shared-memory ownership/revoke model? | Copy vs ring/shared pages, timeout/cancel/backpressure, stale handles and restart semantics remain open. | Versioned schemas and ownership rules, then comparable in-process/copy/shared-buffer benchmarks and fault tests. | P1 before ABI/driver/service development. |

## 4. P1 — drivers, display, storage and security contracts

| ID | Open question | Why unresolved / affected decisions | Evidence or decision needed | Gate |
|---|---|---|---|---|
| **OTQ-19** | For each first driver, is DMA constrained by an active IOMMU/SysMMU, bounce buffers or only trusted-domain policy? | GT-I9300 public device trees mention some System MMUs; they do not prove every bus master is covered or enabled. | Map requester → translator → memory range, coherency, abort/reset and firmware. | P1 before claiming driver isolation; per-controller physical evidence required. |
| **OTQ-20** | Which drivers are boot-critical, and what are their lifecycle/failure contracts? | Console, storage, timer and display dependencies differ; crashes may leave DMA active. | Dependency list, MMIO/IRQ/clock/reset/power, timeout/abort, restart/degraded behavior and safe fallback. | P1 before driver placement or boot/service DAG. |
| **OTQ-21** | How does first-image scanout work on an exact board? | Retained framebuffer unknown; FIMD/panel path needs clocks, power, reset, timing and DMA-safe buffer. | Exact handoff or primary panel/controller documentation, format/pitch/alignment, cache/fence and safe enable path. | P1 before physical first-pixel claim; QEMU only checks virtual rendering. |
| **OTQ-22** | What is the minimum software graphics and input stack? | Renderer, present service, compositor, fonts, touch/keyboard path and accessibility are separate responsibilities. | Define first pattern vs interactive frame vs Level B Experience; frame-buffer count, max dimensions and no-GPU fallback. | User can approve scope; numerical latency and device path P1/physical. |
| **OTQ-23** | Which storage durability guarantee is promised after write/flush/rename/update? | eMMC FTL hides physical NAND; no MEILIS persistent storage or eMMC measurements exist. | Transaction semantics, power-loss fault-injection design, flush ordering and exact-media testing later. | P1 before filesystem family/recovery claims. |
| **OTQ-24** | Are system, app and user data on separate logical stores/partitions, and what if no rollback slot exists? | Filesystem proposal describes classes; old bootloaders may not expose A/B or spare capacity. | Logical layout independent from hardware partition assumptions; recovery/data-preservation requirement. | P1 before updater/install format; exact SKU required for slot claims. |
| **OTQ-25** | Which user data are encrypted, where are keys rooted, and how can users recover them offline? | Checksums, signatures and encryption protect different properties; no key hierarchy exists. | Threat model, key derivation/storage/recovery/reset, accepted loss mode and reviewed primitives. | P1 before encryption or “secure data” claim. |
| **OTQ-26** | Who controls app/package/system signing and key revocation? | Builder, Store, Package and release signing roles can become one trust domain if unspecified. | Separate build/review/signing/runtime roles, offline local installation, revocation freshness and recovery. | P1 before packages, Store or updates. |
| **OTQ-27** | Which user-visible permissions and capability types exist, and how are they attenuated/revoked? | Capability model has concepts, not object ABI; sensor, file, display, radio and inter-app grants differ. | Rights vocabulary, delegation, stale-handle/restart semantics, audit/privacy and consent UI. | P1 before app ABI/security policy. |
| **OTQ-28** | How do app and service crashes preserve workspace and revoke device/data access? | OS process exit does not necessarily abort DMA or finish FS transaction. | Define crash ordering, mapping revocation, hardware quiesce, FS commit/repair and restart limits. | P1 before production isolation/recovery claim. |

## 5. P1/P2 — applications, profiles, ecosystem and device qualification

| ID | Open question | Why unresolved / affected decisions | Evidence or decision needed | Gate |
|---|---|---|---|---|
| **OTQ-29** | Is the native app payload AOT, bytecode, hybrid, or later? | Native AOT and portable runtime trade different binary, memory, startup and validation costs. | Selected sample apps and comparable per-ISA memory/startup/security results after ABI/toolchain research. | P1 before application ABI freeze; not needed for this workshop. |
| **OTQ-30** | What is the exact `.meilis` internal kind/schema/migration rule? | Workspace vs Package/System conflict; no persisted prototype schema needs byte-for-byte preservation, but user intent still matters. | User naming direction, bounded parser format, canonical signing, migration, file handler and install confirmation policy. | Naming user decision now; bytes/trust P1. |
| **OTQ-31** | What does each install preset/template enable by default? | Names are known; apps, services, per-user/device scope and mutability are not. | User scenarios and profile-composition rules; verify no persona changes authority. | P1 before profile schema. |
| **OTQ-32** | What does deterministic Adaptive Core do when evidence is incomplete or contradictory? | `unknown`, `unsupported`, `partial` and `failed` are different; profile confidence/key/freshness undefined. | Provenance vocabulary, conflict resolution, stale profile and safe default policy. | P1 before catalog or auto-configuration. |
| **OTQ-33** | Is Locate a separate named service, part of Connect, or a provider API? | Appears in Stage 0/0.1/0.6 diagram but not the Stage 0.6 twenty-layer list. | Assign owner, permission API and offline/age/precision semantics; no raw modem/Wi-Fi scan by apps. | P2 for local Lite; P1 before location service. |
| **OTQ-34** | Which functions belong to Connect versus local telephony/system services? | Calls/SMS are handset/modem functions; pairing/file transfer/notification sync are cross-device features. | Feature taxonomy, target host OS APIs, per-feature consent and revocation. | P2; does not block local boot. |
| **OTQ-35** | What Android/Windows compatibility level, if any, is useful? | APK/PE parsing is not runtime compatibility; no target app matrix/API level exists. | Named application/API list, per-tier memory and support lifecycle. | P2; research objective is already approved, not execution support. |
| **OTQ-36** | Which physical device is user-owned/available and recoverable? | GT-I9300/GT-I8160/512-MiB candidates are research only; no unit, SKU or restore route established. | User confirmation, exact unit identity/firmware/boot state, stock restore evidence and separate action approval. | P1 before any physical work; MAD-018/ADR-025 remain blocked. |
| **OTQ-37** | Which maintenance/security lifetime can each tier and device receive? | Legacy firmware/security support, Store governance, radio blobs and recovery key lifecycle are not decided. | Support policy, update/revocation pathway and end-of-support behavior by exact profile. | P2 before product support claims/public distribution. |
| **OTQ-38** | What qualifies a target as Engineering Boot, first pixel, Minimal Experience or Comfortable Lite? | Existing A/B/C gates exist but targets and product language remain proposals. | User-accepted gate definitions plus logs/build identity; physical tests for touch/display/storage/power/512-MiB claims. | User can approve terms; results require later evidence. |

## 6. Decision/evidence order

1. **User direction first:** local Lite vs full phone; profile axes; `.meilis` high-level meaning; Kernel/Core terminology; software-rendering fallback; Mind constraints.
2. **Design before implementation:** bootstrap/authority DAG; trust-state vocabulary; memory ledger; process/service granularity; IPC/driver/DMA rules; app permission and package trust boundaries.
3. **Per-target research:** exact boot path, supported CPU features, memory/reservations, panel/storage/radio and restore.
4. **Only after separate approvals:** virtual prototypes for functional contracts and failure paths; physical tests only with exact user-approved device and recovery plan. Do not use QEMU timing as phone evidence.
5. **Claim gate:** no “512-MiB comfortable”, full smartphone, verified boot, broad device support or package compatibility claim without its stated evidence.

No action in this backlog grants permission to choose a compiler seed, implement a kernel, build an image, install tools, run an experiment, or write device storage.

