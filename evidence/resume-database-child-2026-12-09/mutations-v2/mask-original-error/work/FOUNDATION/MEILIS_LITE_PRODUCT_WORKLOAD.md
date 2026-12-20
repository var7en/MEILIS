# MEILIS Lite — Legacy smartphone product workload

**Stage:** 0.3 — product-workload definition  
**Date:** 2026-12-01  
**Status:** proposed acceptance profile for user review; not a support claim or implementation authorization.

## 1. Definition

**MEILIS Lite is the resource configuration of the single MEILIS ecosystem intended to make an older ARMv7-A smartphone useful for everyday local tasks—not merely boot its kernel.** A Lite-qualified device should boot to an interactive experience, retain the magnetic canvas, accept touch input, open local documents/apps responsively, preserve data through ordinary failures, and expose clear status for phone/radio features that depend on the exact hardware.

“Comfortable” is not a universal numeric property of the CPU family. It must be assessed against a named workload, exact phone SKU, available memory after reservations, display/input/storage drivers, thermal/power state and user scenario. A device can run the system and still fail the Comfortable Lite acceptance bar.

### Three outcome levels

| Level | Meaning | User-facing status |
|---|---|---|
| **A — Engineering Boot** | Own kernel enters, validates handoff and initializes enough mechanisms for a diagnostic/recovery console. | Engineering milestone only; **not MEILIS Lite**. |
| **B — Minimal Experience** | Graphical shell, magnetic canvas, touch, settings, local storage and at least one native app run. | Experience prototype / platform preview; **not yet Comfortable Lite**. |
| **C — Comfortable Lite** | Core local workload is responsive, recoverable and secure on a qualified Legacy profile; each phone capability has a tested status. | A device with unsupported mandatory phone hardware may qualify for Comfortable Lite local use only as a capability-limited mobile profile; it cannot claim the full-smartphone profile. |

## 2. Evidence, history and proposals

### Requirements inherited from project history

- **LEGACY FIRST**; old ARMv7-A hardware around 2012 is the design pressure, not a secondary benchmark.
- Lite / Standard / Advanced remain resource configurations of **one** MEILIS ecosystem.
- The magnetic canvas remains a defining Experience concept, with move/snap/resize/hide/restore, panels and widgets.
- Local use, user control, editable appearance and explicit permissions remain product principles.
- MEILIS Mind is optional; boot, permissions, local documents and basic settings must work without AI or network.
- Be honest about prototypes, hardware profiles, locked bootloaders, vendor firmware and community driver evidence.
- The current Simple/Kids/Creator/Developer names belong to the visual prototype; Minimal/Standard/Personal were requested as installation presets. They must not be conflated.

### New Stage 0.3 proposals

- Define a measurable minimal local workload and treat console-only as an engineering stage.
- Define a smartphone feature set separately from the capability of any particular old phone.
- Split RAM planning into Kernel, drivers, system services, graphics, Experience workspace state, one foreground app, cache and emergency reserve.
- Add cold-start, input-to-frame, frame-pacing and power measurement targets. These are hypotheses until measured.

## 3. Minimal complete user experience

### Local base experience

| Capability | Minimal Lite behavior | Notes / dependencies |
|---|---|---|
| Boot and shutdown | Boot to a safe lock/session surface; orderly shutdown/restart; expose progress and recoverable error. | OEM/ROM time is measured separately; recovery depends on device boot chain. |
| Lock screen | Show time/status, hide private notifications until unlock, allow supported unlock method. | Biometric unlock is optional and sensor/driver dependent; a PIN/password path and recovery policy need separate Security ADR. |
| Experience workspace | Magnetic canvas with saved workspace, move/snap/resize/hide/restore, panels/widgets and customizable theme. | No GPU or Mind requirement. Persistent canvas storage is essential for Comfortable Lite. |
| Touch and navigation | Multi-touch if the digitizer supports it; keyboard/physical-button navigation and visible focus fallback. | Calibration/orientation, palm rejection and gesture behavior vary by panel/controller. |
| Settings | Display/brightness where supported, sound, network, user/profile, privacy/permissions, storage, battery/power, apps and system status. | Settings report unavailable capabilities rather than expose fake controls. |
| Local storage and files | Browse internal/user storage, create/open/rename/copy/delete, show space and errors, preserve user documents. | Filesystem and eMMC behavior are separate unqualified areas. |
| App install/remove | Install signed compatible packages locally/offline, preview permissions, update/rollback safely, uninstall and manage app data. | Store is not required; `.meilis` type ambiguity remains a Stage 0.2 decision. |
| Notifications | Local system/app notifications with per-app controls, privacy on lock screen and bounded retention. | Push/network notification is optional; notification manager must not require Connect. |
| Basic recovery | A local recovery/diagnostic route survives Experience crash and missing display/GPU service. | Must be tied to a device-specific recovery path; A/B/rollback cannot be assumed. |

