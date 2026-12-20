# MEILIS ZERO — foundation architecture

**Status:** own-platform design proposal; component implementation and kernel model remain open decisions.

## 1. Independence boundaries

The desired product owns its source and interfaces at each of these layers:

| Layer | MEILIS-owned deliverable | External boundary that cannot be wished away |
|---|---|---|
| Language/toolchain | MEILIS Language specification, compiler, assembler/linker plan, libraries and build graph | Processor instruction set, object/boot firmware requirements, cryptographic algorithms/standards |
| Boot | MEILIS boot image format, verifier, handoff ABI and recovery logic after the firmware boundary | ROM, OEM boot stages, UEFI or vendor secure boot may control what can execute |
| Kernel | MEILIS Kernel, VM, scheduler, IPC, system-call ABI, device/security mechanisms | ISA manuals, interrupt controllers, MMU/cache/DMA details and board wiring |
| Hardware adaptation | MEILIS profile database, compatibility evaluator, driver lifecycle and policy | DTB/FDT, ACPI, PCI/USB, eMMC/SD, display/touch protocols and proprietary firmware |
| Storage | MEILIS filesystem format, repair tools, data and update contract | Flash/eMMC FTL behavior, sector/flush semantics, hardware encryption support |
| User platform | Core, Security, Runtime, Package, Experience, Mind, Connect, Locate, Studio, Builder and Store | App source/ABI, network standards, display/audio device interfaces, signing infrastructure |

Public standards may be implemented for interoperability without using a foreign OS as the base. Firmware-provided Device Tree or ACPI data is input, not kernel architecture. Using an ISA's documented instructions is not “copying an OS”.

## 2. Candidate platform stack

```mermaid
flowchart TB
  subgraph Product[MEILIS product-owned layers]
    LANG[MEILIS Language + compiler toolchain]
    BUILD[MEILIS Build System + artifact provenance]
    IMG[MEILIS image / signature / recovery format]
    K[MEILIS Kernel]
    HAL[MEILIS architecture HAL + board adapters]
    DR[MEILIS drivers / device services]
    FS[MEILIS Storage + filesystem]
    SYS[Core / Security / Adaptive Core / services]
    ABI[MEILIS System ABI + Runtime]
    UX[Experience / magnetic canvas]
    APP[Package / apps / Store]
    DEV[SDK / IDE / Studio / Builder]
    LANG --> BUILD --> IMG --> K
    K <--> HAL
    HAL <--> DR
    K <--> FS
    DR --> SYS
    FS --> SYS
    SYS --> ABI
    ABI --> UX
    ABI --> APP
    DEV --> BUILD
    DEV --> APP
  end
  subgraph Machine[Existing device foundations]
    ROM[Boot ROM and SoC firmware]
    FW[OEM loader / UEFI / secure monitor]
    CPU[ARMv7-A / ARM64 / x86-64]
    BUS[Memory / storage / display / input / radio controllers]
  end
  ROM --> FW --> IMG
  CPU --> K
  BUS --> HAL
```

The diagram separates platform ownership from hardware requirements. The OEM boot chain is not MEILIS software simply because MEILIS uses it; if it blocks unsigned images, the device may be unsupported.

## 3. Kernel structure: evaluate before freezing

Three structures need a measured comparison:

- **Monolithic:** kernel services/drivers share one privileged address space. Potentially efficient direct calls and fewer processes, but driver defects enlarge the privileged failure domain.
- **Microkernel:** minimal mechanisms with services/drivers in user mode. Better potential fault isolation and small privileged policy surface, but more messages/context switches, extra service stacks and complex IPC/DMA design.
- **Hybrid/modular:** a carefully bounded privileged core plus isolated services and explicit “fast-path” exceptions. Can fit weak hardware if exceptions are rare and justified, but risks becoming an unprincipled monolith.

### Stage 0 design candidate

Use an **authority-oriented resource kernel**:

1. Kernel owns only the mechanisms required to enforce CPU mode, memory, scheduling, IPC, interrupt delivery and unforgeable resource capabilities.
2. Filesystem, networking, package installation, hardware policy, UI and AI are services, not kernel features.
3. Each driver is classified by observable requirements: IRQ latency, MMIO/DMA access, isolation support, restart safety and RAM/CPU budget. Placement is based on those properties—not a universal rule that all user-space or all kernel drivers are safer.
4. Only when real ARMv7 measurements show a hot path cannot meet the interaction/power requirement may a narrow implementation move into the trusted kernel boundary. That decision requires a reason, API contract, budget and rollback/fallback.
5. Common high-level contracts are independent of implementation; kernel boundary and service policy are separate decisions.

This is a MEILIS proposal synthesized from product constraints, **not a claim of a newly invented computer-science architecture** and not a copy of seL4, Redox, MINIX or Linux.

