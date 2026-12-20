# MEILIS — architecture decision readiness

**Stage:** 0.6 preparation for user architecture review  
**Date:** 2026-12-01  
**Status:** recommendations and readiness assessment only. Existing ADR/MAD statuses remain unchanged; this document is not an approval or implementation authorization.

## 1. How to read readiness

- **A — ready for a bounded user decision:** current product/research basis is enough to choose a direction or requirement. Approval still requires the user's explicit decision. Any detailed protocol, implementation, target or quantitative claim may remain open.
- **B — needs additional research/design:** the concept is clear enough to work on, but alternatives, threat model, interface or resource analysis are incomplete.
- **C — premature until prototype/physical evidence:** a defensible decision depends on measured end-to-end behavior, a failure/recovery test, or exact-device/boot-chain evidence. This stage ran none.

`Current ADR status` below reproduces the Stage 0.2 Architecture Decision Review, not the Stage 0.1 MAD register. **No row is changed to APPROVED here.** A proposal can be ready for user review while still being `PROPOSED` or `BLOCKED`.

## 2. Executive readiness result

- Existing, explicit product-direction approvals remain: independent product and own-platform goal, LEGACY FIRST test classes, one resource-tiered ecosystem, requested naming directions, investigation of MEL and filesystem, and compatibility research. They do not approve implementations.
- **Most decision-ready proposals:** separate resource/install/persona axes; keep a capability-limited local Lite workload distinct from a full-smartphone claim; software rendering as the minimum display fallback with GPU optional; deterministic evidence-based hardware matching and advisory-only Mind; defer APK/Windows compatibility from Lite; host-first Builder/Studio and Store late/optional; settle the user-facing `.meilis` type conflict.
- **Not ready for kernel selection:** no MEILIS kernel measures, no authorized architecture prototype, no physical Cortex-A9/512-MiB test, no per-driver DMA isolation map and no first-pixel or service-restart data.
- **Recommended architecture direction (proposal only):** a capability/resource-authority model around a minimum kernel mechanism boundary, a user-space Core supervisor, separately mediated Security policy and per-driver placement by evidence. This is an **organizing model**, not a decision for microkernel, monolithic or hybrid implementation.
- **No exact boot/phone recommendation can be promoted:** GT-I9300 remains a Stage 0.4 conditional research candidate; ADR-025 and MAD-018 remain blocked for physical selection/action.

## 3. Stage 0.2 ADR readiness matrix (all 27)

