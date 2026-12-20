# MEILIS ZERO — component boundaries and dependency graph

**Status:** Stage 0.1 ownership proposal. Interfaces are concepts, not implemented ABIs or approved API schemas.

## 1. Dependency graph

Arrows below mean **required startup/build dependency**, not every runtime message. RPC and event traffic may be bidirectional; that does not make both components require each other to boot.

```mermaid
flowchart TD
  HW[ROM / OEM firmware / UEFI] --> BOOT[MEILIS Boot]
  HWF[Hardware Foundation schemas / signed profile data] --> BOOT
  BOOT --> K[MEILIS Kernel]
  K --> CORE[MEILIS Core bootstrap / service lifecycle]
  K --> SEC[MEILIS Security service]
  CORE --> SEC
  K --> DF[Driver Framework]
  HWF --> DF
  CORE --> DF
  K --> AD[Adaptive Core]
  HWF --> AD
  DF -. optional health/profile evidence .-> AD
  AD -. optional status report .-> CORE
  CORE --> RT[MEILIS Runtime / stable system ABI]
  SEC --> RT
  FS[Storage / Filesystem service] --> RT
  RT --> EXP[MEILIS Experience]
  CORE --> EXP
  SEC --> EXP
  DF --> EXP
  RT --> APP[MEILIS apps]
  PKG[MEILIS Package service] --> INST[Installed app/system artifacts]
  SEC --> PKG
  FS --> PKG
  INST --> APP
  PKG --> STORE[MEILIS Store client]
  CORE -. optional read-only suggestions .-> MIND[Optional Mind]
  SEC --> MIND
  CORE -. optional service .-> CON[Optional Connect]
  DF --> CON
  SEC --> CON
  CORE -. optional service .-> LOC[Optional Locate]
  DF --> LOC
  SEC --> LOC
  LANG[MEILIS Language spec] --> COMP[MEILIS Compiler]
  COMP --> BS[MEILIS Build System]
  BS --> BUILDER[MEILIS Builder]
  BS --> STUDIO[MEILIS Studio]
  HWF --> BUILDER
```

Solid arrows mean a required dependency or provided artifact/interface. Dashed arrows mean optional event/suggestion/service relationships; they are not boot prerequisites. `MEILIS Core bootstrap` is the minimal first user-space supervisor. It can start while device discovery is incomplete; it starts Security and Driver Framework in a fail-closed order. Driver health is an optional input to Adaptive Core, not a prerequisite for the Core service itself. Kernel Memory is an internal Kernel subsystem, not another daemon.

## 2. Ownership contract for each component

