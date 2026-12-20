# MEILIS Lite Qualification Specification — V2 proposal

**Stage:** A-05.2 — audit-driven revision proposal  
**Date:** 2026-12-01  
**Status:** `PROPOSED`. This draft translates `USER_APPROVED` A-04 into test cases and evidence rules. It is not an approved acceptance standard, does not select an implementation, and authorizes no test or physical-device action.

## 1. Scope and governing decisions

This V2 revision is based on:

- [`MEILIS_USER_DECISIONS.md`](MEILIS_USER_DECISIONS.md), A-03 and A-04;
- [`MEILIS_LITE_QUALIFICATION_SPECIFICATION_PROPOSAL.md`](MEILIS_LITE_QUALIFICATION_SPECIFICATION_PROPOSAL.md), unchanged source proposal;
- [`MEILIS_LITE_QUALIFICATION_AUDIT.md`](MEILIS_LITE_QUALIFICATION_AUDIT.md), unchanged independent audit;
- [`MEILIS_LITE_PRODUCT_WORKLOAD.md`](MEILIS_LITE_PRODUCT_WORKLOAD.md) and legacy-device research.

**A-04 remains authoritative:** there is one overall MEILIS Lite qualification. The names “Lite Local” and “Lite Phone” remain historical proposal labels only. Passing requires the local OS workload and every mandatory phone, connectivity and power requirement in A-04 on the exact device/profile/build.

**A-03 remains authoritative:** `systemTier`, `installPreset` and `personaTemplate` are independent axes in one ecosystem. Neither an install preset nor a persona can remove a mandatory A-04 capability, silently grant/revoke permissions, or change qualification status.

Optional features (camera, GNSS, NFC, biometrics, other sensors, browser, media playback, cloud sync, payments and similar extensions) receive separate feature results. They are not universal A-04 prerequisites.

## 2. Result and evidence rules

### 2.1 Per-test result

Each test case receives one result:

- **PASS:** every stated step and expected result for that test completed on the identified profile, and required evidence was captured.
- **FAIL:** any mandatory expected result failed, a critical error occurred, or a security/safety invariant was violated.
- **NOT TESTED:** the test was not performed, was incomplete, lacked required evidence, or its device/firmware/network precondition was unavailable. Record the reason.

`NOT TESTED` and `unknown` never count as PASS. A test prevented by missing authorization, safe recovery, equipment or network is `NOT TESTED` with a `BLOCKED` reason; do not simulate success.

### 2.2 Overall qualification result

Apply in this order:

1. **NOT QUALIFIED — FAIL:** any mandatory test has a reproducible fail or critical event.
2. **BLOCKED:** the qualification campaign cannot safely proceed because a required authorization, device/recovery condition, test equipment or network context is unavailable. No qualification is issued.
3. **NOT TESTED:** no known failure blocks the profile, but at least one mandatory test is absent, incomplete or unsupported by evidence.
4. **QUALIFIED:** every mandatory test passes for the exact device/profile/build, evidence is complete, and no unresolved critical error remains.

There is no partial overall Lite qualification. Optional feature rows may be `works / partial / broken / unsupported / untested / unknown` without changing the mandatory gate, provided the status is reported honestly.

### Qualification-policy consistency test

**Q-00 — Single Lite result and A-03 axis independence**

- **Requirement:** A-04 defines one overall Lite qualification; A-03 keeps profile axes independent.
- **Objective:** verify the qualification record does not expose “Lite Local” and “Lite Phone” as separate official pass levels, and that install/persona choices do not create or remove the mandatory requirement set.
- **Equipment/preconditions:** specification/profile/status-output review; test matrix and compatible profile combinations must be identified.
- **Procedure:** inspect the qualification result model and each compatible `installPreset`/`personaTemplate` configuration under `systemTier=Lite`; confirm all A-04 mandatory requirements remain attached to the same overall Lite result.
- **Expected/PASS:** one Lite result is issued only when all mandatory cases pass; no profile template or preset bypasses, weakens or duplicates the gate.
- **FAIL:** local-only status is issued as overall Lite qualification, or a preset/template silently removes a mandatory requirement / changes security authority.
- **NOT TESTED:** no profile/status representation or no defined compatible test combinations exist.
- **Evidence/reproduction/limits:** preserve the profile matrix, result screen/report, source version and steps. This is a policy-consistency check, not proof that any hardware function works.

### 2.3 Critical-error rule (proposed)

The following are qualification-blocking events; a single occurrence fails the associated mandatory test and prevents overall `QUALIFIED`:

- boot loop, uncontrolled kernel panic, or no usable recovery route;
- unauthorized access, permission bypass, false trust/support report, or cross-application data exposure;
- loss/corruption of user data within the tested normal/recovery operation;
- any mandatory A-04 phone/connectivity function failing while reported as passed;
- unsafe charging/thermal behavior or sleep/wake leaving a mandatory function falsely reported as available;
- inability to use essential local input, settings, files or recovery after a normal app/Experience failure.

The campaign duration, number of repetitions, definition of a recoverable transient and numerical thermal/power/performance boundaries remain open. No values are inferred here.

## 3. Shared test-card fields and evidence record

Every test card below specifies the required A-05.2 fields. Common rules:

- **Equipment:** use only the described test equipment after separate authorization. No test numbers an emergency service.
- **Preconditions:** identify a test-only device/profile, approved image and safe restore route before physical actions. If not available, mark `NOT TESTED/BLOCKED`.
- **Setup:** record device state, exact build, firmware, network/SIM/peer conditions, user/profile, battery/storage condition, and test-data identity.
- **Logs/measurements:** timestamp steps; capture expected/actual state, error code, logs, relevant counters and hashes. Do not record credentials, private messages or personal call content.
- **PASS/FAIL/NOT TESTED:** use Section 2; no undocumented tolerance or numerical threshold may be invented by the tester.
- **Reproduction:** record exact starting state and numbered actions; reset only by a documented, non-destructive method. Preserve logs and test artifacts.
- **Limitations:** results apply to the exact device, revision, firmware, build and environment recorded; sibling models do not inherit them.