| ADR | Current status | Readiness | Decision that could be reviewed / evidence still needed | Main dependency and risk |
|---|---|---:|---|---|
| **001 Kernel architecture family** | PROPOSED | **C** | Keep monolithic, microkernel, hybrid and other models open until same-workload measurements. Need latency/RAM/fault-recovery comparison. | ADR-002/013/020/027; family choice by ideology can miss Lite costs. |
| **002 Privileged kernel functions and driver placement** | PROPOSED | **C** | Approve only per-driver rules after exact MMIO/IRQ/DMA/IOMMU/latency/restart inventory; no blanket placement. | ADR-001/011/013/021; DMA may bypass process isolation. |
| **003 Own language vs. existing language** | PROPOSED | **B** | Confirm scope of MEILIS Language as research/long-term product goal vs. first-kernel prerequisite. Compare sustained compiler/toolchain cost. | MAD-009 is approved as research only; ADR-004–010. |
| **004 Minimum language subset** | PROPOSED | **B** | Define required kernel/service/app subset and conformance tests before syntax/implementation. | ADR-003/005/007/008; oversized language can delay first kernel. |
| **005 MEL syntax and core types** | PROPOSED | **B** | Compare alternatives through semantics, diagnostics, ABI and safety case; no grammar prototype was made. | ADR-003/004/006; migration/compatibility cost. |
| **006 MEL memory/concurrency safety** | PROPOSED | **B** | Specify lifetime, aliasing, interrupt/async and shared-memory rules; compare ownership/region/other models without selecting a language. | ADR-005/013; unsound safety model or hidden runtime cost. |
| **007 Stage 0 compiler seed language** | BLOCKED | **B** | Read-only compare seed options, provenance and replacement plan; specific seed/toolchain still requires explicit approval before setup/build. | ADR-003/004/008/010; trusting-trust and dependency lock-in. |
| **008 Compiler IR/backend** | PROPOSED | **B** | Define minimal target/codegen requirements and differential tests before selecting owned vs. temporary backend. | ADR-004/007/009; ABI/relocation/backend workload. |
| **009 Assembler/object/linker ownership** | PROPOSED | **B** | Agree on boundaries and staged replacement criteria; object/image format and linker layout need design. | ADR-008/011; invalid relocation/image can compromise boot. |
| **010 Build system bootstrap** | PROPOSED | **B** | Set provenance, offline inputs, reproducibility and host/target split before selecting orchestrator. | ADR-007–009; hidden host tools become permanent. |
| **011 Boot path and firmware boundary** | PROPOSED | **B** | The abstract rule “only after a permitted firmware handoff” is ready as a constraint; exact loader, image, trust and recovery path require per-SKU research. | MAD-018/ADR-025; OEM may refuse MEILIS or lack restore. |
| **012 Kernel system-call ABI** | PROPOSED | **B** | Draft stable, architecture-specific mechanism boundary only after object/capability and process model are clarified. | ADR-001/013/014/021; ABI is costly to change. |
| **013 Kernel-to-service IPC** | PROPOSED | **C** | Need comparable in-process/copy/shared-buffer test and memory/fault-recovery evidence before choosing protocol/fast path. | ADR-001/002/012/021; latency, revocation and DMA/cache risks. |
| **014 Application ABI / Runtime model** | PROPOSED | **B** | Decide API/lifecycle goals; defer native AOT vs. bytecode/hybrid commitment pending toolchain and per-tier costs. | ADR-003/012/015–017; ABI lock-in and 512-MiB runtime cost. |
| **015 `.meilis` extension and internal kind** | PROPOSED | **A** | User can resolve high-level workspace/package/system naming and “data never auto-executes”; exact container bytes/parsers still need Security design. | MAD-007; accidental execution/file-association confusion. |
| **016 Package manifest/version/integrity** | PROPOSED | **B** | Define requirements for target, ABI, permissions, hashes/signatures, revocation, canonicalization and bounded parsing. | ADR-015/021/025; signer/key trust and parser abuse. |
| **017 Resource/install/persona profiles** | PROPOSED | **A** | User can approve or revise the separate axes: Lite/Standard/Advanced; Minimal/Standard/Personal; Simple/Kids/Creator/Developer. | MAD-005/006; defaults, “Standard” collision and security-role confusion. |
| **018 Filesystem architecture family** | PROPOSED | **B** | Compare simpler journal/log/COW families with explicit crash and flash model before design selection. | MAD-014/ADR-019; FTL/flush and recovery guarantees unknown. |
| **019 Filesystem integrity/encryption/recovery** | PROPOSED | **B** | Agree on data-preservation/read-only recovery requirements; choose key/encryption approach only after threat/key-recovery model. | ADR-018/021; lost keys, power-fail corruption, flash wear. |
| **020 Legacy Lite graphics architecture** | PROPOSED | **A** | Direction “software 2D is baseline; GPU optional and profile-specific” can be reviewed now. Exact buffers/driver/backend/latency remain hardware gates. | ADR-002/027; first-pixel and touch performance unmeasured. |
| **021 Security boundary/trust/update authority** | PROPOSED | **B** | Review least-authority and kernel-enforcement principles; exact root policy, verified/unverified states, keys, rollback and recovery need boot evidence. | ADR-002/011/016/019/022/025; old OEM trust chain is unknown. |
| **022 Adaptive System and Mind authority** | PROPOSED | **A** | Direction “deterministic evidence-based matching; Mind advisory only and never grants/loads/signs” can be reviewed now. Driver activation protocol still needs Security/driver evidence. | MAD-013/ADR-002/021; false profile can grant unsafe device access. |
| **023 Android APK compatibility** | PROPOSED | **A** | User can confirm APK execution is not a Lite boot dependency and remains separately scoped research; no runtime/API level is chosen. | MAD-016/ADR-014; ART/framework cost and permissions. |
| **024 Old Windows app compatibility** | PROPOSED | **A** | User can confirm Windows compatibility stays outside Lite and requires a named app/API scope. | MAD-016/ADR-014; PE loading alone is not compatibility. |
| **025 First physical handset** | BLOCKED | **C** | No selection/action until user-owned test unit, exact SKU/revision, boot permission and independent stock restore evidence are established. | MAD-018/ADR-011; data loss, brick, battery/eMMC failure. |
| **026 SDK/Studio/Builder/Store sequencing** | PROPOSED | **A** | Direction “host-first Builder/SDK, Studio when APIs stabilize, Store late/optional” can be user-reviewed. | ADR-003/008/014/016; signing/governance not ready for public Store. |
| **027 Comfortable Lite baseline workload** | PROPOSED | **A** | User can choose staged local baseline (canvas, input, local storage/settings and one native app) versus requiring full phone features; numeric targets stay hypotheses. | Stage 0.3 and ADR-017/020/025; exact 512-MiB physical comfort remains C. |