### What “full smartphone” means

For a device to be described as a **fully functional MEILIS smartphone**, basic telephony, messaging, contacts, cellular network state/data, Wi-Fi, Bluetooth, call-audio paths and essential local management are core expectations. If its modem, firmware, SIM, radio interfaces or audio stack cannot be driven, MEILIS may still be a partially supported handheld platform, but it must not claim full smartphone qualification.

## 4. Smartphone feature classification

| Feature | Priority class | Hardware/software dependency | Qualification rule |
|---|---|---|---|
| Voice calls (incoming/outgoing/emergency routing where supported) | **Mandatory for full-smartphone profile** | Modem/baseband, SIM, radio firmware, telephony protocol/service, audio route, carrier/network support. | Test incoming, outgoing, call state, microphone/speaker/earpiece and recovery. No phone-support claim from Android operation alone. |
| SMS | **Mandatory for full-smartphone profile** | Modem/baseband, SIM, SMS protocol/service, notification/contact integration. | Test send/receive, encoding, storage, permissions and offline/no-service behavior. |
| Contacts | **Mandatory for full-smartphone profile** | Local database/UI is software; SIM/account import and call/SMS actions are hardware/service dependent. | Local create/search/edit/export works offline; caller/SMS integration tested separately. |
| Mobile registration, voice and data state | **Mandatory for full-smartphone profile** | Modem, radio bands, antenna, calibration, firmware, subscription and region. | Report exact supported bands/services and broken/untested states; no inferred support from chipset name. |
| Wi-Fi | **Mandatory for full-smartphone connectivity; hardware dependent** | Chip/driver, firmware, antenna, regulatory data, power management and Security permission. | Separate scan/connect/reconnect/suspend testing; local/offline Experience still boots without it. |
| Bluetooth | **Mandatory for full-smartphone connectivity; hardware dependent** | Controller, firmware, profiles, audio route, pairing and radio coexistence. | Test pairing and each supported profile; do not infer from Wi-Fi chip family. |
| Gallery / local image viewer | **Desirable preinstalled app; hardware-light** | Local file access, image decoders, thumbnail/cache budget; camera is not required to view imported media. | Must not scan/upload content without consent; memory bounded on large images. |
| Camera capture/preview | **Desirable; hardware dependent** | Sensor, ISP, camera control, firmware, driver, permissions, display and storage. | Preview/capture/video are separate feature tests; camera “detected” is not “works”. Absence must be reported, not hidden. |
| Call audio route (mic, receiver, speaker) | **Mandatory for full-smartphone profile; hardware dependent** | Audio codec/DSP, mixer/routing, mic bias, amplifier and service. | Test incoming/outgoing call routes, mute, ring and suspend/wake; a boot beep is not call-audio support. |
| Media playback and audio controls | **Desirable; hardware dependent** | Audio codec/DSP, mixer/routing, speaker/headset and media service. | Measure latency, underrun and power; distinguish from the call-audio requirement. |
| Browser | **Desirable, high implementation cost** | HTML/CSS/JavaScript engine, TLS/certificates, networking, fonts, graphics, accessibility, sandbox and frequent web standards changes. | Stage 0.3 requests feasibility research; no browser engine or full web compatibility is promised. |
| Calendar | **Desirable** | Local date/time, notifications, import/export and optional account sync. | Offline event viewing/editing should work if included; sync is optional. |
| NFC | **Additional; hardware dependent** | NFC controller, secure element/firmware, antenna, policy and payment certification. | Not a Lite boot dependency; payment functionality requires separate security/regulatory work. |
| GNSS/location | **Additional / hardware dependent** | GNSS receiver, antenna, firmware, permissioned Locate service. | May return coarse/unknown/offline state; no raw location access by default. |
| Advanced camera, biometric unlock, voice assistant, cloud sync, payment wallet | **Additional; device/service dependent** | Dedicated sensors, protected keys, network or certification. | Optional modules; must not consume baseline Lite resources or authority. |