| Component | Purpose and owned responsibilities | Inputs / outputs or interface | Required dependencies | Forbidden responsibilities | Consumers / prerequisites |
|---|---|---|---|---|---|
| **MEILIS Language** | Define syntax, types, ownership/effects, errors, concurrency and language editions. | Spec, conformance tests, IR/ABI rules. | Product use cases, hardware and security requirements. | Choosing compiler host language by fiat; changing kernel APIs without versioning. | Compiler, SDK, Kernel/driver/service/app authors. |
| **MEILIS Compiler** | Parse/type-check MEL, emit target code/debug info; own backend path over time. | Versioned source and compiler flags → object/image/debug artifacts. | Language spec, IR, ABI, target descriptions. | Operating as package Store, silently installing code, assuming LLVM/GCC is permanent. | Build System, Builder, Studio. |
| **MEILIS Boot** | Verify/select a permitted MEILIS image, validate profile/handoff, provide recovery. | Firmware state, boot image, manifest, RAM map, FDT/ACPI → Kernel handoff/status. | OEM ROM/firmware interface, signature policy, profile schema. | Replacing hardware Boot ROM; bypassing locked OEM policy; probing arbitrary MMIO. | Kernel, Recovery, Package/System update. |
| **MEILIS Kernel** | CPU privilege, memory/process/thread/scheduler/IPC/IRQ/timer/capability mechanisms. | Boot ABI, system calls, object/capability and event mechanisms. | Boot contract, ISA and hardware resource model. | Full FS, Store, AI, application policy or high-level UI. | Core, Security, Driver Framework, Runtime, services. |
| **MEILIS Hardware Foundation** | Own schemas and evidence catalog for board/SKU/features/boot/driver status. | Signed profile records with provenance/version/test evidence. | Public hardware docs, tests, release governance. | Claiming compatibility from SoC name; executing drivers or collecting private data by default. | Boot, Adaptive Core, Driver Framework, Builder, Runtime. |
| **MEILIS Driver Framework** | Device object model, dependency order, grants, lifecycle, health/restart and driver IPC. | Kernel resource capabilities + profile match → driver service lifecycle/status. | Kernel primitives, Hardware Foundation schema, Core bootstrap supervisor. | Granting arbitrary memory/DMA; loading unsigned code; allowing Mind to activate drivers. | Adaptive Core receives optional status; Core displays status; Runtime uses qualified device-class APIs. |
| **MEILIS Memory** | **Kernel subsystem**, not a separate always-on daemon: physical allocator, virtual mappings, paging policy and statistics. | Kernel internals + capability-gated memory objects to clients. | Boot RAM map, CPU MMU, allocator and Kernel object model. | Owning user-facing permissions or filesystem policy. | Kernel, driver framework, Runtime, app/resource accounting. |
| **MEILIS Runtime** | Stable app/service ABI, loader contract, libraries, language runtime and compatibility routing. | Versioned system APIs, app metadata/capabilities, service protocols. | Kernel syscalls, Core services, Security and Filesystem. | Exposing raw kernel ABI or implying APK/Windows support by parsing a file. | Experience, native apps, Studio/API tooling. |
| **MEILIS Security** | Trust policy, identity, user permissions/consent, audit, signature/key policy interface. | Boot integrity, user policy, resource requests → allow/deny/limit/audit decision. | Kernel enforcement primitives, Boot trust status and initial signed policy. | Weakening kernel checks, trusting an unsigned profile, giving Mind signing authority. | Core, Runtime, Package, Store, Connect, Locate, Experience. |
| **MEILIS Core** | Bootstrap/service lifecycle, sessions, health status, global configuration and policy orchestration. | Kernel object API; Security decisions when available; driver/profile status; service contracts. | Kernel and minimal bootstrap supervisor. Sensitive actions fail closed until Security is ready. | Owning hardware-specific register drivers or requiring Mind/network/Store to boot. | Runtime, Experience, Adaptive Core reports, Connect, Locate, Mind (optional). |
| **MEILIS Adaptive Core** | Read-only inventory, deterministic compatibility evaluation, safe configuration and fallback recommendation. | Hardware inventory + signed profiles + optional driver test states → config proposal/report. | Hardware Foundation catalog and Kernel inventory. Driver status is a later optional event feed. | Loading code, signing packages, bypassing Security, requiring AI/cloud. | Core, Builder, user-facing compatibility reports. |
| **MEILIS Experience** | Magnetic canvas, window/session UI, accessibility, input/display policy and appearance. | Runtime/UI API, Display/Input services, user profile and permission state. | Runtime, Core session, Security and qualified display/input services. | Direct MMIO, kernel policy, forced app restrictions or Mind dependency. | User, apps/widgets, Studio previews. |
| **MEILIS Mind** | Optional explanation, local analysis and proposed automation intents. | Read-only/capability-scoped event data → suggestion or typed intent. | Runtime, Security policy and explicitly enabled data access. | Boot-critical action, permission grant, kernel code injection, signing or arbitrary shell. | User/Core approval path only. |
| **MEILIS Connect** | Optional paired-device communication, notifications and scoped data transfer. | Authenticated peers, network service, per-feature capability/consent. | Core identity/session, Security and network driver/service. | Running without consent, exposing camera/mic/clipboard by default, being a boot dependency. | Apps, Experience, paired devices. |
| **MEILIS Package** | Validate package container/manifest/signature, dependency/ABI, install/remove and transaction. | Typed package (candidate `.meilis`) + publisher trust → installed app/system artifact/status. | Security verifier, Runtime/API catalog, Filesystem and system-update boundary. | Executing at download/open time; kernel replacement outside protected system update; requiring Store. | Store, Builder, Runtime, user/admin. |
| **MEILIS Store** | Catalog, repository metadata, publisher listing, consent and updates discovery. | Signed catalog + network/local repo → candidate package metadata. | Package format, publisher identity, Security and Connect/network when online. | Being kernel trust root, installing without Package verification or requiring Internet for local use. | Users, Package client, publishers. |
| **MEILIS Locate** | Optional location abstraction with source, precision, age, permission and offline state. | GNSS/network providers + user consent → coarse/fine/unknown location result. | Driver Framework providers, Security and Core API. | Raw modem/Wi-Fi scan/GNSS access for apps; sending data to cloud without consent. | Apps/Experience through Runtime. |
| **MEILIS Studio** | Host-first IDE/editor, language diagnostics, debugging and project workflow. | MEL source, SDK, compiler diagnostics and device/emulator profile. | Compiler, SDK, Build System and test adapters. | Requiring Studio to boot target OS or flashing devices silently. | Developers, Builder, package authoring. |
| **MEILIS Builder** | Host-first orchestrator to choose target profile and invoke reproducible OS/app builds. | Locked sources, profile, compiler/build graph → images/packages/provenance report. | Build System, Compiler, Hardware Foundation catalog, signing workflow. | Being the kernel, acting as runtime installer without consent, claiming unsupported devices. | Studio, release engineers, Package/Store pipeline. |

## 3. DAG and no-cycle rules

1. **Kernel does not depend on Core/Runtime/Experience.** It exports mechanisms and accepts requests; higher layers call down.
2. **Memory is inside the Kernel.** Runtime allocators are separate policies over Kernel-provided memory objects.
3. **Hardware Foundation is data/schema.** Adaptive Core consumes the catalog and inventory; Driver Framework consumes signed profile resources and manages drivers; neither owns the other’s implementation.
4. **Security policy is above Kernel enforcement.** Kernel enforces capabilities even if Security service is absent; failure denies new sensitive operations. Core may call Security but Security does not need Runtime or Mind to start.
5. **Core does not depend on Mind, Store, Connect or Locate.** Those are optional services; no response from them blocks boot.
6. **Package installation does not depend on Store.** Local/offline packages pass the same signature/permission validation. Store is a catalog client of the package schema.
7. **Builder/Studio are host tools.** They can build OS artifacts but are not required to run those artifacts; Store and target boot do not depend on Studio.
8. **Runtime ABI is versioned independently of Kernel implementation.** Compatibility adapters can change without rewriting Experience, but binary compatibility is not promised across different ISAs.

## 4. Interfaces to freeze later

- MEL source/module ABI and stable system-call surface;
- kernel object/capability schema and per-target syscall register ABI;
- driver resource/IRQ/DMA IPC and health/restart protocol;
- boot manifest and handoff ABI;
- hardware-profile schema/version and evidence vocabulary;
- Security permission vocabulary and audit event format;
- filesystem transaction and `.meilis` container schema;
- Runtime service protocols, Package manifest and Store metadata.

Each interface gets a version, owner, allowed dependency direction, error semantics and compatibility tests before implementation.