## 4. Stage 0.1 MAD register crosswalk (all 22)

Statuses below are unchanged from `MEILIS_ARCHITECTURE_DECISION_REGISTER.md`. “Readiness” is this document's recommendation for the **scope** of a future user decision, not a new status.

| MAD | Current status | Readiness / interpretation |
|---|---|---|
| **001** independent product; no foreign kernel foundation | APPROVED | **A — already approved strategic constraint**; do not broaden beyond its wording. |
| **002** own kernel/platform/tooling direction | APPROVED | **A — already approved goal**, not a design/schedule approval. |
| **003** LEGACY FIRST classes | APPROVED | **A — already approved priority**; RAM/performance qualification remains unmeasured. |
| **004** one ecosystem with resource tiers | APPROVED | **A — already approved product structure**; tier details remain hypotheses. |
| **005** requested preset/template names | APPROVED | **A — names approved**; relationship/defaults are not. |
| **006** separate profile axes/editability | PROPOSED | **A — user can approve/revise** after review of the collision and implications. |
| **007** resolve `.meilis` conflict | BLOCKED | **A — high-level user-facing format role can be chosen**; exact schema/cryptography/update design remains B. |
| **008** permanent implementation language | BLOCKED | **B — compare MEL feasibility, target ABI and toolchain burden first**; no Rust/C selection. |
| **009** investigate MEILIS Language | APPROVED | **A — approved research goal only**, not a language implementation or semantics. |
| **010** Stage 0 seed compiler/language | BLOCKED | **B — compare trust/reproducibility and replacement cost**; any environment setup needs separate approval. |
| **011** temporary hosted toolchain | PROPOSED | **B — policy needs user decision and auditable bootstrap plan**. |
| **012** select kernel family | BLOCKED | **C — needs same-workload prototype/physical evidence** before final family selection. |
| **013** Resource Authority Kernel as organizing candidate | PROPOSED | **A — can be approved as a research organizing principle only**, not as a kernel family or driver-placement rule. |
| **014** investigate own filesystem | APPROVED | **A — research goal approved**; actual format/algorithm remains open. |
| **015** bounded journal + COW checkpoint candidate | PROPOSED | **C — do not approve as the format without crash/fault injection, RAM/wear and recovery evidence.** |
| **016** research APK/Windows compatibility | APPROVED | **A — research objective only**, no execution/compatibility promise. |
| **017** typed `.meilis` container | PROPOSED | **A — user can decide the high-level container direction**, while security/signatures/bytes remain open. |
| **018** exact test phone/select/unlock/flash | BLOCKED | **C — exact device, restore proof and separate authorization required.** |
| **019** proposed MEL-0 → ARMv7 QEMU experiment | BLOCKED | **C — keep blocked until dependencies and a separate experiment authorization are satisfied.** |
| **020** infer Stage 6.5 | REJECTED | Guardrail remains **REJECTED**; no evidence found to reopen it. |
| **021** claim comfort/support/compatibility without evidence | REJECTED | Guardrail remains **REJECTED**. |
| **022** existing Rust UI/Buildroot image is the OS foundation | REJECTED | Guardrail remains **REJECTED**. |

