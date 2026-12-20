# MEILIS Lite Qualification Proposal — independent audit

**Review:** A-05.1  
**Date:** 2026-12-01  
**Status:** independent document audit. The A-04 user decision remains unchanged; the reviewed A-05 proposal remains `PROPOSED`. This audit is not an implementation plan or test authorization.

## 1. Audit summary

The proposal **faithfully reflects the central A-04 policy**: one overall MEILIS Lite qualification, mandatory phone capabilities, required Wi-Fi/Bluetooth and power lifecycle checks, optional feature reporting, and exact-device evidence. It does not reinstate Lite Local / Lite Phone as separate qualification levels. It also correctly warns that QEMU is not a physical-phone test and that GT-I9300 is only a conditional 1-GiB research candidate.

However, the document is currently a **qualification outline, not an executable/reproducible acceptance specification**:

- It has 11 local test rows (`L-01…L-11`) and 9 phone rows (`P-01…P-09`): 20 broad test outlines.
- A-04’s 11 grouped obligations are represented at different levels: the single-qualification rule is explicit; nine operational groups have partial test outlines; the protected-system-components/user-control requirement has no dedicated acceptance test.
- **Complete, repeatable test protocols: 0/20 rows.** Rows have candidate pass evidence, data, critical failures and dependencies, but generally lack preconditions, ordered steps, unambiguous per-row PASS/FAIL rules and a reproduction procedure.
- **Coverage count for A-04:** 1 policy/model item is clearly represented; 9 operational groups are partially specified; 1 system-component protection/user-control group is not explicitly testable as written. The 9 partial groups are calls, SMS, contacts, mobile registration, call audio, mobile Internet, Wi-Fi, Bluetooth, and power/sleep/wake.

The most important gaps are:

1. The proposal does not test that boot/security/package/recovery components are protected from ordinary removal while optional apps/services remain user-controlled and no imposed advertising is introduced.
2. “QUALIFIED” depends on “required quality and recovery checks pass,” but those checks have no final test procedures, per-test pass limits, repetition/stability rules or accepted critical-error policy.
3. Radio, charging, sleep/wake and physical-device claims need real-device / carrier / laboratory evidence; the source currently lists broad outcomes rather than reproducible conditions.
4. A-04 makes telephony, mobile Internet, Wi-Fi, Bluetooth and power management mandatory for Lite. Stage 0.3’s RAM estimates and some optional-service assumptions predate that decision; the mandatory phone stack’s memory/power budget is not recalculated.

No numerical limits were invented in this audit. Existing Stage 0.3 thresholds remain hypotheses until user review and relevant measurements.

## 2. A-04 conformance and A-03 compatibility

### Compatibility with A-03

A-03 says `systemTier`, `installPreset` and `personaTemplate` are independent settings in one ecosystem; presets/templates do not become access-control mechanisms. A-04 specifies a **qualification rule for the Lite system/device profile**, not a fourth profile axis and not a new edition. Therefore there is no direct contradiction:

- A-04 does not alter the A-03 axis names, independence or mutability.
- `installPreset` and `personaTemplate` cannot remove or disable a capability required for Lite qualification.
- The resulting software must still be compatible with supported A-03 combinations; A-04 qualification attaches to the exact device/build, not to “Kids”, “Minimal” or another preset.
- No A-03 field creates missing hardware capability; an exact device that cannot pass an A-04 requirement cannot receive the overall Lite qualification.

The pre-A-04 Stage 0.3 proposal allowed a capability-limited local experience to qualify separately from a full-smartphone profile. That was a proposal, not an already approved qualification rule. A-04 now supersedes that split: the two labels may remain historical discussion terms but must not be used as separate official qualifications.

### Requirement-by-requirement coverage

Coverage ratings refer to the current A-05 draft only:

- **Policy captured:** the decision is stated, but is not itself a functional test.
- **Partial test outline:** expected behavior and some evidence are named; reproducible procedure/acceptance rules are incomplete.
- **No explicit test:** the requirement is not mapped to a dedicated observable test.

