# MEILIS — Stage 0.2 Architecture Decision Review

**Date:** 2026-12-01  
**Purpose:** present independent architecture decisions for user review and approval.  
**Status:** every ADR below is `PROPOSED` or `BLOCKED`; no Stage 0.2 decision is approved.

> Recommendations are OpenCode's analysis, not user decisions. Existing Stage 0 documents and the Stage 0.1 register are not rewritten. Stage 6.5 was not located; Stage 6.4 is the latest documented runtime measurement.

## How to review

Each ADR has its own ID and decision boundary. “Legacy First impact” describes likely effects on ARMv7-A / 512-MiB devices, not test results. A favorable recommendation does not remove its risks or authorize implementation.

---

## MEILIS-ADR-001 — Kernel architecture family

**Question / context:** Which kernel organization should the own MEILIS Kernel pursue? Stage 6.6 suggested a microkernel-first hybrid, but Stage 0.2 reopens that choice.

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Monolithic | Direct calls; fewer process/address-space transitions; mature performance patterns. | Driver faults share a privileged domain; broad kernel API/TCB; concurrency and testing burden. |
| Microkernel | Small mechanism TCB; service/driver failure can be isolated and restarted. | IPC, TLB/cache and per-service memory costs; more protocols and boot orchestration. |
| Hybrid/modular | Can place measured fast paths in kernel while keeping policy/services outside. | “Hybrid” can become an unbounded monolith unless exceptions are tightly governed. |
| Exokernel/library-OS style | Small privileged mechanism can expose hardware resources directly to specialized library OSes; attractive for low-level control and isolation experiments. | Duplicated abstractions/runtime per app, hard system-wide policy and driver ecosystem, poor fit for a general multi-app phone OS without another large service layer. |
| Unikernel/single-purpose image | Small application-specific image and potentially low overhead for an appliance/service. | One image per workload, weak fit for a general interactive multi-user/app platform, and difficult shared-driver/update governance. |
| Capability/resource-authority design | Explicitly controls access to memory, CPU, IPC, IRQ and devices; can be layered over more than one kernel family. | It is an authority model, not a complete kernel family; still needs VM, scheduler, interrupt and service design. |

**Why it matters:** this controls the TCB, driver boundaries, IPC cost, memory footprint and scope of every port.  
**Legacy First:** pure service isolation may cost RAM/latency; a monolith may fit the call budget but increase risk on old hardware. No data resolves this trade-off.  
**OpenCode recommendation:** PROPOSE a capability-oriented resource-authority model as the organizing principle, then compare monolithic, microkernel and bounded-hybrid placements with one defined ARMv7 workload. Do not equate “capability” with “microkernel” or approve a family before the comparison.  
**Consequences:** the first experiment should measure both a direct/in-process path and an isolated IPC path where feasible; later ADRs for drivers and IPC depend on this.  
**Status: PROPOSED.**

---

## MEILIS-ADR-002 — Privileged kernel functions and driver placement

**Question / context:** Which hardware/software functions execute in privileged kernel mode, and which run as isolated services?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| All drivers in kernel | Direct access and low IPC overhead; simpler early boot dependencies. | Driver bugs compromise kernel; updating/debugging expands privileged TCB. |
| All feasible drivers in user space | Process fault containment and restartability; clearer resource grants. | Extra stacks, IPC, copies and scheduling; DMA can defeat isolation without an IOMMU/SMMU. |
| Per-driver placement rules | Can keep tiny latency-critical mechanisms privileged and isolate high-risk services. | Requires explicit, reviewable classification and per-device evidence. |

**Why it matters:** ARMv7 handsets vary widely in IRQ, MMIO, DMA, IOMMU, cache-coherency and available documentation.  
**Legacy First:** a user driver may not be memory-isolated from bus-master DMA on older hardware; a second process also consumes scarce RAM.  
**OpenCode recommendation:** PROPOSE a narrow trusted kernel core (CPU/exception, memory, scheduler, IPC, IRQ/timer routing) and per-driver placement. Keep policy, filesystems, networking, graphics and general device logic outside the kernel by default, but mark a DMA-capable driver unsupported or explicitly trusted if hardware cannot constrain it.  
**Consequences:** driver framework, hardware profiles, RAM accounting and security claims must record privilege class and DMA assumptions.  
**Status: PROPOSED.**

---

## MEILIS-ADR-003 — Own language versus adopting an existing language

**Question / context:** Is MEILIS Language a required product technology, or should the first kernel use an existing systems language?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| New MEILIS Language | Own semantics, ABI, resource and security model; can target Kernel, services and apps. | Adds compiler/bootstrap/debugger/stdlib/ecosystem to an already large OS effort. |
| Existing language as product language | Mature compiler, tools, diagnostics, libraries and developer pool. | Leaves a long-term toolchain/language dependency; may not fit desired ownership or memory/safety model. |
| New language as long-term goal, temporary seed language during bootstrap | Makes self-hosting possible without pretending the first compiler appears from nothing. | Temporary toolchain is part of the trust chain and must have a clear replacement/reproducibility path. |

**Why it matters:** language scope could become a larger program than the kernel; the first boot should not wait for a complete application language.  
**Legacy First:** a compact, predictable language/runtime may reduce code and memory costs, but a custom compiler and libraries initially have no target-specific maturity.  
**OpenCode recommendation:** PROPOSE MEL as a strategic research/implementation goal because the user explicitly requested it; do not make full MEL self-hosting a prerequisite for the first kernel-entry experiment. A seed language is a separate decision.  
**Consequences:** split approvals for language purpose, minimum subset, implementation model and bootstrap host; seed/compiler implementation remains blocked by ADR-007.  
**Status: PROPOSED.**