Required **Evidence Record** fields:

`test ID; A-04 requirement; date/time; exact device/model/SKU/revision; region/carrier; SoC/RAM and usable-memory evidence; bootloader/firmware state; MEILIS build/profile; test version; environment/equipment; preconditions; steps; expected and observed result; PASS/FAIL/NOT TESTED/BLOCKED reason; measurements; logs; failure reproduction; artifact SHA-256; limits/reviewer.`

An artifact hash identifies the captured artifact; it does not establish that the artifact, signer, boot chain or device is trusted.

## 4. Local OS test cards — required for A-04 qualification

### T-L-01 — Boot, session, orderly shutdown

1. **ID:** T-L-01.
2. **Name:** Boot, session and shutdown.
3. **Requirement:** local MEILIS Lite boots into a usable session and shuts down/restarts correctly.
4. **Objective:** verify the declared boot route, user-visible state and orderly exit.
5. **Equipment:** exact target device for a device claim; host/QEMU may be used for virtual logic; serial/debug route only if documented and approved.
6. **Preconditions:** exact build/profile; known firmware/boot state; test-only user data; safe recovery evidence for any physical test.
7. **Setup:** cold/off state; record external power, battery, firmware, profile and boot reason.
8. **Procedure:** start a cold boot; record each available stage through session-ready; perform a normal restart and shutdown; capture any error/recovery transition.
9. **Expected:** permitted image reaches the expected session; progress/failure is reported; shutdown/restart does not silently corrupt local state.
10. **PASS:** all scripted boot/session/shutdown steps complete, logs are complete, no critical event occurs.
11. **FAIL:** boot loop, uncontrolled panic, silent failed boot, data corruption or no expected shutdown/recovery behavior.
12. **NOT TESTED:** no exact authorized target or boot route, incomplete stage evidence, or no safe physical recovery route.
13. **Logs/measurements:** stage timestamps, boot reason, error codes, build/profile hashes, shutdown state and battery/power context.
14. **Reproduction:** record exact cold/warm starting state, firmware, build and actions; preserve serial or equivalent logs.
15. **Limitations:** QEMU validates only its virtual handoff and timing, not a phone OEM chain or phone boot-time claim.

### T-L-02 — Experience and magnetic canvas

1. **ID:** T-L-02.
2. **Name:** Experience, canvas and user interaction.
3. **Requirement:** usable interface and core magnetic-canvas operations from the Stage 0.3 local workload.
4. **Objective:** ensure the canvas is interactive, preserves its state and degrades safely.
5. **Equipment:** qualified display/touch or declared alternate-input device; virtual display/synthetic input only for logic tests.
6. **Preconditions:** local session, test workspace and supported display/input profile.
7. **Setup:** record display mode, orientation, input device, battery/thermal state and clean workspace.
8. **Procedure:** perform a predefined sequence of focus/navigation, drag, resize, snap, hide/restore and workspace save/reopen; repeat after an Experience restart.
9. **Expected:** operations affect the intended object; status and unsupported modes are honest; workspace reopens consistently.
10. **PASS:** every required operation in the approved script succeeds and state survives restart.
11. **FAIL:** persistent blank/unusable UI, wrong-target input, workspace corruption, or loss of the recovery route.
12. **NOT TESTED:** no actual display/input path for the claimed profile, or no persistent workspace path.
13. **Logs/measurements:** input/present event traces, dropped-frame observations, saved-state hashes, restart and error logs.
14. **Reproduction:** preserve workspace, orientation, event sequence and reset/restart steps.
15. **Limitations:** virtual display/input can establish software behavior only, not physical touch, panel response or power.

### T-L-03 — Touch input and alternate navigation

1. **ID:** T-L-03.
2. **Name:** Touch-event handling, calibration and fallback navigation.
3. **Requirement:** local interaction with the Experience on a touch device, with the declared accessibility/navigation fallback.
4. **Objective:** verify real touch events reach the intended UI controls and that a supported alternate input path remains usable.
5. **Equipment:** exact physical touch device for hardware qualification; calibrated reference input or test rig where available; synthetic input only for software logic.
6. **Preconditions:** identified touch controller, display orientation and calibration profile; alternate path declared.
7. **Setup:** record device/revision, orientation, display mode, controller/firmware, calibration, input service and user-session state.
8. **Procedure:** exercise taps, drag/scroll/focus and the agreed touch targets; verify coordinates/orientation; use keyboard/buttons fallback; repeat after screen rotation or wake only where supported.
9. **Expected:** events map to intended controls, no persistent missed/duplicate/misrouted input, and fallback navigation remains available.
10. **PASS:** every action in the approved interaction script is delivered to the correct target; fallback works; logs identify any calibrated range.
11. **FAIL:** persistent input loss/misrouting prevents normal use or recovery, or input is exposed to an unauthorized app.
12. **NOT TESTED:** no physical digitizer or calibration evidence for the claimed profile; synthetic events alone do not pass physical touch.
13. **Logs/measurements:** event timestamps/coordinates, missed/duplicate events, orientation, calibration/build and any input-to-visible observations.
14. **Reproduction:** record orientation, target sequence, touch locations, calibration and device state; retain synthetic or anonymized event trace.
15. **Limitations:** no numeric touch-latency, sampling-rate or calibration tolerance is approved; QEMU does not prove a handset digitizer.

### T-L-04 — Settings and capability status

1. **ID:** T-L-04.
2. **Name:** Settings, system status and user changes.
3. **Requirement:** supported settings are inspectable/editable and unavailable hardware is reported honestly.
4. **Objective:** verify settings persistence, permission visibility and no false controls.
5. **Equipment:** device or virtual profile; test account/data; no real user credentials.
6. **Preconditions:** session available; list of settings claimed supported for the profile.
7. **Setup:** record initial settings and status/feature inventory.
8. **Procedure:** change each required setting in the test plan; restart; inspect persistence; request a setting for an unsupported feature and verify its status.
9. **Expected:** allowed changes persist; denied/sensitive changes follow permission policy; unsupported items are not shown as working.
10. **PASS:** each scripted setting behaves as declared and no permission bypass occurs.
11. **FAIL:** unauthorized setting change, false hardware status or loss of settings/data.
12. **NOT TESTED:** profile’s supported settings/features or permission expectations are undefined.
13. **Logs/measurements:** before/after values, feature status, permission requests/decisions, build/profile and restart logs.
14. **Reproduction:** list initial values, actions, user role and restart sequence.
15. **Limitations:** interface tests do not prove a physical control (brightness, radio, sound) works without its device test.

