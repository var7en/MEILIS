# MEILIS Foundation — Stage 0.1 architecture review

**Date:** 2026-12-01  
**Status:** review complete; Foundation is coherent enough to freeze strategic constraints, but not enough to freeze kernel/language/format implementations. This is not authorization to write source code.

## 1. Executive conclusion

Stage 0 describes the intended independent product and the major technical domains. It preserves Legacy First and correctly distinguishes a research reference from proven MEILIS support. It is **not yet a fully acyclic implementation architecture**: several documents name the same layer differently, some diagrams use bidirectional arrows without distinguishing dependency from runtime interaction, and important decisions remain intentionally open.

Stage 0.1 therefore proposes a **two-part freeze**:

1. **Freeze the product constraints already stated by the user:** independent platform, own kernel, investigate own language/compiler, no foreign OS/kernel as product base, Legacy First, resource tiers within one ecosystem, flexible Experience, offline base operation, no implementation during this review.
2. **Do not freeze technical designs yet:** language semantics/host seed, kernel family and implementation language, exact boot ABI, driver placement, filesystem format, `.meilis` container, Runtime compatibility, signing keys and physical test phone remain PROPOSED or BLOCKED.

The recommended first implementation experiment is a narrowly scoped **MEL-0 → ARMv7-A serial kernel-entry vertical slice**. It must not begin until the user approves the bootstrap/toolchain policy and the required test boundary.

## 2. Review of all 16 Stage 0 documents

| Document | Review result | Consistency issue or required boundary |
|---|---|---|
| [`MEILIS_ZERO_VISION.md`](MEILIS_ZERO_VISION.md) | Clear product scope, Legacy First, evidence labels and superseded-history note. | “Profiles” initially combine resource tier, installation preset and UI persona; Stage 0.1 separates these axes. |
| [`MEILIS_FOUNDATION_ARCHITECTURE.md`](MEILIS_FOUNDATION_ARCHITECTURE.md) | Covers the stack and firmware/standard boundary. | Earlier arrows such as `Kernel ↔ services` can be read as a cyclic dependency. New boundary model defines arrows as required dependencies; IPC may be bidirectional at runtime without a boot dependency cycle. |
| [`MEILIS_LANGUAGE_DESIGN.md`](MEILIS_LANGUAGE_DESIGN.md) | Language properties and memory-model alternatives are identified. | “Ownership/borrowing or affine/region” is a candidate, not an approved language design. Need grammar, formal semantics, ABI and conformance tests before implementation. |
| [`MEILIS_COMPILER_DESIGN.md`](MEILIS_COMPILER_DESIGN.md) | Separates compiler stages, bootstrap, code generation and build provenance. | A temporary host compiler/LLVM/backend can be a bootstrap bridge, but would contradict “from scratch” if silently shipped as a permanent dependency. Keep host seed replaceable and disclose it. |
| [`MEILIS_BOOT_DESIGN.md`](MEILIS_BOOT_DESIGN.md) | Correctly places MEILIS after Boot ROM/OEM/UEFI and treats handoff as device-specific. | “Own boot” cannot replace ROM or override locked vendor policy; define the MEILIS-owned stage and exact supported boot chain per SKU. UEFI specification page retrieval was blocked, so exact implementation details need re-verification. |
| [`MEILIS_KERNEL_DESIGN.md`](MEILIS_KERNEL_DESIGN.md) | Covers required subsystems, ARMv7 constraints and candidate kernel families. | Its “Resource Authority Kernel” is a proposed model, not an approved microkernel/hybrid choice. “Storage interface” is kernel block/resource mechanism; filesystem policy remains a service. |
| [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md) | Distinguishes installed RAM from usable RAM, and QEMU from physical phone. | RAM table was inherited from Stage 6.6 and is only a planning hypothesis; re-evaluate after kernel/compiler architecture, actual reservations and workload are known. |
| [`MEILIS_ADAPTIVE_SYSTEM.md`](MEILIS_ADAPTIVE_SYSTEM.md) | Deterministic discovery/profile matching, safe fallback and optional Mind are coherent. | Separate “hardware catalog/schema” (data) from Adaptive Core (runtime evaluator) and Driver Framework (resource grant/driver lifecycle). The AI must not be in the trusted activation path. |
| [`MEILIS_RUNTIME_DESIGN.md`](MEILIS_RUNTIME_DESIGN.md) | Correctly treats APK and Windows support as compatibility platforms, not file loaders. | It proposes one typed `.meilis` container but must be reconciled with previous `.meilis` workspace-only intent. No installer/store, ABI or Android framework is implemented. |
| [`MEILIS_GRAPHICS_DESIGN.md`](MEILIS_GRAPHICS_DESIGN.md) | Preserves magnetic canvas and software path; GPU is optional and board-specific. | Weston/LVGL/DRM are comparison sources only. “Own graphics” requires MEILIS display/input contracts and a software rasterizer before any GPU claim. |
| [`MEILIS_FILESYSTEM_DESIGN.md`](MEILIS_FILESYSTEM_DESIGN.md) | Identifies crash recovery, FTL, wear, bounded memory and recovery concerns. | The journal + COW design is a candidate combining known ideas, not a proven novel design. Need transaction semantics, independent checker, power-cut tests and real eMMC before format freeze. |
| [`MEILIS_SECURITY_DESIGN.md`](MEILIS_SECURITY_DESIGN.md) | Trust boundaries, DMA caveat, Mind limits and update concerns are explicit. | Kernel capabilities enforce mechanisms; Security owns policy/consent. No claim is possible where ROM/bootloader or DMA isolation is unavailable. Cryptographic algorithms should be reviewed standards, not invented. |
| [`MEILIS_DEVELOPMENT_PLATFORM.md`](MEILIS_DEVELOPMENT_PLATFORM.md) | Correctly puts Studio/Builder on the host and Store late. | Distinguish Compiler (translation), Build System (dependency graph/runner), Builder (profile/image orchestration UI/CLI) and Studio (editing/debugging). None is a boot-time dependency. |
| [`MEILIS_IMPLEMENTATION_ROADMAP.md`](MEILIS_IMPLEMENTATION_ROADMAP.md) | Has stages, dependencies, risks, tools and virtual-vs-physical gates. | Current graph places compiler, boot, kernel and hardware work at a high level; Stage 0.1 adds a smaller first experiment and explicit review gates, not dates. |
| [`MEILIS_TECHNOLOGY_DECISIONS.md`](MEILIS_TECHNOLOGY_DECISIONS.md) | Correctly labels `.meilis`, profiles and technologies as open/proposed. | It is the Stage 0 decision record; Stage 0.1 adds a new register with the requested statuses and records user directives separately from technical approval. |
| [`MEILIS_RISK_REGISTER.md`](MEILIS_RISK_REGISTER.md) | Covers boot, compiler, hardware, DMA, storage and compatibility risk. | Risks should be traceable to component ownership and stage gates; add explicit service dependency cycles and boot ABI compatibility to review findings. |