---

## MEILIS-ADR-004 — Minimum language subset for the first kernel/runtime

**Question / context:** What must MEL support before it can build a kernel and basic system services?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Full expressive language first (generics, macros, async, reflection, rich runtime) | Attractive developer experience; fewer later syntax additions. | Delays kernel bring-up, expands compiler/optimizer/runtime, increases RAM and security surface. |
| Small freestanding subset first | Easier bootstrap, deterministic compilation and bounded runtime; can target Kernel. | Initial APIs are less convenient; language version must avoid trapping itself. |
| Separate kernel and application languages | Kernel can stay tiny; apps can use a richer language. | Two toolchains/ABIs/SDKs and more compatibility boundaries. |

**Why it matters:** compiler scope and kernel boot schedule are directly coupled.  
**Legacy First:** no mandatory GC, JIT, large standard library or implicit thread runtime in the 512-MiB boot path.  
**OpenCode recommendation:** PROPOSE a small `MEL-0` freestanding subset (fixed-width integers, functions, modules, static data, explicit errors, bounded allocation interfaces and an unsafe hardware boundary); defer macros/reflection/GC/JIT until use cases justify them.  
**Consequences:** the subset and expansion rules need a conformance suite; this is a decision about v0 scope, not the whole language.  
**Status: PROPOSED.**

---

## MEILIS-ADR-005 — MEL syntax and core type system

**Question / context:** What type and syntax model should be evaluated for MEL?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| C-like syntax and mostly manual types | Familiar to systems developers; easy to map to instructions. | Familiarity does not guarantee safety; integer/aliasing errors remain easy. |
| Expression-oriented algebraic types and pattern matching | Exhaustive state handling, explicit error results and clearer APIs. | Type checker and diagnostics become more complex; syntax may feel less familiar. |
| Gradual/dynamic core | Fast experimentation and flexible scripts. | Runtime checks, dynamic allocation and representation overhead complicate kernel use. |

**Why it matters:** syntax/type rules affect implementation effort, binary footprint, API evolution and memory safety.  
**Legacy First:** require explicit widths, overflow/conversion rules and a low-overhead freestanding subset; do not require reflection or runtime type metadata.  
**OpenCode recommendation:** PROPOSE statically checked algebraic data/result types and explicit integer widths, with deterministic layout only for declared ABI types. Compare at least two syntax prototypes before freezing grammar.  
**Consequences:** needs formal semantics, parser/type-checker tests and a versioning plan; no Rust syntax or type system is assumed.  
**Status: PROPOSED.**

---

## MEILIS-ADR-006 — MEL memory and concurrency safety model

**Question / context:** How does MEL manage lifetime, aliasing, threads and asynchronous tasks?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Explicit manual allocation everywhere | Predictable machine mapping and simple seed compiler. | High use-after-free/aliasing risk; difficult app/service security. |
| Ownership/borrowing or affine/linear resources | Deterministic lifetime and many errors rejected statically. | Complex rules for self-referential, interrupt, async and shared driver structures. |
| Regions/arenas with explicit sharing | Bounded bulk lifetime and low runtime overhead. | Long-lived objects, hotplug and mixed-lifetime services need careful region design. |
| Tracing GC as the default | Simplifies app-level memory ownership. | Pause/heap/root costs and nondeterminism unsuitable for kernel/IRQ; heavy on 512 MiB. |

**Why it matters:** memory safety is not just syntax; concurrency and hardware aliasing must be part of the model.  
**Legacy First:** no mandatory tracing GC or hidden allocator in Kernel/interrupt context; static/arena allocation and strict budgets are important.  
**OpenCode recommendation:** PROPOSE safe-by-default deterministic lifetime (ownership/affine or an equivalent formally defined model), explicit bounded allocators, and narrowly isolated `unsafe` for MMIO/DMA/assembly. Apps may later opt into managed memory above Runtime.  
**Consequences:** ownership transfer across process/IPC boundaries must be designed separately from in-process references; “safe MEL” is not a hardware or compiler proof.  
**Status: PROPOSED.**

---

## MEILIS-ADR-007 — Stage 0 compiler seed implementation language

**Question / context:** What implements the first MEL compiler before MEL can compile itself?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| C seed | Small, widely understood, low runtime assumptions. | Manual memory safety and host compiler trust; does not satisfy a permanent own-language goal. |
| Rust seed | Strong host-side safety and existing project familiarity. | Still an external compiler/dependency; prior Rust preference is not an approval and creates a trust/bootstrap chain. |
| Scheme/Lisp/Python-like seed | Rapid frontend iteration and reference interpreter options. | Runtime/packaging footprint and generated-code integration may add a dependency. |
| Handwritten assembly seed | Small and explicit target path. | Not maintainable as a parser/type checker/compiler; architecture-specific and error-prone. |
| Existing compiler generator/backend | Fastest route to object code and multiple targets. | May become a permanent toolchain foundation unless deliberately replaced. |

