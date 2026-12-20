# MEILIS Lite Qualification Specification — V4 proposal

**Stage:** A-05.6 — V3 blocker-remediation editorial revision  
**Date:** 2026-12-02  
**Status:** `PROPOSED`. V4 is a document-only consistency revision of V3. It preserves A-03/A-04 and D-01…D-12, does not claim to close technical/campaign blockers, and authorizes no test, build, RF activity, or physical-device action.

## 1. Scope and governing decisions

This V4 revision is based on the V3 proposal and its cited sources:

- [`MEILIS_USER_DECISIONS.md`](MEILIS_USER_DECISIONS.md), A-03 and A-04;
- [`MEILIS_LITE_QUALIFICATION_SPECIFICATION_PROPOSAL.md`](MEILIS_LITE_QUALIFICATION_SPECIFICATION_PROPOSAL.md), unchanged source proposal;
- [`MEILIS_LITE_QUALIFICATION_AUDIT.md`](MEILIS_LITE_QUALIFICATION_AUDIT.md), unchanged independent audit;
- [`MEILIS_LITE_PRODUCT_WORKLOAD.md`](MEILIS_LITE_PRODUCT_WORKLOAD.md) and legacy-device research;
- [`MEILIS_USER_DECISIONS.md`](MEILIS_USER_DECISIONS.md), append-only decisions D-01…D-12;
- [`MEILIS_LITE_QUALIFICATION_V2_INDEPENDENT_AUDIT.md`](MEILIS_LITE_QUALIFICATION_V2_INDEPENDENT_AUDIT.md) and its separate [V2 count reconciliation note](MEILIS_LITE_QUALIFICATION_A05_3_COUNT_RECONCILIATION.md).

**A-04 remains authoritative:** there is one overall MEILIS Lite qualification. The names “Lite Local” and “Lite Phone” remain historical proposal labels only. Passing requires the local OS workload and every mandatory phone, connectivity and power requirement in A-04 on the exact device/profile/build.

**Local-workload provenance:** A-04 makes local-system requirements part of the one Lite gate, but does not enumerate every local operation or its acceptance script. T-L-01…T-L-11 use the Stage 0.3 workload and later test-design proposals to operationalize that local portion; those detailed operations remain `PROPOSED` unless separately user-approved. They must not be presented as additional `USER_APPROVED` product requirements.

**A-03 remains authoritative:** `systemTier`, `installPreset` and `personaTemplate` are independent axes in one ecosystem. Neither an install preset nor a persona can remove a mandatory A-04 capability, silently grant/revoke permissions, or change qualification status.

Optional features (camera, GNSS, NFC, biometrics, other sensors, browser, media playback, cloud sync, payments and similar extensions) receive separate feature results. They are not universal A-04 prerequisites.

**A-05.4 authority:** D-01…D-12 are recorded in the user decision log. D-02 is `USER_DECISION — DEFERRED`, not an approved network context. V4 preserves the exact recorded scope; recommendations or unresolved operational details remain `PROPOSED`.

**Revision rule:** the V2-derived body and V3 decision overlays are preserved. V4 applies only the editorial/status/schema corrections listed in §17; it does not close or override any V3 technical, user-decision, or campaign blocker. V2 and V3 remain unchanged.

## 2. Result and evidence rules

### 2.1 Per-test outcome, blockers, and capability states

Each executed test receives one outcome:

- **PASS:** every card-specific mandatory expected result completed on the identified device/profile/build and required evidence is complete.
- **FAIL:** any card-specific mandatory expected result failed, a critical invariant was violated, or a confirmed mandatory A-04 function is unavailable on the exact profile.
- **NOT TESTED:** the test was not run, is incomplete, lacks sufficient evidence, or its result cannot be determined.

Record readiness/blocker information separately from the outcome:

- **BLOCKED** is a campaign/test prerequisite state or blocker reason, not a successful outcome. When a blocker prevents execution, record outcome `NOT TESTED` plus the specific `BLOCKED` reason.
- **UNSUPPORTED** is a per-feature capability status, not a test outcome. A confirmed unsupported mandatory A-04 function fails qualification for that exact profile; an unknown or unverified capability remains `NOT TESTED` with its blocker. Unsupported optional features do not fail the mandatory gate.
- A-04 mandatory functions that are unknown, unsupported, or untested never count as PASS.

### 2.2 Overall qualification result