## 3. Project and experimental consistency

- `WORKLOG.md` records Stage 6.6 as a Rust-kernel recommendation and Stage 0 as “own platform/from zero.” The new user instruction supersedes Rust as a default implementation language and the Stage 6.6 microkernel-first recommendation as a selected architecture; both remain study candidates.
- `FOUNDATION_RESEARCH.md` sets Legacy First and records real device uncertainty. Its GT-I9300/HTC/Sony/Ace 2 discussion is research evidence only; no phone is approved.
- `ARCHITECTURE/` Lite docs prefer Linux + Buildroot for the earlier boot experiment. That is a historical research route, not a product kernel decision under the Stage 0 mission.
- Stage 5.9 is a successful Buildroot Linux build, not a kernel boot. Stage 6.2 is Linux/QEMU boot, Stage 6.3 is three brief QEMU runs, Stage 6.4 is two Linux guest observations. **No Stage 6.5 report was found.**
- Stage 6.4’s 512-MiB QEMU Linux guest reported `MemTotal=505,016 KiB` and idle `MemAvailable≈472.67 MiB`; the values are not additive with `MemFree`, slab, CMA, caches or summed RSS. They do not measure a custom kernel, full MEILIS stack, old phone RAM, UI comfort or energy.
- `experiments/legacy-first/` proves a tiny ARMv7-A semihosting program ran under QEMU system emulation. It does not prove a bootloader, kernel, Linux guest, process model or physical-phone support.
- Current `README.md` and `ARCHITECTURE.md` describe the Rust/egui macOS prototype only. Its Simple/Kids/Creator/Developer personas, in-memory canvas and demo Mind are not a finished MEILIS OS architecture.

