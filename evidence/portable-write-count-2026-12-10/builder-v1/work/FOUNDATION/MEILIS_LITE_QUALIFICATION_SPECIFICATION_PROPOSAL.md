# MEILIS Lite Qualification Specification — proposal

**Stage:** A-05 research proposal  
**Date:** 2026-12-01  
**Status:** `PROPOSED` — translates user-approved A-04 into a testable specification outline. Not an approved release standard, implementation plan, numerical target set or authorization to test devices.

## 1. Purpose and relationship to existing decisions

This proposal defines how a **single overall MEILIS Lite qualification** could be evaluated for an exact hardware/software profile.

- A-03 (`USER_APPROVED`) keeps `systemTier`, `installPreset` and `personaTemplate` as independent profile axes in one ecosystem.
- A-04 (`USER_APPROVED`) requires the local OS workload **and** the specified phone capabilities for the one overall MEILIS Lite qualification.
- The earlier “Lite Local” / “Lite Phone” names remain historical working proposals, not qualification classes.
- An install preset or persona does not change A-04 test obligations. Removing an optional app cannot disable a mandatory capability.
- Optional hardware features are reported individually; they do not imply that every device has a camera, GNSS, NFC or similar component.

This document provides a test matrix, evidence model, failure classification and open choices. It deliberately does not choose numeric limits, exact implementations, hardware, driver placement, package ABI or test duration.

## 2. Qualification result model

### Overall device result

| Result | Proposed meaning |
|---|---|
| **MEILIS Lite qualified** | Every mandatory row in Sections 3 and 4 passes on the exact device/profile/build; required quality and recovery checks pass; no unresolved critical failure remains. |
| **Not qualified — mandatory failure** | At least one mandatory function is known to fail, is unsafe, or cannot meet an A-04 requirement on this exact profile. Optional features may still be reported. |
| **Not qualified — insufficient evidence** | At least one mandatory function is `NOT TESTED`, `UNKNOWN` or only inferred from specifications/community reports. This does not claim the hardware is impossible to support. |

A device can have a working preview, engineering boot, or many working features and still **not** have the overall Lite qualification. Any missing mandatory item blocks the overall result.

### Per-feature states

For each hardware-dependent feature, record one of:

`works / partial / broken / unsupported / untested / unknown`

Attach test method, exact build/profile, hardware revision, firmware dependencies, date and logs. A feature state must not be inferred solely from an ID, device-tree node, SoC name, vendor OS or community port.

## 3. Mandatory local OS function matrix

Every row below is proposed as required for the local Lite workload that A-04 builds upon. The checking method is a future test design, not permission to run it now.