### A — bounded choices ready for user review

The following can be decided at **direction level** without claiming implementation or physical qualification:

1. Approve/revise the proposed Kernel vs. Core boundary in the next section.
2. Confirm resource tier vs. installation preset vs. persona as independent profile axes.
3. Define local Comfortable Lite separately from the full-smartphone feature claim; agree the basic local workload before numerical targets.
4. Decide high-level `.meilis` Workspace/Package/System naming while retaining separate data/executable semantics.
5. Confirm software-rendered 2D as a baseline capability and GPU acceleration as optional per-profile research.
6. Keep Mind advisory and optional; make hardware matching deterministic/evidence-backed.
7. Keep APK/Windows compatibility outside baseline Lite and maintain host-first Builder/Studio with Store late.

These are **not approvals from this document**. If the user accepts one, only the exact corresponding decision/register row should change through the project's normal approval process.

### B — research/design required before approval

- MEL feasibility/scope, language subset/types/memory model, compiler IR/backend, assembler/object/linker, build/bootstrap trust.
- Boot contract design beyond the already-agreed “only after a permitted firmware handoff”; verified/unverified trust model and image/recovery profile.
- Syscall and app/system ABI, IPC schemas, driver resource/revocation, resource and error semantics.
- Package manifest/signing/key lifecycle, `.meilis` byte-level format, filesystem family and encryption/key recovery.
- Service graph details, profile schema, security policy/bootstrap rules and feature-policy mappings.
- Concrete APK/Windows compatibility tier and tools/support lifecycle.

### C — evidence/prototype/physical gate

- Choose final kernel family or driver placement; quantify IPC/scheduling overhead vs. isolation.
- Finalize per-device DMA/IOMMU policy, SMP startup/coherency, timer/IRQ performance and physical memory map.
- Approve a production filesystem/update recovery promise after fault injection/flash evidence.
- Approve a specific phone; establish its stock restore path and boot permission first.
- Claim first pixel, touch latency, storage durability, power, Comfortable Lite, full smartphone or broad handset support only after exact-build and physical tests.

## 5. Proposed kernel and system model for review (not approved)

### Kernel recommendation

Carry forward the **capability/resource-authority model as the organizing principle**, while leaving monolithic, microkernel, bounded hybrid and other concrete implementation families open. The proposal is:

- Kernel owns a small, explicit machine-enforcement boundary: exception/trap, address-space/memory primitives, scheduling mechanism, timer/IRQ routing, IPC transport and capability/resource checks.
- Core is the **user-space supervisor/orchestrator** for service lifecycle, sessions, configuration and health. It is not the allocator, scheduler or a second privileged “Core kernel.”
- Security owns user policy/consent/audit; Kernel enforces rights even when Security is unavailable.
- Driver placement is per-driver: measured for RAM, latency, trust, restartability and DMA/SysMMU coverage. Without safe DMA containment, a driver remains explicitly trusted or unsupported.
- Service, app, network, filesystem, package and graphics policy stay outside the privilege core by default; a fast path requires a named workload, benchmark, threat analysis and removal/fallback rule.

**Why this is a useful proposal:** it directly separates authority and policy, supports isolated services where hardware permits and does not pretend the word “microkernel” solves RAM/latency/DMA. It fits the current product boundary without selecting a family. **What it does not prove:** that this is novel, faster, smaller, safer, implementable in a selected language, bootable on GT-I9300 or comfortable at 512 MiB.

### Core and Kernel ambiguity (preserve and resolve explicitly)

