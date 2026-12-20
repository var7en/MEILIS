# MEILIS Boot Architecture

**Status:** research proposal; no MEILIS bootloader, kernel entry protocol or recovery flow implemented.

## 1. Common boot stages

```mermaid
sequenceDiagram
  participant HW as Boot ROM / platform firmware
  participant BL as Existing bootloader / UEFI
  participant MB as MEILIS boot stage
  participant K as MEILIS Kernel
  participant BOOT as Minimal bootstrap/init environment
  participant S as Core, drivers and system services
  participant UX as Experience / user
  HW->>BL: establish initial trust and load next stage
  BL->>MB: authenticated image + device/boot metadata (platform-specific)
  MB->>MB: validate profile, image signatures, memory map, DTB/ACPI, init bundle
  MB->>K: enter architecture-specific state with bounded handoff
  K->>K: CPU, exceptions, timer, memory, console, capability root
  K->>BOOT: create initial user address space + boot capabilities
  BOOT->>S: start boot-critical services and device drivers
  S->>S: test storage, input/display, power; degrade safely if absent
  S->>UX: start Experience when a usable profile is available
  UX-->>S: normal local operation
  K-->>BL: watchdog/boot-status result or recovery handoff
```

## 2. Boot contract

Every MEILIS kernel image needs a versioned handoff contract. It must state:

- entry address and CPU execution state, exception level/mode, interrupt mask and supported feature bits;
- MMU/cache state, coherency assumptions, required barriers and DMA quiescence;
- physical RAM ranges and all reservations (firmware, secure monitor, bootloader, kernel, DTB/ACPI, init image, framebuffers, DMA);
- immutable pointer/size/version for FDT/DTB or ACPI tables, boot command/config, boot reason and verified-boot status;
- init/boot bundle location and length, image hashes/signature chain, entropy seed quality indicator;
- early console/debug output, timer source if available, boot watchdog and recovery request.

The kernel validates every pointer, size, alignment and range before use. The boot stage owns hardware initialization that must happen before the kernel can safely assume the platform is running. Nothing in the contract implies all firmware is trusted; profiles can mark evidence unauthenticated.

## 3. Platform boot paths

### ARMv7-A smartphones (Legacy First)

Expected chain, varying by exact device:

`SoC Boot ROM → OEM primary/secondary bootloader(s) → signed/verified boot stages and vendor configuration → possible recovery/download mode → permitted chain-loaded or installed MEILIS image`.

For a 2012 phone, the boot protocol is not standardized across vendors. It may require proprietary bootloader stages, signed images, special USB download tools, vendor firmware or a chainload route. A locked bootloader can refuse a custom image; unlocking may wipe data or be unavailable. A Linux `zImage` boot convention is a useful reference for ARM register/DTB handoff, **not** MEILIS’s required ABI and not proof a phone bootloader will invoke it.

Required per-device research before any real-device operation: exact model/SKU/revision, bootloader state, allowed image signatures, kernel/DT handoff, secure monitor/TEE boundary, stock firmware package, recovery/unbrick evidence, backup and explicit user approval. Existing Foundation research names `GT-I9300` as a possible bring-up candidate; it is not selected hardware, and no physical test/flash is authorized.

### ARM64

Use UEFI where the target actually exposes a compatible UEFI boot path; otherwise define a documented platform handoff with FDT or ACPI evidence. AArch64 entry level, MMU setup and image container differ from AArch32 and must not be reached by reusing the ARMv7 entry code. Boot ROM, vendor boot chain, secure monitor, Android boot image and AVB metadata may remain vendor-controlled.

### x86-64 PCs

UEFI/PE/COFF EFI application is the recommended first PC boot route; BIOS/CSM can be a later compatibility project, not part of the initial kernel contract. UEFI provides boot services and a memory map that must be explicitly exited/handed off before the kernel replaces firmware page tables or uses memory. ACPI/SMBIOS/PCI enumeration are platform evidence; they do not supply MEILIS drivers.

### Tablets

Treat tablet as a device form factor, not a boot architecture. It may use phone-like locked ARM firmware, UEFI ARM64, or a PC boot path. Profile exact SoC, panel, touch controller, PMIC, secure-boot policy and recovery route.