| ID / function | Proposed pass evidence | Data to record | Critical failure examples | Hardware dependency / QEMU boundary |
|---|---|---|---|---|
| **L-01 Boot and session** | Permitted boot path reaches an interactive session; progress and recoverable errors are visible; orderly shutdown/restart works on the qualified profile. | Build/profile identity; boot stages and error codes; cold/warm runs; successful/failed transitions. | Boot loop, kernel panic in ordinary boot, unreported boot failure, or no available recovery route. | OEM boot/firmware and storage are device-specific. QEMU proves only its selected virtual boot path. |
| **L-02 Experience and magnetic canvas** | Canvas displays and supports the agreed basic operations: move, resize, snap, hide/restore; state persists after restart. | Screen mode, input/present events, dropped frames, save/reopen results, crash logs. | Canvas permanently unusable; saved state lost/corrupted; UI crash prevents access to recovery. | Real display/panel and memory path needed for physical claim; QEMU can only test virtual display behavior. |
| **L-03 Touch and alternate navigation** | Touch events map to correct controls/coordinates on the exact screen; basic navigation remains possible through an alternate path such as keyboard/buttons or recovery UI. | Controller/revision, orientation/calibration, event timestamps, missed/duplicate events, alternate-input path. | User cannot operate or recover the system due to unresponsive/misrouted input. | Touch controller, bus/IRQ and panel require physical tests; QEMU synthetic events do not prove digitizer function. |
| **L-04 Settings and status** | User can inspect and change supported appearance, privacy, permissions, storage, apps and device settings; unsupported controls are honestly marked unavailable. | Settings changed, persistence across restart, authorization result, unavailable-feature status. | Settings expose an unauthorized action, silently report unsupported function as working, or cannot recover from a bad configuration. | Device-specific controls depend on drivers; service logic can be model-tested virtually. |
| **L-05 Local files and Workspace** | Create/open/copy/move/rename/delete local files and Workspace data; corrupt/unknown Workspace opens a safe read-only/import path; no data executes on open. | Operations, bytes written, reopen results, format version, error/recovery status, test data hashes. | Cross-app data disclosure, silent corruption/loss, or opening data triggers code/install. | Persistent storage, filesystem and flush behavior require exact media; virtual block devices test logic only. |
| **L-06 Native application execution** | A MEILIS application launches with its declared identity/permissions; app failure leaves the OS/recovery usable; app data follows a documented retention rule. | App/build/API profile, launch result, memory high-water, permission grants/denials, crash/restart log. | App escapes its authority, reads another app’s protected data, or crashes the essential OS/recovery domain. | Runtime/ABI and memory measurements must match the eventual target; QEMU does not establish phone support. |
| **L-07 App install/update/remove** | A compatible package can be installed locally without Store/network, reviewed before install, launched, updated/removed under a defined transaction; removal follows user-data policy. | Package identity/version, signer result if signature mechanism is approved, permission preview, transaction/recovery result. | Invalid package activates; removal/update silently deletes unrelated user data; interrupted install leaves unreported broken state. | Package format/signing/update mechanisms are not selected; virtual fault tests only after separately approved implementation. |
| **L-08 User-data persistence** | Workspace, settings and application data save/reopen after ordinary restart and approved failure scenarios; export/recovery path is clear. | Test file hashes, flush/rename results, restart/corruption injection result, storage health and build ID. | Silent loss/cross-user leak/corruption or destructive recovery without clear warning. | Exact eMMC/SD behavior and sudden-power-loss claims require physical media; QEMU cannot prove FTL behavior. |
| **L-09 Basic security and permissions** | App/service isolation and permission decisions are observable; denied requests do not reach protected data/device; revocation blocks subsequent access where specified. | Principal, requested permission, decision, test object, audit record and negative-test result. | Unauthorized privilege/access, permission bypass, false “sandboxed/verified” claim. | Security model, capability implementation and trust state are not yet selected; tests must not imply a verified-boot chain that is absent. |
| **L-10 Recovery after failure** | After Experience/app/optional-service failure, a local recovery/diagnostic route remains accessible and user data can be preserved/exported. | Injected failure type, recovery route, time/steps, data integrity, dependent-service status. | Unrecoverable boot loop, hidden data loss, recovery depends on Internet/Mind/Store. | Real recovery path/bootloader is device-specific; QEMU only tests simulated failure paths. |
| **L-11 Critical-error handling** | Critical errors are detected, classified and surfaced; the system avoids endless restart loops and preserves an available safe route. | Error class, time/build/device state, restart count, user-facing status and recovery result. | Kernel panic/boot loop, data corruption, unauthorized action, or essential interaction/recovery irrecoverably unavailable. | Physical failures (battery, storage, radio) cannot be fully reproduced in QEMU. |

**Touch note:** A-04 requires a full Lite phone to pass the local Experience plus phone functions. This proposal treats usable touch as part of the baseline because the Stage 0.3 workload identifies touch or alternate navigation; whether an alternate-only physical device can qualify overall Lite requires explicit user clarification before A-05 is finalized.

## 4. Mandatory phone function matrix from A-04

The following phone functions are mandatory for the **single overall MEILIS Lite qualification**, per the user-approved A-04. This is a product requirement, not evidence that any phone exposes the necessary interfaces.