The top-level Worklog once describes Core broadly as “processes, resources, system services and component interaction.” The kernel designs assign execution/memory/scheduler/IPC mechanisms to Kernel; the Stage 0.1 review calls this C-06 and proposes Core as user-space bootstrap/service/session coordinator. Stage 6.6 diagrams also use Core for user-space policy. These historical wordings are not silently rewritten here.

**Recommendation for a new decision:** reserve **Kernel** for privileged mechanisms/enforcement; define **MEILIS Core** as the first user-space lifecycle coordinator; if “Core” remains an umbrella product name, explicitly split its kernel mechanism part from user-space Core services. A minimum signed/immutable boot policy must initialize authority before the Security service is ready; this bootstrap trust boundary is itself open.

## 6. Proposed security and application models

### Security/authority direction

- Hardware/ROM/OEM trust is external; report `verified`, `permitted-but-unverified` or `blocked` only when evidence supports the state.
- Kernel enforces memory isolation, scoped object handles, resource quotas, IRQ/MMIO grants, IPC validation and revocation. Security policy cannot override Kernel denial.
- Initial Core/Security bootstrap gets only a minimal bounded authority set. Sensitive grants fail closed when policy is unavailable; local recovery remains reachable.
- Applications receive no ambient device, raw physical memory, arbitrary filesystem or global input access. They request scoped permissions via Runtime/Security.
- Drivers get bounded resource maps and IRQs; DMA needs a verified per-requester IOMMU/SysMMU, bounce buffers or an explicit trusted classification; otherwise the capability is unsupported.
- Mind receives opt-in, scoped evidence and may submit an intent only. It cannot sign, install, flash, grant permissions, create code authority or bypass user confirmation.
- Package verification is offline-capable; installation does not execute content; Workspace parsing never executes code. Signing, key lifecycle, revocation, anti-rollback and recovery need separate policy and threat review.

### Application direction

Native apps should use a **versioned MEILIS Runtime/System Interface** rather than private kernel objects, undocumented compiler layouts or Linux syscall assumptions. The exact native code/portable payload model remains open. App domains should have scoped file, display/input, network/radio, camera/mic/location and inter-app rights plus measurable resource limits.

- Preserve the `.meilis` conflict instead of treating ADR-015 as approved. First decide the user-visible meaning/extension; then separately design magic/version/kind, signatures, parser bounds, migration and install/update semantics.
- APK execution is a separately approved compatibility project; metadata inspection, porting aid and Android Runtime/framework compatibility are different support levels.
- Windows compatibility likewise needs named application/API scope; a PE parser is not a Windows runtime.

### One ecosystem, three independent configuration axes

- **System tier:** Lite / Standard / Advanced describes qualified resource/feature ceiling.
- **Install preset:** Minimal / Standard / Personal describes initial app/setup choices.
- **User template:** Simple / Kids / Creator / Developer describes editable presentation defaults; not authority or parental control by itself.

One source/API ecosystem may build separate ARMv7, ARM64 and x86-64 images and exact board profiles. Lite cannot silently lose its minimum because Advanced/compatibility services are costly. Current RAM envelopes, default app lists, persona merge rules and full-smartphone-vs-local-Lite line remain unapproved.

## 7. Proposed development sequence and evidence gates

No dates and no implementation are authorized. Stage order may overlap in research, but target work depends on reviewed interfaces.

