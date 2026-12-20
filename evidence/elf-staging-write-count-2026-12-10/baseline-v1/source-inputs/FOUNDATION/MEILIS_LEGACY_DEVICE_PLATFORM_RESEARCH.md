# MEILIS ZERO — Legacy device platform research

**Stage:** 0.4 — physical legacy-device platform research  
**Date:** 2026-12-01  
**Status:** desk research and candidate recommendation only. No device has been purchased, connected, unlocked, flashed, physically tested, or approved as a supported MEILIS platform.

## 1. Audit finding and decision boundary

The requested Stage 0.4 file did **not** exist when this completion audit began. `FOUNDATION_RESEARCH.md` already contained useful preliminary handset comparison and GT-I9300 notes, and `WORKLOG.md` contained historical candidate mentions, but there was no dedicated Stage 0.4 report or Worklog entry documenting completion of the device research. Those earlier notes are background evidence, not proof that this stage had been completed.

This report recommends a **research/bring-up candidate**, not a product reference device or a purchase. MEILIS remains an independent platform; Linux/community port evidence is used only to estimate hardware discoverability and does not make Linux, Android, or another kernel MEILIS's foundation. No kernel family or implementation language is selected here. The 512-MiB Lite target still requires a separate exact-device physical test; a 1-GiB handset cannot qualify it.

### Evidence labels

- **Documented** — manufacturer, upstream technical documentation/source, or an identified project's device page says this.
- **Community report** — status reported by an OS/community project; not independently reproduced here and not MEILIS evidence.
- **Estimate/inference** — engineering assessment from published facts; must be validated on the exact handset.
- **Unknown** — not substantiated by the accessible sources or varies by SKU, board revision, firmware, or individual unit.
- **MEILIS physical test** — none. There are no physical-device results in this report.

## 2. Candidate shortlist and exact-model cautions

