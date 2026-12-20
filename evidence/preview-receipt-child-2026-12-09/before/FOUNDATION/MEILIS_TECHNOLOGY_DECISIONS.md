# MEILIS ZERO — technology and architecture decision register

**Date:** 2026-12-01  
**Status:** the strategic “independent platform” objective is user-directed; technical choices below remain proposals, hypotheses or open decisions.

## 1. Decision table

| ID | Topic | Current Stage 0 position | Status |
|---|---|---|---|
| **Z-001** | Product foundation | MEILIS-owned architecture, specifications, implementation and artifacts; no Linux distro, Android fork, shell-over-OS or modified foreign kernel as product foundation. | **Strategic direction set by user** |
| **Z-002** | LEGACY FIRST | Start by designing for ARMv7-A / 512 MiB, then 768 MiB and 1 GiB; ARM64 and x86-64 follow. “Comfortable” is unverified until physical measurements. | **Product requirement; usability unproven** |
| **Z-003** | System language | Investigate MEILIS Language as a new language for kernel, drivers, services and apps. No final semantics, compiler implementation language, host language or target ABI chosen. | **Research objective** |
| **Z-004** | Compiler | Own compiler, codegen, assembler/linker and build system are long-term goals. Use a staged, replaceable Stage 0 seed and independent verification; no permanent LLVM/GCC dependency accepted yet. | **Direction; bootstrap choice open** |
| **Z-005** | Kernel architecture | Study monolithic, microkernel and hybrid/resource-authority models. Candidate: small authority-enforcing kernel with profile-driven device services and measured fast-path exceptions. | **Architecture proposal; requires user review** |
| **Z-006** | Implementation language for kernel | Rust remains one comparator only. Stage 6.6’s “Rust-based kernel” direction is superseded as a language selection by this Stage 0 instruction. | **Open** |
| **Z-007** | Boot | Own MEILIS boot stages and image/handoff/recovery design after whatever ROM/OEM/UEFI boundary the target exposes. Existing boot firmware cannot be assumed replaceable. | **Design proposal; per-device feasibility open** |
| **Z-008** | Hardware discovery | Validated DTB/ACPI/UEFI/bus facts + signed profile catalog + deterministic compatibility rules. | **Design proposal** |
| **Z-009** | Driver placement | Decide per driver using latency, fault domain, DMA/IOMMU, memory and recovery evidence; no blanket “all userspace” or “all kernel”. | **Open policy with evaluation criteria** |
| **Z-010** | Filesystem | Define and implement MEILIS on-disk format after crash-consistency/wear/performance study. Borrow no code/format automatically; standards and concepts can be studied. | **Goal; format open** |
| **Z-011** | Graphics | MEILIS-owned compositor/Experience and software 2D fallback; hardware GPU optional per qualified profile. | **Design direction; API/backend open** |
| **Z-012** | Application runtime | Native MEILIS ABI first; optional APK/Windows compatibility is separate and non-core. | **Proposed priority** |
| **Z-013** | `.meilis` meaning | Prior concept: magnetic-canvas workspace/document. New request: app package `.meilis`. Candidate reconciliation: one typed container with a strict internal kind (`workspace` or `package`); do not execute based on suffix. | **Requires explicit user approval** |
| **Z-014** | User profiles | System tiers Lite/Standard/Advanced are separate from persona/profile labels Minimal/Standard/Personal. Prototype Simple/Kids/Creator/Developer are historical UI presets. | **Needs product naming confirmation** |
| **Z-015** | Security crypto | Own permission/trust/update architecture, but use reviewed cryptographic primitives/standards rather than inventing algorithms. | **Safety recommendation** |
| **Z-016** | Linux | Research, comparison, temporary host/testing environment or fallback for portable components; not the product kernel/platform foundation. | **Strategic boundary set by user** |
| **Z-017** | Stage 6.5 | No report, matching Worklog entry or `output/images` files found in current project. Latest documented runtime test is Stage 6.4. | **Observed repository state** |
| **Z-018** | Current prototype | macOS Rust/egui app and OS Builder remain prototypes/tools, not the kernel, Runtime or definitive UI stack. | **Confirmed project boundary** |

## 2. `.meilis` and profile conflict resolution

`.meilis` cannot be treated simultaneously as a single opaque workspace serialization and a blindly executable package. The proposed unified-container design separates:

- header magic, version, kind discriminator and bounded parser;
- `workspace` payload, opened as data in Experience;
- `application-package` payload, signature-checked, permission-reviewed and installed only after explicit user action;
- different signing/trust rules for documents and executable artifacts.

Alternatively, reserve `.meilis` for the workspace and choose a different app suffix. User decision required before format compatibility or file association is implemented.

Similarly, Lite/Standard/Advanced resource tiers and Minimal/Standard/Personal persona profiles should be distinct namespaces. Historical prototype personas are not automatically migrated or security roles.

## 3. Explicit non-decisions

- No final MEL syntax/type system, compiler host language or Stage 0 seed.
- No LLVM, GCC, Rust, C, C++, Redox, seL4, MINIX or Linux kernel implementation dependency.
- No microkernel/monolithic/hybrid final selection; Stage 0 candidate needs measurement and review.
- No universal binary/device support promise.
- No bootloader unlock/flash, physical phone selection, Android or Windows compatibility promise.
- No formal memory/latency/power number is a measured MEILIS result.

## 4. Review questions for the user

1. Approve a typed `.meilis` container for both workspace data and app packages, or keep those formats separate?
2. Are Minimal/Standard/Personal UX personas intended to replace or coexist with the old prototype personas?
3. What baseline user scenarios define “comfortable Lite” (canvas resolution/frame rate, number of apps, network, storage)?
4. Is proprietary firmware acceptable for selected 2012 hardware if clearly identified, or is a free-firmware-only requirement intended?
5. Should Android APK support be a long-term optional compatibility environment, or a prioritized product requirement?
6. Should Windows support target selected old x86 apps, source/API ports, or remain exploratory only?
7. Is a temporary bootstrap compiler/toolchain on macOS acceptable if it is not shipped and has a removal/reproducibility plan?
8. Which exact device, if any, is already owned as test-only hardware? No device action is authorized by Stage 0.

## 5. Sources

- [`MEILIS_ZERO_VISION.md`](MEILIS_ZERO_VISION.md)
- [`MEILIS_LANGUAGE_DESIGN.md`](MEILIS_LANGUAGE_DESIGN.md)
- [`MEILIS_RUNTIME_DESIGN.md`](MEILIS_RUNTIME_DESIGN.md)
- [`MEILIS_KERNEL_DESIGN.md`](MEILIS_KERNEL_DESIGN.md)
- Historical Stage 6.6 register: [`ARCHITECTURE/KERNEL/MEILIS_KERNEL_DECISIONS.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_DECISIONS.md).