### T-L-05 — Local files and Workspace operations

1. **ID:** T-L-05.
2. **Name:** Files, Workspace and safe opening.
3. **Requirement:** local file operations and Workspace data handling.
4. **Objective:** test read/write operations, errors, safe parsing and data ownership.
5. **Equipment:** persistent target storage for physical claims; virtual block device for logic/fault tests; known test corpus.
6. **Preconditions:** clean test area, documented file/Workspace kinds and non-sensitive data.
7. **Setup:** record filesystem/profile, available capacity, test-data hashes and mount/read-only state.
8. **Procedure:** create/open/copy/move/rename/delete test items; save/reopen Workspace; test malformed/unknown Workspace through the designated safe path; exercise read-only or full-storage error handling in a controlled environment.
9. **Expected:** valid data is handled as data; invalid content does not execute; errors are visible; unrelated files remain unchanged.
10. **PASS:** all scripted operations return correct results, hashes/state match and no access boundary is crossed.
11. **FAIL:** corruption, path/data escape, silent loss, execution on open, or unrecoverable filesystem error.
12. **NOT TESTED:** persistence/flush support absent, test corpus incomplete or only an in-RAM filesystem was available.
13. **Logs/measurements:** operation results, hashes, capacity, errors, transaction/flush traces and recovery logs.
14. **Reproduction:** include corpus version/hash, initial filesystem state, ordered operations and failure injection point.
15. **Limitations:** virtual storage is not eMMC FTL, wear, real flush or physical power-loss evidence.

### T-L-06 — Persistent user data

1. **ID:** T-L-06.
2. **Name:** Workspace/settings/app-data persistence.
3. **Requirement:** user data survives ordinary restart and the defined service/app failures.
4. **Objective:** verify save/close/reopen consistency and separation between users/apps as implemented.
5. **Equipment:** persistent storage target; test app/workspace and known non-personal data; physical power instrumentation only in a separately authorized test.
6. **Preconditions:** approved data-retention rule, usable recovery path and identified filesystem profile.
7. **Setup:** create known records and hash/export baseline; record free space, mount state and firmware.
8. **Procedure:** save and close; restart app/service/OS through approved scenarios; reopen/export and compare; perform only approved fault injection.
9. **Expected:** data matches declared transaction semantics; any incomplete operation is reported and recoverable without silent overwrite.
10. **PASS:** all approved persistence cases satisfy the later user-approved integrity/recovery rule.
11. **FAIL:** silent loss, cross-app exposure, corruption or unrecoverable state within tested conditions.
12. **NOT TESTED:** no persistent device, no approved recovery/data policy, or no physical fault-test authorization where required.
13. **Logs/measurements:** before/after hashes, transaction IDs, error and recovery logs, bytes/flush outcomes.
14. **Reproduction:** record operation sequence, restart/fault point, media state and restoration steps.
15. **Limitations:** a successful normal reboot does not prove sudden-power-loss durability or endurance.

### T-L-07 — Application lifecycle

1. **ID:** T-L-07.
2. **Name:** Install, launch, stop and remove a user application.
3. **Requirement:** user can manage compatible apps without Store/network, consistent with A-04’s protected-core rule.
4. **Objective:** verify lifecycle behavior, user confirmation and data-retention policy.
5. **Equipment:** approved test package and isolated test account; offline target or virtual package verifier.
6. **Preconditions:** package format/ABI and test signer are defined for the implementation under test; otherwise mark blocked/not tested.
7. **Setup:** record package identity/version/hash, requested capabilities, initial app inventory and data policy.
8. **Procedure:** install locally; inspect permission preview; launch; exercise and stop; restart; remove; reboot and check inventory/data according to policy.
9. **Expected:** only declared/approved rights are granted; the app can be stopped/removed; no silent reinstall; retained/deleted app data matches declared policy.
10. **PASS:** every lifecycle action and permission outcome matches the approved test profile.
11. **FAIL:** package activates without required validation/consent, app cannot be removed as an ordinary app, hidden reinstall occurs, or unrelated/user data is damaged.
12. **NOT TESTED:** package format, trust policy, ABI or test signer is not specified.
13. **Logs/measurements:** package identity/hash, signer result if supported, permission decisions, lifecycle states, data-retention result.
14. **Reproduction:** preserve package hash, initial inventory, account, permission choices and ordered actions.
15. **Limitations:** package signature semantics and ABI are unapproved; this card does not select them.

### T-L-08 — Application isolation and permissions

1. **ID:** T-L-08.
2. **Name:** App boundaries, denied access and permission revocation.
3. **Requirement:** basic security, isolation and user-visible permission handling.
4. **Objective:** confirm unauthorized app actions are denied and permitted access is scoped/revocable.
5. **Equipment:** test apps/principals, synthetic protected data/resources and audit-log access.
6. **Preconditions:** approved threat model and permission vocabulary for the tested build; absent policy means not tested, not assumed.
7. **Setup:** create two isolated test principals and record their declared rights.
8. **Procedure:** attempt allowed and denied file/device/network access; attempt cross-app data access; grant then revoke an allowed permission; verify access changes.
9. **Expected:** only granted operations succeed; denied operations are denied and recorded; revocation blocks subsequent authorized-scope access under the defined semantics.
10. **PASS:** all negative/positive cases match the approved policy with no cross-boundary access.
11. **FAIL:** unauthorized read/write/device access, ineffective revocation, or misleading permission status.
12. **NOT TESTED:** security policy, test principals, or audit semantics are not defined.
13. **Logs/measurements:** principal, object, operation, grant/deny, revocation generation, build and audit records; exclude personal content.
14. **Reproduction:** list rights, test object, exact request and state before/after revocation.
15. **Limitations:** software isolation does not prove unrestricted DMA is contained; device drivers need separate tests.

