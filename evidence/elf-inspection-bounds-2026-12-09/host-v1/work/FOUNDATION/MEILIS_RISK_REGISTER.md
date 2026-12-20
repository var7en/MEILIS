# MEILIS ZERO — technical risk register

**Status:** first-pass risks for review. Likelihood/impact are qualitative, not statistical forecasts.

| ID | Risk | Likelihood / impact | Mitigation or decision gate |
|---|---|---|---|
| **Z-R01** | Scope—language, compiler, kernel, FS, GUI, SDK, Store and compatibility—is larger than the team can sustain. | High / Critical | Keep a narrow bootable vertical slice; defer Store, Windows/APK compatibility, wireless and heavy AI until kernel/runtime evidence. |
| **Z-R02** | “From scratch” is interpreted as replacing ROM, firmware, ISA or public standards, which is not feasible for existing phones. | Medium / Critical | State ownership boundary: own MEILIS software after firmware handoff; accept documented CPU/UEFI/FDT/ACPI/device protocols. |
| **Z-R03** | Locked/closed phone boot chain prevents MEILIS from loading, or unlock wipes data/bricks device. | High / Critical | Exact SKU, unlock route and stock restoration evidence before any physical experiment; no purchase/unlock/flash without separate approval. |
| **Z-R04** | ARMv7 512-MiB memory budget cannot provide comfortable UI/apps after unknown carve-outs. | High / Critical | Treat envelopes as hypotheses; test 512/768/1024; measure usable RAM and peak UI/driver workloads; preserve recovery reserve. |
| **Z-R05** | Custom language/compiler bootstrapping is delayed by type-system, codegen, linker and self-host cycles. | High / High | Stage 0 subset and reproducible seed; separate language semantics from backend; temporary toolchain is explicit and replaceable. |
| **Z-R06** | Malicious or faulty compiler seed poisons kernel/app binaries (“trusting trust”). | Medium / Critical | Pin sources/toolchains; reproducible builds; independent rebuild/cross-check; eventually DDC or equivalent with assumptions stated; code/signing separation. |
| **Z-R07** | Self-hosting compiler is mistaken for correctness or supply-chain independence. | High / High | Require semantic tests, differential compiler outputs, independent bootstraps and provenance; self-hosting is only one milestone. |
| **Z-R08** | Custom language unsafe model is unsound or difficult for developers. | Medium / Critical | Formalize semantics, keep unsafe/hardware boundaries explicit, test memory/ownership rules, document FFI/ABI and consider external review. |
| **Z-R09** | Kernel model is chosen ideologically, ignoring microkernel IPC/RAM/power or monolithic TCB costs. | Medium / High | Prototype representative call paths; compare same workload; architecture ADR required. |
| **Z-R10** | User-space driver process cannot contain DMA without IOMMU/SMMU. | High / Critical on legacy | Inventory DMA support; use validated IOMMU, bounded bounce buffers/trusted classification, or mark device unsupported. |
| **Z-R11** | Driver and firmware availability is much lower than CPU-family/marketing claims suggest. | High / High | Exact per-device profile, public-documentation audit, `works/partial/broken/untested` tests; do not promise radios/cameras/GPU. |
| **Z-R12** | One “universal binary” fails across ARMv7/AArch64/x86-64, boot modes or board revisions. | High / High | Separate target triples/artifacts and signed profiles over a common source/API contract. |
| **Z-R13** | Filesystem corrupts user data, writes too much, uses excessive RAM or has slow recovery. | Medium / Critical | Write format specification, checksums/atomicity model, fault injection, near-full/low-power testing, repair/export tool before RW deployment. |
| **Z-R14** | eMMC/FTL behavior defeats assumed raw-flash wear strategy or flush order. | Medium / High | Target logical block interfaces, measure exact device and document flush/write-cache requirements; no false NAND geometry assumption. |
| **Z-R15** | `.meilis` extension collision causes workspace documents to be treated as executable packages. | High until resolved / High | User decision; if unified, strict magic/kind, separate parsers/signatures, no implicit execution and explicit install action. |
| **Z-R16** | Android APK support is underestimated as a file-parser task. | High / High | Treat ART, DEX, framework, Binder, Bionic, permissions, native ABI, graphics and service APIs as a separate compatibility platform. |
| **Z-R17** | Windows application compatibility is assumed from PE loader alone. | High / High | Scope selected programs and API sets; separate PE, Win32/NT, DLL, graphics, registry, COM and architecture translation work. |
| **Z-R18** | Own 2D renderer/compositor cannot reach acceptable touch response on weak CPU/GPU. | Medium-High / High | Start software canvas, bound effects/buffers, set p95 latency targets and test on exact panel; optional GPU remains profile-specific. |
| **Z-R19** | Old PMIC, battery, thermal throttling or suspend behavior makes the OS unstable or drains battery. | High / High | Real power/current and thermal tests, known-good battery; QEMU results not used for power claims. |
| **Z-R20** | Secure boot/update/recovery is not possible under an OEM locked bootloader. | High / Critical | Per-device boot policy; state unknown/unverified honestly; no production installation without supported recovery route. |
| **Z-R21** | Profile names and UI personas are conflated with security/ability classes. | Medium / Medium | Separate resource tier (Lite/Standard/Advanced), persona (Minimal/Standard/Personal) and old UI prototypes in product schema. |
| **Z-R22** | MEILIS Mind is granted authority or becomes a boot/network dependency. | Medium / Critical | Advisory-only intents, explicit policy/user confirmation, no kernel-code injection; all base behavior works offline without Mind. |
| **Z-R23** | Store, publisher, moderation, signing-key rotation and legal/commercial obligations overwhelm engineering. | Medium / High | Store is a late stage; start with offline development/install workflow and explicit governance/maintenance policies. |
| **Z-R24** | Stage 6.5 is inferred from generated directories or old plans. | Medium / Medium | Mark Stage 6.5 “not located/unverified”; request the missing report if it exists elsewhere. Stage 6.4 remains latest documented measurement. |

## Immediate risk gates

1. User decides `.meilis` type design and persona/resource-profile taxonomy.
2. User confirms temporary hosted bootstrap tools are acceptable during development, with no product dependency.
3. MEL language/runtime vs direct AOT application scope is clarified.
4. One test scenario set is defined for “comfortable Lite”.
5. A physical phone is selected only after exact SKU/recovery research and a separate explicit authorization.

## Sources

- [`MEILIS_TECHNOLOGY_DECISIONS.md`](MEILIS_TECHNOLOGY_DECISIONS.md)
- [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md)
- [`MEILIS_SECURITY_DESIGN.md`](MEILIS_SECURITY_DESIGN.md)
- [`FOUNDATION_RESEARCH.md` §4, §6, §8](../FOUNDATION_RESEARCH.md)
- [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md)