| A-04 requirement group | A-05 location | Coverage | Audit finding |
|---|---|---|---|
| One overall Lite qualification; no Local/Phone qualification split | §§1–2, 9, 12 | **Policy captured** | Correct. `Lite Local` and `Lite Phone` are called historical working names, not qualification classes. |
| Incoming and outgoing calls | P-01 | **Partial test outline** | Direction/state/recovery are mentioned, but no exact setup, call-state sequence, acceptance rule or test-network procedure. |
| Send and receive SMS | P-02 | **Partial test outline** | Direction, encoding/storage/permission are named; delivery conditions and repeatable pass/fail procedure are not fixed. |
| Contacts integrated with calls/SMS | P-03 | **Partial test outline** | Local CRUD and linking are described; import sources, duplicate/error cases and explicit pass criteria are open. |
| Registration on a supported mobile network | P-04 | **Partial test outline** | Exact operator/band/region is to be recorded, but “supported” has no approved scope or registration-state acceptance rules. |
| Call audio: microphone, speaker, receiver and routing | P-06 | **Partial test outline** | Bidirectional routing is named; route matrix, call conditions, audio-quality criterion and reproducible failure procedure are absent. |
| Mobile Internet | P-05 | **Partial test outline** | Data transfer/reconnect is named; no approved endpoint, required service set, loss/latency criterion or test environment. |
| Wi-Fi: real connection, data transfer, reconnect and sleep/wake recovery | P-07 | **Partial test outline** | The required scenarios appear, but network/security setup, transfer corpus, AP conditions and pass/fail rules are not specified. |
| Bluetooth: connection/data/reconnect/sleep-wake; profiles/audio separate | P-08 | **Partial test outline** | It correctly calls for testing each claimed profile and separate audio evidence; it does not define which profiles a release must support or their exact procedures. |
| Critical system components protected; optional services/apps remain under user control; no imposed advertising | L-07, L-09, §§1/5/11 | **No dedicated test** | Install/remove and permissions are general, but there is no test that a normal user cannot remove boot/security/package/recovery components, can control optional services/apps, and is not given forced advertising. This is the principal direct A-04 coverage gap. |
| Power, charging, shutdown, sleep/wake, service/device recovery, no dangerous heat/anomalous energy | L-01, P-09, §§7/10 | **Partial test outline** | Lifecycle and metrics are listed, but no safe charging/thermal method, anomaly definition, baseline, acceptance window or restore test protocol. Numerical values correctly remain open. |

**Coverage totals:** 11 A-04 groups: 1 policy captured; 9 partial operational outlines; 1 without a dedicated test. Of the 20 A-05 `L-*`/`P-*` rows, none is yet a complete repeatable acceptance protocol.

## 3. Completeness of each test outline

| Required test element | Proposal coverage | Finding |
|---|---|---|
| Unambiguous expected behavior | **Partial** | Most rows give an outcome but not full scope. “Supported mobile network,” “safe charging,” “recovery” and “correct call audio” need definitions. |
| Test method | **Partial** | “Place/receive,” “transfer,” “reconnect” and “save/reopen” are useful test verbs, not complete procedures. |
| Preconditions / test setup | **Mostly absent** | No standard setup sheet specifies device state, user profile, network/SIM/AP/security configuration, battery state, firmware, tester endpoint or required service versions. |
| Data and logs | **Partial** | Section 6 asks for exact identity/logs; individual feature rows list some measurements, but no required log schema, timestamps, privacy filter or artifact retention. |
| PASS criterion | **Partial** | Overall gate requires all mandatory items pass, but row-level expected values/allowed transient failures and recovery conditions are not defined. |
| FAIL criterion | **Partial** | Critical-failure examples exist, but many lack a deterministic threshold and severity rule. |
| NOT TESTED | **Covered conceptually** | Section 2 correctly prevents an untested mandatory item from counting as pass. It should be represented in each per-test record, not only the overall summary. |
| Hardware/software dependencies | **Partial to good** | Each row identifies key dependencies, but exact firmware/driver/profile versions and dependency status must be attached to a test instance. |
| Failure reproduction | **Mostly absent** | The proposal requests failure records but gives no reproduction steps, starting state, reset/recovery instructions or repeatability rule. |

