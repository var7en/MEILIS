# MEILIS Hardware Foundation — Legacy First

**Status:** hardware taxonomy, test profile and unverified RAM envelopes; no reference device selected.

## 1. Legacy-first device classes

| Profile | Target class | Expected constraints | Qualification requirement |
|---|---|---|---|
| **Lite / minimum** | ARMv7-A, Cortex-A7/A9/A15 class, 512 MiB installed RAM, old phone (~2012) | Unavailable firmware/GPU carve-outs, 32-bit address space, low memory bandwidth, weak CPU/GPU, limited flash and battery, vendor boot chain, proprietary radio/PMIC firmware. | Exact 512-MiB physical device test; QEMU `-m 512M` is only functional emulation. |
| **Standard / legacy middle** | ARMv7-A, 768 MiB–1 GiB | More resident capacity but still old SoC, old storage/display, limited software support. | Repeat same workload and recovery/latency tests; no linear projection from 512 MiB. |
| **Advanced** | ARM64 and/or stronger ARMv7, initially 2 GiB+ as a research class | More RAM and optional hardware features; larger UI/app workloads possible. | Exact platform and driver tests. Advanced must not move Lite minimum upward. |
| **x86-64 development/desktop** | PC/VM systems | UEFI/ACPI/PCI and different cache/interrupt/boot model. | Separate architecture port and device profile; does not qualify mobile support. |

These capacities are installed-RAM buckets, not RAM guaranteed to the OS. Firmware, secure world, GPU/display, DMA buffers and bootloader can reserve memory. Stage 6.4’s Linux QEMU memory accounting is useful as a methodology example, not a MEILIS estimate.

## 2. CPU feature policy

ARMv7-A is the minimum ISA family under consideration. Cortex-A7, Cortex-A9 and Cortex-A15 are not treated as identical:

- query actual architecture revision, A32/T32 state, VFP/NEON, MMU/page-table mode, cache topology, CPU count and timer/interrupt features before using them;
- generic kernel baseline must not execute optional NEON/FPU instructions until detected and enabled;
- specify a 32-bit ABI and pointer/physical-address model explicitly; LPAE is optional and cannot be assumed on all boards;
- plan UP first, then SMP; CPU count in DTB does not prove all cores start correctly;
- test cache maintenance, barriers, TLB behavior, alignment and atomics on actual silicon.

ARM64 is a separate port, not “ARMv7 with larger pointers”: exception levels, system registers, page tables, boot state, atomics and ABI differ. x86-64 adds UEFI/ACPI/PCI/APIC/interrupt and PE/COFF/ELF ecosystem interactions; it must not distort the ARMv7 minimum.

## 3. Memory-envelope hypothesis

The following is a planning hypothesis carried from prior kernel research, **not validated for an own kernel**. It assumes illustrative firmware carve-outs and uses disjoint budget buckets for planning:

| RAM bucket (MiB) | 512 Lite | 768 Standard test | 1,024 Standard test |
|---|---:|---:|---:|
| Hardware/firmware unavailable reserve | 64 | 64 | 96 |
| Kernel core | 16 | 20 | 24 |
| Essential in-kernel drivers | 8 | 12 | 16 |
| User-space driver services | 32 | 40 | 56 |
| Mandatory system services | 32 | 40 | 56 |
| Graphics/input working set | 40 | 48 | 64 |
| Foreground application aggregate | 96 | 160 | 280 |
| Reclaimable cache/shared IPC buffers | 48 | 80 | 128 |
| Emergency recovery/safety reserve | 96 | 96 | 128 |
| Elastic uncommitted headroom | 80 | 208 | 176 |
| **Total** | **512** | **768** | **1,024** |

If an exact phone has more reserved memory than its bucket, the profile is not automatically “512 MiB supported”; the working sets/reserve must be remeasured or the device fails qualification. No Linux `/proc` metric can simply be substituted for MEILIS allocator counters.

## 4. Storage, display and energy constraints

- Phone eMMC/SD usually presents logical blocks through an internal Flash Translation Layer (FTL); MEILIS cannot assume it knows physical NAND erase blocks. Do not use raw-NAND algorithms as a universal phone-storage strategy.
- Storage latency, flush ordering, power-loss behavior and wear vary by controller/firmware. Test actual device and filesystem semantics; QEMU is not a flash-wear simulator.
- Old display pipelines may have fixed panel timings, limited formats, hardware overlays and large carve-outs; GPU and display-controller are separate hardware functions.
- Low-end GPU support may be absent or proprietary. Basic 2D and magnetic canvas must have a software path; no GPU or APK support claim from a SoC name.
- Battery capacity, internal resistance, PMIC control, thermal throttling and suspend/resume can dominate old-device UX. QEMU cannot establish energy performance.

## 5. Proposed comfort and measurement criteria

Targets are to calibrate on hardware; they are not claims:

| User-visible measure | Draft Lite goal | How to test |
|---|---|---|
| Kernel entry → core/recovery console | ≤2 s on an emulated reference for same-build regression; measure physical separately. | Host monotonic plus serial markers, fixed QEMU profile, separate firmware time. |
| Kernel entry → first usable Experience frame | ≤5 s target on an exact supported device after display/input drivers qualify. | Cold boots, panel-ready marker, actual first frame and input response. |
| Magnetic-canvas drag and touch | 30 fps sustained on baseline Lite display mode; input-to-visible-frame p95 ≤50 ms, p99 ≤100 ms. | Identical workload; real touch/display timestamps; record drops and thermal state. |
| Foreground launch | First baseline app p95 ≤500 ms after service-ready, excluding first-ever installation/compile. | Cold/warm launch distinguished, storage and CPU frequency recorded. |
| System idle | Mandatory services within the RAM envelopes; no optional background service without need. | Own allocator/process counters plus service inventory. |
| Memory pressure | Preserve 96-MiB emergency reserve in the 512-MiB budget and keep input/recovery responsive. | Controlled allocation pressure, service crash, filesystem transaction and reboot recovery. |
| Power | No fixed mW promise before a reference phone is chosen. | Measure battery-rail current in boot idle, screen-on, interaction, radio idle and suspend; compare baseline firmware where available. |

QEMU results are functional and regression evidence. CPU timing, energy, thermal behavior, touch latency, GPU pipeline and memory carve-outs require a physical device.

## 6. Reference-device status

Existing research considered HTC One V/Xperia U (512-MiB candidates), Galaxy Ace 2 GT-I8160 (768-MiB class) and Galaxy S III GT-I9300 (1-GiB practical bring-up candidate). None is approved, acquired, connected, unlocked, flashed or tested for MEILIS ZERO. Community Linux status is not a MEILIS compatibility claim. Any first handset choice requires exact SKU/revision, bootloader state, stock restore evidence, battery/storage condition and explicit user approval.

## 7. Sources

- [`FOUNDATION_RESEARCH.md` §4 and §11](../FOUNDATION_RESEARCH.md)
- [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md)
- [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md)
- [ARM Architecture Reference Manual](https://developer.arm.com/documentation/ddi0406/latest/)
- [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/)
- [QEMU Arm system emulator documentation](https://www.qemu.org/docs/master/system/target-arm.html)
