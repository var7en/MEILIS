# MEILIS ZERO — implementation roadmap

**Status:** dependency-based roadmap; no dates promised and no implementation authorized by this document.

## 1. Dependency graph

```mermaid
flowchart TD
  F0[Stage 0: platform decision / requirements / risks]
  H[Legacy hardware + boot profile research]
  L[MEILIS Language semantics and ABI]
  C0[Stage 0 compiler and build bootstrap]
  C1[Self-host compiler / assembler / linker]
  B[MEILIS boot contract and image verification]
  K[Kernel CPU / exception / timer / memory]
  P[Process, scheduler, capabilities, IPC]
  D[Driver framework and hardware discovery]
  FS[Storage interface + filesystem]
  G[Software graphics + display/input]
  S[Core / Security / Runtime / services]
  PKG[Package / update / recovery]
  SDK[SDK / Studio / Builder]
  COMP[APK or Windows compatibility research]
  PHONE[Physical legacy phone qualification]
  F0 --> H
  F0 --> L
  L --> C0 --> C1
  H --> B
  C0 --> B
  B --> K --> P
  P --> D
  P --> FS
  D --> G
  D --> S
  FS --> S
  C1 --> PKG
  S --> PKG --> SDK
  G --> SDK
  S --> COMP
  H --> PHONE
  B --> PHONE
  D --> PHONE
  FS --> PHONE
  G --> PHONE
```

Compiler language research, hardware-profile research, threat modeling, storage design and graphics workload definition can proceed in parallel during design. Kernel implementation is gated on an approved boot contract, language/ABI bootstrap and test plan. Physical-phone work is always a separate user-approved gate.

## 2. Stages, dependencies and readiness criteria

| Stage | Goal and prerequisites | Tools to evaluate (not install now) | Expected result / tests / completion criterion | Complexity / primary risk |
|---|---|---|---|---|
| **0. Foundation research** | Current stage; establish product boundary, evidence, candidate architectures, decisions and conflicts. | Existing docs, official specifications, read-only host inventory and web references. | 16 documents, diagrams, risk/decision registers, open questions. Complete when user can approve/revise the scope without undocumented assumptions. | Medium; contradictions can be mistaken for decisions. |
| **1. Requirements and profile contract** | User review of Lite comfort, user profiles, required hardware features and compatibility semantics. | Scenario matrix, exact-device documentation, signed profile schema draft. | Requirement IDs and acceptance tests; device evidence separated from family-level claims; no phone chosen without recovery evidence. | Medium; product scope grows beyond Legacy First. |
| **2. Hardware and boot survey** | Build on Stage 0 and exact ARMv7/AArch64/x86 standards. | ARM manuals, DTB/ACPI/UEFI specs, QEMU, boot-chain documents. | One virtual ARMv7 profile plus candidate physical-board profiles with boot state, RAM map, drivers and unknowns. | High; locked OEM firmware blocks boot. |
| **3. MEILIS Language specification** | Language goals and kernel/application requirements reviewed. | Formal semantics notes, parser/type-checker test corpus, comparative prototypes later. | Small language RFC covering types, ownership, errors, concurrency, unsafe, ABI and edition policy. No syntax/implementation choice becomes final without tests. | High; language design consumes the OS schedule. |
| **4. Stage 0 compiler plan** | Language subset stable enough to bootstrap; host implementation language chosen by ADR. | Existing host compiler/toolchain as temporary bridge, with hashes/provenance; no permanent dependence selected. | Reproducible Stage 0 specification, seed trust assumptions, comparison harness, self-host transition criteria. | High; poisoned seed/toolchain or host leakage. |
| **5. Compiler frontend / typed IR** | Approved Stage 0 plan and language tests. | Host-side parser/type checker prototype; fuzz/property testing. | Valid MEL subset compiles to an independently testable typed IR; negative type/effect tests pass; source diagnostics defined. | High; semantic bugs or early feature creep. |
| **6. First backend and linker path** | Typed IR and ABI selected. | Temporary host backend/assembler/linker; QEMU for target smoke; independent disassembler. | Deterministic output for a tiny program, relocations and symbols correct on ARMv7 first; artifact provenance recorded. | Very high; cross-target ABI and toolchain burden. |
| **7. Self-host compiler and own toolchain** | Stage 0 produces Stage 1 compiler; tests/reproducibility established. | Multiple independent rebuild environments; compare stage outputs; optionally DDC. | Stage 1 builds Stage 2 from MEL source; documented binary/source correspondence and limits; own assembler/linker added by a reviewed milestone. | Very high; “self-hosting” can hide a compromised seed. |
| **8. Build system and artifact pipeline** | Compiler interface and source manifest stable. | Temporary orchestrator then own deterministic build graph; content hashes, offline cache, test runner. | ARMv7/ARM64/x86 target separation; signed artifacts; reproducible manifest; no implicit network inputs. | High; dependency and signing supply-chain errors. |
| **9. Bootable ARMv7 virtual prototype** | Boot ABI, Stage 0 compiler and test machine selected. | QEMU `vexpress-a9` for ARMv7 functional work; serial console; image inspection tools. | Own kernel enters, validates handoff and prints recovery-console marker repeatedly. No claim of Linux boot, phone support or 512-MiB comfort. | High; a virtual board differs from a handset. |
| **10. Kernel mechanisms** | Boot marker and CPU feature map stable. | QEMU functional tests, model/property tests, sanitizers on host-side code, formal proof tools considered later. | CPU init, exceptions/interrupts, timer, memory manager, allocator, threads, scheduler, IPC and system-call contract each pass invariants and failure tests. | Very high; memory/capability bug can compromise all system layers. |
| **11. Hardware discovery and drivers** | Kernel resource authority/IPC and signed profile design stable. | QEMU bus models; later vendor documentation; test harness for fault/DMA. | UART, timer, storage and input/display class drivers have explicit profiles; crash/timeout/resource conflict paths recover. | Very high; missing docs/firmware and DMA without IOMMU. |
| **12. Storage and filesystem** | Block device interface and power-loss requirements approved. | Virtual block devices, power-fail fault injection, image analyzers, endurance instrument for physical media. | Format spec, independent formatter/checker, crash-consistency tests and recovery; atomicity promises documented. | Very high; data loss, flash wear, write amplification. |
| **13. System services and security** | Process/IPC/capability mechanisms, app identity and consent vocabulary approved. | Fuzzers, model tests, device/driver fault injection, independent security review. | Core/Security/Runtime service graph boots without network/Mind; permission denials, isolation and restart tests pass. | High; policy bugs and large TCB. |
| **14. Graphics and Experience** | Display/input profile and software-rendering path exist. | Virtual framebuffer/recorded input first; selected physical panel/touch later; memory/latency tools. | Magnetic canvas functions, software renderer, accessibility/reduced-motion, OOM fallback and input-to-frame latency meet reviewed targets. | Very high; display-panel bring-up and RAM pressure. |
| **15. Package and update system** | ABI, signing roles, filesystem layout and recovery model fixed. | Offline signing/verification harness, package manifest validator, interrupted-update tests. | Signed `.meilis` package/workspace type decision, install/uninstall, consent, update rollback and data-preservation tests pass. | High; package typo/extension conflict, key loss, brick risk. |
| **16. SDK, Studio, Builder and Store** | Language/API/package format stable enough for external developers. | Host tools, emulator profiles, deterministic builds, content moderation and signing workflow. | App project → build → test → sign → local install workflow; Store only after policy/legal/support model approved. | High; ecosystem/governance is as large as technical work. |
| **17. ARM64 and x86-64 ports** | Core ABI/tests, ELF/image format and machine-independent subsystems stable. | QEMU ARM64 `virt`, UEFI firmware test setup and QEMU x86-64 after host inventory. | Separate boot, VM, timer/IRQ and driver adapters; same portable service tests; no “universal kernel binary” claim. | High; every ISA/platform adds maintenance burden. |
| **18. Android and Windows compatibility** | Native apps, Runtime and security policy stable; concrete target app list selected. | APK/DEX inspection, ART/framework references, PE/COFF parser and API test corpus. | Compatibility declared per API/ABI/app class and resource profile; optional, sandboxed, not part of Lite boot. | Very high; frameworks and undocumented behavior dwarf file loaders. |
| **19. Physical Legacy bring-up** | Exact test-only phone, user approval, stock restore evidence, signed image and recovery plan. | Serial/download mode, board inventory, power/current measurement and per-feature test logs. | Boot first, then storage/display/touch/network/power in sequence; full `works/partial/broken/untested` matrix with repeated tests. | Critical; bootloader lock, data wipe, aging battery/eMMC, proprietary firmware. |

