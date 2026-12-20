# MEILIS Hardware Adaptive Architecture

**Status:** Stage 6.6 proposal. No hardware database, discovery service or driver loader has been implemented.

## 1. Goal and non-goals

MEILIS should identify a device from trustworthy firmware/board data, discover what is present, match only known-compatible drivers and services, select a conservative configuration, and explain what is unsupported. Users should not have to hand-enter dozens of technical settings.

“Adaptive” does **not** mean guessing undocumented register maps, downloading arbitrary code, or claiming support from a CPU/GPU name. It is a deterministic, auditable pipeline; MEILIS Mind may explain evidence but cannot decide or perform privileged kernel changes.

## 2. Discovery-to-profile pipeline

```mermaid
flowchart LR
  ROM[Boot ROM / bootloader / firmware] --> H[Validated handoff: memory map, DTB or ACPI, boot reason]
  H --> DISC[Read-only discovery]
  DISC --> INV[Hardware inventory + provenance]
  DB[Signed MEILIS Hardware Profile DB] --> MATCH[Deterministic compatibility matcher]
  INV --> MATCH
  MATCH --> PLAN[Driver/service plan + capability grants]
  PLAN --> VERIFY[Signature, ABI, dependency and policy checks]
  VERIFY --> LOAD[Load approved user-space drivers/services]
  LOAD --> HEALTH[Health checks and device tests]
  HEALTH --> CONFIG[Adaptive Lite/Standard/Advanced configuration]
  CONFIG --> REPORT[User report: supported / partial / unsupported / unknown]
  M[Optional Mind] -. read-only explanation/recommendation .-> REPORT
  M -. cannot load code or grant capability .-> PLAN
```

Each state transition writes a bounded, privacy-conscious diagnostic record: source, profile/database revision, matched IDs, driver build/signature, test status, failure class and timestamp. Hardware inventory can be exported locally without network access.

## 3. Hardware discovery sources and trust

| Information | Preferred source | Validation and limit |
|---|---|---|
| CPU architecture/features | CPU identification registers (for AArch32/AArch64), firmware/ACPI CPU tables, and per-CPU bring-up | Cross-check architectural feature bits; never infer GPU/display capability from CPU model alone. Do not execute optional instructions before feature gating. |
| CPU count/topology | Device Tree `/cpus`, ACPI processor/topology tables, runtime CPU bring-up | Firmware may describe possible CPUs rather than online/working cores; report both. |
| RAM ranges and reserves | Bootloader handoff, DTB `/memory` and `/reserved-memory`, ACPI memory map/UEFI memory map when applicable | Bounds, alignment, overlaps, arithmetic overflow and reserved ranges validated before allocator use. Never discover RAM by destructive writes on a phone. |
| Board/SoC identity | DTB `compatible` chain, ACPI IDs, platform/SMBIOS/firmware identifiers, signed profile fingerprint | A string is a hint, not proof: require corroborating subsystem IDs and tested profile. |
| MMIO and IRQ resources | Device Tree `reg`, interrupts, `dma-ranges`; ACPI resource descriptions; bus enumeration | Treat tables as untrusted input even when supplied by firmware; validate against physical memory map and permitted controller ranges. |
| PCI/USB/other buses | Bus configuration space and standard enumeration after a safe bus-controller driver is active | Enumerate only supported buses; no blind scanning of arbitrary physical addresses or device registers. |
| Display/input/storage/power | Device IDs, DT/ACPI bindings, bus enumeration plus explicit driver health tests | Capability result advances only after actual device operation (e.g. console, panel, touch, storage read/write) is verified. |
| Boot/security state | Verified-boot result from trusted boot stage, secure-boot variables, bootloader state, recovery information | If the boot chain cannot provide authenticated state, say “unverified”; do not invent a secure-boot claim. |

DTB/ACPI describes platform resources and topology; it does not supply a driver, firmware blob, working panel sequence or proof that the hardware is safe to use. Firmware tables are parsed with size/version/bounds checks and retained as read-only evidence where possible.

### Cortex-A7 / A9 / A15 compatibility policy

All three are relevant ARMv7-A-class Legacy First targets, but a core-family string is not a complete feature contract. The profile must record actual AArch32/A32/Thumb-2 support, VFP/NEON availability, MMU/page-table features (including whether LPAE is available), CPU count/SMP behavior, interrupt/timer topology, cache/coherency and board DMA constraints. Kernel baseline code must not execute optional NEON/VFP instructions before feature gating; optimized paths are selected only after runtime detection. Even an identical Cortex-A9 name does not make two phone boards interchangeable.

## 4. MEILIS Hardware Profile database

One profile identifies a specific board/SKU/revision and software compatibility envelope, not merely a SoC family. Proposed profile fields:

- stable profile ID, aliases, manufacturer/model/SKU/board revision and source provenance;
- CPU ISA, supported architectural features, MMU/page-table mode, endianness and ABI;
- RAM ranges, known reservations/carve-outs, DMA address width/coherency limits;
- boot-chain type, entry protocol, signed-image requirements, unlock/restore evidence status;
- compatible Device Tree/ACPI IDs and minimum/maximum firmware versions where known;
- device inventory and dependency graph: interrupt controller, timer, storage, display, touch, audio, radios, sensors and power;
- driver/service package IDs, cryptographic signatures, version constraints and capability requests;
- test record per feature with exact image/profile, date, method, result (`works`, `partial`, `broken`, `untested`) and logs;
- safe fallback profile, unsupported features and data-loss/boot risks.