| Candidate | Exact scope evaluated | SoC / CPU / ISA | Installed RAM / GPU | Display, storage and battery (published specs; exact unit still to verify) | Research judgment |
|---|---|---|---|---|---|
| **Samsung Galaxy S III international** | **GT-I9300**, codename `i9300` / `m0`; GT-I9300T is listed by LineageOS as a related supported model, but is not assumed identical for this decision. Exclude GT-I9305 LTE and US carrier Snapdragon models. | Samsung Exynos 4412; 4× Cortex-A9 at 1.4 GHz; ARMv7-A / 32-bit AArch32, not ARM64. | 1 GiB; ARM Mali-400 MP4. | 4.8-inch 1280×720 Super AMOLED; 16/32-GB eMMC configurations and microSD; removable 2100-mAh Li-ion battery (LineageOS device page). | **Rank 1, conditional first bring-up candidate**: strongest evidence found for a community boot and basic display/touch/Wi-Fi/3D, plus a mainline device-tree description. It is not a Lite-RAM qualification device and has significant boot, power, age, and unsupported-feature risks. [1–5] |
| **HTC One V** | Product family often identified with `primo`; exact retail SKU, radio variant, region, board revision, and carrier are **not established** by the available source set. Do not treat `primo`/`primou` names as proof that every One V SKU is interchangeable. | Qualcomm Snapdragon S2 MSM8255; single-core Scorpion around 1 GHz; ARMv7-A/AArch32; Adreno 205. | 512 MiB; Adreno 205. | 3.7-inch 480×800 Super LCD2; commonly published 4-GB internal storage plus microSD; 1500-mAh battery. These are secondary-reference values, not verified against a particular SKU. [6] | Useful as a 512-MiB physical stress target if a known-good exact variant and restore route are available. HTC kernel-source release and historical HTCDev-unlock reports exist, but no current exact-SKU unlock/restore guarantee or verified current Linux peripheral matrix was found. [7–9] |
| **Sony Xperia U** | **ST25i** and **ST25a**, codename `kumquat`; radio bands and carrier bootloader eligibility vary. Board revision and firmware must be read from the actual handset before any future approved test. | ST-Ericsson NovaThor U8500; dual Cortex-A9 at 1 GHz; ARMv7-A/AArch32. | 512 MiB; Mali-400-class GPU (secondary specification lists Mali-400; exact SKU configuration should be confirmed). | 3.5-inch 480×854 TFT; 8-GB flash (less available to user); removable 1320-mAh battery. No microSD slot in published Xperia U specifications. [10,29] | Another genuine 512-MiB test class, but no verified current Linux bring-up/status matrix for `kumquat` was established. Sony's unlock flow includes model-specific eligibility and warns that unlocking erases data; its flash tool has a limited model/software scope. Neither is proof that a particular ST25 unit is eligible or restorable. [11–13] |
| **Samsung Galaxy Ace 2** | **GT-I8160**, codename `codina`. Do not silently include GT-I8160P/NFC or GT-I8160L variants. Hardware/firmware and available memory may differ between versions. | ST-Ericsson NovaThor U8500; dual Cortex-A9, commonly specified at 800 MHz; ARMv7-A/AArch32. | Commonly published 768 MiB; Mali-400-class GPU. Exact RAM/GPU configuration should be confirmed for the physical SKU. | 3.8-inch 480×800 PLS LCD; 4-GB internal flash plus microSD; removable 1500-mAh battery are commonly published GT-I8160 figures. [14] | **Rank 2 / reserve candidate**. U-Boot has explicit `codina`/GT-I8160 board documentation and a documented chain-load route from Samsung's original bootloader. This is unusually concrete boot research, not proof that all devices boot a current image or are safely recoverable. [15] |
| **Samsung Galaxy S Advance** | **GT-I9070**, codename `janice`; exclude other regional/revised variants unless separately identified. | ST-Ericsson NovaThor U8500; dual Cortex-A9, commonly specified at 1 GHz; ARMv7-A/AArch32. | Commonly published 768 MiB; Mali-400-class GPU. | 4.0-inch 480×800 Super AMOLED; 8/16-GB storage variants plus microSD; removable battery in published specifications. | Additional 2012 candidate. U-Boot `stemmy` documentation names `janice`/GT-I9070, but its hardware-support maturity and exact recovery path are less evidenced here than GT-I8160. Lower priority than the two ranked candidates. [15,16] |
| **Samsung Galaxy Nexus** | **GT-I9250** (GSM international); do not conflate with Verizon SCH-I515 or Sprint SPH-L700. | TI OMAP 4460; dual Cortex-A9; ARMv7-A/AArch32. | 1 GiB; PowerVR SGX540. | 4.65-inch 1280×720 Super AMOLED; 16-GB internal storage, no card slot; removable 1750-mAh battery in the GT-I9250 specification. [17] | Historically important Android reference, but this review did not establish a current exact-SKU independent Linux device status matrix or restore assurance. Not preferred over GT-I9300 for first MEILIS platform research. |
| **LG/Google Nexus 4** | **LG-E960**, codename `mako`; distinguish from later Nexus models. | Qualcomm APQ8064 / Snapdragon S4 Pro; 4× Krait; ARMv7-A/AArch32; Adreno 320. | 2 GiB; Adreno 320. | 4.7-inch 1280×768 IPS LCD; 8/16-GB eMMC, no microSD; sealed 2100-mAh battery. [18] | Stronger and historically developer-friendly, but its 2-GiB memory makes it a poor first proxy for Legacy Lite. Available community/upstream work is not a verified complete MEILIS or mainline phone port. [19] |

**Revision/SKU rule:** marketing names are insufficient. Any future physical test would first record the model text on the handset and regulatory label, region/carrier, bootloader state, firmware, board revision if accessible without risky disassembly, storage/RAM variant, battery condition, and matching recovery package. For any model where that evidence is unavailable, the variant remains **unknown**, not assumed.

## 3. Comparative ranking

Ranking weighs (a) documented route to early code, (b) source/device-description availability, (c) community evidence for basic hardware, (d) whether it helps Legacy First, and (e) reversibility risk. It is not a ranking of current market price or product quality.

