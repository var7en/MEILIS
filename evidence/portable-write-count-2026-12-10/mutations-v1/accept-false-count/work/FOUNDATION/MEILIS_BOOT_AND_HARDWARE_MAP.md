# MEILIS — boot and hardware map

**Stage:** 0.5 boot-chain and GT-I9300 hardware dependency map  
**Date:** 2026-12-01  
**Status:** desk research. No hardware addresses are invented or prescribed for implementation. No kernel architecture, boot ABI, physical device, toolchain or driver is selected.

## 1. Platform identity and evidence limits

### GT-I9300 in scope

- Exact handset class: **Samsung Galaxy S III international `GT-I9300`**, Linux device-tree compatible `samsung,i9300`, family `m0`/`midas`; Exynos 4412.
- Product references state 1 GiB installed RAM, four Cortex-A9 at 1.4 GHz, ARMv7/AArch32, Mali-400 MP4 and 720×1280 Super AMOLED. This is not ARM64. Do not substitute LTE `GT-I9305` or Qualcomm carrier models. [B1,B2]
- Upstream Linux's GT-I9300 DTS includes a nominal memory range and inherits shared Galaxy S III/Midas SoC/board nodes. This is valuable public evidence about named interfaces and wiring; it is not a Samsung SoC manual, complete schematic, bootloader handoff record, or proof that a physical revision matches every node. [B1–B4]
- All Linux device trees and driver implementations cited below are **study objects**. MEILIS may implement its own specifications, algorithms and drivers; copying them or depending on Linux is not proposed.

### Evidence statuses

| Status | Meaning |
|---|---|
| **Documented in exact/shared device tree** | A mainline Linux DTS/DTSI declares that compatible/interface/resource relationship for this board family. Does not prove actual physical revision or function. |
| **Documented generic SoC block** | Exynos4/Exynos4412 source declares controller class/support. May not be enabled or connected on GT-I9300. |
| **Project/community reported** | A named third-party OS reports function; not MEILIS evidence. |
| **Inferred** | Plausible from SoC/board structure but needs independent technical confirmation. |
| **Unknown** | Exact controller, revision, electrical route, firmware, license, boot exposure or successful function not established. |
| **MEILIS test** | None. |

## 2. Power-on and trust chain

```mermaid
sequenceDiagram
  participant B as Battery / USB / power key
  participant P as Board PMIC / reset / clocks
  participant C as SoC reset / CPU core
  participant R as Immutable Boot ROM
  participant V as Samsung vendor loader(s)
  participant L as Optional MEILIS-owned loader stage
  participant K as MEILIS Kernel
  B->>P: power request
  P->>C: rails/reset release (exact sequence unknown)
  C->>R: implementation-defined reset entry
  R->>V: select/authenticate/load permitted vendor stage
  V->>V: initialize DRAM/clocks and vendor policy (stage details unknown)
  V->>L: only if signing/unlock/chain-load path permits
  L->>L: validate image, profile, memory map and recovery state
  L->>K: hand off known CPU state and bounded boot record
  K->>K: vectors, allocator, timer/IRQ, scheduler and recovery path
```

The diagram purposely leaves vendor loader names and exact transfers unspecified: no complete public GT-I9300 primary/secondary boot-stage description was located. Existing Samsung **Download Mode** is documented for historic third-party installation, but it does not mean MEILIS can replace Boot ROM, bypass secure-boot policy, use normal fastboot semantics, or restore any unit after a failed flash. [B5,B6]

