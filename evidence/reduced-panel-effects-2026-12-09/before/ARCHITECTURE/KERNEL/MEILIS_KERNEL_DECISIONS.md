# MEILIS Kernel — decision register

**Date:** 2026-12-01  
**Status:** proposed Stage 6.6 decisions; strategic direction below reflects the user's explicit instruction. Detailed technical ADRs remain for review before implementation.

## 1. Strategic decisions and recommendations

| ID | Decision / recommendation | Status | Rationale and consequences |
|---|---|---|---|
| **K-DEC-001** | MEILIS OS is intended to have its own Rust-based MEILIS Kernel. Linux is not the required future foundation. | **Strategic direction set by user** | Linux remains build/research/comparison/fallback. New kernel design and milestones are mandatory; existing Linux experiments remain useful evidence, not the product kernel. |
| **K-DEC-002** | Preserve **LEGACY FIRST**: target old ARMv7-A smartphones first, with 512/768/1024 MiB test classes; ARM64 and x86-64 are follow-on architecture ports. | **Product priority retained; numeric specs unqualified** | Old devices are the constraint. Comfortable experience is a goal to measure, not a compatibility promise. |
| **K-DEC-003** | Recommend a capability-oriented, microkernel-first modular hybrid: small mechanism kernel; user-space services/drivers by default; measured fast-path exceptions only. | **Recommendation; requires user approval before implementation** | Balances TCB/fault isolation and long-term modularity against IPC, RAM and power costs on Cortex-A7/A9. No evidence yet that it meets latency goals. |
| **K-DEC-004** | Do not copy or fork seL4, Redox, MINIX or Linux as MEILIS Kernel. Use them as engineering references. | **Proposed** | Their code, proof scope, licenses, hardware matrix and design constraints are project-specific. Code reuse needs a separate review. |
| **K-DEC-005** | Keep `.meilis` for user workspace/document data; keep magnetic canvas at Experience layer; MEILIS Mind is optional and never boot-critical. | **Carry forward from prior requirements** | Preserves prior product decisions and separates user data from executable/update formats. |
| **K-DEC-006** | High-level MEILIS components use a stable, versioned MEILIS System Interface; do not bind them directly to Linux syscalls or private kernel structs. | **Proposed** | Enables native MEILIS Kernel and optional Linux adapter without promising binary compatibility. |
| **K-DEC-007** | Hardware adaptation is deterministic and evidence-backed; Mind can advise but cannot inject kernel code, sign drivers, grant permissions or flash devices. | **Proposed safety constraint** | Prevents AI/network dependency in boot and blocks autonomous activation of untrusted hardware code. |
| **K-DEC-008** | RAM budgets in `MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md` are planning envelopes only. | **Hypothesis** | Stage 6.4 measured Linux in QEMU, not MEILIS Kernel or physical device. No memory number is an achieved kernel result. |
| **K-DEC-009** | Stage 6.5 is currently **not located or verified**. Do not infer it from Buildroot `output/build/`. | **Observed repository state in this review** | No matching report, image entries or Worklog section were found; Stage 6.4 remains the latest documented test. |
| **K-DEC-010** | No kernel implementation, toolchain installation, Linux/Buildroot change, QEMU experiment edit, device unlock/flash or Real Dreams access in Stage 6.6. | **Scope constraint** | This stage creates architecture Markdown only and adds an append-only Worklog entry. |

## 2. Technical choices still open

1. Kernel object/capability semantics, revocation model and whether formal verification is expected for selected primitives.
2. Exact ARMv7-A baseline: A32-only or A32+Thumb, hard-float/VFP/NEON policy, LPAE, SMP and minimum CPU feature set.
3. First own-kernel boot contract and whether QEMU `vexpress-a9` remains the first virtual platform.
4. Required Lite functions: serial only, storage, display/touch, Wi-Fi, audio, camera, suspend/resume.
5. Driver isolation under devices without IOMMU; trusted-driver exception policy and acceptable firmware blobs.
6. Stable system ABI, process model, filesystem/runtime and native package format.
7. Boot trust, signing keys, anti-rollback and recovery architecture for each bootloader family.
8. Whether the first physical device is an existing user-owned test handset; exact SKU and recovery evidence are not established.
9. Whether Linux fallback means portable source/API services only, or a narrower set of components; no Linux binary-compatibility guarantee.
10. Which targets receive first-class support and security maintenance: ARMv7 phones, ARM64 tablets/PCs, x86-64 PCs.

## 3. Superseded context and preserved history

Earlier `FOUNDATION_RESEARCH.md` and the four `ARCHITECTURE/MEILIS_LITE_*.md` documents recommend Linux + Buildroot as an experimental baseline and list kernel selection as open. They are retained without rewriting. Their Stage 5.9–6.4 observations remain valid for the tested Linux/QEMU configurations; their Linux-default architecture recommendation is superseded by K-DEC-001 for future product direction.

This register is not authorization to begin any implementation. The user must review K-DEC-003, the RAM envelopes and the open choices before the roadmap enters coding.

## 4. References

- [`MEILIS_KERNEL_VISION.md`](MEILIS_KERNEL_VISION.md)
- [`MEILIS_KERNEL_ARCHITECTURE.md`](MEILIS_KERNEL_ARCHITECTURE.md)
- [`MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md`](MEILIS_KERNEL_MEMORY_AND_PERFORMANCE.md)
- [`MEILIS_KERNEL_SECURITY_MODEL.md`](MEILIS_KERNEL_SECURITY_MODEL.md)
- [`MEILIS_KERNEL_RISK_REGISTER.md`](MEILIS_KERNEL_RISK_REGISTER.md)
