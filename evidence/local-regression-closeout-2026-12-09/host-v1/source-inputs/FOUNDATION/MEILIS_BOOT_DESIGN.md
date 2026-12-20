# MEILIS Boot — independent boot architecture

**Status:** proposed boot chain and handoff contract; no bootloader or kernel entry code.

## 1. Own boot software, existing hardware trust

MEILIS can own its second-stage/OS loader, image verifier, profile selector, kernel handoff ABI and recovery policy. It cannot replace a mask-ROM Boot ROM or silently override an OEM secure-boot policy. On a PC, UEFI or legacy BIOS mediates initial execution; on an old phone, a vendor chain may require signed images, special partitions, download mode or firmware unavailable to MEILIS.

An unsupported or locked device must be reported honestly. No unlock, bootloader write or flash operation is part of Stage 0.

## 2. Power-on-to-desktop flow

```mermaid
sequenceDiagram
  participant CPU as CPU/SoC reset
  participant ROM as Boot ROM
  participant OEM as OEM firmware / boot chain / UEFI
  participant MBL as MEILIS loader
  participant K as MEILIS Kernel
  participant INIT as Bootstrap and Core
  participant AD as Adaptive Core / drivers
  participant UX as Experience
  CPU->>ROM: reset vector and immutable first instructions
  ROM->>OEM: authenticate/execute permitted next stage
  OEM->>MBL: load only if chain policy and platform allow
  MBL->>MBL: verify signature, target profile, image and memory map
  MBL->>K: handoff CPU state, RAM map, FDT/ACPI, boot bundle and reason
  K->>K: exception vectors, allocator, scheduler, IPC and recovery console
  K->>INIT: start initial domain with minimal capabilities
  INIT->>AD: start discovery and only profile-matched drivers
  AD->>INIT: feature status / safe fallback
  INIT->>UX: start canvas and user session when display/input path is usable
```

## 3. Architecture-specific entry paths

| Target | First-stage reality | MEILIS-owned step and constraint |
|---|---|---|
| ARMv7-A old phone | Boot ROM → one or more proprietary bootloaders → vendor signature/recovery/download mechanism. Varies by exact SKU. | MEILIS image only runs if existing chain permits signed/chain-loaded image. Do not assume UEFI, Fastboot or one standard Samsung/Qualcomm interface. Keep serial/recovery route if available. |
| ARM64 tablet/phone | May be UEFI, Android boot image/AVB, vendor-specific or a combination. | Separate AArch64 entry and profile. Consume FDT/ACPI/bootconfig only after validating lengths and trust. |
| ARM64/PC | UEFI can load a PE/COFF EFI application/loader when firmware implements a compatible interface. | MEILIS may own an EFI-stage loader and then hand off to its kernel. UEFI boot services, memory map and exit/handoff rules must be verified against exact specification version. |
| x86-64 legacy PC | BIOS/CSM may start a sector/chain loader in legacy mode. | Later compatibility port; not the first boot path. Secure boot and firmware availability vary. |
| x86-64 UEFI PC | UEFI boot manager loads an EFI application from a system partition. | Preferred PC path for initial x86 port; use signed MEILIS loader when policy permits. |

The Linux ARM boot protocol is a useful reference for RAM initialization, CPU state and FDT handoff, but it does not become MEILIS’s required contract. UEFI, FDT and ACPI are standards/interfaces to firmware, not foreign kernels.

## 4. MEILIS kernel handoff contract

Define versioned architecture-specific records with a common logical schema:

- magic/version/size and checksums; target ISA, profile ID, entry state and CPU-feature snapshot;
- boot reason, verified-boot status and signature chain identifiers (including “unknown/unverified”);
- physical RAM ranges, firmware/secure-world reservations, loader/kernel/stack, FDT/ACPI, boot bundle, framebuffer and DMA carve-outs;
- immutable pointers and lengths for FDT/DTB, ACPI tables, boot configuration and init bundle;
- cache/MMU/exception/interrupt state and which CPU/core is online;
- monotonic timer source/frequency if available, boot watchdog/recovery token and entropy quality;
- early serial/console information, log buffer and loader diagnostics.

The kernel validates every offset, size, alignment, overlap and arithmetic operation before accessing memory. It does not accept a string like “GT-I9300” as authority to map arbitrary register ranges. Unknown ABI versions fail to the loader/recovery path, not to an unsafe guess.

## 5. Startup ordering and recovery

1. Firmware/loader validates the selected image and boot target; loader records a failure code if verification fails.
2. Kernel starts with interrupts controlled, maps its own code/data and establishes the minimum allocator and exception/console path.
3. Core creates the first isolated service domain and passes only bootstrap capabilities.
4. Storage/discovery services start by dependency graph; no Network, Mind, Store, Connect or model download is required.
5. Adaptive Core verifies device capabilities; Experience selects software rendering or a low-graphics/console path.
6. Health status is returned to the boot manager. A new system slot is marked good only after explicit boot success; exact A/B/recovery mechanism depends on hardware.

If the boot chain cannot expose a safe rollback, MEILIS must not promise one. System update must not overwrite user `.meilis` workspace data. Signed recovery bundles and update-key rotation are separate design requirements.

## 6. Locked bootloaders and firmware

A locked device may refuse a custom OS image, restrict critical partitions, require vendor signing keys, or disable user unlock. Android documentation describes OEM-unlock eligibility and possible factory reset for supported Android flows; this does not generalize to every 2012 phone. Proprietary firmware may be necessary for radios, GPU, camera, PMIC or storage and can have separate license/security lifetime.

Per-device compatibility record must include exact model/SKU/revision, carrier/region, bootloader lock state, image format, signing policy, chainload evidence, stock restore source, data-wipe behavior, secure-world assumptions and unresolved risks.

## 7. Sources

- [ARM booting documentation (Linux handoff reference)](https://docs.kernel.org/arch/arm/booting.html)
- [Device Tree Specification](https://devicetree-specification.readthedocs.io/en/stable/)
- [UEFI specifications](https://uefi.org/specifications/) (direct page retrieval returned HTTP 403; confirm exact release and handoff details before implementation)
- [Linux ARM UEFI support notes](https://docs.kernel.org/arch/arm/uefi.html)
- [AOSP Verified Boot](https://source.android.com/docs/security/features/verifiedboot)
- [AOSP bootloader lock/unlock](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking)
- Project status: [`STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_2_DEVTMPFS_FIX.md`](../experiments/linux-boot/STAGE_6_2_DEVTMPFS_FIX.md), [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md).