| Boundary | What is publicly supportable | MEILIS ownership / gate | Unknowns |
|---|---|---|---|
| Power/reset | Shared DTS declares PMIC regulators, power-key GPIO, charger/fuel-gauge dependencies and state relationships. [B3] | Hardware-stage sequencing is outside MEILIS if controlled by PMIC/ROM. Any later power policy must be spec-backed and fail safe. | Power-on reset vector; rail order; brown-out limits; regulator timings; which PMIC state is ROM/OEM-owned; physical battery health. |
| Boot ROM | ARM architecture explains CPU reset/exception behavior; no publicly reviewed GT-I9300 Boot ROM source, manual or immutable code image. [A1,A2] | Never assume replaceability. Product qualification is blocked if no permitted signed/chain-loaded path. | ROM implementation, authentication keys/fuses, USB recovery entry, anti-rollback. |
| Samsung loader chain | Historical LineageOS target documents Download Mode and old custom-recovery flow for exact GT-I9300/GT-I9300T; not manufacturer restore guarantee. [B5,B6] | MEILIS may own a later verifier/loader only if vendor policy permits. Keep recovery and verified stock restore as preconditions to any future physical action. | Loader versions, stage names, image format rules, unlock state and exact regional restore files per handset. |
| DRAM | GT-I9300 DTS declares a 1-GiB-class range; Exynos4412 DTS describes a memory-controller/performance domain. [B1,B4] | Trust only validated boot map/reservations; never derive free pages from installed RAM alone. | DRAM training, rank/bus timings, reserved memory, secure-world/GPU/modem carve-outs, firmware's map and memory-controller state. |
| MEILIS second stage | No MEILIS loader exists. Linux ARM's legacy protocol is one example of a loader/kernel contract, with explicit CPU state, RAM, boot data and DMA quiescence. [B7] | Define an independent, versioned contract and verify signature/profile/bounds only after a boot path is approved. | Whether GT-I9300 allows an unsigned or user-authorized stage and what data survives transfer. |

## 3. GT-I9300 component map

No register addresses are reproduced in this map. Where a controller is identified, the authoritative next step would be a matching Samsung/ARM technical manual and board/revision validation; DTS resource declarations are discovery clues, not safe permission to probe.