| Phase | Prerequisite/result | Verification and limitations | GT-I9300 / physical need | Key risks |
|---|---|---|---|---|
| 0. Requirements / readiness | User resolves Lite workload boundary, feature tiers, profile axes, `.meilis` high-level meaning, Core/Kernel terminology. | Cross-document review; verify no status promotion without approval. | None. | Conflicting “phone OS” vs local Lite acceptance; scope expansion. |
| 1. Boot trust/profile research | Exact target boot chain, image acceptance, RAM map, profile data, stock restore and recovery requirements identified. | Source review only initially; Linux boot docs are not MEILIS ABI. | Exact GT-I9300 needed to establish its real lock/firmware state; separate approval. | Locked chain, inaccessible DRAM init, untrusted handoff, data-loss. |
| 2. ABI/toolchain design | Boot record, CPU feature profile, kernel objects, capabilities, syscall/IPC, driver and app ABI drafts. | Written invariants and conformance plans before implementation; no seed chosen. | None for design; physical bus behavior later. | Interfaces frozen too early; toolchain trust and boot cycles. |
| 3. Own kernel entry / exceptions / timer | Approved language/seed/toolchain and boot contract. | QEMU can check functional entry, malformed records, exceptions/timer on a chosen virtual board; no phone firmware proof or silicon timing. | GT-I9300 only after permitted image path and recovery approval. | Toolchain absent/untrusted, CPU initial state mismatch, interrupt silence. |
| 4. Memory/process/IPC | Entry and feature baseline; memory map/exception path. | QEMU model tests for maps, isolation, IPC, failure paths; measure host/emulator separately. | Physical test needed for usable RAM/carve-outs, cache, DMA and responsiveness. | Corruption, race, stack/page-table budget, DMA exposure, IPC cost. |
| 5. Driver framework / first devices | Kernel resource model, profiles, authority and lifecycle semantics. | Virtual UART/block/IRQ models test protocol/failures; not target device support. | Actual profile for console, eMMC, FIMD, touch and power. | Missing manuals/blobs; unsafe DMA; unrecoverable device writes. |
| 6. Storage / filesystem | Stable block service, durability and key model. | Virtual block fault injection and checker/recovery tests; no eMMC FTL proof. | Physical eMMC and controlled power-loss/endurance evidence after approval. | User-data loss, write amplification, no rollback space. |
| 7. First pixel / input | Memory handles, IRQ/timer, display/input contracts and driver profile. | Virtual framebuffer/recorded inputs validate renderer; QEMU cannot validate AMOLED, MIPI, touch or power. | Exact GT-I9300 panel/touch path, only if boot/access allowed. | No retained framebuffer, controller/panel docs, DMA/coherency/latency. |
| 8. Services / Runtime / native app | Stable process, IPC, Security, FS and device service interfaces. | Service graph, permission tests, crash/restart, offline app launch; no APK compatibility inferred. | Physical tier for RAM, input, storage and thermal qualification. | ABI churn, privilege cycles, too many always-on daemons. |
| 9. Minimal Experience | Storage + display/touch or alternate input + Experience canvas + one native app. | Stage 0.3 Level B tests; QEMU is functional only, physical latency separately measured. | Exact profile for experience claims. | Font/compositor RAM, first-frame delay, canvas persistence and accessibility. |
| 10. Comfortable Lite and security qualification | User-approved Level C criteria, stable recovery/update, exact supported feature matrix. | Repeated stress, p50/p95/p99, OOM/data recovery, independent security review. | **Mandatory exact 512-MiB physical device**; GT-I9300's 1 GiB cannot qualify it. | Insufficient RAM, radio/power gaps, inaccessible/unsafe boot chain. |
| 11. Ecosystem expansion | Stable service/runtime APIs, package policy and support governance. | Builder/Studio release pipeline; Store only after key/revocation/moderation/legal plan. | Additional qualified device/ISA profiles. | Multi-target support matrix, Store supply-chain, compatibility commitments. |

Host-side Builder/Studio, language semantics, threat modeling, device-source research, storage failure model and visual workload definition can be designed in parallel. Do not begin conflicting implementations of an ABI or `.meilis` format before ownership/compatibility review.

## 8. Candidate new ADRs (not entered in the existing Register)

These are proposed additions for a future, explicitly approved ADR update. They are **not** decisions, and the old Register remains untouched.