| ID / function | Proposed pass evidence | Data to record | Critical failure examples | Hardware / environment dependency |
|---|---|---|---|---|
| **P-01 Incoming/outgoing calls** | Place and receive calls on the declared supported network/SIM context; call state and end/recovery behavior work. Emergency calling is not claimed unless separately and safely validated. | Exact device/SIM/network/region, call direction/state, timestamps, failure/recovery, firmware/service versions. | Calls fail while reported as supported; stuck call state; service crash breaks local OS. | Baseband/modem, SIM, RF bands, carrier, firmware and local radio rules. |
| **P-02 SMS** | Send and receive SMS in the declared test context; messages and permissions behave as specified through restart/no-service transitions. | Direction, encoding, delivery state, storage result, permission and network context. | Send/receive path fails while claimed supported; messages cross application/user boundary. | Modem/baseband, SIM, carrier/network and protocol/firmware. |
| **P-03 Contacts integration** | Create/edit/search/export local contacts; call/SMS actions use the correct contact and permission path. | CRUD, lookup, linked-call/SMS result, import/export and data-retention behavior. | Wrong recipient, unauthorized contact exposure or corrupted local contact store. | Local database/UI is software; SIM/account sync is optional unless separately required. |
| **P-04 Supported mobile network registration** | Device registers and reports state for the explicitly declared bands/operator/region; unsupported/no-service states are distinguishable. | Radio state, network/operator/band when accessible, SIM state, signal/status provenance and reconnect result. | False “registered” status, persistent radio failure reported as pass, or unsafe radio control. | Modem, RF front end, calibration, antenna, SIM, carrier and firmware. |
| **P-05 Mobile Internet** | Transfer data over the declared supported mobile network; report no-service, reconnect and permission state accurately. | Network/operator/profile, connection/disconnection, transfer result, latency/loss as observations, radio/power state. | No data path despite pass claim; access without permission; broken connection prevents local operation. | Modem, bands, APN/network provisioning, carrier and power-management interface. |
| **P-06 Call audio** | Bidirectional voice path verified through microphone plus receiver/speaker routes; mute/end/reconnect and relevant call states work. | Route, codec/device state where exposed, audio direction, interruptions, privacy state and failure reason. | One-way/no audio, wrong route, microphone leakage or audio service crash that prevents calls. | Codec/DSP, amplifiers, mic bias, routing, PMIC, firmware and exact board revision. |
| **P-07 Wi-Fi** | Perform actual scan/connection, data transfer, disconnect/reconnect and recovery after sleep/wake in the declared profile. | Controller/revision, firmware/calibration, network/security type, connect/reconnect logs, transfer result, wake state. | Controller detection without functioning data path; false pass; unauthorized network access. | Radio chip, antenna, regulatory configuration, firmware, driver, power and local access point. |
| **P-08 Bluetooth** | Pair and transfer data; reconnect after sleep/wake. Test each claimed profile separately; Bluetooth audio is separately evidenced. | Controller/firmware, peer/profile, pairing consent, transfer/reconnect, audio route if claimed. | Pairing/data path fails while reported as supported; unapproved peer access or credential leak. | Controller/firmware, antenna/coexistence, host stack, peer and exact profile support. |
| **P-09 Power, charging, sleep and wake** | Safe charging/status and orderly shutdown; sleep/wake restores required services, input and claimed radio/phone functions without user-data corruption. | Battery health, power source, thermal state, charge/status, wake source, service/driver restoration, current/energy observations. | Unsafe charging/thermal behavior, sleep/wake leaves mandatory functions broken while reported pass, unexplained data loss. | Battery, PMIC, regulators, firmware, wake sources, device drivers and physical measurement. |

No threshold for call setup time, SMS delivery time, network throughput, battery life, temperature, wake latency or test duration is approved here. The exact supported operator/region and the safe policy for emergency-call claims remain open.

## 5. Additional hardware-dependent capabilities

These features receive separate per-device statuses and do **not** become mandatory for every Lite device by A-04:

| Feature | Suggested evidence if claimed | Dependencies / boundary |
|---|---|---|
| **Camera** | Capture/preview/image save, permission and recovery; report front/rear/video separately. | Sensor, ISP, tuning/firmware, driver, codec, memory and storage. Camera “detected” is not operational support. |
| **GPS/GNSS / location** | Fix/state and age/precision provenance; permissions, offline/unknown behavior. | Receiver, antenna, firmware, time/sky conditions and power. Do not equate phone location API with a working MEILIS provider. |
| **NFC** | Controller operation and supported data/profile cases; payment is a separate certification/security claim. | Controller, antenna, secure element, firmware and policy. |
| **Biometrics / sensors** | Per-sensor function and permission tests. | Sensor/driver, calibration, protected storage or security hardware as applicable. |
| **Media playback / Bluetooth audio profiles** | Playback and each named profile separately; measure glitches/power as observations. | Audio codec/routes, profile interoperability, firmware and device state. Not implied by call audio. |
| **Browser, cloud sync, payments, assistant** | Separate named feature and privacy/security test plan. | Large runtime, network, accounts, certification or additional hardware; not a baseline qualification shortcut. |