| Component | Publicly identified controller / interface | Evidence and confidence | MEILIS driver/service work if reachable | Unknowns / blockers |
|---|---|---|---|---|
| **UART / serial** | Exynos4 SoC DTS describes Exynos UART controllers; the shared Midas DTS selects a serial node for stdout. [B3,B4] | Generic SoC and shared-board device-tree evidence. | UART MMIO, clock/pinmux, FIFO/IRQ and bounded console/log buffer; make diagnostic console optional if not exposed. | The DT's selected node does not prove a retail GT-I9300 exposes that UART on a safe physical connector. Pin routing, voltage/cable/pinout and bootloader state remain unverified; no physical console is confirmed. |
| **RAM / memory controller** | 1-GiB nominal GT-I9300 memory range declared by board DTS; Exynos4412 platform has DRAM controller/bus/clock resources. [B1,B4] | Exact model DTS plus generic SoC tree. | Parse boot map; reserve firmware/secure/GPU/DMA; initialize allocator/MMU/cache using actual processor manuals and handoff. | DRAM topology/training code and true available memory; DTB may not be the retail loader's actual map. No memory-pressure test on phone. |
| **Internal storage** | Shared Midas DTS maps a Samsung DesignWare-style MMC host as non-removable, 8-bit, consistent with eMMC; model specifications list eMMC and storage variants. [B2,B3] | Board-family DTS + product specs. | Host-controller protocol, clocks/reset, interrupts, DMA/bounce-buffer policy, block queue, error recovery and partition abstraction. Filesystem is separate. | Exact physical eMMC part/health, controller timing, boot-region access, partition table, write-protect/flush semantics, firmware and DMA setup. |
| **microSD** | Shared Midas DTS declares a separate SDHCI interface with card-detect. [B3] | Board-family DTS. | SD host init, card insertion/removal, voltage/timing negotiation, bounded block I/O. | Exact board routing/card detect/voltage, controller behavior and card condition. |
| **Display engine** | Exynos FIMD (`samsung,exynos4210-fimd`) scanout/overlay path; Exynos MIPI-DSI host. [B2,B4] | Shared Galaxy S III DTS and generic Exynos DTS; upstream Linux FIMD driver describes buffer/pitch/vblank interactions. [B9] | Clocks/power domain, DMA-safe framebuffer, format/pitch validation, timing programming, vblank/TE synchronization, backlight/brightness and teardown. | Which hardware features/formats and alignment are safe on exact silicon; buffer address constraints; bootloader framebuffer persistence. |
| **Panel** | `samsung,s6e8aa0` MIPI-DSI panel; DTS gives a 720×1280 timing and regulator/reset relationships. [B2] | Specific shared Galaxy S III declaration; Linux panel driver contains initialization sequence for the compatible panel family. [B10] | Safe rail/reset sequence, DSI host, panel DCS setup, brightness and error handling. Keep user pixel path separate from panel control. | Exact panel revision/version, MIPI lanes/electrical details, aging, initialization differences and acceptable command/licensing source. |
| **Touchscreen** | Melfas MMS114 over I²C; declared address, interrupt, coordinate extent and supply rails. [B2] | Specific shared board declaration and public Linux driver. [B11] | I²C controller, interrupt edge/debounce, packet parser, multi-touch IDs, calibration/orientation, timestamped input and suspend/wake. | Physical controller revision/firmware, actual calibration, IRQ electrical behavior and alternate device revisions. |
| **System timer** | Exynos4412 MCT (`samsung,exynos4412-mct`) with clock and interrupt relationships. [B4] | SoC DTS declaration; not an ARM architected Generic Timer assumption. | Monotonic time, timer interrupts, one-shot deadline and scheduler integration; handle wrap/frequency changes. | Exact counter frequency/reset/suspend continuity and real firmware clock state. |
| **Interrupt controller** | Cortex-A9-compatible GIC plus Samsung Exynos interrupt combiner. [B4] | Generic SoC tree, inherited by GT-I9300. | GIC/combiner initialization, source masks/acknowledge/EOI, IRQ capability delivery, storm detection and per-core routing. | GIC revision, secure/firmware ownership, exact interrupt routing and wake behavior by revision. |
| **CPU caches / SMP** | Cortex-A9 cores; DTS declares SCU and PL310 shared L2. [B4] | SoC DTS describes architectural topology. | Core boot, coherency, per-core vectors/stacks, cache/TLB maintenance and barriers, inter-core synchronization. | Initial SCU/L2 state, secondary core release protocol, firmware-reserved SRAM use and which DMA masters are coherent. |
| **Power / PMIC / battery** | Shared Midas DTS declares MAX77686 regulators/rails, MAX77693 USB/charger/MUIC, MAX17047 fuel gauge, temperature channels and power key. [B3] | Strong board-family source clue, not electrical schematic or validated GT-I9300 instance. | Regulator dependencies, safe clock/device order, thermal monitoring, charging state reporting, suspend/wake policy and low-battery recovery. | Exact PMIC revision/wiring, battery age/resistance, charge safety limits, thermal calibration, deep-suspend and safe cut-off threshold. |
| **USB / connector** | Exynos USB2 PHY/HSOTG; shared Midas description includes a Samsung 11-pin micro-USB/MUIC and role-switch relationship. [B3,B4] | Board-family DTS. | USB device/host role, PHY clocks/rails, enumeration, bounded transfer and recovery; separately identify whether USB can carry a safe console/debug channel. | Cable/adapter specifics, exact connector routing/role state, whether boot stage exposes USB, USB debug or Download Mode protocol. |
| **Wi-Fi** | DTS describes a Broadcom-compatible FullMAC function on an SDIO/MMC interface with reset/power-sequence and host-wake IRQ. [B3] | Board-family software binding, not verified radio-chip identification. | SDIO host integration, radio control, power sequencing, firmware loading/licensing, network service and suspend/coexistence. | Exact BCM part/module/revision, calibration/NVRAM, firmware binary provenance, regulatory data, antenna and support status. Do not infer it from the generic `compatible` string. |
| **Bluetooth** | DTS describes a Broadcom-compatible Bluetooth function on a UART with shutdown and host/device wake GPIOs. [B3] | Shared board description. | UART transport, wake/sleep, firmware, pairing/security policy and audio profile service. | Exact radio part, UART wiring/clock, firmware/licensing, coexistence and present-day accessory/network compatibility. |
| **Audio** | WM1811 codec over I²C with I²S interface and board routing for headphone, speaker, receiver and microphones. [B2,B3] | Detailed shared-board description. | Codec bus/control, I²S/clock, mixer/routing, amplifier/mic bias, buffer timing and stream service. | Actual codec/component revisions, amplifier board wiring, DSP/firmware dependency, call-quality and low-power behavior. |
| **Camera / ISP** | Shared tree names S5C73M3 and S5K6A3 image sensors, Exynos FIMC/CSI/ISP pipeline and flash/strobe interfaces. [B2,B3,B4] | Source declarations only; exact sensor role may depend on module/revision. | Sensor control, CSI lane/clock, FIMC/ISP pipeline, formats, synchronization, capture service and permission boundary. | Sensor revisions, calibration, ISP firmware, proprietary tuning, image quality, driver state and full camera path. |
| **Cellular modem / SIM** | GT-I9300 is 3G/GSM international according to device specs; modem/baseband is a separate subsystem, not represented by the cited mainline board tree as a normal SoC peripheral. [B1,B2] | Product-level radio spec; hardware integration insufficiently described in public sources found. | Separate modem transport/protocol, SIM control, registration/voice/SMS/data services, audio routing and emergency behavior. | Exact baseband chip, IPC/transport, firmware, protocol/licensing, carrier bands/coverage, current 2G/3G network availability. No MEILIS cellular path. |
| **GPS / GNSS** | Device specs include GPS; no complete exact controller/interface/antenna/firmware chain established in this source set. [B1] | Capability-level, not a driver map. | Permissioned location service, time-to-fix/status/provenance and offline/unknown behavior. | GNSS controller sharing with baseband/Wi-Fi, transport, antenna, calibration and firmware. |
| **NFC** | Device specs list NFC; exact controller/transport/secure element not identified in accessible GT-I9300 DTS. [B1] | Product-level capability only. | NFC controller protocol, secure-element policy and app permissions if ever supported. | Chip, bus, firmware, secure element, payment certification and physical revision. No NFC claim for MEILIS. |
| **Thermal / watchdog / RTC** | Exynos DTS describes thermal sensor (TMU), watchdog, RTC and interrupt/clock relationships. [B4] | SoC DT declaration; board calibration and behavior not tested. | Watchdog-safe boot/recovery, monotonic vs wall clock distinction, temperature policy and suspend wake. | Calibration, alarm wake sources, backup-cell state, firmware integration and thermal thresholds. |