Apply in this order:

1. **NOT QUALIFIED — FAIL:** any mandatory test has a reproducible fail or critical event.
2. **BLOCKED:** the qualification campaign cannot safely proceed because a required authorization, device/recovery condition, test equipment or network context is unavailable. No qualification is issued.
3. **NOT TESTED:** no known failure blocks the profile, but at least one mandatory test is absent, incomplete or unsupported by evidence.
4. **QUALIFIED:** every mandatory test passes for the exact device/profile/build, evidence is complete, and no unresolved critical error remains.

There is no partial overall Lite qualification. Optional feature capability status uses the canonical values `SUPPORTED`, `PARTIAL`, `BROKEN`, `UNSUPPORTED`, or `UNKNOWN`; report these separately from per-test outcomes and without changing the mandatory qualification gate.

### Qualification-policy consistency test

**Q-00 — Single Lite result and A-03 axis independence**

- **Requirement:** A-04 defines one overall Lite qualification; A-03 keeps profile axes independent.
- **Objective:** verify the qualification record does not expose “Lite Local” and “Lite Phone” as separate official pass levels, and that install/persona choices do not create or remove the mandatory requirement set.
- **Equipment/preconditions:** specification/profile/status-output review; test matrix and compatible profile combinations must be identified.
- **Procedure:** inspect declared compatible combinations of all three A-03 axes. Verify presets/templates do not remove A-04 requirements or change authority. Change `systemTier` after installation in the profile model; create a new configuration revision, bind evidence to exact device/build/tier, show any capability/qualification mismatch, and confirm qualification is not inherited automatically. No reinstallation is implied. If the compatibility matrix is absent, mark Q-00 `NOT TESTED` with a blocker.
- **Expected/PASS:** one Lite result is issued only when all mandatory cases pass; no profile template or preset bypasses, weakens or duplicates the gate.
- **FAIL:** local-only status is issued as overall Lite qualification, or a preset/template silently removes a mandatory requirement / changes security authority.
- **NOT TESTED:** no profile/status representation or no defined compatible test combinations exist.
- **Evidence/reproduction/limits:** preserve the profile matrix, result screen/report, source version and steps. This is a policy-consistency check, not proof that any hardware function works.

### 2.3 Severity and repeat policy (D-06; V4 operational proposal)

D-06 is `USER_APPROVED` for four severity labels, per-test impact, predeclared repeat rules, preservation of first and subsequent results, and the critical invariants below. This table remains a proposal for applying D-06; it sets no numeric thresholds.

| Severity | V4 proposed interpretation | Test/qualification effect |
|---|---|---|
| **critical** | Breach of an A-04, security, or safety invariant; confirmed data loss/corruption within the tested operation; unauthorized access; false mandatory-support claim; or loss of required recovery. | Immediate `FAIL` for the affected mandatory test and `NOT QUALIFIED`; no repeat can erase the event. |
| **major** | A mandatory expected result fails, or a failure prevents an A-04 function from being used/recovered as required, without a separate critical invariant being established. | `FAIL` for the affected mandatory test; the overall mandatory gate cannot pass. |
| **minor** | A documented defect that does not violate a mandatory expected result or security/safety invariant. | Record it; it does not silently change a mandatory test outcome. If impact is uncertain, use `NOT TESTED` pending adjudication. |
| **informational** | Observation with no identified acceptance impact. | Record for traceability; it creates no PASS credit. |

**Repeat rule:** the repeat/retest rule and applicable recovery condition must be declared before a campaign. Preserve the initial observation, all reruns, build/profile identity, and remediation as distinct records. A rerun does not overwrite or erase a prior failure. V4 sets no repeat count, duration, error-rate, or transient-failure threshold. The exact adjudication of a recoverable transient across multiple runs remains a blocker for an unconditional campaign-level PASS until a campaign-specific rule is approved and recorded.

Physical fault injection is not implied or authorized. Only a separately approved safe software/simulator trigger may be used.

## 3. Shared test-card fields and evidence record

Inherited cards retain the V2 field structure. T-I-01 was added in V3 and specifies its own evidence/outcome fields in §13.4. V4 adds no test card. Common rules:

- **Equipment:** use only the described test equipment after separate authorization. No test numbers an emergency service.
- **Preconditions:** identify a test-only device/profile, approved image and safe restore route before physical actions. If not available, mark `NOT TESTED` (record any `BLOCKED` reason separately).
- **Setup:** record device state, exact build, firmware, network/SIM/peer conditions, user/profile, battery/storage condition, and test-data identity.
- **Logs/measurements:** timestamp steps; capture expected/actual state, error code, logs, relevant counters and hashes. Do not record credentials, private messages or personal call content.
- **PASS/FAIL/NOT TESTED:** use Section 2; no undocumented tolerance or numerical threshold may be invented by the tester.
- **Reproduction:** record exact starting state and numbered actions; reset only by a documented, non-destructive method. Preserve logs and test artifacts.
- **Limitations:** results apply to the exact device, revision, firmware, build and environment recorded; sibling models do not inherit them.

Required **Evidence Record** fields:

`test ID; A-04 requirement; date/time; exact device/model/SKU/revision; network context only if actually selected; SoC/RAM and usable-memory evidence; bootloader/firmware state; MEILIS build/profile and configuration revision; test/fixture version; environment/equipment; preconditions; steps; expected and observed result; outcome (PASS/FAIL/NOT TESTED); separate BLOCKED reason; feature status; severity; run/retest identity; measurements; logs; failure reproduction; artifact SHA-256; limits/reviewer.`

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
6. **Preconditions:** apply D-11: synthetic committed test data, implementation-defined commit point, normal restart cases, export/backup path, and exact recovery profile. Missing commit semantics or recovery path means `NOT TESTED` (record any `BLOCKED` reason separately).
7. **Setup:** create known records and hash/export baseline; record free space, mount state and firmware.
8. **Procedure:** save and close; restart app/service/OS only through the defined normal-restart scenarios; reopen/export and compare. No fault injection or power-cut is part of this D-11 baseline; any later destructive scope requires separate authorization and protocol.
9. **Expected:** data matches declared transaction semantics; any incomplete operation is reported and recoverable without silent overwrite.
10. **PASS:** scripted normal app/service/OS restart cases preserve the defined committed test records, and local export/backup contents match expected synthetic-data hashes. This does not pass power-loss durability.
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
6. **Preconditions:** package format/ABI/test signer and implementation-specific trust policy are defined for the build; D-08 does not select them. Until then T-L-07 remains `NOT TESTED` with a `BLOCKED` reason.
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
6. **Preconditions:** approved threat model, permission vocabulary, and a completed fixture identity/object/operation/expected-decision matrix exist for the tested build. D-08 approves fixture governance, not a security architecture or rights policy. Missing policy/matrix means `NOT TESTED` (record any `BLOCKED` reason separately).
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
6. **Preconditions:** apply D-01/D-05. The exact build has a versioned protected/optional manifest and declared ordinary-user role; the image/inventory is independently sampled and privacy-safely reviewed. Missing build artifacts means `NOT TESTED` (record any `BLOCKED` reason separately); no protection mechanism is prescribed.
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
6. **Preconditions:** exact-profile recovery entry, D-11 restart/export policy, and approved safe non-destructive software triggers are documented. Missing recovery path or triggers means `NOT TESTED` (record any `BLOCKED` reason separately).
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
6. **Preconditions:** apply D-06 and §2.3; define safe software/simulator triggers and per-test impact before execution. Missing triggers or campaign-specific repeat adjudication means `NOT TESTED` (record any `BLOCKED` reason separately).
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
6. **Preconditions:** D-02 is deferred; no region/operator/bands/SIM context is approved. T-P-01 is `NOT TESTED` (record any `BLOCKED` reason separately) until a safe campaign context is separately defined; no emergency call is permitted.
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
6. **Preconditions:** D-02 network context is deferred; a specific safe SIM/network/test endpoint and test-fixture/permission policy must exist. Otherwise `NOT TESTED` (record any `BLOCKED` reason separately).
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
6. **Preconditions:** synthetic contacts/fixture manifest, separately defined permission policy, and safe endpoint mapping exist. D-02 is deferred, so network-linked cases are `NOT TESTED` (record any `BLOCKED` reason separately) until a context is chosen.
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
6. **Preconditions:** D-02 is explicitly deferred; no test region/operator/bands/SIM/APN is approved. T-P-04 remains `NOT TESTED` (record any `BLOCKED` reason separately) until a safe exact campaign context is selected. V3 makes no network-support claim.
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
8. **Procedure:** apply D-04: after D-02 context and endpoint are established, transfer a known synthetic payload in both upload and download directions and verify integrity in each direction; use only an approved safe reconnect procedure; verify local work remains available offline.
9. **Expected:** data path transfers the test corpus, reports failures honestly, enforces permission and recovers according to the defined profile.
10. **PASS:** both upload and download of the declared synthetic payload pass integrity checks, required reconnect cases succeed, permissions are respected, and no unauthorized traffic occurs. Missing D-02 context/endpoint means `NOT TESTED` (record any `BLOCKED` reason separately), never PASS.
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
6. **Preconditions:** apply D-03. An independent reviewer first verifies that the baseline data-transfer contract is genuinely profile-neutral and reproducible. No Bluetooth/audio profile is approved. If neutrality cannot be established, T-P-08 remains `NOT TESTED` (record any `BLOCKED` reason separately); extra profile claims require separate evidence.
7. **Setup:** record controller/revision, firmware, peer IDs (privacy-safe), profile, distance/test environment and power state.
8. **Procedure:** only after the profile-neutral baseline contract and compatible test peer are specified, discover/pair with consent; connect; transfer the versioned synthetic corpus; disconnect/reconnect; test declared exact-profile sleep/wake. Additional profiles/audio remain separate claims.
9. **Expected:** pairing and data path work as declared; revoked peers cannot reconnect without consent; optional profiles have distinct statuses.
10. **PASS:** A-04 baseline pairing/data/reconnect/sleep-wake cases pass; each extra profile passes only if claimed.
11. **FAIL:** baseline case fails while reported passed, unauthorized peer access, credential exposure or false profile claim.
12. **NOT TESTED:** no physical controller/peer/firmware, or no declared test profile for an extra capability.
13. **Logs/measurements:** discovery/pair/connect state, transfer hash, profile ID, reconnect/wake state, revocation and driver errors.
14. **Reproduction:** record peer model/revision, pairing state, profile, power transition and sequence.
15. **Limitations:** A-04 names no Bluetooth profile. D-03 approves a profile-neutral baseline in principle; independent feasibility review is still required. No profile/audio support is inferred.