## 4. Device Tree, ACPI and memory discovery

- **Device Tree/FDT:** preferred first portable description for ARMv7 board bring-up. Consume memory, reserved regions, CPU nodes, bus `compatible`, MMIO ranges, interrupts and DMA windows. A DTB is declarative input; its presence does not imply a matching driver.
- **ACPI:** use where platform firmware supplies tables, especially UEFI PCs and some ARM64 platforms. Validate lengths/checksums/relationships and keep ACPI-specific parsing behind the platform discovery adapter.
- **UEFI memory map:** preserve types and reservations through `ExitBootServices`; do not reallocate pages owned by firmware before the required transition.
- **Other sources:** PCI/USB discovery after the corresponding bus controller is operational; bootloader configuration and signed MEILIS profile provide supplemental IDs.

All sources are treated as bounded, potentially malformed data. Detect overlap/overflow, duplicate ranges, invalid table pointer, unsupported versions and resource conflicts before enabling allocators or drivers. There is no “scan all MMIO and see what responds” fallback.

## 5. Boot bundle and bootstrap services

Proposed boot artifact set per hardware profile:

1. signed boot-stage/kernel image with ISA and board-profile ID;
2. optional FDT/ACPI overlay or signed profile data, validated against the base firmware tables;
3. minimal signed boot bundle containing bootstrap, console, device manager, required storage driver(s), recovery shell and boot-status writer;
4. later user-space service/application images, loaded only when their required device capabilities are available.

The bootstrap first establishes a local recovery/serial console and records a structured failure code. Then it starts only services needed to discover storage and provide the requested baseline. Experience starts after a known display/input or declared fallback exists. Mind, Connect and network are not boot-critical.

## 6. Failure recovery and update model

- Keep at least one independently bootable recovery route; exact A/B, recovery partition or external restore procedure depends on the device.
- Stage a new signed image and profile, validate signature, target compatibility and free space, then commit boot selection only after a healthy boot confirmation.
- Watchdog timeout, kernel panic, failed essential service or failed health test returns to known-good image/recovery where hardware supports it.
- Never infer that “A/B is available” from a generic design diagram; old phones may have fixed partitions, vendor bootloader constraints, no safe rollback or fragile eMMC.
- System update never overwrites `.meilis` user workspaces; data backup/migration and anti-rollback need independent policy.

## 7. Boot measurements

Record separate timestamps: Boot ROM/firmware (if observable), bootloader start/end, kernel entry, core memory/IRQ ready, bootstrap launch, storage-ready, input/display-ready, Experience first frame and login-ready. Report median/p95 over repeated physical cold boots, power source, thermal state, profile and firmware.

QEMU timestamps are useful for deterministic functional regression on the same host/config, not a phone speed claim. Bootloader timings may be unavailable on locked devices; report that gap rather than estimating it.

## 8. References

- [Device Tree Specification: FDT, nodes, memory and reservations](https://devicetree-specification.readthedocs.io/en/stable/)
- [UEFI specifications](https://uefi.org/specifications/) (direct page retrieval was blocked during this research; verify exact version during implementation)
- [Linux ARM UEFI support notes](https://docs.kernel.org/arch/arm/uefi.html): comparative reference for UEFI configuration tables and memory-map handoff, not a MEILIS boot contract
- [Linux ARM booting protocol](https://docs.kernel.org/arch/arm/booting.html): comparative reference for AArch32 handoff and DTB placement, not a MEILIS ABI
- [Linux ARM64 booting](https://docs.kernel.org/arch/arm64/booting.html)
- [AOSP — bootloader lock/unlock model](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking)
- [AOSP — Verified Boot](https://source.android.com/docs/security/features/verifiedboot)
- [Redox boot process](https://doc.redox-os.org/book/boot-process.html) (implementation reference; its page notes an out-of-date overview diagram)
- [`FOUNDATION_RESEARCH.md` §4 and §11](../../FOUNDATION_RESEARCH.md), [`STAGE_5_9_FIRST_BUILD.md`](../../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md).