1. **GT-I9300 — conditional first bring-up candidate.** Best balance of accessible SoC/board information and reported community operation of display, touchscreen, Wi-Fi, and 3D. A 1-GiB buffer may make early console/UI work less constrained. The main trade-off is that this does not test the 512-MiB Lite floor, and the community status is not a current MEILIS test or a promise of complete peripheral support.
2. **GT-I8160 — reserve candidate.** U-Boot documentation explicitly names `codina` and describes chain-loading from Samsung's original loader; this gives a useful, concrete boot-path reference and 768-MiB middle tier. Device-specific current display/touch/power/recovery status is not established as well as for the i9300.
3. **HTC One V — 512-MiB stress candidate if exact SKU and recovery route are proven.** Its installed memory maps directly to the minimum tier, but available evidence leaves too much uncertainty around SKU, current unlock, and restore.
4. **Xperia U — 512-MiB alternative stress candidate.** Exact ST25 variants and Sony unlock eligibility are material; no sufficiently strong current device-specific Linux status was established in this review.
5. **GT-I9070, GT-I9250, and LG-E960/Nexus 4 — comparison-only candidates.** Useful if already on hand, but not preferred over the top two under the current evidence and Lite objective. The Nexus 4 is particularly unsuitable as a 512-MiB proxy.

### 3.1 Component evidence for the four required handsets

| Component | GT-I9300 | HTC One V | Xperia U | GT-I8160 |
|---|---|---|---|---|
| Boot / recovery | Samsung Download Mode and historical LineageOS recovery process documented; exact stock restore remains unverified. [1,3] | Historical HTCDev unlock/RUU discussions and kernel-source publication exist; exact variant and current restore package unverified. [7–9] | Sony unlock eligibility is per-unit/model; official flash tool only covers a limited scope and requires an unlocked device. [11–13] | U-Boot documents `codina` chain-loading Samsung's original loader through Download Mode/Heimdall. This is not a tested restore guarantee. [15] |
| CPU / MMU / interrupts / timer | Exact SoC and Linux DTS/kernel sources available. MEILIS CPU/MMU/IRQ/timer operation untested. [1,4,5] | SoC/CPU specs available; no exact-device independent driver status was established here. [6–9] | U8500 specs and manufacturer white paper/archive references exist; `kumquat`-specific current driver status not established here. [10,28,29] | U8500 board is explicitly named by U-Boot; current MEILIS and Linux peripheral behavior not established by that boot document. [15] |
| Display / touch / GPU | Community reports display/touch/3D; DTS describes board devices; Lima is generic Mali-400 Linux evidence. No MEILIS driver. [4,6,7] | Display/GPU specifications only; current independent display/touch/GPU bring-up status unknown. [6] | Display/GPU specifications only; current `kumquat` display/touch/GPU bring-up status unknown. [10,29] | Display/GPU specifications only; current `codina` display/touch/GPU status not established by the U-Boot page. [14,15] |
| Storage / power | eMMC/microSD and board descriptions documented; health, power/charging and deep-idle behavior unknown; one community power concern merits re-check. [1,4,8] | Internal storage and microSD specifications published; controller, flash health, charging and suspend status unverified. [6] | 8-GB internal flash/no microSD/removable battery in secondary specs; flash health and power behavior unverified. [10,29] | Internal flash/microSD/removable battery in secondary specs; flash health, charging and suspend status unverified. [14] |
| Console / debug | User-accessible serial console/electrical interface not verified. | Exact safe serial/debug method not verified. | Exact safe serial/debug method not verified. | U-Boot documents a 1.8-V UART-over-USB arrangement for its U8500 Samsung board work; exact revision/electrical setup must still be verified before any future use. [15] |

### Recommendation

**Recommend the Samsung Galaxy S III `GT-I9300` as the first research/bring-up handset, conditionally, and the Samsung Galaxy Ace 2 `GT-I8160` as the reserve candidate.** Reasons: i9300 has a detailed, exact international-model spec reference, Linux mainline device-tree material, an available kernel-source lineage, historical Download Mode/recovery documentation, and community-reported basic display/touch/Wi-Fi/3D operation. The Ace 2 has explicitly documented `codina` U-Boot chain-loading and is closer to an intermediate RAM tier.

This is **not** approval to obtain, unlock, connect, or flash either phone. If the intended first milestone must specifically prove the 512-MiB Lite floor, neither recommended 1-GiB/768-MiB candidate qualifies; the HTC One V or Xperia U should then be reconsidered only after a fully identified, working sample and exact restore route are independently verified. Existing ownership, local availability, price, battery condition, and repair/parts situation have not been checked.

## 4. GT-I9300 deep review

### 4.1 Exact SoC and architecture