No dates are assigned. A stage is not complete because an image boots once; its stated negative tests, resource limits, recovery criteria and evidence must pass.

## 3. Virtual versus physical validation

**Can be tested in a virtual environment:** parser/IR semantics, linker output, kernel entry on a supported virtual board, process/memory/IPC invariants, malformed boot records, virtual storage and crash recovery, service lifecycle, package signatures and some software graphics logic.

**Requires hardware:** OEM boot ROM/locked boot behavior, actual 512-MiB memory map/carve-outs, panel/touch, old GPU, eMMC/SD controller behavior and wear, Wi-Fi/Bluetooth/modem firmware, suspend/resume, battery current, thermals and radio coexistence.

QEMU tests are valuable functional evidence but are not cycle-accurate handset, GPU, DRAM, power or thermal measurements. AVD is Android emulation, not a MEILIS phone boot path.

## 4. Parallelizable work

During design: language semantics, threat model, bootloader survey, hardware profiles, filesystem failure model and graphics workload can be researched in parallel. After interface review: compiler frontend tests, build provenance, hardware-profile validator and app API specification can progress independently.

Do **not** parallelize incompatible decisions into separate implementations: freeze a provisional ABI before driver/runtime work; one source of truth for profile/schema; one boot-image signing/recovery model; independent architecture ports must pass the same conformance suite.

## 5. References

- [`MEILIS_ZERO_VISION.md`](MEILIS_ZERO_VISION.md)
- [`MEILIS_TECHNOLOGY_DECISIONS.md`](MEILIS_TECHNOLOGY_DECISIONS.md)
- [`MEILIS_RISK_REGISTER.md`](MEILIS_RISK_REGISTER.md)
- [`FOUNDATION_RESEARCH.md` §4 and §7](../FOUNDATION_RESEARCH.md)
- [GNU compiler bootstrap](https://gcc.gnu.org/install/build.html), [Reproducible Builds](https://reproducible-builds.org/docs/definition/).