“Mandatory” in this table is the proposed product bar for a full-smartphone profile, not a claim that every 2012 device exposes working interfaces. A missing mandatory hardware capability blocks that **full-smartphone claim** and is reported as unsupported; it does not prevent qualifying the local Experience separately as a capability-limited mobile profile. Camera/gallery/media are desirable multimedia features whose support is reported separately. Difficult features remain on the research list rather than being silently reclassified as impossible.

## 5. Minimum preinstalled application set

### Base MEILIS Lite image

| App/service | Classification | Reason |
|---|---|---|
| Experience shell + lock/session surface | **System required** | First user interaction, canvas, navigation, lock/privacy state and recovery entry. |
| Settings | **System required** | Permissions, device status, appearance, storage, battery and available hardware features. |
| File Manager | **System required** | Local document access, import/export and recovery visibility; does not execute files on open. |
| Package Manager / installer UI | **System required** | Signed local install, permission preview, update/remove and data retention. It can work without Store. |
| Notification center/service | **System required** | Surface system/app state and phone/SMS state where available. |
| Clock | **System baseline app** | Time, alarms/timer if supported; wall clock accuracy is hardware/RTC dependent. |
| Calculator | **System baseline app** | Small local utility and low-cost usability test. |

### Full-smartphone suite (shipped when profile supports it)

- **Dialer** — call UI, emergency affordance only where validated, call history and audio route.
- **SMS/Messaging** — send/receive, local storage, permissions and notification links.
- **Contacts** — local address book and explicit SIM/account import/export.
- **Telephony service** — modem orchestration, state and radio permissions; separate from dialer UI.

The dialer/SMS/contacts applications can be present as user-visible shells while showing “hardware not supported”; this does **not** make the device a fully qualified phone.

### Bundled but removable / later install

- **Gallery** — local photo/video browser; camera is not required to view imported images.
- **Camera** — optional app tied to sensor/ISP/driver/firmware qualification.
- **Calendar** — local calendar first, sync optional.
- **Browser** — investigate separately. A usable modern web browser is a major project (parser, layout, scripting, TLS, certificates, codecs, sandbox, accessibility and frequent compatibility updates). A limited text/HTML reader is not “full browser support.” External engines could be studied but would be a dependency decision, not a silent foundation.
- **Audio player**, maps/location, cloud sync, payment, advanced assistant — optional and user-installable.

All non-essential apps must be removable/disableable without breaking boot or deleting user data. Core trust/recovery services remain protected from accidental removal but their interfaces and permissions remain transparent.

## 6. Magnetic canvas interaction requirements

The canvas is the primary Experience workspace, not a decorative desktop backdrop:

- drag, snap/unsnap, resize, hide/restore and reorder cards/panels/widgets;
- persistent positions, z-order, groups and per-workspace state;
- keyboard/focus alternative for touch-disabled or broken digitizers;
- safe touch target sizes, orientation/rotation and edge handling per profile;
- one-finger drag and pinch/zoom only where gesture conflict is resolved; no required multi-touch gesture for core navigation;
- user-selected themes, colors, fonts, icon sizes, reduced motion and accessibility contrast;
- panels/widgets can be added/removed and changed after installation; templates are starting points only;
- low-resolution mode reduces simultaneous surfaces, shadows and animation while retaining the same core operations;
- a corrupted/unsupported workspace opens read-only recovery/import path; it does not crash the shell or run embedded code.

`Workspace` data must remain independent of GPU, display mode, system tier and persona template. Saving the layout and verifying it after restart is a Level B/C requirement; the current macOS prototype keeps its state in memory.

## 7. Touch, graphics and accessibility

- Basic screen supports touch or an explicit alternate input path; input service exposes timestamped events, device identity, calibration/orientation and health status.
- Gesture recognition must not block simple tap, drag, scroll or keyboard focus.
- Software renderer is mandatory for baseline Lite; GPU acceleration is per-device optional.
- Define a baseline display mode from the real screen; do not impose one framebuffer resolution on all phones.
- Initial performance hypotheses: sustained 30 fps for basic canvas movement and input-to-visible-frame p95 ≤50 ms / p99 ≤100 ms. These are proposals for physical test, not results.
- Accessibility is part of base Experience: scalable text, semantic focus order, high contrast, reduced motion and non-touch navigation.

## 8. RAM planning envelopes (hypotheses)