- LineageOS's international Galaxy S III page identifies **GT-I9300 / GT-I9300T**, Exynos 4412, 1 GB RAM, 4× Cortex-A9 at 1.4 GHz, ARM architecture, Mali-400 MP4, 16/32 GB storage, 720×1280 Super AMOLED, and a removable 2100-mAh battery. It explicitly says the device is no longer maintained by LineageOS. [1]
- `GT-I9300` is the 3G/GSM international platform in this comparison. It is not interchangeable with LTE `GT-I9305` or Qualcomm-based carrier S III models. The recommendation only applies to an actual GT-I9300; the `GT-I9300T` listing is not enough to waive its own radio/firmware checks. [1]
- Cortex-A9/Exynos 4412 here means **32-bit ARMv7-A/AArch32**, not ARM64. CPU/MMU/exception and interrupt behavior must follow the actual ARM and Exynos manuals and boot handoff; the product's kernel architecture remains undecided. [1,2,20]

### 4.2 Boot, unlock and recovery

- The device uses Samsung's vendor boot chain and Samsung **Download Mode**; it is not a normal fastboot-unlock target. LineageOS documents Recovery and Download Mode key combinations and historical installation instructions. The same page marks i9300 unmaintained and notes the old Android 7.1/LineageOS 14.1 track. [1,3]
- AOSP's generic unlock documentation distinguishes OEM unlock permission from SIM/carrier unlock and says bootloader unlocking normally erases user data. That general Android policy is not proof of the exact state or availability of unlock on any GT-I9300. [21]
- Heimdall is a community Samsung flashing utility, and stock firmware packages have historically circulated through third parties. Neither a tool nor a download-mode screen establishes a verified restore package, a safe device-specific procedure, or successful recovery from a failed flash. Exact region/CSC, bootloader revision, partition map, cable/host compatibility, battery condition, and a checksummed stock image remain unresolved per-device gates.
- A future decision must separately prove (a) which software can be loaded on the exact unit, (b) whether the existing boot chain can chain-load it, (c) a tested stock restore path and required files, and (d) what data/warranty/brick risks remain. This desk study proves none of those for a physical handset.

### 4.3 Documentation, source, and drivers

- Linux mainline includes `exynos4412-i9300.dts` and shared Galaxy S III device-tree material. The DTS names and wires a number of board devices (including a Melfas MMS114 touchscreen interface in the shared configuration). A DTS is valuable hardware-description source; it is not a complete hardware manual, a binary firmware archive, or a proof that a current kernel boots and drives every part of a particular board revision. [4]
- Samsung's Open Source Release Center is the manufacturer source-distribution entry point; historical Samsung kernel-source releases and the LineageOS kernel tree are available. A published Android kernel tree is not the full Android userspace/HAL/firmware stack, and it does not mean closed GPU, modem, camera, or radio firmware is available under open terms. [5]
- Mainline/graphics evidence is component-specific. Mesa documents **Lima** as an open driver for Mali-4xx/Utgard, with OpenGL ES 2.0 as its main target, but also states that the Mali GPU does not control the display: a separate SoC display engine and buffer-sharing path are required. This is generic Mali/Exynos stack evidence, not a MEILIS GPU result. [6]
- U-Boot's `stemmy` support page concerns the U8500 Samsung devices including Ace 2, not the Exynos i9300. Do not transfer that boot procedure to GT-I9300. [15]

### 4.4 Component-level evidence and unknowns