### Important device-tree interpretation

The board DTS is a declarative Linux hardware map. Its `compatible` string may name a controller family or software binding rather than the exact chip marking. `reg`, `interrupts`, clocks and GPIO properties identify resources in that software description; this report intentionally does not copy them as implementation-ready register addresses. Actual board revision, voltage levels, security boundaries, reset prerequisites and proprietary firmware still require primary chip manuals/schematic evidence.

Some SoC DTS nodes describe System MMU/IOMMU units for specific display, camera or multimedia masters. This does **not** prove universal coverage of all bus masters, active translation on a retail phone, or isolation of arbitrary user-space drivers. For each DMA engine, map requester → translator → memory region and establish ownership/cache coherency, or classify it as trusted/unsupported. [B4,D1]

## 4. Boot and hardware dependency graph

```mermaid
flowchart TD
  BAT[Battery / USB power / key] --> PMIC[PMIC rails, reset and clocks]
  PMIC --> RESET[SoC reset state]
  RESET --> ROM[Boot ROM / Boot source policy]
  ROM --> OEM[Samsung vendor stages / Download recovery]
  OEM -->|only with permitted path| ML[MEILIS stage: verify profile/image]
  ML --> HANDOFF[Validated CPU state + RAM map + reserved ranges]
  HANDOFF --> EXC[Vectors / faults / IRQ]
  HANDOFF --> MMU[MMU, cache, page allocator]
  EXC --> TIMER[MCT/GIC clock and interrupt path]
  MMU --> SCHED[Threads / scheduler / IPC / capabilities]
  TIMER --> SCHED
  SCHED --> CORE[Core supervisor / initial services]
  CORE --> PROFILE[Read-only device inventory / dependency graph]
  PROFILE --> DRIVERS[Authorized drivers / power / IRQ / DMA]
  DRIVERS --> STORAGE[eMMC / microSD + filesystem]
  DRIVERS --> SCREEN[FIMD + MIPI DSI + panel]
  DRIVERS --> TOUCH[Melfas I2C touch]
  SCREEN --> PIXEL[MEILIS-owned test pattern / software 2D]
  TOUCH --> INPUT[Input service / calibration]
  PIXEL --> UX[Experience / magnetic canvas]
  INPUT --> UX
  STORAGE --> UX
  UX --> APP[First native app]
  RADIO[Wi-Fi / Bluetooth / modem / GPS / NFC] -. optional and separate .-> CORE
  CAMERA[Camera/ISP] -. optional and separate .-> CORE
  AUDIO[Codec / I2S / routing] -. optional feature service .-> CORE
```

### Three gates

1. **Engineering Boot:** boot chain permits image → handoff validates → exception/recovery/allocator/timer/IRQ path → console or explicit no-console diagnostic channel. The serial route on GT-I9300 is not physically confirmed.
2. **Minimal Experience:** storage + display/panel + software renderer + touch/alternate input + local session/workspace + one native app. Radio/camera are not required for this local milestone but their status must remain visible.
3. **Comfortable Lite:** the reviewed Stage 0.3 workload, responsive and recoverable on an exact 512-MiB handset with measured usable RAM, graphics/input/storage/power and failure behavior. A 1-GiB GT-I9300 cannot qualify this gate.

