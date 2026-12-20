# MEILIS Adaptive System — hardware discovery and configuration

**Status:** deterministic-adaptation proposal; discovery software and profile database do not exist.

## 1. Adaptive system objective

Hardware adaptation is a system service with a safe, deterministic policy—not a model making privileged guesses. It must identify evidence, distinguish unknown from unsupported, select only compatible driver/configuration bundles, test the result and explain fallback. Boot, security and local operation work without Mind or internet.

## 2. Discovery and trust

```mermaid
flowchart LR
  ROM[Boot ROM / firmware] --> H[Validated boot handoff]
  H --> CPU[CPU/feature inventory]
  H --> MEM[RAM map/reservations]
  H --> FDT[DTB / ACPI records]
  BUS[Bus enumerators] --> DEV[Device IDs/resources]
  CPU --> INV[MEILIS Hardware Inventory + evidence]
  MEM --> INV
  FDT --> INV
  DEV --> INV
  DB[Signed profile catalog] --> MATCH[Rules-based compatibility matcher]
  INV --> MATCH
  MATCH --> GRANT[Capability and dependency plan]
  GRANT --> LOAD[Verify and start driver services]
  LOAD --> TEST[Bounded feature health tests]
  TEST --> CONFIG[Select resource/display/service configuration]
  CONFIG --> REPORT[Works / partial / unsupported / unknown report]
  MIND[Optional Mind] -. read-only explanation .-> REPORT
```

### Sources of hardware facts

- **CPU:** architectural ID registers and per-core feature probes; versioned firmware tables where available.
- **RAM:** trusted handoff map, FDT `/memory` and reservations, ACPI/UEFI memory map where the boot path provides it.
- **Platform:** Device Tree `compatible` chains, ACPI identifiers, PCI/USB IDs and board/SKU identifiers from firmware.
- **Device resources:** MMIO ranges, interrupts, DMA address windows, clock/reset/power dependencies from FDT/ACPI and supported-bus enumeration.
- **Runtime capability:** successful driver start and safe feature test. “ID recognized” is not “device works”.

All firmware input is treated as untrusted bytes: length and version checks, integer-overflow checks, range-overlap checks, duplicate handling, strict unknown-field policy and parser fuzz tests. Never probe arbitrary physical addresses by reading/writing them on a phone.

## 3. Hardware Profile catalog

A MEILIS profile is keyed to a precise device and software support envelope, not “ARM phone” or a family marketing name. Proposed fields:

- vendor, exact model/SKU, board revision/region and confidence/provenance;
- processor ISA/features/topology, MMU/page-table mode, timer and interrupt controller;
- installed RAM versus usable RAM ranges, firmware/GPU carve-outs, cache/DMA coherency and address width;
- boot chain, image/signature policy, recovery route evidence and known limitations;
- display controller/panel/touch IDs and modes; storage type/geometry/flush behavior; audio/radio/sensor/PMIC dependencies;
- driver package ID, ABI, signature, firmware/blob hashes, resource requirements and dependency graph;
- test state per feature: `identified`, `driver-available`, `boot-tested`, `feature-tested`, `qualified`, `partial`, `broken`, `untested`;
- exact image/build, test method, date, logs, known failure and compatible profile version.

Catalog updates are signed/versioned and cannot grant drivers more privilege than kernel policy allows. Community or OEM claims are citations, not MEILIS verification. A device profile can be downloaded only as a signed data update; it cannot inject executable code by itself.

## 4. Driver match and load process

1. Enumerate resources using validated firmware/bus data.
2. Match exact IDs/revision, ISA/ABI, kernel interface, firmware dependencies and board profile.
3. Validate signatures, resource conflicts, driver dependencies and required capabilities.
4. Start in a restricted service domain. DMA-capable drivers require IOMMU confinement, controlled bounce buffers, or explicit trusted-domain status; lack of IOMMU can mean “unsupported”.
5. Perform safe test, monitor health and publish measured status.
6. On error, revoke handles, stop/restart under bounded policy, mark dependants degraded and use a tested fallback.

For ARMv7/A7/A9/A15, feature flags are measured, not inferred from family text. Optional NEON/VFP, LPAE, SMP, timer, GIC, DMA and cache-coherency behavior may vary. Each board needs an adapter even when the CPU core matches another product.

## 5. Adaptive configuration policy

Deterministic policy selects:

- boot/recovery profile and minimum service set;
- resource budgets from usable RAM, not installed-RAM labels alone;
- display mode, resolution, buffering, animation and software/GPU path;
- supported storage, input and network services;
- power profile (interactive, balanced, low-power), wake sources and service suspension;
- safe fallback when no display driver, GPU, radio or storage provider passes.

Changes are staged, explainable and reversible. Unknown hardware remains disabled. No automatic firmware flashing, boot-partition changes, arbitrary register writes or unattended kernel-module loading.

## 6. MEILIS Mind role

Mind can read approved diagnostic evidence and:

- explain why a device/profile did not match;
- suggest which public specification or test could close a gap;
- produce a candidate profile/driver change for developer review;
- summarize repeated crashes or power/memory results.

Mind cannot authoritatively match a driver, sign it, grant device capabilities, change boot policy, run code as the kernel or depend on cloud access for boot. All executable changes pass compiler/toolchain tests, signature/provenance validation, human review and a safe update path.

## 7. Compatibility reporting

Show separate fields for boot permission, kernel support, storage, display, touch, GPU acceleration, Wi-Fi/Bluetooth, audio, camera, power/suspend, battery/thermal, recovery and security update status. Use `works / partial / broken / unsupported / untested / unknown` with build ID, method and evidence. The system should automatically choose a usable config, but the report must state what is missing and why.

## 8. Sources

- [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/)
- [Official Device Tree specification release page](https://www.devicetree.org/specifications/)
- [UEFI specifications](https://uefi.org/specifications/) (direct read was blocked in this research; verify before coding)
- [Linux driver model](https://docs.kernel.org/driver-api/driver-model/overview.html) and [ARM boot handoff reference](https://docs.kernel.org/arch/arm/booting.html)
- [AOSP HAL overview](https://source.android.com/docs/core/architecture/hal)
- [seL4 supported hardware](https://docs.sel4.systems/Hardware/), [Redox hardware support](https://doc.redox-os.org/book/hardware-support.html)
- [`FOUNDATION_RESEARCH.md` §4, §11](../FOUNDATION_RESEARCH.md)