**Why it matters:** this is the classic bootstrap chicken-and-egg; no compiler/source can be trusted merely because it self-hosts.  
**Legacy First:** the host seed runs on developer hardware, so it need not fit a phone; generated kernel code and runtime must fit ARMv7.  
**OpenCode recommendation:** BLOCK the specific seed language until a short comparison of available host tools, safety, reproducibility, target-code path and replacement cost is approved. A temporary hosted seed is more realistic than a handwritten full compiler.  
**Consequences:** seed source/hash, compiler identity and output provenance become part of the first release chain; user approval is needed before setting up/building a seed.  
**Status: BLOCKED.**

---

## MEILIS-ADR-008 — Compiler IR and machine-code backend

**Question / context:** How does the MEILIS compiler generate ARMv7, ARM64 and x86-64 code?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Direct machine-code generation | Maximum ownership and no external IR/backend dependency. | Large ISA and relocation implementation burden; optimizer/debug quality arrives slowly. |
| Own typed MEILIS IR and own staged backends | Product owns semantic checks and codegen; supports precise target profiles. | Multi-target backend is high effort; IR must be designed without overfitting. |
| Existing LLVM/GCC backend permanently | Mature instruction selection, optimization and debug pipelines. | Contradicts a fully owned compiler foundation and adds toolchain/language dependencies. |
| Existing backend temporarily as differential oracle | Helps validate early MEL output/ABI without declaring it product foundation. | Requires parallel output testing and a planned removal or optional status. |

**Why it matters:** code generation influences compiler size, kernel performance, binary portability and bootstrap complexity.  
**Legacy First:** a minimum ARMv7-A backend, code-size optimization and strict feature gating precede sophisticated vectorization or JIT.  
**OpenCode recommendation:** PROPOSE an owned typed IR and an incremental ARMv7 backend, while allowing an external backend only as a transparent temporary oracle if approved.  
**Consequences:** object format, relocations, calling convention, debug records and optimizer correctness need separate acceptance tests; ADR-009 is related but distinct.  
**Status: PROPOSED.**

---

## MEILIS-ADR-009 — Assembler, object format and linker ownership

**Question / context:** Which pieces must be MEILIS-owned for a self-contained toolchain?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Keep external assembler/linker | Faster bring-up and established relocation support. | Permanent dependency unless a replacement plan exists; builds may differ by host version. |
| Own image linker first, external assembler temporarily | Controls final layout/entry/permissions while reducing initial ISA encoding work. | Must parse object formats/relocations robustly; still has temporary assembler trust. |
| Own assembler, object format and linker | Full control of artifacts and ABI. | Very large testing and maintenance cost across ARMv7/ARM64/x86-64; easy to create invalid or insecure images. |

**Why it matters:** a compiler that only emits source for another compiler is not the complete toolchain requested.  
**Legacy First:** linker controls binary size, alignment, memory layout and loader footprint; do not require a large runtime loader.  
**OpenCode recommendation:** PROPOSE staged ownership: define a documented MEILIS object/image contract, temporarily accept verified host objects, then own linker/layout first and assembler/backend by target. No file format is frozen here.  
**Consequences:** each stage needs relocation tests, independent disassembly, reproducibility and rejection of malformed inputs.  
**Status: PROPOSED.**

---

## MEILIS-ADR-010 — Build system bootstrap and ownership

**Question / context:** Does the first build use a temporary orchestrator or require a MEILIS build engine before compiler work?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Own complete build engine before first kernel | Strong end-to-end control from day one. | Creates a bootstrapping cycle and delays first target test. |
| Temporary host build script/tool, later own engine | Fast initial iteration, provided all inputs and outputs are recorded. | Hidden host/dependency assumptions can become permanent if not audited. |
| Existing mainstream build system forever | Mature caching and graph features. | Long-term dependency conflicts with “own toolchain/platform” goals. |

**Why it matters:** compiler, boot image and kernel builds must be repeatable and safely attributable.  
**Legacy First:** build tooling runs on development hosts, so its RAM does not consume phone RAM; target artifact determinism still matters.  
**OpenCode recommendation:** PROPOSE a minimal explicit build graph for the first seed, record every host dependency and prohibit network access during compilation; replace the graph executor after language/compiler APIs stabilize.  
**Consequences:** exact source/flags/tool hashes and artifact manifests are required before boot-image signing; Builder GUI is a consumer, not the build engine itself.  
**Status: PROPOSED.**

---

## MEILIS-ADR-011 — Boot path and firmware boundary

**Question / context:** Where does MEILIS own the loader, and how should a first ARMv7/PC path be chosen?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| MEILIS loader after an allowed ROM/OEM handoff | Owns image validation and kernel contract without replacing immutable firmware. | Locked OEM chain may not permit it; signatures/partition rules vary by SKU. |
| UEFI-first MEILIS loader for PCs/newer boards | Standard firmware interfaces and memory-map services where available. | Not present on all ARMv7 phones; UEFI spec/version and board compliance must be verified. |
| Per-board vendor-specific chainload adapter | Reaches some legacy phones and their vendor boot protocol. | Requires exact model evidence, can be proprietary, and can fail irreversibly if restore is unknown. |

**Why it matters:** no kernel can run if firmware refuses to load it; boot state determines security, RAM map, device-tree and recovery options.  
**Legacy First:** old smartphones often have non-uniform signed boot chains; this is a product-support gate, not a minor installer detail.  
**OpenCode recommendation:** PROPOSE MEILIS-owned second-stage loader and versioned handoff, with UEFI as one adapter and vendor boot paths per exact qualified device. Do not promise unlockability.  
**Consequences:** boot ABI, image signing, hardware profile and recovery design must be approved per target.  
**Status: PROPOSED.**