An eventual test case should include: test ID and requirement; exact device/build/profile; prerequisites and environment; numbered steps; expected result; explicit PASS/FAIL/NOT TESTED rule; required measurements/logs; failure severity; reproduction and recovery steps; and evidence provenance. A-05 should not be treated as acceptance-ready until these fields are specified for each mandatory case.

## 4. Functional depth audit

### Local operation

- **Boot/shutdown:** L-01 names orderly shutdown and visible errors. Needs distinct boot stages, clean shutdown state, abrupt reset/power-loss scope, and confirmation that the supported recovery route exists on that device.
- **Interface/canvas:** L-02 identifies core operations and persistence. It needs a fixed interaction script and pass rules for lost input, stalled frame, corrupted canvas and recovery after app/Experience restart.
- **Touch:** L-03 includes calibration, event mapping and alternate navigation. Decide whether alternate-only input qualifies A-04’s local baseline; Stage 0.3 permits an alternate path, but numerical interaction limits are open.
- **Settings:** L-04 covers supported controls and unavailable states. It needs a list of mandatory settings/actions, persistence tests and a test that settings cannot bypass permissions.
- **Files/workspace:** L-05 and L-08 cover operations and save/reopen, but there is no complete test corpus for full storage, permission denial, format-version mismatch, near-full storage, interrupted write or recovery/export.
- **App execution/install/remove:** L-06/L-07 cover basic launch and transactional behavior. They do not yet define the native app format/ABI, trust model, test publisher, invalid/revoked package handling, protected-system removal denial or user-data retention on uninstall.
- **Security/isolation:** L-09 states negative tests but does not define subjects, protected objects, permission set, threat model, exploit/fault cases, expected audit event or success oracle. No real sandbox implementation exists.
- **Recovery:** L-10 names Experience/app/service failure, but does not define independent recovery entry, data export/restore, whether recovery works without network/display, or exact bootloader limitations.

### Phone operation

- **Calls/SMS/contacts:** Rows P-01 to P-03 are the right distinct domains. They need a repeatable harness, target network/SIM and region, test numbers/peers, states to traverse, timing samples, privacy constraints and explicit result handling.
- **Mobile registration/data:** P-04/P-05 correctly separate registration from data transfer. The specification still needs the operator/band/APN scope and clear distinction between no coverage, unsupported band, authentication error, modem failure and MEILIS regression.
- **Audio:** P-06 correctly treats call audio separately from a boot beep. It needs a matrix of microphone, earpiece, speaker, mute/ring/route changes and what constitutes an acceptable/failed route. No audio-quality threshold is approved.
- **Wi-Fi:** P-07 must measure actual connection and data, not node/driver presence. Add a defined access-point/security setup, disconnection causes, reconnect, sleep/wake, credential privacy and performance observations.
- **Bluetooth:** P-08 correctly requires actual pairing/data and per-profile evidence. Add a protocol/profile list approved for the release, peer/device matrix, authentication/revocation, reconnect and specific audio profile tests if claimed.
- **Power:** P-09 lists charge/sleep/wake and measurement. There is no physical safety procedure, known-good battery criterion, temperature/current reference, background radio state control or decision rule for “anomalous” consumption. Do not create limits without user-reviewed real-device data.

## 5. Component presence versus functional proof

The proposal correctly rejects presence-only qualification in several places, but the eventual test catalog must enforce this distinction for every feature:

| Weak evidence that must not pass a feature | Functional evidence needed |
|---|---|
| Wi-Fi controller ID or driver loaded | Scan, authenticate/connect, transfer data, disconnect/reconnect, suspend/wake recovery on exact hardware/profile. |
| Bluetooth controller discovered | Pair with a named peer, transfer data, reconnect after sleep; each claimed profile and audio route tested separately. |
| Modem registered or radio service running | Incoming/outgoing calls, SMS both directions, contact integration, call-audio routes and cellular data actually work in the stated network context. |
| Audio device detected or boot sound plays | Microphone, receiver and speaker routing during calls, with mute/end/recovery behavior. |
| Battery percentage displayed | Charging, current/energy observations, thermal state, suspend/wake and recovery measured on a known-condition physical unit. |
| App starts successfully | Denial/isolation tests, access to another app’s data/device rejected, malformed/invalid package handled, uninstall/update data policy verified. |
| System package exists or is signed | Exact authority chain verified; protected component removal denied to ordinary user; update/recovery and key status tested. |
| Kernel enters or QEMU shows pixels | Full local app/data workflow and exact physical display/input/power path pass for a device qualification. |

## 6. Evidence-source matrix

The proposal distinguishes QEMU from physical devices, but does not yet provide a single four-source evidence matrix. Android Emulator and radio-laboratory evidence need explicit boundaries in the final spec.

| Evidence source | Can support | Cannot by itself support |
|---|---|---|
| **QEMU system emulation** | Logic of a selected virtual boot path, parsers, simulated devices, service/app behavior, synthetic input, virtual storage/network and failure handling. | OEM phone boot permission, real RAM carve-outs/bandwidth, panel/touch, actual cellular/SIM/radio, charging, battery/thermal, physical sleep/wake or eMMC FTL behavior. |
| **Android Emulator** | Android application/companion compatibility work within its simulated Android environment; selected app/UI tests if that is the test target. | MEILIS OS boot, a real phone’s modem/radio/firmware, physical power/charging, hardware revision, or MEILIS phone qualification. |
| **Exact physical handset** | End-to-end MEILIS boot, display/touch, storage, radios, call/SMS/audio, suspend/wake, battery/thermal and recovery for that exact SKU/build. | Other variants, regions, carriers, hardware revisions or devices merely sharing the SoC/RAM class. |
| **Radio lab / controlled RF setup** | Controlled modem/RF behavior for the tested band, protocol, device and simulated network conditions when equipment and authorization allow. | Public-carrier interoperability, all bands/regions, emergency-call compliance or real-world coverage unless those are separately tested. |

Evidence must state source type. `QEMU pass`, `Android Emulator pass`, `lab modem pass` and `physical MEILIS device pass` are different records and cannot be substituted for one another.

## 7. LEGACY FIRST and compatibility risk

The A-04 set makes Lite a demanding low-resource smartphone qualification, not merely a local shell. Telephony, mobile Internet, Wi-Fi, Bluetooth and power/suspend can add drivers, firmware, background services, buffers, wakeups and recovery paths to the 512/768/1-GiB profiles.

This is an **engineering risk**, not a reason to weaken or override A-04:

- Existing Stage 0.3 RAM tables and some earlier prose treat telephony as conditional or put radio features outside the local workload. They predate A-04 and cannot serve as proof the mandatory phone stack fits.
- The proposal correctly does not promise 512-MiB operation, but has no updated per-service/resource accounting for the new mandatory phone requirements.
- A device missing a mandatory A-04 feature cannot be overall Lite-qualified even if its local UI works. It may have observed partial functionality, but must not receive the overall pass.
- GT-I9300 is an untested 1-GiB research candidate, not an approved device, not a 512-MiB proxy and not evidence that a different variant works.
- Proprietary baseband/radio firmware, carrier/band/regulatory differences and aging batteries may make a particular phone impossible to qualify. The only honest result may be `unsupported` or `not tested` for that exact profile.