## 4. Contradictions and clarifications to freeze

| ID | Conflict/ambiguity | Stage 0.1 clarification |
|---|---|---|
| **C-01** | “Own technology” vs using any host compiler/OS in bootstrap. | Product foundation is MEILIS-owned; a temporary host tool can bootstrap only under a documented, replaceable Stage 0 path and user-approved policy. |
| **C-02** | Stage 6.6 says Rust kernel; Stage 0 says no automatic language choice. | Rust is a comparator; kernel implementation language is BLOCKED pending evaluation. |
| **C-03** | Stage 6.6 proposes microkernel-first hybrid; Stage 0 says do not choose a kernel family early. | Resource-authority model is a PROPOSED candidate only; compare alternatives, then test. |
| **C-04** | `.meilis` is a canvas project/document and a requested app package suffix. | Recommend typed container with explicit kind and safe opening, or separate app suffix; requires user approval. |
| **C-05** | “Minimal/Standard/Personal” and “Lite/Standard/Advanced” both use “Standard”; older UI names differ. | Use separate fields for resource tier, installation preset and user persona. Exact defaults/migration still need approval. |
| **C-06** | `FOUNDATION_RESEARCH.md` §5 logical sketch places process/memory/IPC/resource policy inside “MEILIS Core / minimum TCB”, while the Stage 0 Kernel design assigns the mechanisms to Kernel and gives Core a service-orchestration role. | For Stage 0.1, treat Kernel as the mechanism/enforcement layer; treat Core as user-space bootstrap/service/session coordinator. If “Core” is retained as a product umbrella, split its Kernel and service responsibilities explicitly rather than one overlapping TCB box. |
| **C-07** | Hardware Foundation, Adaptive System and Driver Framework overlap. | Foundation owns profile schema/catalog; Adaptive Core evaluates inventory and proposes config; Driver Framework validates/starts a driver and owns grants/health. |
| **C-08** | Security, Core, Mind and package/update permissions could form cycles. | Kernel enforces rights; Security owns policy; Core invokes Security; Mind is optional advisory only; Package installs locally without Store. |
| **C-09** | Compiler, Build System, Builder and Studio overlap. | Compiler translates MEL; Build System executes a reproducible dependency graph; Builder orchestrates target/profile artifacts; Studio is the developer IDE. |
| **C-10** | “One universal kernel” could mean one binary for every device. | One architecture of components, separate ISA builds and signed board profiles; no universal binary promise. |
| **C-11** | “Own bootloader” may imply replacing ROM/OEM/UEFI on phones. | MEILIS owns stages after permitted firmware handoff. Locked/signed chains may make a device unsupported. |
| **C-12** | “Own filesystem” could imply every physical NAND page is controlled. | First target logical eMMC/SD blocks behind FTL; raw NAND is separate hardware/driver work. |
| **C-13** | APK/Windows support could be interpreted as a native app promise. | Compatibility layers are optional, separate Runtime projects; package parsing alone does not provide API compatibility. |

## 5. Freeze recommendation

Freeze only user-stated strategic constraints: independent product, own kernel goal, investigate own language/compiler, LEGACY FIRST, system tiers in one ecosystem, offline/Mind-optional base behavior, preserve magnetic canvas, and no implementation in Stage 0.1. Keep every architectural mechanism/format in the decision register `PROPOSED`, `EXPERIMENTAL` or `BLOCKED` until the user approves or an experiment supplies evidence.

## 6. Sources

- [`MEILIS_TECHNOLOGY_DECISIONS.md`](MEILIS_TECHNOLOGY_DECISIONS.md)
- [`MEILIS_COMPONENT_BOUNDARIES.md`](MEILIS_COMPONENT_BOUNDARIES.md)
- [`MEILIS_ARCHITECTURE_DECISION_REGISTER.md`](MEILIS_ARCHITECTURE_DECISION_REGISTER.md)
- [`WORKLOG.md`](../WORKLOG.md), [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md)
- Stage reports and `experiments/legacy-first/README.md` listed in `MEILIS_ZERO_VISION.md`.