---

## MEILIS-ADR-012 — Kernel system-call ABI

**Question / context:** Which stable interface crosses user/kernel privilege boundary?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| POSIX/Linux-like syscall clone | Familiarity and possible source ports. | ABI scope grows rapidly; not needed to implement a clean MEILIS kernel and can inherit unwanted legacy behavior. |
| Small MEILIS syscall set with opaque handles/capabilities | Explicit resources, compact boundary and freedom to evolve mechanisms. | Requires MEILIS Runtime/SDK and porting; needs strict versioning and documentation. |
| Architecture-specific APIs without common contract | Easiest per-target bring-up. | Applications and services become unportable and architecture ports duplicate policy. |

**Why it matters:** system-call ABI is one of the most expensive interfaces to change after apps exist.  
**Legacy First:** compact, low-copy calls and explicit 32-bit/64-bit data layouts reduce overhead and avoid truncation on AArch32.  
**OpenCode recommendation:** PROPOSE a small versioned MEILIS syscall ABI using opaque handles and fixed-width wire data; expose portable higher-level calls through Runtime, not Linux syscall emulation.  
**Consequences:** needs per-ISA register/trap conventions, error model, feature negotiation and conformance tests.  
**Status: PROPOSED.**

---

## MEILIS-ADR-013 — Kernel-to-service IPC protocol

**Question / context:** How do Kernel, Core and driver services exchange events and larger data?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Shared-memory queues only | Low copy cost for large data. | Complex lifetime/revocation, synchronization and validation; wastes memory if queues are over-allocated. |
| Copying message calls only | Simple validation and clear request/reply semantics. | Expensive for graphics/storage/network buffers on slow ARMv7. |
| Bounded message IPC + capability-granted shared pages | Small control messages stay easy to check; bulk traffic can avoid copies. | More protocol and cache/DMA rules; requires strict ownership/size checks. |

**Why it matters:** IPC affects driver isolation, responsiveness, RAM and service restart.  
**Legacy First:** use bounded small messages, batching/coalescing and shared buffers only for large payloads; avoid per-pixel/per-sector IPC.  
**OpenCode recommendation:** PROPOSE a typed, versioned control protocol plus capability-granted shared-memory/ring-buffer data plane; do not expose Rust object layout as ABI.  
**Consequences:** specify cancellation, timeout, backpressure, stale-handle generation and restart behavior; benchmark on physical A7/A9.  
**Status: PROPOSED.**

---

## MEILIS-ADR-014 — Application ABI and Runtime execution model

**Question / context:** Should apps be native-per-architecture, portable bytecode, or both?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Native AOT per target | Best predictable startup/runtime potential and no mandatory VM. | Multiple architecture slices and package sizes; ABI compatibility must be maintained. |
| Portable bytecode + interpreter | Distribution portability and easier verifier/sandbox model. | Interpreter speed, memory, runtime/GC and native binding costs on 512 MiB. |
| AOT plus optional portable payload | Enables native Lite and portability where useful. | Larger tooling, package matrix and validation surface. |
| JIT-first | Adaptive optimization at runtime. | W^X/security, compile latency, memory, power and cold-start cost; poor baseline for legacy. |

**Why it matters:** Runtime defines application compatibility, memory, package and SDK commitments.  
**Legacy First:** no JIT or large managed runtime in mandatory boot path; native AOT is a plausible baseline but must be measured and not fixed as final yet.  
**OpenCode recommendation:** PROPOSE native AOT for the first Lite apps; investigate portable bytecode as an optional future target; reject “one binary everywhere” assumption.  
**Consequences:** ABI versioning, library lifecycle, capabilities, package manifest and app migration all depend on the choice.  
**Status: PROPOSED.**

---

## MEILIS-ADR-015 — `.meilis` extension and internal kind

**Question / context:** Can `.meilis` mean both workspace document and app/system package?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| `.meilis` only for Workspace; new app suffix | Clear file association and opening semantics. | Conflicts with explicit request for a `.meilis` app package. |
| Multiple typed kinds in one `.meilis` container | Preserves workspace extension and supports Package/System kinds under one suffix. | Parser/UX complexity; users could confuse data with executable package if UI is careless. |
| Multiple formats with same suffix but no common envelope | Minimal migration for each format. | Ambiguous detection, unsafe handler selection and long-term compatibility burden. |

**Why it matters:** extension is user-facing and relates to import/execute safety and old workspace data.  
**Legacy First:** simpler and low-memory parsing is important; untrusted package opening must never trigger execution.  
**OpenCode recommendation:** PROPOSE one envelope with magic/version/kind (`Workspace`, `Package`, `System`), but require kind/signature validation and explicit install action. Keep Workspace data-only.  
**Consequences:** existing prototype has no persisted canvas format; nevertheless, file handlers, migration, signatures and backward compatibility must be reviewed before final bytes are frozen; final envelope approval is still required.  
**Status: PROPOSED.**

---

## MEILIS-ADR-016 — Package manifest, versioning and integrity

**Question / context:** How does a `.meilis` container describe contents, trust and compatibility?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Human-readable manifest only | Easy to inspect and debug. | Canonicalization/signature ambiguity and parse/resource attacks. |
| Canonical deterministic manifest plus payload hashes/signature | Stable signed bytes; machine validation and provenance. | Requires canonical encoding, key lifecycle, revocation and manifest schema governance. |
| Separate policies for Workspace, Package and System kinds | Correctly treats data and executable trust differently. | More implementation and migration paths. |