### T-P-09 — Power, charging, sleep, wake and service restoration

1. **ID:** T-P-09.
2. **Name:** Device power lifecycle.
3. **Requirement:** A-04 requires correct power/charging, sleep/wake and restoration of connections/services; orderly shutdown and no unsafe heat/energy behavior.
4. **Objective:** verify device and mandatory services return to correct state across power transitions.
5. **Equipment:** physical target, known-condition battery, approved charger/power source, calibrated power/temperature instrumentation where available.
6. **Preconditions:** apply D-07/D-09. Exact profile declares implemented power states and A-04 service-restoration set; battery/charger judged safe; procedure and stop conditions reviewed. Physical measurement needs separate authorization. Otherwise `NOT TESTED` (record any `BLOCKED` reason separately).
7. **Setup:** record battery health, charger, ambient/device temperature, display/radio/service states, build and firmware.
8. **Procedure:** follow only the reviewed, separately authorized safety checklist. Exercise exact-profile declared power states; after each wake verify applicable A-04 functions. Record observations without applying unapproved numeric limits; stop on suspected unsafe behavior.
9. **Expected:** no unsafe charge state; status is truthful; the device shuts down correctly; mandatory services/functions recover or report a clear failure.
10. **PASS:** declared lifecycle transitions and restoration checks pass, and measurements meet thresholds approved after safe baseline. Until procedure/thresholds exist, no energy/thermal PASS.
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
6. **Preconditions:** apply D-07. Text-only protocol preparation is allowed. Physical measurements require exact device, safe battery/charger, reviewed procedure, equipment, stop/recovery conditions, and separate explicit authorization. Numeric thresholds are deferred until safe baseline and separate review; without approved limits this card is `NOT TESTED` (record any `BLOCKED` reason separately) for acceptance.
7. **Setup:** record ambient temperature, battery health/charge, power source, display/radio state, firmware, device placement and instrument calibration.
8. **Procedure:** capture baseline idle; run each approved workload state; measure charge, screen-on interaction, call/data and sleep/wake transitions; note unexpected temperature rise, resets or energy behavior.
9. **Expected:** complete, attributable measurements with no unsafe behavior; comparison is against limits only after those limits are user-approved.
10. **PASS:** only after an approved safe protocol and later-reviewed numeric criteria exist, all required states are measured and satisfy those criteria. Until then observations cannot count as PASS.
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