## 6. Proposed result and evidence record

### Per-test and overall statuses

- Per mandatory test: `PASS`, `FAIL` or `NOT TESTED`.
- Per optional/device feature: `works / partial / broken / unsupported / untested / unknown`.
- **Overall MEILIS Lite qualification:**
  - `QUALIFIED` only when every mandatory local and A-04 phone test passes on the exact device/profile/build and required quality gates pass.
  - `NOT QUALIFIED — FAIL` if any mandatory item demonstrably fails or is unsafe.
  - `NOT QUALIFIED — INSUFFICIENT EVIDENCE` if a mandatory item is unknown/not tested, or required test evidence is missing.

“Not tested” is not proof of hardware failure, but it cannot count as a pass. Optional features may be `unsupported` or `untested` while the device qualifies, provided the user-approved mandatory set passes and the optional status is shown accurately.

### Required record per device/build

- Exact model, SKU, region/carrier variant, board/hardware revision when known, SoC and RAM configuration.
- Installed RAM **and** measured/validated usable ranges/reservations; never infer from nominal capacity alone.
- Bootloader/firmware/build state, permitted image path and recovery evidence status.
- MEILIS image/build ID, configuration/profile, package/runtime versions and relevant firmware/blob identities/licensing notes.
- Battery/storage condition, SIM/operator/region/network context and test environment.
- Test procedure/version, date, logs, expected/observed result, feature status, known limitations and reviewer.
- Results must not transfer automatically to a sibling SKU, board revision, firmware build or carrier configuration.

## 7. Quality criteria to measure (no numerical thresholds set)

| Criterion | Proposed check | Measurements to collect | Threshold status |
|---|---|---|---|
| **Stability** | Repeat cold/warm boot, local workload, app install/remove, phone-feature cycles and recovery paths. | Pass/fail counts, crashes/restarts, feature state, test duration, device temperature/state. | Number of cycles and duration open. |
| **Responsiveness** | Canvas interaction, app/settings launch, call/SMS UI, connection and wake scenarios. | p50/p95/p99, frame pacing/drops, input-to-visible time, launch/setup time, sample method. | Stage 0.3 values (e.g. 30 fps, p95/p99 latency) are hypotheses only, not accepted limits. |
| **Data integrity** | Save/reopen workspace, settings, app data, contacts/messages; test controlled process/service failure. | Content hashes, transaction outcomes, recovery result, data-loss/corruption incidents. | Exact persistence and power-loss guarantee open; physical storage testing required. |
| **Security** | Negative tests for app isolation, permissions, package validation, data sharing, radio/sensor access and revocation. | Unauthorized-access attempts, denials, audit status, principal/rights/build. | Threat model, permission vocabulary and signing trust not yet approved/implemented. |
| **Power/autonomy** | Measure idle, screen-on, interaction, call/radio, data transfer, sleep and wake. | Battery health, current/energy, wakeups, thermal observations, runtime distributions. | No battery-life, mW, temperature or wake-time thresholds approved. |
| **Recovery** | Fail Experience/app/service and verify local diagnosis/recovery; assess update recovery only where implemented and device-supported. | Failure injection, recovery route, data preservation, restoration steps, time-to-recover. | No generic A/B/rollback assumption; exact boot path matters. |
| **Critical-error absence** | Record kernel panic, boot loop, data corruption, privilege bypass, unsafe charging/thermal event, loss of a mandatory phone path. | Severity, reproduction, build/device state, logs and recovery. | A-05 should propose severity taxonomy and run length; no numeric allowance/duration yet. |

Existing Stage 0.3 proposals such as kernel-console/first-frame times, canvas frame rate, p95/p99 touch latency and app launch time may be evaluated as candidate thresholds. They are **not** inherited as approved pass limits. Power autonomy has no approved numerical target.

## 8. Test evidence boundaries

### What QEMU can contribute

For a selected virtual machine, QEMU may check software logic such as boot-record parsing, simulated services, local file/package behavior, app lifecycle, permission denials, crash/restart logic, synthetic input, virtual network protocols and virtual-block fault handling.

Such results apply only to that virtual machine and image. They do **not** demonstrate:

- a phone OEM boot chain accepting MEILIS;
- actual usable RAM/carve-outs or bandwidth;
- the physical touchscreen, display panel, brightness or scanout timing;
- cellular registration, calls, SMS, SIM, radio calibration or call audio;
- physical Wi-Fi/Bluetooth firmware/profile interoperability;
- charging safety, battery condition, thermal behavior, suspend/resume or autonomy;
- eMMC/SD FTL, wear, flush behavior or physical power-loss durability.

### What requires a physical device

All mandatory A-04 phone features, power/charging/sleep/wake and hardware-dependent display/input/storage tests require an exact physical profile for a qualification claim. Any physical test requires a user-approved test-only unit, a verified safe/recovery route and separate explicit authorization. This proposal grants none.

## 9. Legacy First device and profile rules

- Qualification is keyed to the exact device/SKU/revision/build/firmware and tested network context.
- A reported `512 MiB` or ARMv7-A label is not sufficient: usable memory, boot permission, mandatory radio paths and power behavior must be evidenced.
- A real 512-MiB device is required to claim operation at that physical memory class. QEMU `-m 512M` does not qualify it.
- The GT-I9300 remains a conditional 1-GiB research candidate. It is not selected, physically tested or supported by MEILIS; it cannot substitute for a 512-MiB test.
- A device missing a mandatory A-04 function may be reported as operational in some respects, but it must not receive the overall Lite qualified result under the approved A-04 rule.
- Camera, GNSS, NFC, biometrics and other optional functions remain independently classified and must not be silently promoted to universal requirements.

## 10. Critical error taxonomy — proposal

Treat these as candidate qualification-blocking events:

1. **Boot/platform:** repeated boot loop, uncontrolled kernel panic, wrong-profile activation, or inability to reach the declared recovery path.
2. **Data:** silent corruption/loss of user files, Workspace, contacts or application data; unsafe repair that destroys data without disclosure.
3. **Security:** privilege bypass, cross-application data exposure, package activation without validation/required approval, or a false security/verified-boot claim.
4. **Experience:** persistent inability to access input/settings/local data or recovery after a normal app/Experience failure.
5. **Phone core:** any mandatory call/SMS/contact/cellular/mobile-data/call-audio/Wi-Fi/Bluetooth function fails while marked passed or supported.
6. **Power/safety:** unsafe charging/thermal behavior or wake/sleep failure that leaves mandatory services falsely reported working.
7. **Evidence integrity:** missing exact build/device identity, logs or required procedure; unsupported/community/QEMU evidence reported as physical MEILIS qualification.

Whether all incidents have zero tolerance, how to classify a recoverable transient failure, and how long/cycles to run must be specified and user-reviewed in A-05. No numerical run length is set here.

## 11. Open questions for the user before an A-05 final specification

1. Approve or revise the proposed local-function checklist: which minimum preinstalled/system apps are required?
2. Define the precise test context for “supported mobile network”: region, operator/carrier, bands and SIM/subscription conditions.
3. Confirm whether mobile Internet must pass a particular data scenario; what minimum Wi-Fi connection/data-transfer scenarios count?
4. Which Bluetooth profiles are required for overall Lite qualification, beyond pairing/data transfer and sleep/wake reconnection? Is Bluetooth audio in scope?
5. Are incoming/outgoing calls, SMS and call-audio routes sufficient for phone-core acceptance, or is there a defined emergency-calling requirement? Any emergency-call claim needs safe/legal test rules.
6. What sleep/wake and power lifecycle scenarios are mandatory, and what measurable energy/temperature thresholds should later be considered?
7. What duration, repetition count, workloads and severity rules define stability and “no critical errors”?
8. What package signer/trust, permission-preview and offline-install requirements should be treated as A-05 acceptance criteria?
9. Which exact device/profile may eventually be used for physical qualification, if any? This is not a request to select, obtain, unlock or flash one now.
10. Which existing Stage 0.3 responsiveness targets should be considered as candidate thresholds after baseline measurements?

## 12. Proposal status and non-authorization

This is a **PROPOSED** qualification outline derived from A-04, Stage 0.3 workload research and hardware evidence limits. It does not approve any threshold, claim support for a device, select an implementation or authorize tests. A-05 is not `USER_APPROVED` until the user reviews and explicitly accepts or revises its requirements.