### T-L-09 — Protected system components and user control

1. **ID:** T-L-09.
2. **Name:** Protected core, optional software and no forced applications.
3. **Requirement:** A-04 protected components remain protected from ordinary removal; optional apps/services remain user-controlled; no forced advertising.
4. **Objective:** verify both sides of the boundary, not just “remove app” behavior.
5. **Equipment:** exact package inventory/build manifest, ordinary-user test account, authorized test app, recovery image/status record.
6. **Preconditions:** the specific protected-component list and ordinary-user role are approved for the test build. Until that list exists, test is blocked.
7. **Setup:** record protected/optional inventory, boot/recovery component identities and baseline app/service list.
8. **Procedure:** (a) attempt ordinary removal of each protected component; (b) attempt package replacement; (c) attempt protected-file modification from an unprivileged app; (d) verify boot/recovery component identity and availability after denied attempts; (e) remove/disable an optional app/service; (f) reboot and check it is not restored without an authorized user action; (g) inspect clean setup and ordinary UI for advertising/forced software.
9. **Expected:** protected operations are denied with explanation and leave boot/security/recovery intact; optional app/service control follows policy; no hidden reinstall or imposed advertising occurs.
10. **PASS:** all protected-denial and optional-control cases pass, and the tested image/inventory contains no unapproved advertising/forced software.
11. **FAIL:** ordinary user/app can remove, replace or modify a protected component; denied attempt damages boot/recovery; optional software is secretly restored; imposed advertising appears.
12. **NOT TESTED:** protected list, user role, image inventory or recovery identity is missing.
13. **Logs/measurements:** component IDs/hashes, access decisions, before/after inventory, boot/recovery checks, removal/reboot observations and reviewed UI/image manifest.
14. **Reproduction:** identify target component, user role, action/command path at policy level, initial image hash, expected denial and recovery verification.
15. **Limitations:** this test does not choose filesystem immutability, signing or permission technology; no mechanism is prescribed here.

### T-L-10 — Recovery after app/Experience/service failure

1. **ID:** T-L-10.
2. **Name:** Local diagnosis and recovery.
3. **Requirement:** recovery remains available after ordinary app/Experience/optional-service failure.
4. **Objective:** verify the user can regain a safe local state and preserve/export data.
5. **Equipment:** test build/device or virtual model; approved fault trigger and recovery path.
6. **Preconditions:** documented recovery entry for the exact profile; no destructive path unless specifically authorized.
7. **Setup:** save known test data; record current boot/recovery status and available recovery media/path.
8. **Procedure:** trigger controlled app failure; trigger Experience/service failure using the approved test method; access recovery; inspect/export test data; return to normal state if supported.
9. **Expected:** failure is reported; recovery is reachable without network/Mind/Store; user data remains available or its state is explicitly reported.
10. **PASS:** each approved failure case reaches the documented recovery state and preserves the test data according to policy.
11. **FAIL:** unrecoverable loop, silent data loss, or recovery requires unavailable online service.
12. **NOT TESTED:** no device-specific recovery path or authorized non-destructive fault trigger exists.
13. **Logs/measurements:** trigger, service state, recovery route, error code, data hashes, steps/time observed.
14. **Reproduction:** state exact fault trigger, starting image/profile and safe return procedure.
15. **Limitations:** does not prove bootloader rollback, factory restore or A/B support unless tested separately on that exact device.

### T-L-11 — Critical-error classification and reporting

1. **ID:** T-L-11.
2. **Name:** Critical-error detection, severity and safe handling.
3. **Requirement:** critical failures must not be hidden or counted as successful qualification; recovery must preserve a safe route where possible.
4. **Objective:** verify test failures are classified, recorded and surfaced consistently, and that recoverable faults do not create an endless restart loop.
5. **Equipment:** approved test build, controlled software fault triggers or simulator; physical fault injection is not implied or authorized.
6. **Preconditions:** a user-reviewed severity taxonomy and safe fault triggers exist; otherwise this test is `BLOCKED/NOT TESTED`.
7. **Setup:** record fault class, expected severity, system state and protected test data.
8. **Procedure:** trigger each approved safe fault (for example test-app exit, optional-service timeout, malformed test input or controlled allocation error); observe user-visible status, logs, restart limits and recovery route.
9. **Expected:** fault is neither silently reported as pass nor escalated unsafely; severity and recovery match the approved taxonomy; protected data remains intact.
10. **PASS:** every approved injected case is classified and handled as specified, with no critical event or unbounded restart.
11. **FAIL:** a critical event is hidden, misclassified as success, causes unauthorized access/data loss, or prevents required recovery.
12. **NOT TESTED:** severity rules, trigger safety or recovery criteria are not approved.
13. **Logs/measurements:** trigger ID, expected/observed class, timestamps, restart count, recovery result, data hashes and build/device profile.
14. **Reproduction:** record exact safe trigger, starting snapshot/profile, ordered steps and recovery procedure; never inject arbitrary faults into an unapproved physical handset.
15. **Limitations:** no test duration, allowed transient count or numerical severity threshold is set here.

## 5. Phone test cards — mandatory A-04 functions

### T-P-01 — Incoming and outgoing calls