The categories below reorganize the earlier Stage 6.6 planning envelope to make `Experience workspace` and `one foreground app` explicit. Values are **not measurements**, are not approved minimum requirements and are not tied to Rust or a final kernel architecture. Each row partitions a nominal-memory planning bucket; actual shared/cache accounting must be measured without double-counting.

| Disjoint planning bucket (MiB) | 512 Lite | 768 Standard test | 1,024 Standard test |
|---|---:|---:|---:|
| Firmware/bootloader/device carve-outs (unavailable to OS) | 64 | 64 | 96 |
| Kernel core | 16 | 20 | 24 |
| Essential in-kernel drivers | 8 | 12 | 16 |
| User-space driver services | 32 | 40 | 56 |
| Mandatory system services (includes telephony service only if hardware profile requires it) | 32 | 40 | 56 |
| Graphics/input compositor, buffers and renderer | 40 | 48 | 64 |
| Experience canvas/workspace state | 24 | 32 | 48 |
| One foreground app working set | 72 | 128 | 232 |
| Reclaimable file cache / IPC buffers | 48 | 80 | 128 |
| Emergency recovery/safety reserve | 96 | 96 | 128 |
| Elastic uncommitted headroom | 80 | 208 | 176 |
| **Nominal RAM total** | **512** | **768** | **1,024** |

The sums are planning arithmetic, not expected RSS or physical `MemAvailable`. The 64/96-MiB hardware reserve is an illustrative placeholder; a real handset may reserve a different amount. If usable RAM is lower, the profile must be renegotiated or rejected rather than consuming the emergency reserve.

Stage 6.4 measured one minimal Linux/QEMU guest at 512 MiB assigned: `MemTotal=505,016 KiB` and idle `MemAvailable≈472.67 MiB` after basic services and a root shell, without graphics, persistent storage, app workload or phone hardware. This cannot validate any row above. `MemFree`, `MemAvailable`, slab, CMA, caches and summed RSS must not be added as independent categories.

## 9. Performance targets (proposed, unmeasured)

| Metric | Proposed Lite target | Measurement rule |
|---|---|---|
| Kernel entry → core/recovery console | ≤2 s in a stable virtual regression profile; record actual physical result separately. | Firmware/ROM time excluded and reported separately. |
| Kernel entry → first usable canvas frame | ≤5 s on a qualified physical target after display/input paths are ready. | Cold boots, repeated runs and first-frame timestamp; no QEMU-to-phone inference. |
| Dialer/settings cold launch | p95 ≤500 ms after service-ready on the selected reference device. | Cold/warm and storage state distinguished. |
| Canvas touch-to-visible response | p95 ≤50 ms, p99 ≤100 ms; basic canvas 30 fps sustained for a 60-second interaction test. | Real touch timestamp and panel/present timing; record dropped frames and thermal state. |
| Idle resource envelope | Stay within the table; retain the proposed emergency reserve and no mandatory background AI/network service. | Own kernel/service counters with categories defined; measure steady state and boot peak. |
| Two-app multitasking | Not a 512-MiB Lite requirement; evaluate 768 MiB/1 GiB and report degradation. | Preserve foreground interaction and do not OOM the core. |
| Power/suspend | No absolute mW claim before device selection; target responsive wake and lower idle current relative to a measured baseline. | Battery-rail measurements, temperature, display/radio state and battery health recorded. |

Targets are decision inputs. They must be calibrated against user expectations and real hardware, not presented as achieved performance.

## 10. Level gates

| Level | Minimum test result | What may be claimed |
|---|---|---|
| **A — Engineering Boot** | Own kernel/boot path reaches a diagnostic or recovery console and validates its handoff. | Engineering boot only; not Lite or a phone OS. |
| **B — Minimal Experience** | Canvas, touch/alternate input, settings, local storage, file manager and one native app work in an identified profile; workspace survives restart. | Minimal Experience preview for that test profile; not Comfortable Lite. |
| **C — Comfortable Lite** | Base apps remain responsive under memory pressure; data/recovery pass; exact display/input/storage/power tests pass; mandatory smartphone functions are individually qualified or clearly marked unsupported. | Qualified only for exact device/SKU/build/features tested. Full smartphone claim requires the mandatory telephony suite. |

## 11. Hardware dependencies and constraints