| Area | GT-I9300 evidence | What it does **not** establish |
|---|---|---|
| CPU, MMU and memory | Exynos 4412 / 4× Cortex-A9 / ARMv7-A / nominal 1 GiB are documented; Linux DTS and kernel trees exist. [1,4,5] | MEILIS exception/MMU setup, usable RAM after reservations, memory timings, cache policy, DMA safety, memory pressure, or support of an individual board revision. |
| Interrupts and timers | Exynos SoC kernel/device-tree support is publicly represented in Linux sources. [4,5] | A MEILIS GIC/timer driver, stable timer calibration, interrupt routing across suspend, or independently validated IRQ behavior. The exact board handoff also matters. |
| Boot and console/debug | Samsung Download Mode/recovery flow is documented by the historical LineageOS target; U-Boot/device-source material is available for research. [1,3–5] | A guaranteed serial console on an unmodified retail unit, a documented user-accessible UART header, safe bootloader replacement, or a recoverable MEILIS image. |
| Display and touch | Community port status reports display and touchscreen working; mainline DTS has board/display/touch declarations. [4,7] | MEILIS display-controller driver, panel calibration/brightness, reliable suspend/resume, touch latency, or all panel/revision variants. |
| GPU | Mali-400 MP4 documented; Mesa Lima supports Mali-400 in its Linux graphics stack. Community status reports 3D on a community build. [1,6,7] | Integration into a non-Linux MEILIS driver stack, particular firmware independence, acceptable Lite performance, or correctness on this candidate unit. |
| Storage | 16/32-GB eMMC and microSD documented; Linux source describes relevant controllers. [1,4] | Actual eMMC health/age, boot partition condition, card-slot reliability, FTL behavior, sustained writes, or restore success. |
| Power, charging, battery and thermals | Removable 2100-mAh battery is specified. A community issue records a battery/voltage concern in a particular mainline scenario. [1,8] | Battery health, charging safety, fuel-gauge accuracy, PMIC regulator sequencing, deep idle, thermal limits, or whether the reported issue reproduces on this unit. Treat it as a risk, not universal failure. |
| Wi-Fi / Bluetooth / modem | Community reports Wi-Fi works and Bluetooth is partial; Replicant/community material identifies device-specific proprietary firmware dependencies. Calls/SMS/mobile data are reported broken in the referenced community matrix. [7,9] | MEILIS radio support, current firmware licensing/distribution rights, carrier bands, SIM operation, call audio, emergency calling, or compatibility with today's networks. |
| Audio, camera, sensors, GPS, NFC | Community matrix reports audio/camera partial; GPS/NFC and telephony functions broken for the cited community port. Hardware specs list several sensors. [1,7] | Usable MEILIS support, exact feature behavior, complete media/camera pipeline, proprietary ISP/DSP blobs, or sensor calibration. |
| Physical condition and repair | Removable battery is an advantage for serviceability versus sealed packs. [1] | Availability/authenticity of replacement batteries, screens, eMMC repair, local parts, repair cost, or unit-specific corrosion/impact damage. |

Community status above comes from a community-maintained postmarketOS/Nura device entry. The page was bot-protected during direct access in this audit; its status must be treated as secondary, version-dependent evidence and rechecked before any later physical decision. It does **not** report MEILIS testing. [7]

## 5. Boot, recovery, repair and market comparison

| Candidate | Unlock/boot evidence | Restore/recovery confidence from desk research | Repair / parts | Price and availability |
|---|---|---|---|---|
| GT-I9300 | Samsung Download Mode and historical community install route documented; no generic fastboot assumption. [1,3] | **Medium-low / unit-specific**: historical tool and firmware ecosystem exists, but no exact matching stock image or restore procedure was verified in this audit. | Removable battery helps; replacement quality and screens/boards are unknown. | No current listings sampled; **price and local availability unknown**. |
| HTC One V | Historical HTCDev unlock reports and HTC kernel-source publication exist, but do not cover every SKU/carrier/current server state. [7–9] | **Low / exact SKU and RUU needed**; no matching recovery package checked. | Battery is commonly described as internal; parts/source and safe replacement status not verified for exact variant. | No current listings sampled; **unknown**. |
| Xperia U ST25i/ST25a | Sony's unlock flow includes model selection and warns of data loss; Sony flash tool applies only to a limited set of models/software and already-unlocked devices. [11–13] | **Low / exact handset eligibility and matching stock image unresolved**; official tool's limited scope is an explicit caveat. | Removable battery; model-specific parts availability and repair economics unknown. | No current listings sampled; **unknown**. |
| Ace 2 GT-I8160 | U-Boot docs describe using Samsung Download Mode/Heimdall and chain-loading the original Samsung bootloader. [15] | **Medium-low**: documented chainload route is stronger evidence than generic instructions, but not a proven unit-specific stock restore; flashing U-Boot is still a consequential write. | Common removable battery is a serviceability advantage; parts availability/quality unknown. | No current listings sampled; **unknown**. |
| Other candidates | Varies; see cited device and project sources. | Not evaluated to the same depth; no restore routes approved. | Unknown. | Unknown. |

