# MEILIS — Stage 0.8 historical reconciliation

**Stage:** 0.8 — historical audit and decision preparation  
**Date:** 2026-12-01  
**Status:** reconciliation of dated research and status records. No past document, source register or decision status is changed by this note.

## 1. Purpose and evidence rule

This note reconciles the historical `ARCHITECTURE/` research branch with the current `FOUNDATION/` direction and checks Stage 0.7’s decision accounting. It distinguishes:

- **Current product requirement:** a scope expressly stated by the user and, where applicable, recorded as `APPROVED` in the Stage 0.1 register.
- **Historical proposal:** a recommendation valid for discussion at its date, not automatically a current selection.
- **Superseded recommendation:** a past direction displaced as the current product choice; its documents and valid measurements remain historical evidence.
- **Measured evidence:** only what the named configuration actually observed.

No separate report/file formally titled `STAGE_6_5_*.md` was found. However, the Worklog contains a **“MEILIS Lite: архитектурное исследование”** entry between Stage 6.4 and Stage 6.6, and the four `ARCHITECTURE/MEILIS_LITE_*.md` documents were created for that research branch. The branch must be reviewed; it must not be erased by the absence of a numbered Stage 6.5 completion report. Conversely, these documents are not evidence of physical MEILIS tests or a formally approved Stage 6.5 architecture.

## 2. Historical Lite architecture branch

### Materials found and what they proposed

| Historical material | Main proposal at the time | What remains useful | Current reconciliation |
|---|---|---|---|
| [`MEILIS_LITE_ARCHITECTURE.md`](../ARCHITECTURE/MEILIS_LITE_ARCHITECTURE.md) | Continue a Linux kernel + minimal Buildroot userland for near-term Lite investigation; MEILIS services above it. | It explicitly separates one ecosystem from profiles, calls 512/768/1-GiB buckets test classes, preserves Mind-free local work, and records the exact limitations of Linux/QEMU memory observations. | “Use Linux as the immediate product base” is **SUPERSEDED** by the later independent own-OS direction and current user constraint. Linux build/boot and accounting facts remain valid only for their exact guest/configuration. |
| [`MEILIS_LITE_GRAPHICS.md`](../ARCHITECTURE/MEILIS_LITE_GRAPHICS.md) | Compare Weston/Pixman + DRM/KMS, direct DRM/KMS buffers, LVGL DRM, fbdev and optional Mesa/Lima. | Software 2D as fallback, bounded buffers, GPU/display separation, first-pixel requirements, accessibility and realistic 512-MiB uncertainty. | Linux-specific component choices (Weston, Wayland, DRM/KMS, Pixman, LVGL DRM, Lima) are **research comparators**, not selected MEILIS OS dependencies. Re-investigate the same layering for an own stack; do not treat QEMU CLCD failure as phone display evidence. |
| [`MEILIS_LITE_CORE_RUNTIME.md`](../ARCHITECTURE/MEILIS_LITE_CORE_RUNTIME.md) | Reuse Linux primitives for the near-term experiment; Core as a compact set of user-space services; Unix-domain sockets as initial IPC candidate; conditional Linux UID/namespaces/seccomp/Landlock/cgroups. | Service minimization, process failure/restart concerns, optional Mind/Connect, careful Linux memory accounting and the warning that OS service counts are not QEMU measurements. | Linux PID 1, Unix sockets, Linux namespaces, seccomp, Landlock, cgroups and Linux service APIs cannot be inherited as MEILIS contracts. They remain implementation comparators. The product-level Core/Kernel boundary must be reconciled with C-06, not copied from the Linux runtime model. |
| [`MEILIS_LITE_SECURITY_PACKAGES.md`](../ARCHITECTURE/MEILIS_LITE_SECURITY_PACKAGES.md) | Buildroot image-first system base for Linux Lite; consider Linux repositories/packages, Android runtime/container, signed updates and RAUC-like slots later; `.meilis` workspace-only. | Threat assets, least authority, offline installation/update requirements, system/user-data separation, signing-role separation and caution that package names/signatures are not security by themselves. | Buildroot image-first as product base, Linux package managers, Waydroid/Android container, Landlock/cgroup mapping and RAUC integration are **SUPERSEDED or conditional research**, not adopted MEILIS architecture. Workspace-only `.meilis` conflicts with later package request and remains unresolved. |

### What the Lite branch actually measured