## 4. Architecture comparison criteria

| Criterion | Monolithic candidate | Microkernel candidate | MEILIS authority-kernel candidate |
|---|---|---|---|
| ARMv7 performance | Direct calls; broad privileged path. | IPC, address-space and cache/TLB costs need measurement. | Batch/shared-memory mechanisms; narrow hot-path escape subject to benchmark. |
| 512-MiB RAM | Fewer processes may save overhead; kernel code/features also consume memory. | Service stacks/queues add RAM. | Per-layer caps; combine only compatible services; optional components absent from Lite. |
| Security/fault isolation | Many device faults may affect kernel and system state. | Process boundaries can limit software faults; DMA can still bypass without IOMMU. | Authority is capability-scoped; driver class placement and DMA assumptions are explicit. |
| Bring-up and boot | Simpler call graph, but drivers may be required before a shell. | Need bootstrap, service manager and ordering. | Minimal serial/recovery kernel first; add device services in dependency order. |
| Portability | Kernel drivers often bind to SoC internals. | Small mechanisms can be reused; service contracts still require platform adapters. | Architecture HAL + board profiles + stable MEILIS service ABI. |
| Maintenance | Large privileged integration surface. | Many independent components and protocols to maintain. | Complexity budget is explicit; only a small required set is in the first target. |

No performance or RAM column here is measured for MEILIS. Existing Linux/QEMU observations are a baseline for test-method development only.

## 5. System component boundaries

- **MEILIS Kernel:** execution, memory, scheduling, IPC, interrupts, capability enforcement and minimal recovery primitives.
- **MEILIS Core:** boot/service lifecycle, sessions, component status and deterministic orchestration.
- **MEILIS Security:** permission policy, consent UI integration, audit and trust/identity interfaces. Kernel provides enforcement primitives; Security cannot override them.
- **MEILIS Adaptive Core:** local hardware inventory, profile matching, capability report and fallbacks.
- **MEILIS Mind:** optional and replaceable reasoning service; advisory only.
- **MEILIS Runtime:** stable execution contract for apps and system services, language/library runtime and compatibility routing.
- **MEILIS Package:** signed package manifest, dependency/ABI matching, install/remove and transaction boundaries.
- **MEILIS Store:** repository/catalog/consent interface; not trusted to execute code simply because it is a store.
- **MEILIS Experience:** magnetic canvas, panels, window/session management, accessibility and display policy.
- **MEILIS Connect:** opt-in communication between devices, scoped capabilities and revocation.
- **MEILIS Locate:** optional location abstraction; hardware/radio permission and offline behavior are explicit.
- **MEILIS Studio:** developer IDE/editor and debugging workflow, initially a host tool.
- **MEILIS Builder:** creates target artifacts/profiles with provenance; not a kernel service and not a privileged installer.

These are responsibilities, not processes or completed implementations. An on-device Minimal profile should not run Store, Studio, Mind, Connect discovery or Locate continuously unless a use case requires it.

**MEILIS Locate** must consume location providers through permissioned services (for example a qualified GNSS receiver or an explicitly allowed network provider), report source/precision/age, and allow coarse/unknown/offline results. Apps do not receive raw modem, Wi-Fi scan or GNSS access by default; absence of a provider does not block boot or local work.

## 6. Platform and profile architecture

- **System tiers:** Lite, Standard and Advanced are configurations of one ecosystem.
- **User profiles:** target profiles named Minimal, Standard and Personal. Existing Simple/Kids/Creator/Developer names belong to the desktop prototype until the user resolves whether they remain personas, aliases or are retired.
- **Architecture ports:** separate ARMv7-A, ARM64 and x86-64 build/boot/ABI profiles. Shared source does not imply a universal binary.
- **Device profiles:** exact board/SKU/revision plus boot path, feature evidence, drivers, firmware requirements and safe fallbacks.
- **Host integration:** macOS/Windows/Linux are development or companion environments, not MEILIS product kernel bases. Android APK/Windows support are optional compatibility layers, not a boot requirement.

## 7. References

- [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/)
- [UEFI Forum specifications](https://uefi.org/specifications/) (the specification page returned HTTP 403 to the research fetcher; verify exact revision later)
- [Linux ARM booting protocol](https://docs.kernel.org/arch/arm/booting.html): comparative handoff reference only
- [Linux F2FS design documentation](https://docs.kernel.org/filesystems/f2fs.html), [ext4 journaling](https://docs.kernel.org/filesystems/ext4/journal.html)
- [GNU compiler bootstrap process](https://gcc.gnu.org/install/build.html), [LLVM system overview](https://llvm.org/docs/GettingStarted.html)
- [`WORKLOG.md`](../WORKLOG.md), [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md), [`ARCHITECTURE/KERNEL/`](../ARCHITECTURE/KERNEL/)