**Price methodology and result:** no marketplace search or seller comparison was completed, so this report deliberately gives no numeric price range. Asking prices depend on country, postage, carrier lock, condition, accessories and whether the handset is a genuine target SKU. Before any separate procurement decision, collect dated listings from multiple local sources, state currency and shipping, and compare the handset's condition and matching spare parts. The same applies to chargers, batteries, displays, USB/UART adapters and stock firmware availability. No purchase is authorized.

## 6. QEMU, community port, and physical-device evidence are different

1. **QEMU**: the prior project experiment ran a small ARMv7-A semihosting marker on QEMU `virt`/Cortex-A15 and `vexpress-a9`/Cortex-A9 with a configured 512-MiB guest. It was not a phone model, Linux boot, MEILIS kernel, driver test, memory-pressure benchmark, or physical test. QEMU's own manual says Arm boards differ substantially and its many machine models cover only a small fraction of Arm hardware; `virt` is deliberately a generic virtual machine rather than a real phone. [22,23]
2. **Community OS status**: a status such as “works” belongs to a named community build, kernel/driver/firmware version, and exact device scope. It is useful evidence of feasibility and debugging surface, not a transferable MEILIS claim. The GT-I9300 status table is historical/community-reported and partly incomplete. [7]
3. **Physical MEILIS qualification**: none has occurred. Only a separate, explicitly authorized test on an exact handset could establish MEILIS boot, MMU/memory, interrupts/timers, console, display/touch, storage, power, recovery, and Comfortable Lite workload results. No result from QEMU or Android stock software substitutes for it.

For generic ARM Linux, the documented boot contract includes initialized RAM, a boot-data handoff (ATAG or device tree), CPU/interrupt/MMU state, and a jump into the kernel. This is a useful description of the existing Linux protocol, **not** a decision that MEILIS must use Linux's kernel or boot ABI. [20]

## 7. Component bring-up gates for a future approved test

This is a research checklist, not an experiment authorization or Stage 0.5 plan.

| Gate | Evidence to obtain for the exact handset | Candidate-specific open issue |
|---|---|---|
| Identity / revision | Label/model, region, board revision evidence, firmware/build, RAM/storage variant, battery state | i9300 vs i9305/carrier S III; ST25i vs ST25a; Ace 2 P/L variants; One V SKU/board. |
| Boot and recovery | Current bootloader state, documented code-entry mechanism, matching stock image hash, independent restore evidence, data-loss implications | No candidate's restore was verified for a physical unit. |
| CPU / MMU / RAM | SoC and CPU documentation, memory map/reservations, exception state, caches/MMU, usable-memory measurement | Nominal RAM is not available RAM; vendor/GPU carve-outs are unknown. |
| IRQ / timer | SoC interrupt controller, timer source, clock/power dependencies, stable counter and wake behavior | No MEILIS IRQ/timer driver exists or was tested. |
| Debug / console | Safe serial/USB debug availability and electrical levels, documented access without opening/shorting the handset | U-Boot documents a 1.8-V UART-over-USB arrangement for its U8500 stemmy work, but it is not assumed safe/identical on every board and does not apply to i9300. [15] |
| Display / input | Controller/panel/touch IC, bus/address, mode/timing, brightness, rotation, touch mapping, wake | Community display/touch on i9300 is not a MEILIS driver; other candidates are less certain. |
| Storage | eMMC controller, partitions/boot areas, microSD if present, health/read-write and power-loss behavior | Device age and unknown flash health; safely writing boot partitions is high risk. |
| Power | PMIC/regulators, charging path, battery/fuel gauge, thermal sensors, suspend/resume | i9300 community voltage report is a caution; all units have aged batteries. |
| Proprietary functions | Per-component firmware/redistribution terms for Wi-Fi/BT/modem/GPS/camera/audio | Closed components can block modern-radio/full-phone claims even if basic local UI boots. |

## 8. Risks and unresolved questions