- Stage 5.9 is a successful **Buildroot/Linux image build**; it did not itself prove a QEMU boot.
- Stage 6.2–6.4 are **Linux 6.18.7 on QEMU VExpress A9** observations. The minimal Stage 6.4 guest reported `MemTotal=505,016 KiB` and idle `MemAvailable≈472.67 MiB` after its own init/services/root shell.
- Those measurements do **not** estimate a MEILIS kernel, graphics stack, physical phone, 512-MiB carve-outs, application workload, eMMC, battery, modem or performance on Cortex-A9 silicon.
- The graphics document explicitly notes a QEMU CLCD initialization failure. The Linux guest work is not evidence that a display worked.

The Lite research branch’s *questions and constraints* remain useful; its Linux-specific implementation path is not a product foundation.

## 3. Stage 6.6: scope, recommendation and later status

### Complete Stage 6.6 document set checked

The `ARCHITECTURE/KERNEL/` branch contains these ten Stage 6.6 architecture documents, plus its Worklog entry:

1. [`MEILIS_KERNEL_VISION.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_VISION.md)
2. [`MEILIS_KERNEL_DECISIONS.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_DECISIONS.md)
3. [`MEILIS_KERNEL_ARCHITECTURE.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_ARCHITECTURE.md)
4. [`MEILIS_BOOT_ARCHITECTURE.md`](../ARCHITECTURE/KERNEL/MEILIS_BOOT_ARCHITECTURE.md)
5. [`MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md)
6. [`MEILIS_KERNEL_DRIVER_FRAMEWORK.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_DRIVER_FRAMEWORK.md)
7. [`MEILIS_KERNEL_SECURITY_MODEL.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_SECURITY_MODEL.md)
8. [`MEILIS_HARDWARE_ADAPTIVE_ARCHITECTURE.md`](../ARCHITECTURE/KERNEL/MEILIS_HARDWARE_ADAPTIVE_ARCHITECTURE.md)
9. [`MEILIS_KERNEL_IMPLEMENTATION_ROADMAP.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_IMPLEMENTATION_ROADMAP.md)
10. [`MEILIS_KERNEL_RISK_REGISTER.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_RISK_REGISTER.md)

No kernel source/project, toolchain setup or experiment was part of that stage; its roadmap says all steps were future work.

### What Stage 6.6 actually proposed

- **K-DEC-001:** the Stage 6.6 Worklog records a direct user instruction at that time for an own **Rust-based** MEILIS Kernel and says Linux is not required as the product foundation. This is historical user direction and must not be hidden.
- **K-DEC-003 / Kernel Vision:** recommends a capability-oriented, **microkernel-first modular hybrid**: a small mechanism kernel; services and most drivers in user space; measured, reviewed in-kernel fast paths only if needed.
- **Architecture documents:** describe mechanisms (VM, scheduler, IRQ, IPC, capabilities), per-driver authority, stable interfaces, software graphics fallback, boot/profile contracts and service boundaries.
- **Memory document:** the 512/768/1,024-MiB envelopes are expressly hypotheses. Graphics/service/driver costs, process count, power and physical behavior were not measured for MEILIS.
- **Risk/security/driver documents:** correctly warn that Rust is not proof of system security; userspace drivers do not contain unrestricted DMA; OEM trust and recovery are per-device; QEMU does not establish phone support.

The microkernel-first hybrid recommendation relied on *structural* expectations—smaller privileged TCB, service restart and modular drivers—balanced against explicit but unmeasured IPC, RAM, context-switch, power and driver-availability costs. It did not have same-workload MEILIS benchmarks or physical ARMv7 results, and Stage 6.6 itself labels the family recommendation as requiring user approval.

### Current treatment—not erasure

| Stage 6.6 statement | Historical truth | Current treatment |
|---|---|---|
| Rust-based own kernel (K-DEC-001) | Recorded as a direct user strategic instruction at Stage 6.6. | **SUPERSEDED as a current language selection** by later Stage 0 instructions and the present explicit constraint not to treat Rust as selected. Own-kernel/product independence remains a strategic goal (MAD-002); implementation language remains blocked (MAD-008). |
| Microkernel-first modular hybrid (K-DEC-003) | OpenCode recommendation; source says user approval required. No ADR approval or benchmark. | **SUPERSEDED as the active default recommendation**, not rejected as a candidate. Kernel family remains blocked (ADR-001 `PROPOSED`; MAD-012 `BLOCKED`). |
| Linux as comparison/fallback or host adapter | Research and possible adapter discussion. | Allowed only as research/interop or an explicitly approved non-foundation adapter; not the MEILIS OS base. Linux results remain scoped to tested Linux configurations. |
| Capability/resource authority | Cross-cutting rights model described around memory/CPU/IPC/IRQ/devices. | Still a potentially useful **authority model**, not a kernel type and not a selection. It can be layered over multiple families; it does not specify the VM, scheduler, process granularity or driver placement by itself. |