Database updates are signed and versioned. A profile cannot grant wider kernel privilege than policy allows. New or contradictory evidence creates a review item rather than silently changing the tested status.

### Compatibility state vocabulary

`unknown` → `identified` → `driver-candidate` → `driver-loaded` → `feature-tested` → `profile-qualified`.

The user-facing result must distinguish “device ID recognized,” “driver exists,” “driver started,” “feature passed,” and “MEILIS release qualified.” Recognition alone never implies support.

## 5. Driver framework and dependency matching

1. Enumerate bus/controller objects from validated firmware tables and supported bus probes.
2. Match candidates using bus ID + compatible IDs + board revision + resource requirements + driver ABI + required firmware version.
3. Resolve dependencies as a DAG; detect cycles and missing providers before start.
4. Verify signature/provenance and policy; grant only required MMIO range, IRQ, DMA buffer and device-service capabilities.
5. Start driver service unprivileged in a constrained domain where the hardware allows it; monitor health and request completion.
6. Test a read-only/safe probe first; perform state-changing initialization only if driver policy and platform profile permit it.
7. On fault/timeout, revoke handles, stop/restart under bounded policy, mark dependent features unavailable and expose a recovery/diagnostic route.

On ARMv7 phones without an IOMMU, a process boundary does **not** stop a bus-mastering device from corrupting RAM. Drivers that program DMA need a verified DMA domain, carefully controlled bounce/shared buffers and cache maintenance; if none is available, mark hardware unsupported or treat the relevant driver as part of the explicitly trusted TCB. Never claim DMA isolation where hardware lacks it.

## 6. Adaptive configuration

Use signed, deterministic policy rules for:

- choosing the supported kernel/platform profile and service set;
- setting application, graphics, cache and background-service envelopes from measured available RAM;
- selecting resolution, buffer count, software vs. GPU path and reduced effects;
- enabling only verified peripherals and firmware;
- selecting event-driven power/suspend policy and permitted wake sources;
- choosing fallback behavior: console, software 2D, storage recovery, or “boot unsupported” with a clear reason.

Policy is conservative: do not infer missing hardware, do not enable unknown devices, do not auto-flash firmware, and do not optimize away the user's requested capability without a report. Configuration changes are staged and reversible; boot-critical updates require signed image policy and recovery support.

### MEILIS Mind boundary

Mind may analyse diagnostic reports, explain why a match failed, search an already-approved local profile catalog, and draft a driver-adapter proposal for developer review. It:

- has read-only inventory access unless the user grants a specific data permission;
- cannot modify page tables, set interrupt routing, map arbitrary MMIO, write boot partitions, sign packages or inject kernel code;
- cannot make an unreviewed driver active because a model “recognizes” a device;
- may return a recommendation only; deterministic checks, signature verification, tests and explicit user/administrator approval control activation;
- remains optional, local-first and absent from kernel boot dependencies.

## 7. Universal architecture, per-device artifacts

“One kernel by architecture” means shared kernel concepts and system ABI, not one universal binary. Differences include:

- instruction set, word size, exception levels/modes, page-table formats, atomics and calling conventions;
- boot image container, entry-state requirements, DTB/ACPI handoff and secure boot chain;
- SoC memory map, interrupt/timer/GPIO/DMA controller, panel sequencing and power circuitry;
- required board drivers, firmware blobs, RAM carve-outs and module/signature policy.

Build separate kernel images for at least `armv7a` (AArch32), `aarch64` and `x86_64`, with explicit board-profile artifacts. A multi-device installer may package several signed artifacts and select one after validation; it still cannot safely replace per-board kernel configuration and recovery.

Portable layers are: common Rust kernel mechanisms → architecture HAL → bus/controller abstractions → SoC/board adapters → signed MEILIS Hardware Profile → user-space MEILIS System Interface. No application sees physical addresses, raw interrupt numbers or DTB layout.

## 8. Source references

- [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/) and [official release list](https://www.devicetree.org/specifications/)
- [Linux Device Tree binding documentation](https://docs.kernel.org/devicetree/bindings/)
- [UEFI specifications](https://uefi.org/specifications/) (official site; direct specification retrieval was blocked in this research environment)
- [ACPI specifications](https://uefi.org/specifications) (published via UEFI Forum; exact firmware implementation remains platform-specific)
- [Redox hardware support](https://doc.redox-os.org/book/hardware-support.html), [drivers](https://doc.redox-os.org/book/drivers.html)
- [seL4 supported platforms](https://docs.sel4.systems/Hardware/)
- Local platform evidence: [`FOUNDATION_RESEARCH.md` §4 and §11](../../FOUNDATION_RESEARCH.md); `GT-I9300` is an untested 1-GiB candidate, not an approved MEILIS device.