**Why it matters:** system/app packages can execute code or replace boot artifacts; workspace data must not acquire those privileges.  
**Legacy First:** manifest parsing and signature checks must have bounded RAM and work offline; no network dependency to validate a local package.  
**OpenCode recommendation:** PROPOSE a versioned manifest, payload digest table, target profile/ISA, ABI/API requirements and explicit kind. Package/System signatures mandatory; Workspace checksum required and user signature optional; exact crypto/canonical format is a separate decision.  
**Consequences:** define unknown fields, anti-rollback, publisher keys, decompression bounds, permission preview and recovery before implementation.  
**Status: PROPOSED.**

---

## MEILIS-ADR-017 — Resource tiers and installation/persona profiles

**Question / context:** How do Lite/Standard/Advanced relate to Minimal/Standard/Personal and Simple/Kids/Creator/Developer?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| One single profile list | Simple UI model. | Mixes hardware capability, app set, persona and security; “Standard” becomes ambiguous. |
| Two axes: resource tier + user persona | Separates hardware/runtime from presentation. | Does not represent first-run app selection clearly. |
| Three axes: system tier + installation preset + persona template | Explicit composability, matches both user naming sets, permits post-install changes. | More configuration and conflict resolution; needs clear UI and schema. |

**Why it matters:** affects compatibility, app installation, accessibility, security and profile migration.  
**Legacy First:** system tier expresses qualified capability ceiling; Minimal preset can keep RAM low but cannot guarantee a device is comfortable.  
**OpenCode recommendation:** PROPOSE three fields: `systemTier` Lite/Standard/Advanced; `installPreset` Minimal/Standard/Personal; `personaTemplate` Simple/Kids/Creator/Developer; per-user overrides remain editable. Kids is not parental control.  
**Consequences:** app list, appearance and config stay editable after installation; user should approve defaults, precedence, old-profile migration, first-run flow and whether Adaptive Core recommends a tier or asks user.  
**Status: PROPOSED.**

---

## MEILIS-ADR-018 — Filesystem architecture family

**Question / context:** What own on-disk architecture suits old eMMC/SD, low RAM and power loss?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Simple block/in-place metadata | Low complexity, small RAM and potentially low write amplification. | Torn writes can corrupt references; needs precise atomic update strategy. |
| Bounded journal | Clear transaction/replay model and bounded log. | Journal writes and replay; metadata-only journal does not guarantee data atomicity. |
| Log-structured | Sequential write and natural append recovery. | Cleaning/GC can be expensive in latency, RAM and write amplification. |
| Copy-on-write/checkpoint tree | Atomic root/checkpoint and snapshots can simplify recovery. | Metadata churn, fragmentation and near-full space pressure. |
| Hybrid journal + COW root/extents | Can combine atomic metadata commits with efficient file data extents. | More structures and recovery complexity; no MEILIS evidence yet. |

**Why it matters:** filesystem failures can lose user data or make a device unbootable; FTL behavior is hidden and device-specific.  
**Legacy First:** cap metadata cache/journal/GC RAM; avoid unbounded foreground cleanup and excessive writes.  
**OpenCode recommendation:** PROPOSE read-only boot/system plus a separate user-data format candidate using bounded, checksummed metadata transactions and atomic root publication. Compare against simpler journal/log designs; do not claim a novel algorithm.  
**Consequences:** specify durability/flush semantics, `rename`/`fsync`, repair/export, encryption/key recovery, reserved space and flash wear; prototype through fault-injected virtual block devices before physical eMMC.  
**Status: PROPOSED.**

---

## MEILIS-ADR-019 — Filesystem integrity, encryption and recovery

**Question / context:** What data guarantees are required, and how are keys/recovery handled?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Checksums + crash recovery, no encryption initially | Lower implementation cost and easier recovery testing. | Does not protect confidentiality or malicious modification. |
| Full-volume/content encryption from first release | Confidentiality when device is lost; clear user security posture. | Key bootstrapping/recovery, old-device crypto performance, forgotten-password/data-loss risk. |
| Optional per-user encryption after boot/storage model | Supports use cases and separates keys/data. | More complex metadata/key hierarchy, migration and permissions. |

**Why it matters:** “secure filesystem” is not one feature; integrity, confidentiality, atomicity and recovery differ.  
**Legacy First:** encryption and checksums consume CPU, RAM and I/O; measure on Cortex-A7/A9 and do not make cloud/key server mandatory.  
**OpenCode recommendation:** PROPOSE integrity/recovery and read-only safe repair as first invariants; design encryption/key recovery separately, use reviewed cryptographic standards, and do not claim encryption before full key lifecycle tests.  
**Consequences:** user data may be unrecoverable without key backup; define threat model, backup/export and failure UX before enabling encryption by default.  
**Status: PROPOSED.**

---

## MEILIS-ADR-020 — Graphics architecture for Legacy Lite

**Question / context:** What is the minimum graphics path that retains magnetic-canvas interaction?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Software 2D only at first | Works without GPU driver; predictable fallback and memory management. | High CPU cost and rendering performance needs measurement on old Cortex cores. |
| GPU-required compositor | Can improve complex effects on supported boards. | Excludes devices lacking usable GPU/display stack and adds firmware/DMA risk. |
| Software-first with optional per-profile GPU backend | Preserves base availability while allowing acceleration. | Requires separate renderer/driver conformance and consistent visual output. |