- **Boot:** OEM firmware may refuse a custom image; handset boot chains are not uniform.
- **Memory:** installed RAM differs from OS-usable RAM due reserved regions, GPU/DMA/secure-world memory and firmware.
- **Calls/SMS/cellular data:** modem/baseband protocols, SIM, carrier bands, vendor firmware, RF calibration, audio routing and power are device-specific.
- **Wi-Fi/Bluetooth/NFC/GNSS:** controller IDs, firmware, regulatory data, antennas, permission policy and suspend/wake support must all match.
- **Camera:** sensor, ISP, pipeline, codec, firmware and app API are separate dependencies.
- **Audio:** codec, routing, microphone bias, amplifier and PMIC require board-specific drivers.
- **Display/touch/GPU:** panel timing, bridge/controller, touch IC, DMA and GPU userspace are not inferred from CPU/GPU family.
- **Storage/power:** eMMC FTL/flush behavior, aging flash, battery health, PMIC and thermal throttling need physical testing.

No reference handset is selected by this document. The Stage 0.2 ADR-025 candidates remain research-only.

## 12. Historical requirements versus new proposals

| Classification | Items |
|---|---|
| **Inherited project requirements** | LEGACY FIRST; magnetic canvas; customizable workspace; local operation/user data control; one ecosystem with Lite/Standard/Advanced; Mind optional; honest hardware support and fallback. |
| **In-scope functions requested now** | Calls, SMS, contacts, mobile network, Wi-Fi, Bluetooth, camera, gallery and sound must be studied and classified rather than omitted because difficult; Settings, browser feasibility, file manager, clock, calendar and calculator must be evaluated. |
| **New Stage 0.3 proposals** | Basic local Experience as minimum product workload; separate “full smartphone” feature qualification; preinstalled core app set; 512/768/1-GiB disjoint planning envelopes; touch/frame/launch targets; A/B/C readiness levels. |
| **Still unresolved** | Exact Lite workload and comfort bar; supported modem/phone features; browser strategy; app removal rules; RAM budget values; physical reference device; persona mappings; `.meilis` final format. |

## 13. Decisions requiring user approval

1. Is Level C “Comfortable Lite” defined by the basic local canvas/files/apps plus a separate full-smartphone qualification, or must every Lite device provide working calls/SMS/cellular?
2. Which required apps are non-removable system functions versus bundled-but-removable applications?
3. Should Wi-Fi/Bluetooth be part of the full-smartphone qualification bar or desirable device features?
4. Is a 30-fps canvas with p95 ≤50 ms an acceptable initial responsiveness target, or should the target be higher?
5. Are the RAM envelopes merely planning caps, or should they become acceptance ceilings after review?
6. Is a browser required in the first usable Lite release, or researched as a later optional component?
7. Does camera/audio need to qualify for “Comfortable Lite,” or are they hardware-dependent feature qualifications?
8. Which exact user-owned handset, if any, is available for future test-only evaluation? No device action is authorized here.

## 14. Sources and project evidence

- Stage 0/0.1: [`MEILIS_ZERO_VISION.md`](MEILIS_ZERO_VISION.md), [`MEILIS_HARDWARE_FOUNDATION.md`](MEILIS_HARDWARE_FOUNDATION.md), [`MEILIS_GRAPHICS_DESIGN.md`](MEILIS_GRAPHICS_DESIGN.md), [`MEILIS_ADAPTIVE_SYSTEM.md`](MEILIS_ADAPTIVE_SYSTEM.md), [`MEILIS_ARCHITECTURE_DECISION_REVIEW.md`](MEILIS_ARCHITECTURE_DECISION_REVIEW.md), [`MEILIS_PROFILE_MODEL.md`](MEILIS_PROFILE_MODEL.md), [`MEILIS_FIRST_IMPLEMENTATION_PLAN.md`](MEILIS_FIRST_IMPLEMENTATION_PLAN.md).
- Project history: [`WORKLOG.md`](../WORKLOG.md), [`FOUNDATION_RESEARCH.md`](../FOUNDATION_RESEARCH.md).
- Measured Linux/QEMU baseline: [`STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md`](../experiments/linux-boot/STAGE_6_4_GUEST_RUNTIME_OBSERVABILITY.md); Stage 5.9–6.3 limits: [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md).
- Hardware evidence and limitations: [`FOUNDATION_RESEARCH.md` §4 and §11](../FOUNDATION_RESEARCH.md), [`experiments/legacy-first/README.md`](../experiments/legacy-first/README.md).
- Android runtime references for comparison only: [AOSP ART](https://source.android.com/docs/core/runtime), [application sandbox](https://source.android.com/docs/security/app-sandbox).