## 5. First-pixel paths, in order of risk

| Path | What must be true | Advantages | Risks / unknowns | GT-I9300 status |
|---|---|---|---|---|
| Reuse bootloader scanout | Loader exposes buffer address, length, pitch/stride, pixel format, panel readiness, lifetime and cache/DMA ownership in trusted handoff. | Could draw a minimal pattern before full panel init. | Logo may be a temporary buffer; memory may be reclaimed; scanout can be shut down; format/cache details may be omitted. | **Unknown/unproven.** No public MEILIS-compatible framebuffer handoff record found. Do not base product path on it. |
| Initialize own scanout | Correct Exynos FIMD, MIPI-DSI, regulator/clock/reset/pin configuration, panel command sequence, framebuffer DMA address and timing are available. | Reproducible MEILIS ownership of display from controller through panel. | Highest hardware-specific effort; incomplete manuals, panel revision and DMA/reservation issues; invalid sequence can blank/hang device. | DTS and Linux code provide useful clues; no MEILIS driver, no physical result. [B2,B4,B9,B10] |
| Own software 2D | CPU can write or render into a valid scanout buffer, with bounded pixel formats, clipping and text; buffer presented safely. | No Mali driver/3D stack required; best fallback for Lite. | CPU bandwidth/latency and RAM must be measured; tearing if updating the active buffer. | Architecture is feasible in principle; not tested on actual FIMD/panel. |
| Optional Mali acceleration | GPU command processor, GPU MMU, memory/DMA, interrupt and display buffer-sharing path are all supported. | Could accelerate complex rendering where correctly implemented. | Proprietary firmware/stack or reverse-engineered driver dependency; GPU is separate from scanout; power and RAM costs. | Mali-400 MP4 per device specs; Mesa Lima is a Linux comparator, not MEILIS. [B1,B12] |

### Framebuffer questions to resolve before coding

- Exact DMA-visible memory window and whether GT-I9300 display controller can scan any allocated DRAM page.
- Buffer alignment/stride requirements, pixel component order, supported bit depth, byte swapping and maximum line width.
- Cacheability/shareability and clean/invalidate protocol for CPU-written buffers and panel-controller DMA.
- Vblank/TE/VSYNC behavior, atomic/tear-free buffer switch, panel initialization order, brightness and rotation.
- Memory cost vs. panel mode, number of surfaces and rendering workload; choose buffers only after budget review.
- Touch input should be initialized/tested independently of display output: input-ready is not proof of pixels and vice versa.

## 6. QEMU / Linux / physical evidence matrix

| Evidence source | What it actually establishes | What it does not establish |
|---|---|---|
| Existing `experiments/legacy-first/` | A tiny ARMv7-A A32 semihosting marker executes under QEMU system emulation on `virt/cortex-a15` and `vexpress-a9/cortex-a9`, each assigned 512 MiB. [Q1] | Kernel, MMU, page allocator, interrupts/timer, processes, display, touch, storage pressure or any GT-I9300 behavior. |
| Buildroot Stage 5.9 | Linux ARMv7 Cortex-A9/EABIhf image build completed with zImage/DTB/rootfs artifacts. [S1] | That stage alone had no QEMU boot and does not create a MEILIS kernel/compiler. |
| Linux/QEMU Stage 6.2–6.4 | Linux 6.18.7 guest booted on VExpress A9/512 MiB; Stage 6.4 measured guest `MemTotal=505,016 KiB`, idle `MemAvailable≈472.67 MiB`, several Linux services and no persistent block filesystem. [S2,S3] | Any MEILIS budget/driver/process result, mobile phone, FIMD/GT-I9300 display, real touch, eMMC, battery, thermal or radio behavior. Stage 6.2's QEMU CLCD warning also means no successful display path is evidenced by those reports. |
| Community Android/Linux status | Feasibility clue for a particular named third-party build and kernel/device version. GT-I9300 status reports display/touch/Wi-Fi/3D but partial audio/camera/Bluetooth and broken/limited telephony/GPS/NFC. [B13] | MEILIS code, current maintenance, device revision, stock restore or product qualification. |
| Physical MEILIS test | **None.** | All MEILIS boot, driver, UX, power and Comfortable Lite statements remain unverified. |

## 7. Sources