**Why it matters:** graphics and buffers can consume a meaningful share of 512-MiB memory; GPU availability is not the same as display scanout.  
**Legacy First:** magnetic canvas and basic text/touch must work in software or low-graphics mode; 3D GPU is not required.  
**OpenCode recommendation:** PROPOSE own software 2D renderer and MEILIS display/input APIs as baseline, then optional verified per-device GPU. No Weston/DRM/Mesa toolkit is selected as product dependency.  
**Consequences:** specify modes/buffer limits/accessibility and measure touch-to-frame latency, RAM and power on physical hardware before claiming comfort.  
**Status: PROPOSED.**

---

## MEILIS-ADR-021 — Security boundary, trust chain and update authority

**Question / context:** What is trusted, which layer grants authority and how are updates recovered?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Kernel-only permissions | Small policy dependencies; enforcement close to resources. | User consent, identity, updates and policy become too large/complex for kernel. |
| User-space Security policy + kernel capability enforcement | Separates policy/UI from enforcement and permits service updates. | Bootstrap policy, broker crash and TOCTOU need fail-closed design. |
| Secure-boot-required on all devices | Strongest image-authentication story where hardware supports it. | Excludes locked/closed phones without MEILIS signing key; unavailable trust state cannot be invented. |
| Secure boot when supported, explicit unverified profile otherwise | Honest coverage and broader testability. | Security level varies by device; users need clear warning and lower trust profile. |

**Why it matters:** old phones may have no modern hardware root of trust, IOMMU or unlock route.  
**Legacy First:** security model must tolerate absent hardware security without claiming equivalent assurance; preserve offline recovery and keep Mind powerless.  
**OpenCode recommendation:** PROPOSE kernel-enforced capabilities plus separate Security policy service, signed MEILIS artifacts, staged update and exact-device trust status. Use secure boot where proven; otherwise mark unverified and limit claims. Never invent cryptography.  
**Consequences:** trust/key/recovery/rollback and driver DMA policy are blocking ADRs before package signing or real-device flashing.  
**Status: PROPOSED.**

---

## MEILIS-ADR-022 — Adaptive System and Mind authority

**Question / context:** How does hardware adaptation work without allowing AI to load unsafe code?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Static profile rules only | Deterministic, reviewable, works offline. | Unknown devices may remain unclassified; manual catalog maintenance. |
| AI-controlled discovery/driver installation | Potentially faster explanations and candidate matching. | Hallucinated support, untrusted generated code and unsafe privilege escalation. |
| Deterministic matcher + optional advisory Mind | Clear decision provenance plus useful explanation/recommendation. | Requires maintaining signed profile data and human review workflow. |

**Why it matters:** hardware IDs are incomplete evidence, and a wrong driver can brick or corrupt a device.  
**Legacy First:** local profile matching must be small/offline; no network or model in boot path.  
**OpenCode recommendation:** PROPOSE deterministic rules over validated DTB/ACPI/bus evidence and signed profiles. Mind may explain and draft a proposal; only signed code, tests, security policy and explicit approval enable a driver.  
**Consequences:** Adaptive Core consumes verified inventory and reports status; it does not create missing firmware or bypass locked boot chains.  
**Status: PROPOSED.**

---

## MEILIS-ADR-023 — Android APK compatibility

**Question / context:** What does “support APK” mean for an independent OS?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| No APK execution; provide porting docs/tools | Keeps native Runtime small and avoids Android stack requirements. | No direct Android app compatibility. |
| Selective API compatibility layer | Can support a chosen app/use case with scoped services. | Continuous framework/API maintenance; app-specific gaps and security policy mapping. |
| Android Runtime/framework compatibility environment | Highest potential app coverage. | ART, DEX, Android framework, Bionic, Binder, permissions, native ABI, graphics, firmware and substantial RAM/storage cost. |

**Why it matters:** APK is a package, not an executable; Android apps depend on a broad runtime/system-service contract.  
**Legacy First:** full Android compatibility must not be in 512-MiB boot path; measure runtime and test on exact apps/device tier.  
**OpenCode recommendation:** PROPOSE native MEILIS apps first; Android execution remains a separate optional compatibility project with exact API level, ABI and app matrix.  
**Consequences:** do not label APK support in Store or package tools until runtime and sandbox criteria pass.  
**Status: PROPOSED.**

---

## MEILIS-ADR-024 — Old Windows application compatibility

**Question / context:** Which Windows applications and architectures should MEILIS consider?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| No Windows runtime; support source/API porting | Lowest OS burden; native MEILIS ABI remains clean. | Does not run binary-only legacy applications. |
| Selected Win32 user-space API compatibility on x86-64 | Could run a curated old-app set on desktop MEILIS. | PE/COFF loader alone is insufficient; API, DLL, COM, graphics, registry and system semantics are substantial. |
| Full Windows compatibility including x86 translation on ARM | Maximum theoretical reach. | Very high CPU/memory, legal, driver and compatibility cost; poor fit for 512-MiB ARMv7. |

**Why it matters:** “old Windows apps” spans x86/16-bit/32-bit/64-bit binaries and many OS APIs.  
**Legacy First:** not a baseline Lite feature; x86-64 desktop is the most plausible initial research target, not ARMv7 phone.  
**OpenCode recommendation:** PROPOSE source/API porting and a later curated x86-64 compatibility layer, only after native Runtime is stable.  
**Consequences:** define an app test catalog and compatibility statement; do not promise universal Windows support or run Windows kernel drivers.  
**Status: PROPOSED.**