| Candidate ID | Proposed title | Why it is missing / decision boundary | Dependencies |
|---|---|---|---|
| **MEILIS-ADR-028** | Kernel, Core and bootstrap supervisor boundary | Turn C-06 into one normative ownership/startup DAG: privileged mechanisms vs. user-space supervisor/policy, initial authority seed, and fail-closed startup. | ADR-001/002/011/012/021; Component Boundaries; MAD-013. |
| **MEILIS-ADR-029** | Capability object, delegation and revocation semantics | Specify unforgeable handles, rights attenuation, transfer, generation/revocation, resource quotas and audit events independently of kernel family. | ADR-002/012/013/021/022; candidate kernel/security model. |
| **MEILIS-ADR-030** | Driver trust and DMA isolation classes | Establish per-driver profile states: IOMMU/SysMMU-confined, bounce-buffer, explicitly trusted or unsupported; include crash/IRQ/MMIO/power/restart rules. | ADR-002/008/011/021/022/025; exact hardware inventory. |
| **MEILIS-ADR-031** | Boot trust-state and recovery profiles | Define `verified / permitted-but-unverified / blocked`, how a profile records provenance, and what recovery/update claims each state permits. | ADR-011/016/019/021/025; exact boot-chain and restore evidence. |

These candidate ADRs overlap some existing topics but sharpen missing cross-cutting contracts; a future decision review should first determine whether to extend the existing ADRs instead of creating duplicates.

## 9. Stage 0.6 contradictions and limits to preserve

1. **Core meaning / TCB:** Worklog's broad Core description vs. Kernel mechanism boundary vs. Core supervisor in component documents. Stage 0.1 C-06 is a clarification proposal, not approval.
2. **Rust / microkernel-first:** Stage 6.6 records Rust and microkernel-first modular hybrid recommendations. Stage 0/0.1 and current user request make them non-selections. Keep them as historical candidates.
3. **`.meilis`:** workspace/document vs. native Package/System conflict remains blocked/proposed. This architecture preserves data/code separation but chooses no suffix/container.
4. **Profiles:** Stage 0.1 profile separation is a proposed reconciliation; the current labels and their defaults are not formally approved.
5. **Comfortable Lite:** local canvas/app experience can be capability-limited, while full-smartphone claims require calls/SMS/network/audio. User still must determine the acceptance boundary.
6. **Memory envelope:** Stage 0.1 and Stage 0.3 partition some categories differently. Values are hypotheses, not a single adopted budget.
7. **GT-I9300:** Stage 0.4's conditional bring-up recommendation coexists with MAD-018 / ADR-025 `BLOCKED`. There is no contradiction if “candidate” is not promoted to “selected/authorized.”
8. **Stage 6.5:** report remains not located. Stage 0 snapshots, date/header statements and “latest” wording are dated context, not evidence that Stage 6.5 exists.
9. **Linux/Buildroot:** successful Buildroot build and Linux/QEMU boot are valuable research evidence, not the MEILIS kernel/system. No Linux or Rust product foundation follows from them.

## 10. Sources and project records

- [`WORKLOG.md`](../WORKLOG.md) and [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md).
- All existing Stage 0–0.5 architecture, product, device, memory, boot and decision documents under this directory.
- [`ARCHITECTURE/KERNEL/MEILIS_KERNEL_DECISIONS.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_DECISIONS.md), [`MEILIS_KERNEL_ARCHITECTURE.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_ARCHITECTURE.md), [`MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md), [`MEILIS_KERNEL_SECURITY_MODEL.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_SECURITY_MODEL.md), [`MEILIS_KERNEL_RISK_REGISTER.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_RISK_REGISTER.md) — Stage 6.6 proposals and risks; Rust/microkernel recommendation remains superseded as a selection.
- [`MEILIS_LITE_ARCHITECTURE.md`](../ARCHITECTURE/MEILIS_LITE_ARCHITECTURE.md), [`MEILIS_LITE_CORE_RUNTIME.md`](../ARCHITECTURE/MEILIS_LITE_CORE_RUNTIME.md), [`MEILIS_LITE_SECURITY_PACKAGES.md`](../ARCHITECTURE/MEILIS_LITE_SECURITY_PACKAGES.md), [`MEILIS_LITE_GRAPHICS.md`](../ARCHITECTURE/MEILIS_LITE_GRAPHICS.md) — older Linux-default research context, not product foundation.
- [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md), [`STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md), [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md).