Citation keys used in sections above: **A1** Armv7-A/R architecture manual; **A2** Cortex-A9/MPCore manuals; **A3** GIC architecture specification; **A4** Devicetree Specification. **B1** GT-I9300 specs and exact DTS; **B2** shared Galaxy S III DTSI; **B3** shared Midas board DTSI; **B4** Exynos4412/Exynos4x12/Exynos4 SoC DTS files; **B5** historical LineageOS install page; **B6** AOSP bootloader unlocking; **B7** Linux ARM boot protocol; **B8** AOSP Verified Boot and UEFI specifications; **B9** Exynos FIMD driver; **B10** S6E8AA0 panel driver; **B11** Melfas MMS114 driver; **B12** Mesa Lima; **B13** community postmarketOS status. **D1** Linux DMA guide; **D2** Linux MMIO/memory-ordering references. **S1** Stage 5.9; **S2** Stage 6.3; **S3** Stage 6.4; **Q1** ARMv7 marker README.

### Primary/technical references

- [Arm ARMv7-A/R Architecture Reference Manual (DDI 0406)](https://developer.arm.com/documentation/ddi0406/latest/)
- [Arm Cortex-A9 Technical Reference Manual (DDI 0388)](https://developer.arm.com/documentation/ddi0388/latest/) and [Cortex-A9 MPCore TRM (DDI 0407)](https://developer.arm.com/documentation/ddi0407/latest/)
- [Arm Generic Interrupt Controller Architecture Specification (IHI 0048)](https://developer.arm.com/documentation/ihi0048/latest/)
- [Devicetree Specification](https://devicetree-specification.readthedocs.io/en/stable/) — definitions of compatible, reg, interrupts, clocks, memory and DTB format.
- [Linux ARM booting protocol](https://docs.kernel.org/arch/arm/booting.html) — explicitly Linux's ABI only.
- [Samsung/Exynos upstream DTS: GT-I9300](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-i9300.dts), [Galaxy S III](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-galaxy-s3.dtsi), [Midas](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-midas.dtsi), [Exynos4412](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412.dtsi), [Exynos4x12](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4x12.dtsi), [Exynos4](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4.dtsi).
- Upstream implementation clues: [Melfas MMS114](https://github.com/torvalds/linux/blob/master/drivers/input/touchscreen/mms114.c), [Exynos FIMD](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/exynos/exynos_drm_fimd.c), [S6E8AA0 panel](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/panel/panel-samsung-s6e8aa0.c).
- [Linux DMA address-model guide](https://docs.kernel.org/core-api/dma-api-howto.html), [Linux MMIO ordering/mapping guide](https://docs.kernel.org/driver-api/device-io.html), [Linux memory barriers reference](https://docs.kernel.org/core-api/wrappers/memory-barriers.html) — concepts for research; not adopted MEILIS APIs.
- [Mesa Lima documentation](https://docs.mesa3d.org/drivers/lima.html) — open Linux driver support and separation of GPU rendering from display scanout.
- [LineageOS GT-I9300 page](https://wiki.lineageos.org/devices/i9300/) and [historical install page](https://wiki.lineageos.org/devices/i9300/install/) — community model/boot-mode reference; device is unmaintained and not MEILIS tested.

### MEILIS records

- [`MEILIS_POWER_ON_TO_FIRST_PIXEL.md`](MEILIS_POWER_ON_TO_FIRST_PIXEL.md)
- [`MEILIS_KERNEL_ARCHITECTURE_COMPARISON.md`](MEILIS_KERNEL_ARCHITECTURE_COMPARISON.md)
- [`MEILIS_LEGACY_DEVICE_PLATFORM_RESEARCH.md`](MEILIS_LEGACY_DEVICE_PLATFORM_RESEARCH.md)
- [`MEILIS_LITE_PRODUCT_WORKLOAD.md`](MEILIS_LITE_PRODUCT_WORKLOAD.md)
- [`MEILIS_ARCHITECTURE_DECISION_REVIEW.md`](MEILIS_ARCHITECTURE_DECISION_REVIEW.md) and [`MEILIS_ARCHITECTURE_DECISION_REGISTER.md`](MEILIS_ARCHITECTURE_DECISION_REGISTER.md), unchanged.
- [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md), [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md), [`STAGE_5_9_FIRST_BUILD.md`](../experiments/linux-boot/STAGE_5_9_FIRST_BUILD.md), [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md), [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md).