---

## MEILIS-ADR-025 — First physical test handset

**Question / context:** Which exact old phone should eventually receive first physical bring-up?

| Candidate | Advantages | Disadvantages / risks |
|---|---|---|
| HTC One V / Xperia U (512 MiB) | Direct test of the minimum memory class. | Unlock/recovery/active port evidence is weak; device and battery are old; high brick risk. |
| Galaxy Ace 2 GT-I8160 (768 MiB) | Intermediate tier and documented chain-load research. | Exact variant and restore path matter; not a 512-MiB test. |
| Galaxy S III GT-I9300 (1 GiB) | More useful existing community Linux/display/touch research for bring-up. | Does not qualify Lite minimum; old boot chain, partial features, battery/eMMC and restore risk. |
| No phone initially; QEMU only | Zero physical-device risk while boot/ABI evolves. | Cannot validate bootloader, real carve-outs, display/touch, battery or performance. |

**Why it matters:** hardware-specific boot and driver availability dominate an own mobile OS schedule.  
**Legacy First:** eventually requires both a practical 1-GiB bring-up and a genuine 512-MiB validation; one cannot substitute for the other.  
**OpenCode recommendation:** BLOCK selection pending confirmation of a user-owned test-only unit, exact SKU/revision and stock recovery evidence. If none exists, continue QEMU; do not purchase/unlock/flash autonomously.  
**Consequences:** physical bring-up is the last stage after boot emulator, recovery plan and data-safety gates.  
**Status: BLOCKED.**

| Candidate | RAM / platform | Boot, documentation and driver evidence | Advantages | Disadvantages / risks |
|---|---|---|---|---|
| HTC One V (`primo/primou`) | 512 MiB, Qualcomm MSM8255 / ARMv7 class. | Historical HTCDev unlock/RUU material; exact SKU/carrier and current recovery route need re-verification; no current MEILIS/Linux feature matrix established. | Direct minimum-class sample. | Fragmented port/recovery evidence; aged battery/storage; high risk as first bring-up. |
| Sony Xperia U (`ST25i`/`ST25a`, `kumquat`) | 512 MiB, NovaThor U8500 / Cortex-A9 class. | Manufacturer whitepaper exists; Sony unlock eligibility is variant-restricted; current Linux phone bring-up not established. | Direct 512-MiB class sample with manufacturer hardware data. | Boot/recovery eligibility and active driver coverage are uncertain. |
| Samsung Galaxy Ace 2 (`GT-I8160`, `codina`) | 768 MiB, U8500 / ARMv7 class. | U-Boot documents a `stemmy` chain-load path for the original Samsung bootloader; this is not a full OS or MEILIS port. | Intermediate tier and useful boot-chain research. | Not a 512-MiB test; exact variant and stock restore remain gates. |
| Samsung Galaxy S III international (`GT-I9300`, `m0`) | 1 GiB, Exynos 4412 / Cortex-A9 / Mali-400. | Historical community status reports display/touch/Wi-Fi/3D as working in a specific port; audio/camera/Bluetooth partial and GPS/NFC/cellular functions broken or limited. Samsung Download Mode/recovery is not a universal unbrick guarantee. | Strongest practical bring-up candidate among these references. | Does not validate Lite minimum; partial features, boot-chain and battery/eMMC risks; not qualified for MEILIS. |

No candidate has been confirmed as user-owned/available, connected or tested for MEILIS. References are secondary/community evidence, not compatibility approval.

---

## MEILIS-ADR-026 — SDK, Studio, Builder and Store sequencing

**Question / context:** When should the developer ecosystem and Store be built?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Build Studio/Store early | Visible product and developer experience. | APIs/package formats still changing; UI may mask missing platform foundation. |
| Build host SDK/Builder after compiler/API drafts, Store late | Enables testing and development without target hardware; avoids production-store trust/governance too early. | Early developer workflow is rough; host tools still need maintenance. |
| On-device self-hosted Studio first | Strong product independence and demo value. | Requires stable kernel, filesystem, Runtime, display/input and large memory; incompatible with earliest Lite goals. |

**Why it matters:** tools and distribution can become a large parallel product program.  
**Legacy First:** host Studio/Builder do not consume phone RAM; on-device IDE and Store are not required for Lite.  
**OpenCode recommendation:** PROPOSE host-side Builder/SDK CLI first, Studio after ABI/tooling stabilize, public Store last after signatures, publisher review, rollback and governance exist.  
**Consequences:** keep target OS, host development tools and repository service as separate deliverables and security boundaries.  
**Status: PROPOSED.**

---

## MEILIS-ADR-027 — “Comfortable Lite” baseline workload

**Question / context:** Which concrete local user workload defines whether a 512-MiB ARMv7 Lite configuration is comfortable enough to continue?

| Option | Advantages | Disadvantages / risks |
|---|---|---|
| Console/recovery only | Smallest boot and RAM target; useful first bring-up. | Does not satisfy the Experience/magnetic-canvas product goal. |
| Basic local Experience: canvas, settings, local documents, one foreground app, minimal services | Tests the defining offline user experience while keeping scope measurable. | Requires real display/touch, renderer, file storage and app-memory budgets; difficult on unknown phones. |
| Full modern phone workload: multitasking, radios, rich GPU UI and compatibility runtimes | Closest to a broad product promise. | Not realistic as first 512-MiB gate; huge driver/runtime, power and memory scope. |

