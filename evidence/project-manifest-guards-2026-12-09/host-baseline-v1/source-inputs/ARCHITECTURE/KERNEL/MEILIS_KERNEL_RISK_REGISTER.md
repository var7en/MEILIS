# MEILIS Kernel — risk register

**Date:** 2026-12-01  
**Status:** initial design risks; likelihood/impact are qualitative and will change with evidence.

| ID | Risk | Likelihood / impact | Current evidence or gap | Mitigation / gate |
|---|---|---|---|---|
| K-01 | 512-MiB goal cannot support comfortable Experience + drivers + apps. | High / Critical | Only Linux minimal guest measured; no graphics, own kernel or phone test. | Treat budgets as hypotheses; define workload; 512/768/1024 test matrix; stop claims if reserve/latency fails. |
| K-02 | 2012 phone bootloader is locked, device-specific or cannot safely chainload MEILIS. | High / Critical | No exact phone tested; unlock may wipe and recovery is per SKU. | Exact model/region and stock restore evidence before any physical action; no unlock/flash in this stage. |
| K-03 | Board/SoC driver scarcity makes a portable own kernel impractical. | High / High | Stage 5.9–6.4 are VExpress Linux only; no own driver. | Keep first board explicitly scoped; profile driver status; defer unsupported features honestly; compare ongoing driver maintenance. |
| K-04 | User-space driver isolation is defeated by DMA without IOMMU/SMMU. | High / Critical on bus-master devices | Legacy hardware may have no usable IOMMU; no MEILIS DMA model yet. | IOMMU domains, bounded bounce buffers or trusted driver TCB; reject unsupported DMA path. |
| K-05 | Microkernel IPC/switch costs hurt touch/UI responsiveness or battery life on Cortex-A7/A9. | Medium-High / High | No hardware IPC benchmark. | Batch operations, shared memory, event coalescing; measure p99 dispatch/IPC/input-to-frame; only measured fast path exceptions. |
| K-06 | Service/process and isolated driver RAM overwhelms 512-MiB profile. | High / High | Linux daemons RSS are not applicable to new services. | Aggregate per-profile RAM caps; shared read-only pages; reduce optional services; explicit driver count and stack budgets. |
| K-07 | Rust `unsafe`, assembly, FFI, MMIO or DMA wrappers contain memory/logic errors. | Medium / Critical | No kernel source/review/tests. Rust only reduces classes of bugs. | Small audited unsafe islands, invariants, review, fuzzing, property tests, targeted formal verification and independent audit. |
| K-08 | MMU/page-table/cache/atomic mistakes cause memory corruption on ARMv7 weak ordering. | Medium / Critical | Existing test only executed a tiny semihosting program, no MMU. | Architecture-specific design review; tests for barriers/TLB/cache; emulate features where possible and validate physical board. |
| K-09 | Firmware/DTB/ACPI metadata is malformed, wrong or malicious. | Medium / High | No MEILIS parser/profile format. | Strict bounds/overflow/overlap checks, provenance, immutable validated snapshot, fuzzing and conservative unknown state. |
| K-10 | “Universal kernel” expectation collapses into unsupported device matrix. | High / High | Many boot protocols, SoCs and phone variants; no reference device. | Common kernel architecture + per-ISA artifacts + signed board profiles; qualify exact SKU/features, not brand names. |
| K-11 | Mind/adaptive AI is allowed to activate an unsafe driver or setting. | Medium / Critical | No Mind privilege implementation; requirement says advisory only. | Mind read-only, deterministic policy/signature gates, user approval, no kernel-code injection or signing authority. |
| K-12 | Boot/update signing or recovery is inadequate; failed update bricks device or loses data. | Medium / Critical | No boot/update design implemented; recovery varies per phone. | Per-device boot/update profile, signing/key lifecycle, known-good recovery, failure injection, preserve `.meilis`; no unsupported rollback claim. |
| K-13 | Battery, heat, suspend/resume or aging eMMC invalidates “comfortable” operation. | High / High | QEMU cannot measure real power/thermal/phone peripherals. | Physical instrumented tests only after approval; separate driver/PMIC and battery health; no power claims from QEMU. |
| K-14 | Stage 6.5 evidence is assumed from output artifacts or an incomplete directory. | Medium / Medium | No report, images or Worklog entry found for Stage 6.5. | Keep Stage 6.5 explicitly “not located/unverified”; request/reconcile before later architecture decisions. |
| K-15 | Prior Linux-default recommendations conflict with new own-kernel direction. | Certain / Medium | Older Lite docs recommend Linux as practical baseline. | Preserve those files as historical research; Stage 6.6 states user's direction supersedes them; append clarification, do not rewrite history. |
| K-16 | Performance targets become promises before hardware is selected. | High / High | No physical MEILIS timings, RAM, touch latency or power. | Label targets as draft; collect p50/p95/p99 on named board and exact build; publish uncertainty and limits. |
| K-17 | Rust ecosystem/target/linker/toolchain constraints delay custom ARMv7 build. | Medium / High | Tiny Clang assembly test is not a Rust kernel build; Stage 5.9 Linux toolchain is not equivalent. | Separate toolchain inventory/approval, minimal `no_std` toolchain proof and reproducible provenance before implementation. |
| K-18 | Missing CPU feature/ABI differences across Cortex-A7/A9/A15 or instruction sets crash kernel. | Medium / High | Family names do not guarantee same extensions, cache, SMP or LPAE profile. | Runtime feature gate; documented ARMv7-A baseline, fallback paths; separate A32/T32/VFP/NEON/LPAE capabilities. |
| K-19 | MINIX/Redox/seL4 documentation is overgeneralized or stale. | Medium / Medium | Redox book marks itself WIP/TODO in areas; MINIX developer page checked is absent; seL4 verification is configuration-specific. | Cite exact pages/status; use references for concepts only; validate every borrowed claim against current primary docs. |
| K-20 | Compatibility pressure forces an accidental Linux ABI clone or unmaintainable dual stack. | Medium / High | No app ABI or runtime compatibility requirements selected. | Define stable MEILIS System Interface; source/API port first; no full Linux binary ABI promise; maintain Linux host adapter as optional. |

## Immediate high-priority gates

1. Review the recommended kernel model and 512-MiB envelopes.
2. Locate/confirm Stage 6.5 record if one exists outside the current project tree.
3. Decide the initial feature scope (serial/console, storage, display/touch, network, audio).
4. Choose whether firmware blobs are allowed and define which services belong to the initial TCB.
5. Do not select or flash a phone until exact SKU, bootloader and stock restoration have independent evidence and user approval.

## Sources

- [`FOUNDATION_RESEARCH.md` §4–6, §11](../../FOUNDATION_RESEARCH.md)
- [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md)
- [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md)
- [seL4 verified configurations](https://docs.sel4.systems/projects/sel4/verified-configurations.html)
- [Device Tree Specification](https://devicetree-specification.readthedocs.io/en/stable/)
- [Rust no_std overview](https://docs.rust-embedded.org/book/intro/no-std.html)