- **Boot access and reversibility — high:** no selected unit, boot state, stock image, or restore path is verified. Download/flash mode is not itself a guarantee against bricking.
- **Memory target mismatch — high:** recommended i9300 has 1 GiB; reserve Ace 2 commonly has 768 MiB. Neither qualifies a 512-MiB Lite requirement. A separate exact 512-MiB physical target remains necessary.
- **Driver ownership and source completeness — high:** public kernel trees/device trees document parts of the machine; they do not supply a complete independent driver stack or remove proprietary firmware dependencies.
- **Power and battery safety — high:** all candidates are old. Battery health, charging behavior, thermal limits, and voltage thresholds are unknown; i9300 has a community-reported mainline power concern.
- **Radio/function gap — high:** community reports for i9300 do not show complete telephony; current network compatibility and emergency-call behavior are unknown. Do not describe it as a full smartphone MEILIS target.
- **Aging storage — medium/high:** eMMC wear/failure and microSD condition cannot be inferred from published specifications.
- **Parts/price/availability — unknown:** no current local listings, replacement-part inventory, or seller/repair options were checked. This prevents a cost-based selection.
- **Firmware provenance/licensing — unresolved:** exact stock blobs, redistribution permissions, source availability, and compatibility by firmware revision have not been audited.
- **Revision variance — unresolved:** available online names and device trees do not identify the board revision of any physical example.
- **Market/network changes — unresolved:** radio band support, carrier acceptance, and the viability of old 2G/3G devices vary by country and network shutdown schedule.

## 9. Sources

Sources were reviewed on 2026-12-01 where directly accessible. Links to community pages identify their provenance; bot-protected or historical material is not represented as independently tested. Manufacturer pages may be moved or removed. Secondary specification sites are identified as such.