**Why it matters:** kernel/IPC/driver and RAM architecture choices cannot be evaluated without a defined workload and success metric.  
**Legacy First:** use the basic local Experience as the eventual minimum qualification target; console-only is an engineering milestone, not a supported Lite product. Network, AI, APK and Windows compatibility are optional and excluded from the minimum workload unless explicitly added.  
**OpenCode recommendation:** PROPOSE a staged definition: first serial/recovery console; then a responsive magnetic canvas, touch/input, local `.meilis` workspace read/write, settings and one foreground native app with only mandatory services. Set frame/launch/RAM targets as test hypotheses, then calibrate on an exact 512-MiB phone.  
**Consequences:** user should decide required screen resolution, frame-rate floor, app count, connectivity and storage size before detailed kernel and graphics budgets are frozen.  
**Status: PROPOSED.**

---

## Recommended review order

1. **Product and test envelope:** define the Lite workload (ADR-027), confirm profile layers (ADR-017), and decide whether an exact reference handset is available (ADR-025).
2. **Kernel/boot/security boundary:** ADR-001, ADR-002, ADR-011, ADR-012, ADR-013 and ADR-021.
3. **Language/toolchain/bootstrap:** ADR-003 through ADR-010; language subset and compiler seed before implementation.
4. **Runtime/service experience:** ADR-014, ADR-020 and ADR-022.
5. **Data and delivery:** ADR-018, ADR-019, ADR-015 and ADR-016.
6. **Optional ecosystem reach:** ADR-023, ADR-024 and ADR-026.

No Stage 1 work should start until the user separately approves the blocking decisions and authorizes the next stage.

## Coverage of the requested A–H questions

| User question | ADRs |
|---|---|
| **A. Kernel architecture** | ADR-001 (family), ADR-002 (privilege/driver placement) |
| **B. MEILIS Language** | ADR-003 (own language), ADR-004 (first-version features), ADR-005 (syntax/types), ADR-006 (memory/concurrency) |
| **C. Compiler and Bootstrap** | ADR-007 (seed), ADR-008 (IR/backend), ADR-009 (assembler/linker), ADR-010 (build system) |
| **D. `.meilis` format** | ADR-015 (container kinds/extension), ADR-016 (manifest/version/signature/integrity) |
| **E. Profiles** | ADR-017 (resource tiers, installation presets and personas) |
| **F. ABI and system interfaces** | ADR-012 (syscalls), ADR-013 (service IPC), ADR-014 (app ABI/Runtime) |
| **G. Filesystem** | ADR-018 (structure), ADR-019 (integrity, encryption and recovery) |
| **H. First physical device** | ADR-025 (device selection); ADR-011 covers boot-chain feasibility |
| Cross-cutting decisions | ADR-020 graphics, ADR-021 Security/trust, ADR-022 Adaptive/Mind, ADR-023 APK, ADR-024 Windows, ADR-026 SDK/Store, ADR-027 Lite workload |

## Basis documents

- [`MEILIS_ARCHITECTURE_REVIEW.md`](MEILIS_ARCHITECTURE_REVIEW.md)
- [`MEILIS_COMPONENT_BOUNDARIES.md`](MEILIS_COMPONENT_BOUNDARIES.md)
- [`MEILIS_FORMAT_SPECIFICATION_PROPOSAL.md`](MEILIS_FORMAT_SPECIFICATION_PROPOSAL.md)
- [`MEILIS_PROFILE_MODEL.md`](MEILIS_PROFILE_MODEL.md)
- [`MEILIS_FIRST_IMPLEMENTATION_PLAN.md`](MEILIS_FIRST_IMPLEMENTATION_PLAN.md)
- [`MEILIS_ARCHITECTURE_DECISION_REGISTER.md`](MEILIS_ARCHITECTURE_DECISION_REGISTER.md)
- [`FOUNDATION_RESEARCH.md` §3–5 and §11](../FOUNDATION_RESEARCH.md)
- [seL4 manual and verified configurations](https://docs.sel4.systems/projects/sel4/), [Redox OS book](https://doc.redox-os.org/book/), [MINIX 3 documentation](https://www.minix3.org/doc/)
- [Exokernel paper (ACM DOI)](https://dl.acm.org/doi/10.1145/224056.224076), [MirageOS unikernel documentation](https://mirage.io/docs)
- [GCC bootstrap](https://gcc.gnu.org/install/build.html), [LLVM overview](https://llvm.org/docs/GettingStarted.html), [Reproducible Builds](https://reproducible-builds.org/docs/definition/)
- [ARM Architecture Reference Manual](https://developer.arm.com/documentation/ddi0406/latest/), [Device Tree Specification](https://devicetree-specification.readthedocs.io/en/stable/), [UEFI Forum](https://uefi.org/specifications/)
- [Linux F2FS](https://docs.kernel.org/filesystems/f2fs.html), [ext4 journal](https://docs.kernel.org/filesystems/ext4/journal.html), [littlefs design](https://github.com/littlefs-project/littlefs/blob/master/DESIGN.md)
- [AOSP ART](https://source.android.com/docs/core/runtime), [AOSP Verified Boot](https://source.android.com/docs/security/features/verifiedboot), [Microsoft PE/COFF](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)