**Blocking dependency (V3/D-01):** A-04 categories are normative; exact inventory is per tested build in its versioned manifest, with ordinary-user role and protected/optional classification. The manifest and D-05 sample verification must exist for that campaign. This does not select a protection mechanism.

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

### A-04 traceability (T-I-01 adds integration coverage; no A-04 requirement is added)

V3 contains 22 functional cards plus Q-00 = 23 assessed checks. V4 preserves that set; the separate V2 count reconciliation remains specific to the historical A-05.3 audit.

| Requirement / trace | V4 section | Test ID(s) | Required evidence/result |
|---|---|---|---|
| One overall qualification; no Local/Phone qualification levels | §§1–2 | Q-00 | One overall result per exact profile; no parallel level labels or profile-axis bypass. |
| Local-system workload supporting the A-04 local-system gate (detailed in Stage 0.3, not itemized by A-04 itself) | §4 | T-L-01…T-L-11 | Local boot/session, Experience/input, settings/files/data, app/security boundary, protected components, recovery and critical-error evidence. |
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
| Staged coexistence of local workload and mandatory A-04 functions (D-10; integration only, no added product requirement) | §13.4 | T-I-01 plus the applicable A-04 cards | Predeclared staged/pairwise scenarios, exact profile/build, service health, data integrity and source-specific evidence. |

### A-03 profile-axis traceability

| A-03 rule | V4 location / test | Verification |
|---|---|---|
| `systemTier` may change after installation | Q-00, §13.5 | Change creates a configuration revision; evidence remains bound to exact device/build/tier; affected criteria are reassessed; no automatic qualification inheritance or implied reinstall. |
| `installPreset` and `personaTemplate` remain independent/editable and cannot remove A-04 requirements or change authority | Q-00 | Check every combination declared compatible by the profile model; no preset/template weakens the single Lite gate or alters permissions. |
| Compatibility is not universal; profile axes do not create device capabilities | Q-00, §13.5 | Compare selected tier and exact capabilities/evidence; missing matrix is `NOT TESTED`, not assumed compatible. |

## 9. Required Evidence Record

For each test, record:

Use the canonical Evidence Record schema in §3 for every test run. Record source type and exact configuration revision; keep outcome and blocker fields separate; preserve feature status, severity, run/retest identity, raw evidence, artifact hashes, limits, and reviewer. Redact credentials and personal data.

Protect credentials, private calls/messages and personal contacts from logs. A SHA-256 digest identifies a captured artifact; it does not prove that the artifact, firmware, signer or device is trustworthy.

## 10. Legacy First and measurement limits

- Qualification attaches to exact hardware revision, firmware, image, feature profile and tested network context.
- Installed RAM or ARMv7 identity does not establish available RAM or Lite support.
- Actual 512-MiB qualification requires an exact physical 512-MiB device. QEMU `-m 512M` cannot qualify it.
- GT-I9300 remains a conditional 1-GiB research candidate, not an approved or physically tested MEILIS device.
- A-04’s mandatory phone stack may materially affect resident memory, CPU, wakeups and battery use. Revisit the old Stage 0.3 RAM hypotheses with unique physical-page accounting and measurements; do not extrapolate or silently weaken A-04.
- Existing Stage 0.3 figures (including frame-rate/input/boot targets) are hypotheses only. No numerical performance, autonomy, temperature or duration limit is adopted here.

## 11. Deferred items and remaining engineering inputs

A-03/A-04 and D-01…D-12 must not be re-asked. D-02 is explicitly `DEFERRED`; it is not an approved context. The following inputs remain open before dependent tests can pass:

1. A safe exact cellular network/SIM/APN/operator context, if and when a campaign is authorized (D-02 deferred).
2. Independent verification that the D-03 Bluetooth baseline can be tested without assuming a named profile; otherwise T-P-08 remains blocked.
3. Per-build protected/optional manifest and independent privacy-safe image/inventory sample (D-01/D-05).
4. Exact build-specific package/ABI/trust and permission policy; D-08 deliberately does not choose production mechanisms.
5. Versioned synthetic fixtures and a completed permission matrix; expected grant/deny oracle remains policy-dependent.
6. Exact-profile recovery path and safe software/simulator fault triggers; no destructive or physical fault test is authorized.
7. Campaign-specific repeat adjudication for recoverable transient failures; numeric repeat counts/durations remain unset.
8. Exact sleep/wake states and mandatory-service restoration map for a real profile (D-09).
9. Justified pairwise/integrated combinations for T-I-01 (D-10); no memory, latency, throughput, autonomy, temperature, or energy thresholds are invented.
10. Definition of the implementation's committed-data point and transaction semantics for T-L-06/T-L-10 (D-11 does not choose a filesystem).
11. Compatible profile matrix and affected-test map for Q-00; A-03 does not itself enumerate compatibility or per-tier test cases (D-12).
12. Safe physical baseline and later separate review/authorization before any T-P-09/T-P-10 physical acceptance measurement.

Until these inputs are supplied, dependent cards remain `BLOCKED`/`NOT TESTED`; no unsupported or unknown mandatory function counts as passed.

## 12. Proposal status and non-authorization

This V4 document remains **`PROPOSED`**. It preserves A-03/A-04 and the exact D-01…D-12 scope, including the D-02 deferral. It does not select implementation technology, establish hardware capability, approve numeric limits, qualify a device, or authorize testing. No physical tests, calls, SMS, RF, installation, flashing, unlock, power-cut, or fault injection are authorized. Historical V2/V3 and prior audits remain unchanged.


## 13. A-05.4 decision application and test-design additions

### 13.1 Decision-to-specification traceability

| Decision | Recorded status | V4 application | Current limitation |
|---|---|---|---|
| D-01 protected components | `USER_APPROVED` | Use A-04 categories; each build supplies versioned `protected`/`optional` manifest and ordinary-user role. | Exact manifest is per implementation/build; no protection mechanism selected. |
| D-02 cellular context | `USER_DECISION — DEFERRED` | No network, region, operator, band, SIM, APN, or lab setup is presumed. | T-P-01…T-P-05 remain blocked until a safe campaign context is later specified. |
| D-03 Bluetooth baseline | `USER_APPROVED` | Profile-neutral data transfer is the baseline proposal; independent reviewer validates neutrality. | No named profile approved; if neutrality fails, T-P-08 remains blocked. |
| D-04 mobile data | `USER_APPROVED` | Upload and download of known synthetic payload; integrity in both directions. | Endpoint/network, corpus instance, and hardware remain campaign-specific. |
| D-05 inventory verification | `USER_APPROVED` | Versioned image manifest plus independent bounded sample; privacy-safe evidence. | No signer/trust mechanism; exact build artifact required. |
| D-06 severity/repeats | `USER_APPROVED` | Four severity labels; critical invariants immediately fail; predeclared repeats preserve first and later results. | Detailed operational mapping and transient adjudication are proposals/open; no counts/durations. |
| D-07 energy/thermal | `USER_APPROVED` | Text protocol may be prepared; baseline then separate threshold review; separate authorization for physical measurement. | No numeric limits or test authorization. T-P-10 cannot pass yet. |
| D-08 fixtures/data | `USER_APPROVED` | Versioned synthetic corpus, identity/permission matrix, retention/export/cleanup and redaction. | Does not choose production package, signer, security design, or actual rights oracle. |
| D-09 sleep/wake | `USER_APPROVED` | Test only exact-profile implemented/declared states; map A-04 service recovery per state. | Exact modes are per device; `UNSUPPORTED` is never PASS. |
| D-10 integrated workload | `USER_APPROVED` | Staged: local baseline, radio functions individually, then justified pairwise/integrated combinations. | Exact combination set and numerical budgets remain unselected. |
| D-11 persistence/recovery | `USER_APPROVED` | Normal app/service/OS restarts preserve defined committed test data; local export/backup content checked. | No power-loss durability or arbitrary-failure guarantee; commit semantics remain implementation-specific. |
| D-12 systemTier change | `USER_APPROVED` | New config revision, exact device/build/tier evidence, affected criteria reassessed; no inheritance; surface mismatch. | No profile schema or compatibility matrix is chosen; no reinstall is implied. |

### 13.2 Synthetic fixture and permission-matrix requirements (D-08)

A future versioned fixture manifest must identify at least: fixture-set version and digest; synthetic-data declaration; corpus IDs/digests; test principal IDs; object/resource IDs; operation under test; expected decision and its approved policy source; expected state/hash; retention/export/cleanup rule; redaction rules; and reviewer. No personal contacts, messages, credentials, or user files belong in qualification fixtures.