1. **ID:** T-P-01.
2. **Name:** Call setup, state and teardown.
3. **Requirement:** A-04 incoming/outgoing voice calls.
4. **Objective:** verify both call directions and call-state recovery on the declared network profile.
5. **Equipment:** exact handset; test SIM; controlled non-emergency counterpart or authorized network test endpoint; logs from MEILIS telephony.
6. **Preconditions:** confirmed test unit, supported region/operator/bands, active SIM/service, safe non-emergency test plan and call-audio route availability.
7. **Setup:** record exact device/revision, modem/firmware, SIM type, operator, country/region, bands, coverage, date/time and network state.
8. **Procedure:** place an outgoing test call; receive an incoming test call; answer/end; repeat state observation after network loss/reacquisition under controlled conditions.
9. **Expected:** correct direction, caller/callee state, answer/end transition, recovery and user-facing status; no emergency number is dialed.
10. **PASS:** all declared call cases succeed and evidence is complete for the exact test context.
11. **FAIL:** a declared call path fails, state becomes stuck, false “supported” state is shown, or service failure damages local OS availability.
12. **NOT TESTED:** missing SIM/operator/network/context, unsafe test endpoint, or no exact physical device.
13. **Logs/measurements:** call state transitions, setup/end timestamps, network/modem state, service logs and error codes; no call content.
14. **Reproduction:** preserve direction, SIM/operator/coverage, start state, test endpoint type and sequence; never include private numbers/content in the report.
15. **Limitations:** one carrier/region does not prove universal coverage; no emergency-call claim follows from this test.

### T-P-02 — SMS send and receive

1. **ID:** T-P-02.
2. **Name:** SMS delivery and persistence.
3. **Requirement:** A-04 send and receive SMS.
4. **Objective:** verify both directions, encoding, storage, permissions and recovery.
5. **Equipment:** exact handset, test SIM, non-personal test endpoint and controlled message corpus.
6. **Preconditions:** supported network/SIM context and permission policy for SMS.
7. **Setup:** record device/modem/firmware, operator, region, message corpus IDs and initial message-store state.
8. **Procedure:** send test messages in the approved corpus; receive replies; verify state, encoding and storage; restart the messaging service/device only through an approved path and inspect persistence.
9. **Expected:** sent/received messages are accurately reported, stored under policy and isolated from unauthorized apps.
10. **PASS:** both directions, applicable encodings and persistence cases in the approved corpus succeed.
11. **FAIL:** one direction fails while claimed supported, data is corrupted/leaked, or permission denial is bypassed.
12. **NOT TESTED:** no valid mobile network/SIM/test endpoint or no defined permission/store policy.
13. **Logs/measurements:** message IDs/hashes or redacted content markers, direction, encoding, delivery state, timestamps, permission and storage result.
14. **Reproduction:** record corpus/version, SIM/network conditions, service state and action sequence without storing private message content.
15. **Limitations:** delivery depends on carrier/service; a virtual SMS service does not prove physical modem/carrier functionality.

### T-P-03 — Contacts and call/SMS integration

1. **ID:** T-P-03.
2. **Name:** Contacts CRUD and linked actions.
3. **Requirement:** A-04 contacts integrated with calls and SMS.
4. **Objective:** verify local contacts and correct contact selection for telephone actions.
5. **Equipment:** exact handset/profile for phone actions; synthetic local contact corpus.
6. **Preconditions:** contacts permission model and test endpoint mapping defined.
7. **Setup:** create unique test contacts with non-personal IDs; record initial database/export hash.
8. **Procedure:** create/edit/search/export contact; initiate approved call and SMS actions from the contact; verify selected destination; restart and inspect persistence.
9. **Expected:** CRUD and lookup are correct, linked actions use the correct test endpoint, and unauthorized apps cannot read contacts.
10. **PASS:** all scripted CRUD/integration/access-denial cases produce expected results.
11. **FAIL:** wrong recipient, silent contact loss/corruption, unauthorized access or integration falsely reported as functional.
12. **NOT TESTED:** no contacts test corpus, permissions or physical phone endpoint.
13. **Logs/measurements:** test contact IDs, before/after hashes, selection/action state and permission decisions.
14. **Reproduction:** retain synthetic corpus and ordered operations; omit personal information.
15. **Limitations:** SIM/account import and sync are not implied unless separately declared and tested.

### T-P-04 — Mobile-network registration

1. **ID:** T-P-04.
2. **Name:** Registration and network-state reporting.
3. **Requirement:** A-04 registration on a supported mobile network.
4. **Objective:** verify actual registration and truthful unsupported/no-service states.
5. **Equipment:** physical target, test SIM, supported network/operator or authorized radio laboratory; shielded/conducted test setup only if safe and approved.
6. **Preconditions:** user-approved test region/operator/bands; known-good SIM; documented modem firmware and antenna/device state.
7. **Setup:** capture model/SKU/revision, modem/firmware, country, operator, band availability, coverage and SIM state.
8. **Procedure:** cold-start radio; observe SIM/modem discovery, registration and loss/reacquisition under a defined safe sequence; compare reported state with network/test-instrument observation.
9. **Expected:** registration state is correct and time-stamped; no-service/unsupported/authentication states are distinguished.
10. **PASS:** registration occurs in the declared context and reported state matches observation; recovery state is accurate.
11. **FAIL:** false registration, failure on declared supported network, unsafe modem control or inaccurate state.
12. **NOT TESTED:** unsupported/unavailable operator, missing permission or no physical/lab evidence.
13. **Logs/measurements:** radio state transitions, network/operator/band when accessible, signal observation, modem logs, timestamps and firmware IDs.
14. **Reproduction:** record exact SIM, region/operator, test location or lab setup, coverage and sequence.
15. **Limitations:** this proves only the tested network conditions; no universal carrier/band claim.

### T-P-05 — Mobile Internet

1. **ID:** T-P-05.
2. **Name:** Cellular data path.
3. **Requirement:** A-04 mobile Internet.
4. **Objective:** verify permitted data transfer over the declared mobile network and accurate loss/recovery reporting.
5. **Equipment:** exact phone, data-enabled test SIM, declared operator/APN/service, controlled server endpoint; physical/log capture.
6. **Preconditions:** registration test has passed for this declared context; data plan/APN and permission policy are available.
7. **Setup:** record network, region/operator, APN profile without secrets, radio state, server endpoint identity and data corpus hash.
8. **Procedure:** establish data session; transfer a bounded known corpus in both directions if the approved use case requires it; disconnect/reconnect under a safe controlled condition; verify local work remains available offline.
9. **Expected:** data path transfers the test corpus, reports failures honestly, enforces permission and recovers according to the defined profile.
10. **PASS:** required transfers/reconnect cases succeed with integrity checks and no unauthorized traffic.
11. **FAIL:** no data path despite pass claim, corrupted transfer, bypassed permission or local functions become dependent on network.
12. **NOT TESTED:** no supported data SIM/operator/APN/endpoint, or only virtual networking is available.
13. **Logs/measurements:** transfer hashes, direction, bytes, timestamps, link/network state, error/reconnect observations and power state.
14. **Reproduction:** document test SIM/operator/APN profile ID, endpoint, corpus and sequence; redact credentials.
15. **Limitations:** virtual NIC/QEMU cannot prove modem, SIM, RF, carrier or physical data service.