No blanket support statement follows from ARMv7-A, 512 MiB or a device-tree compatible string.

## 8. Findings and recommended corrections to the A-05 proposal

Severity follows the requested definitions: `CRITICAL` means the draft cannot verify an A-04 requirement or could permit a false qualification; `HIGH` means a substantial test/evidence gap; `MEDIUM` means insufficient precision or organization.

| ID / severity | Draft section | Finding | Proposed correction |
|---|---|---|---|
| **AUD-01 — CRITICAL** | §3 L-07/L-09; §1 A-04 relation | A-04 requires critical boot/security/package/base-OS/recovery components protected from ordinary removal, optional apps/services controllable, and no imposed adware. Draft discusses app install/remove generically but has no acceptance test for protected-component removal, optional-service control or forced software. | Add a dedicated requirement and negative/positive tests: ordinary user removal of protected component is denied with reason; optional app/service can be disabled/removed; user data handling is explicit; no forced ads. The protected list itself remains a user/design decision. |
| **AUD-02 — CRITICAL** | §§2, 7, 10 | Overall QUALIFIED uses “required quality and recovery checks pass,” but quality checks and critical-error disposition are not yet deterministically defined. As written, evaluators can disagree or treat an unmeasured result as acceptable. | Define a controlled acceptance profile: test IDs, setup, steps, expected results, per-case PASS/FAIL/NOT TESTED, failure severity, allowed transient states and the exact missing-evidence rule before using the qualification claim. Do not invent numerical thresholds. |
| **AUD-03 — HIGH** | §§3–4 | Rows have useful outlines, but none gives a complete reproducible protocol with prerequisites, ordered steps, environment, test inputs, reset state and reproduction steps. | Add those fields to every mandatory case; include device/build/profile, network/SIM and firmware versions, logs, test artifacts, timestamps and recovery procedure. |
| **AUD-04 — HIGH** | P-01…P-06 | Call/SMS/network/contact/audio cases lack a declared test context and explicit per-case pass/fail details. “Supported network” and “mobile Internet” are not bounded to operator, region, band, SIM or service type. | Define a user-approved support matrix per exact profile; specify call direction/state/routes, SMS direction/state, contacts linking, registration/data endpoints and how no coverage/authentication failures are classified. |
| **AUD-05 — HIGH** | P-07/P-08 | Wi-Fi/Bluetooth scenarios are named, but security mode, peer/AP matrix, transfer corpus, profile list, revocation and reconnection pass conditions are incomplete. | Specify the test environment and each claimed Wi-Fi/Bluetooth profile. Keep controller detection distinct from functional pass; record sleep/wake and reconnect evidence. |
| **AUD-06 — HIGH** | P-09 / quality table | “Safe charging,” “dangerous heat” and “anomalous energy” have no procedure, baseline or user-approved limits; current/energy are only listed as observations. | Define measurement setup, battery-health screening, temperature/current logs, charge/sleep/wake states and who reviews thresholds. Keep numeric limits open until real-device evidence and user review. |
| **AUD-07 — HIGH** | §3 L-07/L-09, §5 | App isolation, permissions, package validation and data retention are described broadly, but there are no explicit attacker/test principals, protected-object matrix, invalid package fixtures, signature/key assumptions or pass/fail oracles. | Specify negative tests and expected denials; distinguish package provenance/signature validation from app safety and from secure boot. Keep unselected ABI/key mechanisms open. |
| **AUD-08 — HIGH** | §3 L-08/L-10, P-09; §4 | Data persistence and recovery are required but interruption points, failure injection, safe recovery steps and evidence of user-data preservation are underspecified. | Define recoverable failure cases and non-destructive recovery tests; separate virtual-block logic evidence from exact eMMC/power-loss evidence. Do not claim A/B rollback without device proof. |
| **AUD-09 — HIGH** | §§6, 8 | Evidence boundaries cover QEMU and physical hardware, but Android Emulator and radio-lab evidence are not given an explicit status matrix. | Add the four-source matrix in Section 6 of this audit to A-05: each result must name QEMU, Android Emulator, radio lab or exact physical handset; prohibit evidence transfer between them. |
| **AUD-10 — HIGH** | §1, §§3–4, §7 | A-04 makes phone connectivity/power mandatory, but historic RAM hypotheses and some “telephony if required” assumptions predate A-04. The spec has no revised footprint accounting. | Add a measurement plan for unique physical pages, resident radio/telephony services, DMA/shared buffers, wakeups and idle/active/suspend states per exact profile. No 512-MiB cap is approved until measured. |
| **AUD-11 — MEDIUM** | L-03 and §3 touch note | The draft leaves open whether alternate-only input could pass. Stage 0.3 allows alternate navigation, while the Lite workload asks for touchscreen behavior. | Ask the user whether touch hardware itself is mandatory or whether an explicitly declared alternate-input profile can satisfy the local interaction test. Do not assume. |
| **AUD-12 — MEDIUM** | §§2, 6, 7 | Per-feature optional states are defined, but the evidence record does not yet define versioning, log retention/privacy, reviewer sign-off or how a changed firmware/build invalidates old results. | Add a versioned test record and requalification/change-impact rules; protect credentials/call/contact data in logs. |
| **AUD-13 — MEDIUM** | §§10–11 | Critical errors are listed but severity boundaries, reproducibility conditions and allowed recoverable/transient cases are not specified. | Define a taxonomy and representative failure scenarios, then have the user approve the qualification policy. |
| **AUD-14 — MEDIUM** | §11 | Several open questions are well identified, but there is no clear input owner/dependency order for which user decisions must precede thresholds and protocols. | Order decisions: supported region/network and phone feature profile; protected-component list; test conditions; then proposed thresholds after baseline measurements. |