For isolation tests, record each `(principal, object, operation, expected allow/deny, policy reference)` row. D-08 approves creating this matrix, not the underlying permission policy. Until the policy and rows are supplied, T-L-08 cannot pass. A missing matrix is not evidence that access is permitted or denied.

### 13.3 Protected/optional image inventory (D-01/D-05)

For the exact image/build, a versioned manifest lists component ID, artifact identity/hash when available, `protected`/`optional` classification, ordinary-user action expectation, and relevant A-04 category/dependency. A bounded independent sample compares the manifest against installed inventory and ordinary-user UI/reboot observations using privacy-safe evidence. This review does not select cryptography, signing, immutability, or package technology. Missing or contradictory inventory means T-L-09 is `NOT TESTED` with a `BLOCKED` reason.

### 13.4 Staged integrated workload card — T-I-01 (D-10)

1. **ID:** T-I-01 (additional integration card; it does not replace any A-04 card).
2. **Requirement:** show that the local workload and all mandatory phone functions can coexist on the exact claimed profile without false status or data-integrity loss.
3. **Objective:** execute the approved staged sequence: local baseline; each applicable radio/phone case individually; then preselected, justified pairwise/integrated combinations.
4. **Preconditions:** exact build/device/profile, synthetic fixtures, D-02 network context where needed, D-09 power states, recovery route, and a campaign plan naming combinations and stop conditions. No physical action without separate authorization.
5. **Setup:** record configuration revision, manifest/fixture versions, initial service and data state, evidence source, battery/storage/network context where applicable.
6. **Procedure:** run T-L local baseline; run relevant A-04 phone/radio tests separately; run only the declared combination sequence; after each stage inspect mandatory service truthfulness, local availability, test-data integrity and recovery state.
7. **Expected:** no mandatory function is falsely shown available; state and data match declared policy; failures are attributable to a stage and recover safely.
8. **PASS:** every predeclared stage/combination completes with required evidence and no mandatory criterion or invariant fails.
9. **FAIL:** a mandatory result fails, data is corrupted/lost within the declared operation, a false support state is shown, or an invariant is violated.
10. **Outcome:** `NOT TESTED` if the integration run is absent or incomplete. **Readiness/blocker:** record `BLOCKED` separately when profile, combination plan, network context, fixtures, recovery, or authorization is missing; infer no combination from this outline.
11. **Evidence:** stage order, service-state snapshots, data hashes, logs, configuration revision, combination rationale, run IDs and blocker/severity records.
12. **Limitations:** this card sets no memory cap, latency, throughput, autonomy, temperature, or repeat count; QEMU does not establish physical radio/power performance.

The D-10 staged design is approved, but actual pairwise/integrated combinations remain to be selected and justified per campaign. T-I-01 is currently `BLOCKED`/`NOT TESTED` for execution.

### 13.5 System-tier change and evidence binding (D-12)

A `systemTier` edit is permitted under A-03 and does not itself trigger OS reinstall. It creates a new configuration revision. Every evidence record binds to exact device/revision/build/tier. The profile/result display must not silently transfer qualification across tier revisions; it shows the existing evidence scope and any mismatch. Reassess affected mandatory criteria under a future compatibility/test matrix. V4 does not define the matrix or claim that a tier change creates capabilities.

## 14. Test outcome, capability, and campaign status

- **Test outcome:** `PASS`, `FAIL`, or `NOT TESTED`.
- **Blocker:** a separate reason/state; if it prevents execution, outcome is `NOT TESTED` and readiness is `BLOCKED`.
- **Feature capability:** `SUPPORTED`, `PARTIAL`, `BROKEN`, `UNSUPPORTED`, or `UNKNOWN` may describe an exact profile; these are not test outcomes. Confirmed `UNSUPPORTED` or `BROKEN` for a mandatory A-04 function cannot pass and fails that exact profile. `UNKNOWN` remains `NOT TESTED`. Optional unsupported/broken features are reported separately and do not alter the mandatory gate.
- **Overall gate precedence:** a mandatory `FAIL` gives `NOT QUALIFIED`; otherwise an unsafe/unavailable prerequisite can make the campaign `BLOCKED`; otherwise missing mandatory evidence gives `NOT TESTED`; only complete evidence with every mandatory A-04 result passing gives `QUALIFIED`.
- No test result is claimed by this document. As of V4, all test outcomes are `NOT TESTED`.