Rust cannot be treated as chosen now because a later instruction explicitly says not to choose a language, MAD-008 remains `BLOCKED`, and Stage 0 design documents mark Rust as a comparator. Its Stage 6.6 history remains visible; it is not silently rewritten into “never requested.”

## 4. Stage 0.7 reconciliation and corrections

### Checks completed

- Verified all **27** Stage 0.2 ADRs against `MEILIS_ARCHITECTURE_DECISION_REVIEW.md`: 25 are source-`PROPOSED`, ADR-007 and ADR-025 are source-`BLOCKED`; none is `APPROVED`.
- Verified the Stage 0.6 A/B/C assessment covers all 27 ADRs. A/B/C is readiness, not a source status. An `A`/reviewable product question does not promote a `PROPOSED` or `BLOCKED` record.
- Verified all **32** Stage 0.7 workshop IDs FD-01…FD-32 and all **38** technical questions OTQ-01…OTQ-38; the priority labels P0/P1/P2 are present.
- Verified MAD-001…022 against the Stage 0.1 register: eight exact-scope `APPROVED`, five `PROPOSED`, six `BLOCKED`, three `REJECTED`; no `EXPERIMENTAL` item.
- The Stage 0.7 matrix had not previously included a complete, explicit row-by-row ADR/MAD crosswalk. This is a **coverage omission**, not a changed status. A full status/readiness crosswalk has now been added in Section 8 of [`MEILIS_FUNDAMENTAL_DECISION_MATRIX.md`](MEILIS_FUNDAMENTAL_DECISION_MATRIX.md).
- The Stage 0.7 audit had phrased Stage 6.5 simply as “not located.” That lost the intermediate Lite research branch recorded in Worklog. Its new wording distinguishes **no standalone numbered completion report** from the four substantive Linux-dependent Lite research documents. No Stage 6.5 test result is inferred.

### Status/promotion audit

No `PROPOSED`, `BLOCKED` or `REJECTED` source entry was promoted. In particular:

- `MAD-001…005`, `MAD-009`, `MAD-014`, `MAD-016` retain only their existing strategic/name/research scopes.
- `MAD-006/011/013/015/017` remain `PROPOSED`.
- `MAD-007/008/010/012/018/019` remain `BLOCKED`.
- `MAD-020/021/022` remain `REJECTED` guardrails.
- Stage 0.2 ADR status remains 25 `PROPOSED`, two `BLOCKED`; readiness A/B/C and “can be discussed now” language are not approvals.

The only Stage 0.7 files corrected were new Stage 0.7 documents. No historical register, `ARCHITECTURE/` document or past Worklog entry was edited.

## 5. Historical material still useful for later research

- **Workload and evidence discipline:** distinguish Engineering Boot, first MEILIS pixel, Minimal Experience and Comfortable Lite; keep QEMU, Linux, community-port and physical MEILIS evidence separate.
- **Low-memory design concerns:** per-service stacks, page tables, pinned buffers, cache overlap, process granularity, software-renderer cost, optional services and OOM/recovery matter independently of kernel family.
- **Graphics layering:** software renderer, compositor, scanout/framebuffer, display controller, panel, touch and optional GPU are separate layers. Linux graphics stacks offer comparison vocabulary, not adopted APIs.
- **Security properties:** least authority, explicit user permissions, no Mind root, offline verification, signing-role separation, fail-closed behavior and no false verified-boot claims remain relevant product principles. Linux mechanisms (UID, namespaces, seccomp, Landlock, cgroups) are not MEILIS contracts.
- **Storage/update concerns:** distinguish app package, system image, user Workspace and physical boot slot; do not assume A/B rollback on old devices.
- **Risks:** old bootloader lock, proprietary firmware, DMA without SMMU, battery/eMMC age, driver availability, feature support and recovery remain open.

### Items that require renewed research before current implementation decisions

1. Own Kernel/Boot/Runtime contract alternatives, not a Linux-derived assumed API.
2. Exact ARMv7 physical-address, MMU, timer, IRQ, cache/SMP and DMA maps for a selected profile.
3. Software rendering/display/input path and per-layer memory, including the first MEILIS-generated pattern versus an interactive Experience.
4. Security bootstrap authority, capabilities, revocation, package keys and recovery in a device boot chain that may be unverified.
5. Persistent storage durability and update rollback for actual media/boot layouts.
6. Applicability of any Linux-comparator mechanism to an independently implemented MEILIS service; no named Linux component becomes a product dependency without a separate decision.

## 6. History boundary

The record that Rust was requested at Stage 6.6, the Lite Linux/Buildroot recommendation, and the later Stage 0–0.8 non-selections are all preserved. “SUPERSEDED” in this note describes current relevance; it does not change the source document’s wording or turn a recommendation into a rejected user decision.