## 9. Recommended A-05 revision structure

1. **Normative requirement register:** unique ID, A-04/A-03 source, mandatory/optional, feature owner, supported-profile scope.
2. **Test case per requirement:** setup/preconditions; exact device/build; ordered steps; expected observation; PASS/FAIL/NOT TESTED; logs/measurements; failure reproduction; recovery; evidence source.
3. **Overall qualification gate:** every mandatory case passes; any mandatory `NOT TESTED` means insufficient evidence; any mandatory `FAIL` means not qualified; optional feature statuses remain separate.
4. **Device/profile evidence sheet:** exact SKU/revision/region, boot/firmware, installed/usable RAM, modem/radio/driver/firmware versions, battery/storage condition, build hash and test date.
5. **Evidence-source matrix:** QEMU, Android Emulator, radio lab and exact physical device, each with explicit “can/cannot substantiate” boundaries.
6. **Security and protected components:** protected list, removal denial tests, optional-service/app controls, data retention and no-adware check; the list/mechanism needs separate design/user review.
7. **Measurement plan:** collect distributions and raw observations first; label existing Stage 0.3 values as hypotheses; propose numerical cutoffs only after baseline evidence and user approval.
8. **Failure and requalification policy:** critical/noncritical taxonomy, reproduction, recovery, firmware/build change-impact and exact-feature support status.

## 10. Audit conclusion

The A-05 draft **captures the single A-04 qualification model and lists every mandatory phone-function category**, but it is not yet a reproducible acceptance specification. Most required behavior has only a partial test outline. The protected-system-components/user-control/no-adware requirement is not directly tested. No A-05 test procedure has demonstrated feature operation.

The most important blocker is not a contradiction in A-04; it is the large gap between mandatory phone requirements and unqualified legacy hardware/firmware, RAM, radio and power evidence. This should be treated as a high engineering risk and tested per exact profile—not as a reason to weaken A-04 or promise universal 512-MiB support.

No experiment, build, installation or physical device test was run for this audit. The A-04 decision and source specification remain unchanged; this audit recommends revisions but does not approve A-05.