## 15. Current specification-readiness ledger (not test results)

| Check | Current readiness | Blocking input / qualification boundary |
|---|---|---|
| Q-00 | `PARTIAL` | Compatible profile matrix and post-install transition cases are not enumerated. |
| T-L-01…05 | `PARTIAL` | Card methods exist; exact device/build scripts, corpora and campaign fixtures remain to be instantiated. |
| T-L-06 | `BLOCKED` | D-11 policy is recorded, but implementation-defined committed-data point, transaction semantics and exact test profile are absent. |
| T-L-07 | `BLOCKED` | Production package format/ABI/test signer/trust contract intentionally unselected. |
| T-L-08 | `BLOCKED` | D-08 fixture governance is approved; permission vocabulary, threat model and completed expected-decision matrix are absent. |
| T-L-09 | `PARTIAL` | D-01/D-05 rule is specified; exact per-build manifest and independent sample evidence do not yet exist. |
| T-L-10 | `BLOCKED` | Exact-profile recovery route and safe non-destructive software triggers are absent. |
| T-L-11 | `BLOCKED` | D-06 labels/critical invariants recorded; detailed mapping, transient adjudication, campaign repeat rule and safe trigger set still need specification. |
| T-P-01…05 | `BLOCKED` | D-02 explicitly deferred; no network/SIM/operator/region/APN context is approved. D-04 sets both data directions but cannot run without campaign context/endpoint. |
| T-P-06 | `BLOCKED` | Depends on a safe call context, exact route matrix and test signal; no numeric audio threshold is set. |
| T-P-07 | `PARTIAL` | No AP/security/peer matrix or exact hardware profile is selected; virtual evidence cannot pass physical radio qualification. |
| T-P-08 | `BLOCKED` | D-03 profile-neutral contract requires independent feasibility review; no profile is selected. |
| T-P-09 | `BLOCKED` | D-07/D-09 require exact declared states, safe procedure, device/battery and separately authorized physical campaign. |
| T-P-10 | `BLOCKED` | D-07 defers thresholds until authorized safe baseline and separate review; no current PASS oracle. |
| T-I-01 | `BLOCKED` | D-10 method is approved; exact combination list, device/build and safe campaign plan are absent. |

These labels describe specification/execution readiness only. They are not observed test outcomes and cannot be converted into PASS by documentation alone.

## 16. V4 status and non-authorization

V4 is a **proposal**, not an approved acceptance standard. D-02 remains deferred, and the current blockers in §15 prevent an unconditional qualification campaign. V4 does not modify A-03/A-04, select a device/network/profile/architecture/language/package format/cryptography/security mechanism, set numeric thresholds, or claim any feature is supported. No physical test, call, SMS, RF operation, installation, unlock, flash, power-cut, or fault injection is authorized. All prior V2 and audit documents remain preserved unchanged.


## 17. V4 document-only change log

V4 was derived from V3. It makes only consistency corrections that do not alter product or implementation decisions:

1. Replaced the stale “V2 section” traceability-column label with “V4 section”; IDs and evidence requirements are unchanged.
2. Replaced the shorter V2-era Evidence Record in §9 with a reference to the canonical expanded schema in §3, avoiding competing field lists.
3. Standardized optional feature capability values to `SUPPORTED / PARTIAL / BROKEN / UNSUPPORTED / UNKNOWN`; test outcomes remain `PASS / FAIL / NOT TESTED`, and `BLOCKED` remains a separate reason/readiness state.
4. Reworded T-I-01 so missing prerequisites yield outcome `NOT TESTED` with a separate `BLOCKED` reason, rather than a combined status.
5. Clarified T-L-06 that D-11's normal-restart/export baseline does not include fault injection or power-cut.
6. Updated version labels/count narration for V4 while preserving the V3 set: 22 functional cards plus Q-00 (23 checks).
7. Normalized inherited `NOT TESTED` outcome wording to record `BLOCKED` separately wherever prerequisites are missing.

No D decision, A-03/A-04 requirement, threshold, network/profile choice, architecture, package/ABI/security mechanism, fixture oracle, or hardware claim was added or changed. The eleven V3 audit findings are not closed by these editorial changes; see the V4 internal audit.