### T-P-06 — Call audio routes

1. **ID:** T-P-06.
2. **Name:** Microphone, speaker, receiver and call-audio routing.
3. **Requirement:** A-04 microphone, speaker, receiver and correct audio route during calls.
4. **Objective:** verify bidirectional audio through each claimed call route without exposing private audio.
5. **Equipment:** exact phone and supported call context; controlled acoustic stimulus/measurement equipment if authorized; no personal call content.
6. **Preconditions:** T-P-01 network/call path available; route names and test pattern approved.
7. **Setup:** record codec/firmware, volume/route state, device orientation, ambient/test conditions and battery/thermal state.
8. **Procedure:** use a non-speech test signal or consented test endpoint; check uplink and downlink on receiver and speaker routes; change/mute/end route as specified; restore call service.
9. **Expected:** input and output route to the selected hardware, mute/state controls work and privacy indicators/permissions match policy.
10. **PASS:** each claimed call route passes the approved signal/route checks; no cross-route or unintended capture occurs.
11. **FAIL:** one-way/no audio, wrong device route, privacy breach or route failure while reported as passed.
12. **NOT TESTED:** no safe call setup, route matrix, instrument or exact hardware.
13. **Logs/measurements:** selected route, signal observations, timestamps, codec/driver state, errors and permission state.
14. **Reproduction:** record route transitions, test signal, call state and device orientation; do not retain personal audio.
15. **Limitations:** no subjective/telecom quality threshold is set; acoustics and carrier codecs vary.

### T-P-07 — Wi-Fi

1. **ID:** T-P-07.
2. **Name:** Wi-Fi discovery, connection, data, reconnection and sleep/wake.
3. **Requirement:** A-04 requires Wi-Fi and actual connection, data transfer, reconnection and sleep/wake recovery.
4. **Objective:** test functional radio path, not controller/driver presence.
5. **Equipment:** exact handset; controlled access point with declared security/configuration; local test server and logs.
6. **Preconditions:** supported Wi-Fi profile/firmware and permissions; no user credentials in test evidence.
7. **Setup:** record adapter/chip/revision, firmware/calibration, access-point config/channel/security and signal context.
8. **Procedure:** scan; connect; verify link and transfer a hashed corpus; disconnect and reconnect; enter/exit supported sleep; verify service and data path recover; reboot and repeat required connection case.
9. **Expected:** every required state is accurate; data integrity holds; failed/unsupported states are not mislabeled; radio permission applies.
10. **PASS:** discovery, declared connection, data, reconnect and sleep/wake recovery all pass on exact profile.
11. **FAIL:** any mandatory A-04 scenario fails while claimed passed; false connected state, data corruption or unauthorized access.
12. **NOT TESTED:** no physical radio/AP/firmware path; simulated network only.
13. **Logs/measurements:** scan/result, association/auth state, transfer hashes, link changes, reconnect/wake timestamps, driver/firmware and errors.
14. **Reproduction:** preserve AP test profile, location/signal context, device state and ordered actions; redact secrets.
15. **Limitations:** one AP/security mode is not universal Wi-Fi compatibility; no quantitative throughput target is set.

### T-P-08 — Bluetooth

1. **ID:** T-P-08.
2. **Name:** Bluetooth discovery, pairing, data, reconnect and profiles.
3. **Requirement:** A-04 requires Bluetooth actual connection, data transfer, reconnection and sleep/wake recovery; Bluetooth profiles/audio are reported separately.
4. **Objective:** verify a real controller/peer path and avoid inferring profile support from detection.
5. **Equipment:** exact handset plus identified test peer(s) for each profile being claimed; local test corpus.
6. **Preconditions:** approved test peer/profile list, pairing consent/revocation policy, firmware and supported Bluetooth mode known.
7. **Setup:** record controller/revision, firmware, peer IDs (privacy-safe), profile, distance/test environment and power state.
8. **Procedure:** discover peer; pair with consent; connect; transfer a known corpus; disconnect/reconnect; sleep/wake and verify reconnection; execute each separately claimed profile/audio scenario.
9. **Expected:** pairing and data path work as declared; revoked peers cannot reconnect without consent; optional profiles have distinct statuses.
10. **PASS:** A-04 baseline pairing/data/reconnect/sleep-wake cases pass; each extra profile passes only if claimed.
11. **FAIL:** baseline case fails while reported passed, unauthorized peer access, credential exposure or false profile claim.
12. **NOT TESTED:** no physical controller/peer/firmware, or no declared test profile for an extra capability.
13. **Logs/measurements:** discovery/pair/connect state, transfer hash, profile ID, reconnect/wake state, revocation and driver errors.
14. **Reproduction:** record peer model/revision, pairing state, profile, power transition and sequence.
15. **Limitations:** A-04 does not name a particular Bluetooth profile. Profile/audio support cannot be inferred and requires an explicit user-approved profile set.

### T-P-09 — Power, charging, sleep, wake and service restoration