1. [LineageOS device page — Samsung Galaxy S III International (`i9300`)](https://wiki.lineageos.org/devices/i9300/) — exact supported model list, SoC/RAM/CPU/GPU, screen/storage/battery and unmaintained status.
2. [Arm — ARMv7-A/R Architecture Reference Manual](https://developer.arm.com/documentation/ddi0406/latest/) — AArch32/ARM architecture reference.
3. [LineageOS historical installation page — i9300](https://wiki.lineageos.org/devices/i9300/install/) — legacy device-specific recovery/Download Mode workflow; not a current restore guarantee.
4. [Linux mainline — `exynos4412-i9300.dts`](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-i9300.dts) and [shared Galaxy S III DTSI](https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/samsung/exynos4412-galaxy-s3.dtsi) — board-level Linux device descriptions.
5. [Samsung Open Source Release Center](https://opensource.samsung.com/), [LineageOS Samsung SMDK4412 kernel source](https://github.com/LineageOS/android_kernel_samsung_smdk4412), and [community mirror identified as Samsung GT-I9300 kernel source](https://github.com/kalltkaffe/galaxy-s3-kernel) — source-distribution/source-tree references; the mirror's provenance should be independently checked, and none of these constitutes a full hardware-stack proof.
6. [Mesa documentation — Lima](https://docs.mesa3d.org/drivers/lima.html) — Mali-4xx support, API scope, and distinction between GPU and display engine.
7. [postmarketOS/Nura — Samsung Galaxy S III (`samsung-m0`)](https://wiki.postmarketos.org/wiki/Samsung-m0) — community status matrix; community-maintained, bot-protected during this audit, not a MEILIS test.
8. [postmarketOS issue — GT-I9300 mainline battery/voltage concern](https://gitlab.com/postmarketOS/pmaports/-/issues/1115) — a reported scenario to re-check, not evidence of universal failure.
9. [Replicant — Galaxy S III GT-I9300](https://redmine.replicant.us/projects/replicant/wiki/GalaxySIIIGTI9300) and [device status](https://redmine.replicant.us/projects/replicant/wiki/ReplicantStatus) — community device and firmware notes; not MEILIS qualification.
10. [Sony Mobile — Xperia U ST25i/ST25a white paper (PDF)](http://www-support-downloads.sonymobile.com/st25/whitepaper_EN_st25_xperia_u.pdf) — manufacturer model data. The fetch tool could not extract the PDF content during this audit, so its exact contents were not independently re-extracted here.
11. [Sony Open Devices — bootloader unlock](https://developer.sony.com/open-source/aosp-on-xperia-open-devices/get-started/unlock-bootloader) — Sony's unlock warning, wipe behavior, and model selector (which includes Xperia U); not proof an individual handset is eligible.
12. [Sony Open Devices — flash tool](https://developer.sony.com/open-source/aosp-on-xperia-open-devices/get-started/flash-tool) — explicitly limited model/software scope and unlocked-device requirement.
13. [Sony — Xperia flash-tool overview](https://www.sony.com/electronics/support/articles/SX150401) — current/archived support link; returned HTTP 403 during this audit, so relied on the accessible Sony Open Devices page for the stated limitation.
14. [Samsung Galaxy Ace 2 GT-I8160 specifications — GSMArena](https://www.gsmarena.com/samsung_galaxy_ace_2_i8160-4559.php) — secondary specs; verify physical variant.
15. [U-Boot — ST-Ericsson U8500 Samsung “stemmy” board](https://docs.u-boot.org/en/v2026.04/board/ste/stemmy.html) — names `codina`/GT-I8160 and `janice`/GT-I9070, describes chain-loading original Samsung bootloader, Download Mode, Heimdall, and a 1.8-V UART arrangement for this board family.
16. [Samsung Galaxy S Advance GT-I9070 specifications — GSMArena](https://www.gsmarena.com/samsung_i9070_galaxy_s_advance-4469.php) — secondary hardware reference.
17. [Samsung Galaxy Nexus GT-I9250 specifications — GSMArena](https://www.gsmarena.com/samsung_galaxy_nexus_i9250-4219.php) — secondary comparison reference.
18. [LG/Google Nexus 4 E960 specifications — GSMArena](https://www.gsmarena.com/lg_nexus_4_e960-5048.php) — secondary comparison reference.
19. [Nura Wiki — Nexus 4 (`mako`)](https://wiki.nura.eco/wiki/Google_Nexus_4_(lg-mako)), [LineageOS Nexus 4 page](https://wiki.lineageos.org/devices/mako/), and [initial Linux device-tree patch discussion](https://lkml.iu.edu/hypermail/linux/kernel/2503.2/00331.html) — community/upstream progress, not complete phone or MEILIS support.
20. [Linux Kernel — ARM booting protocol](https://docs.kernel.org/arch/arm/booting.html) — Linux-specific ARM handoff constraints; cited only as technical reference, not adopted MEILIS ABI.
21. [Android Open Source Project — Lock and unlock the bootloader](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking) — general Android OEM-unlock behavior and data-erasure warning; not exact handset eligibility.
22. [QEMU — Arm System emulator](https://www.qemu.org/docs/master/system/target-arm.html) — board-model differences, generic `virt` scope, and incomplete coverage of Arm hardware.
23. [QEMU — Arm `virt` machine](https://www.qemu.org/docs/master/system/arm/virt.html) and [Versatile Express boards](https://www.qemu.org/docs/master/system/arm/vexpress.html) — virtual machine/board descriptions, not phone emulation.
24. [HTC One V specifications — GSMArena](https://www.gsmarena.com/htc_one_v-4575.php) — secondary reference; SKU-specific values require handset confirmation.
25. [Android Police — HTC One V kernel-source release report](https://www.androidpolice.com/2012/04/17/htc-unloads-kernel-source-code-including-that-of-the-one-v/) — historical source-release report.
26. [XDA Developers — HTC One V unlock/restore discussion](https://xdaforums.com/t/tutorial-how-to-unlock-bootloader-and-root-your-htc-one-v.1598964/) — historical user/community report; not a current manufacturer guarantee.
27. [postmarketOS — porting to a new device](https://wiki.postmarketos.org/wiki/Porting_to_a_new_device) — general explanation of downstream kernels, device-specific blobs, and porting workload.
28. [Sony Open Devices — open-source archives](https://developer.sony.com/open-source/open-devices/downloads/open-source-archives) — Sony source archive entry point; availability of a particular ST25 firmware archive was not established.
29. [Sony Xperia U specifications — GSMArena](https://www.gsmarena.com/sony_xperia_u-4437.php) — secondary hardware reference for the Xperia U family, including ST25i/ST25a bands, memory, display, GPU and removable battery; verify against the exact handset.

## 10. Completion status

- Dedicated Stage 0.4 report: **created by this audit**; the file was absent before the audit.
- Candidate comparison: **completed at desk-research level** for the four required handsets plus GT-I9070, GT-I9250, and LG-E960/Nexus 4.
- Deep GT-I9300 section, component evidence/unknowns, QEMU-vs-community-vs-physical distinction, ranking, recommendation, risk and source register: **included**.
- Exact per-unit revision, successful unlock, exact stock restoration, local price/stock, parts, battery/storage health, and MEILIS driver behavior: **not confirmed**.
- No Stage 0.5 work is authorized or performed by this report.