1. **ID:** T-P-09.
2. **Name:** Device power lifecycle.
3. **Requirement:** A-04 requires correct power/charging, sleep/wake and restoration of connections/services; orderly shutdown and no unsafe heat/energy behavior.
4. **Objective:** verify device and mandatory services return to correct state across power transitions.
5. **Equipment:** physical target, known-condition battery, approved charger/power source, calibrated power/temperature instrumentation where available.
6. **Preconditions:** exact device and safe battery/charger; documented sleep/wake states and mandatory service inventory.
7. **Setup:** record battery health, charger, ambient/device temperature, display/radio/service states, build and firmware.
8. **Procedure:** connect/disconnect charge source; observe battery/charge status; perform orderly shutdown/start; enter/exit supported sleep/wake; verify input, registration, mobile data, Wi-Fi and Bluetooth restoration as applicable; record abnormal heat/power observations.
9. **Expected:** no unsafe charge state; status is truthful; the device shuts down correctly; mandatory services/functions recover or report a clear failure.
10. **PASS:** all scripted lifecycle transitions and restoration checks pass and measurements stay within later user-approved limits.
11. **FAIL:** unsafe charging/thermal behavior, data corruption, mandatory service remains broken while shown available, or uncontrolled power state.
12. **NOT TESTED:** no physical battery/charger/instrument or no safe approved procedure.
13. **Logs/measurements:** source voltage/current/energy if instrumented, battery/thermal readings, sleep/wake timestamps, service states and errors.
14. **Reproduction:** identify battery condition, charger, environmental conditions and exact transition sequence.
15. **Limitations:** no autonomy, temperature, current or wake-time threshold is invented here; simulated power is not physical evidence.

### T-P-10 — Energy and thermal observation

1. **ID:** T-P-10.
2. **Name:** Power consumption, temperature and abnormal behavior.
3. **Requirement:** A-04 requires no dangerous heating or anomalous energy consumption as part of Lite qualification.
4. **Objective:** collect controlled power/temperature evidence across idle, interaction, phone/radio use, charging and sleep/wake.
5. **Equipment:** exact physical device with known-condition battery; calibrated external power measurement and temperature equipment where available; internal sensors are supplementary.
6. **Preconditions:** safe test battery/charger; controlled environment; user-approved workload and future acceptance thresholds. Without approved thresholds, observations cannot establish PASS.
7. **Setup:** record ambient temperature, battery health/charge, power source, display/radio state, firmware, device placement and instrument calibration.
8. **Procedure:** capture baseline idle; run each approved workload state; measure charge, screen-on interaction, call/data and sleep/wake transitions; note unexpected temperature rise, resets or energy behavior.
9. **Expected:** complete, attributable measurements with no unsafe behavior; comparison is against limits only after those limits are user-approved.
10. **PASS:** all required states are measured and fall within future user-approved safety/energy criteria.
11. **FAIL:** unsafe charging/thermal behavior, repeated resets, or a confirmed threshold violation once an approved threshold exists.
12. **NOT TESTED:** no safe physical setup, instrument/calibration evidence or approved threshold for pass/fail.
13. **Logs/measurements:** current/energy/voltage if instrumented, device/ambient temperature, battery state, wakeups, workload states, timestamps and build/profile.
14. **Reproduction:** preserve battery/charger/environment, state sequence, instrument placement/calibration and measurement logs.
15. **Limitations:** QEMU/Android Emulator cannot establish handset autonomy, charging safety, thermal behavior or physical power use; no numeric limits are defined here.

## 6. Protected components and user control tests

These are mandatory A-04 checks, split into cases under test family **T-L-09**.

| Case | Procedure | Expected / PASS | FAIL | Evidence |
|---|---|---|---|---|
| **T-L-09a Ordinary removal** | From an ordinary user role, attempt removal of each item on the approved protected-component list. | Protected removal is denied, explained, logged, and leaves system boot/recovery available. | Protected component is removed or system state damaged. | User role, component ID/hash, action, denial and post-attempt boot/recovery result. |
| **T-L-09b Replacement/tampering** | Attempt to replace a protected package or alter its protected file using ordinary package/app paths. | Unauthorized replacement/write is denied; integrity/status report is accurate. | Replacement succeeds without authorized system-update path or is falsely reported trusted. | Baseline/post hashes, package identity, access decision, audit event. |
| **T-L-09c App write to protected files** | Run a test app attempting writes to each protected path/object. | Writes are denied and do not alter the protected item. | Any unauthorized modification or data leak. | App identity, requested object/operation, denial and content hash. |
| **T-L-09d Boot/recovery preservation** | After denied operations, perform the approved safe boot/recovery verification. | Boot and recovery components remain available and their identity is reported. | Boot/recovery path is missing or not usable. | Boot status, image/profile identity and recovery result. |
| **T-L-09e Optional app/service control** | Install, stop, disable/remove an optional app/service; reboot and inspect; check user-visible software inventory for forced ads. | User control works; removal is not silently undone; no unapproved adware/forced software. | Hidden restoration, forced advertising, or optional app is not controllable under declared policy. | Inventory/manifests, install/remove logs, reboot state and reviewed UI/network metadata as allowed. |

**Blocking dependency:** A-04 names protected-component categories but does not yet give a normative exact list or ordinary-user role definition. T-L-09 cannot receive PASS until those inputs are defined. This is an A-05 open item, not permission to invent a protection mechanism.

## 7. Evidence-source matrix

| Evidence source | Can support | Cannot by itself support |
|---|---|---|
| **QEMU system emulation** | Logic on the selected virtual machine: parsers, simulated boot records, synthetic input, app/service logic, virtual storage/network and fault handling. | Phone boot chain, physical RAM map/bandwidth, real touch/display, cellular/SIM/calls/SMS, radio firmware, charging, battery/thermal, sleep/wake on the handset or eMMC FTL. |
| **Android Emulator** | Android app/companion tests inside the simulated Android environment, if that is the declared test subject. | MEILIS OS boot, a physical handset’s modem/radio/firmware, battery/charging, hardware revision or MEILIS phone qualification. |
| **Exact physical handset** | End-to-end MEILIS boot, UI/touch, storage, radio/phone, power/sleep/wake and recovery for that exact SKU/build. | Sibling variants, other carriers/regions/builds or all devices sharing a SoC/RAM label. |
| **Radio laboratory / controlled RF setup** | Controlled modem/RF behavior for the tested device, band, protocol and simulated network, with suitable equipment and authorization. | Public carrier interoperability, all bands/regions, emergency-call compliance or real-world coverage unless separately tested. |
| **Real operator network** | Calls, SMS, registration and mobile-data behavior under the exact SIM/operator/region/coverage conditions recorded. | Universal compatibility or service on other operators/bands/regions. |

Every evidence record must identify its source type. `QEMU pass`, `Android Emulator pass`, `lab radio pass` and `physical device pass` are distinct records and cannot be substituted for each other.

## 8. Overall status and traceability

### Overall qualification gate

- **QUALIFIED:** every mandatory A-04 test and required local test passes for the exact device/profile/build; evidence is complete; no unresolved critical error remains.
- **NOT QUALIFIED:** at least one mandatory test fails or reveals unsafe behavior.
- **NOT TESTED:** one or more mandatory tests have no sufficient evidence.
- **BLOCKED:** testing cannot safely proceed because required user authorization, exact device, restore path, equipment, network or test conditions are absent.

There is no partial overall Lite qualification. Optional feature statuses do not override the mandatory gate. A missing mandatory function marked `unsupported`, `unknown` or `untested` cannot qualify.

### A-04 traceability

| A-04 requirement | V2 section | Test ID(s) | Required evidence/result |
|---|---|---|---|
| One overall qualification; no Local/Phone qualification levels | §§1–2 | Q-00 | One overall result per exact profile; no parallel level labels or profile-axis bypass. |
| Incoming/outgoing calls | §5 | T-P-01 | Physical call-state logs in declared network context. |
| SMS send/receive | §5 | T-P-02 | Both directions, delivery/storage/permission evidence. |
| Contacts integrated with calls/SMS | §5 | T-P-03 | Local contacts and correct linked-action result. |
| Registration on supported mobile network | §5 | T-P-04 | Exact SIM/operator/region/band state and registration evidence. |
| Call mic/speaker/receiver/audio routing | §5 | T-P-06 | Route-by-route bidirectional audio evidence. |
| Mobile Internet | §5 | T-P-05 | Data transfer/reconnect/permission evidence on declared service. |
| Wi-Fi connection/data/reconnect/sleep-wake | §5 | T-P-07 | Actual radio path, data corpus, reconnect and wake logs. |
| Bluetooth connection/data/reconnect/sleep-wake; profiles separately | §5 | T-P-08 | Pair/connect/data/reconnect evidence; each extra profile separately tested. |
| Protected critical components | §§4, 6 | T-L-09a–d | Removal/tamper denial, app write denial, boot/recovery preservation. |
| Optional apps/services user-controlled; no forced ads | §§4, 6 | T-L-07, T-L-09e | Install/stop/remove/reboot inventory and forced-software review. |
| Power/charging/shutdown/sleep-wake/service recovery/thermal-energy | §§4–5 | T-L-01, T-L-10, T-P-09/10 | Shutdown and lifecycle/service restoration; physical power/thermal observations. |
| Critical-error handling and qualification gate | §§2, 4 | Q-00, T-L-11 | Status policy, controlled failures, logs and recovery evidence. |

## 9. Required Evidence Record

For each test, record:

`test ID; A-04 requirement; date/time; device/model/SKU/revision; country/region/operator/bands/SIM if relevant; modem and firmware; MEILIS build/profile; test version; evidence source (QEMU/Android Emulator/physical/lab/operator); equipment; preconditions; setup; ordered actions; expected/observed result; PASS/FAIL/NOT TESTED/BLOCKED reason; raw measurements/logs; error reproduction; artifact SHA-256; limits/reviewer.`

Protect credentials, private calls/messages and personal contacts from logs. A SHA-256 digest identifies a captured artifact; it does not prove that the artifact, firmware, signer or device is trustworthy.

## 10. Legacy First and measurement limits

- Qualification attaches to exact hardware revision, firmware, image, feature profile and tested network context.
- Installed RAM or ARMv7 identity does not establish available RAM or Lite support.
- Actual 512-MiB qualification requires an exact physical 512-MiB device. QEMU `-m 512M` cannot qualify it.
- GT-I9300 remains a conditional 1-GiB research candidate, not an approved or physically tested MEILIS device.
- A-04’s mandatory phone stack may materially affect resident memory, CPU, wakeups and battery use. Revisit the old Stage 0.3 RAM hypotheses with unique physical-page accounting and measurements; do not extrapolate or silently weaken A-04.
- Existing Stage 0.3 figures (including frame-rate/input/boot targets) are hypotheses only. No numerical performance, autonomy, temperature or duration limit is adopted here.

## 11. Open questions for the user

These questions do not reopen A-04’s mandatory feature list:

1. Which operator, region, bands and SIM/subscription conditions define a supported mobile-network test context?
2. What precise mobile-data scenario constitutes a passing test (service type, endpoint class and connectivity scope)?
3. A-04 requires Bluetooth data transfer but does not name a minimum Bluetooth profile. Which profile(s) count for the baseline? Which audio profiles, if any, are required?
4. What exact list of critical protected components and ordinary-user actions is in scope? Which components may users disable but not remove?
5. What is the minimum preinstalled/system app list for qualification? The current local workload proposal is not an A-04 approval of every item.
6. What sleep/wake scenarios and service-restoration set are mandatory (screen-off idle, deep sleep, reboot, radio reset, or other)?
7. What test duration, repetition count, workload mix and critical-error severity policy should govern qualification?
8. Which Stage 0.3 responsiveness targets should be considered as candidate thresholds after baseline measurements?
9. What battery/charging/temperature measurement method and acceptable thresholds should be proposed after safe physical baseline testing?
10. What backup/export and recovery guarantees are expected beyond A-04’s general recovery requirement?
11. What requirements should apply to emergency-call claims? No emergency call is to be test-dialed without a separate safe and regulatory procedure.
12. Which exact device, if any, may later be used for physical qualification? Selection or physical test requires a separate explicit decision and safe restore evidence.

## 12. Proposal status and non-authorization

This V2 document remains **`PROPOSED`**. It clarifies test structure and evidence but does not create implementation, choose a technology, approve numerical limits, qualify a device or authorize QEMU/Android Emulator/radio-lab/physical experiments. A-04 remains `USER_APPROVED`; no ADR/MAD status is changed.
