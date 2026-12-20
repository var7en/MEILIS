# MEILIS — user decisions

This is an append-only record of explicit user decisions. Each entry preserves its date, exact scope and implementation consequences. A decision about product semantics does not by itself approve a technical implementation.

## A-03 — Three independent profile axes

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision type:** product/profile model

### Approved model

MEILIS uses three independent profile axes:

1. **`systemTier` — system level**
   - `Lite`
   - `Standard`
   - `Advanced`
   - Describes the hardware class and system capabilities.

2. **`installPreset` — initial set**
   - `Minimal`
   - `Standard`
   - `Personal`
   - Describes the initial set of applications and components after installation.

3. **`personaTemplate` — user template**
   - `Simple`
   - `Kids`
   - `Creator`
   - `Developer`
   - Describes the initial configuration of the interface, settings and user experience.

### Required rules

- The three axes are independent.
- Any **compatible** combination is allowed.
- No axis is to be used to limit the user.
- The user may change any axis after installation.
- Changing `personaTemplate` does not, by itself, trigger an OS reinstallation.
- These are three settings within one MEILIS ecosystem, not three different MEILIS editions.
- `Kids` and other `personaTemplate` values do not automatically impose access restrictions. Security permissions and protections are designed separately.

### Rationale

This separates system capability, first-install content and presentation/user-experience defaults. It preserves the approved single-ecosystem structure (Lite/Standard/Advanced) while preventing a presentation template from becoming an implicit security class.

### Architectural consequences and limits

- Future profile schemas and user interfaces must represent these as distinct fields and preserve their independent editability.
- Install and persona changes must not be specified as requiring OS reinstallation.
- Security/guardian permissions must be modeled separately from `personaTemplate`.
- The decision does **not** select a file format, schema, defaults, merge precedence, migration mechanism or implementation.
- “Any compatible combination” does not qualify every hardware/software combination or create hardware capabilities absent from a device; compatibility policy and its evidence remain separate.

### Related records (unchanged)

- `MAD-005` remains `APPROVED` for the requested names only.
- `MAD-006` remains `PROPOSED`; its profile-separation recommendation is now superseded by this explicit user decision at the exact scope above. The historical register is not edited.
- `MEILIS-ADR-017` remains at its existing source status; this record does not update the Stage 0.2 review.

## A-04 — One MEILIS Lite qualification with mandatory phone capabilities

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision type:** product qualification policy

### Approved model

There is **one overall MEILIS Lite qualification**. The working labels **“MEILIS Lite Local”** and **“MEILIS Lite Phone”** are historical discussion proposals only; they are not approved qualification levels or system editions.

A device must pass both the local-system requirements and the following phone requirements to receive the overall MEILIS Lite qualification:

- incoming and outgoing phone calls;
- sending and receiving SMS;
- contacts integrated with calls and SMS;
- registration on a supported mobile network;
- microphone, speaker, receiver and correct call-audio routing;
- mobile Internet;
- Wi-Fi;
- Bluetooth;
- correct power and charging management, sleep and wake.

Wi-Fi and Bluetooth must be tested for actual connection, data transfer, reconnection and recovery after sleep/wake. Bluetooth profiles and audio functions must be tested and reported separately.

### Optional and hardware-dependent features

The overall Lite qualification does **not** imply that every additional hardware function exists or is supported on every device. Camera, GPS/GNSS, NFC, biometrics, sensors and other extensions receive separate per-device compatibility statuses.

### Required qualification rules

- “Lite Local” and “Lite Phone” must not be used as separate official qualification levels or editions.
- The mandatory A-04 requirements above must pass for a device to receive the single overall **MEILIS Lite qualified** result.
- A partial, unsupported, unknown or untested mandatory function cannot be counted as passed.
- QEMU results are not evidence of physical telephone, radio, audio, power, charging, sleep/wake or device compatibility.
- Device support is recorded for the exact device/profile/build; RAM size or a family name alone does not grant qualification.

### Protected system components and user control

Components required for boot, security, application/package management, basic OS operation and recovery are protected from ordinary user removal. Optional services and user applications remain under user control. Protecting system components must not be used to justify non-removable advertising or otherwise imposed software. The exact protected-component list and protection mechanism remain undecided.

### Rationale and relationship to A-03

A-03 establishes independent `systemTier`, `installPreset` and `personaTemplate` axes within one ecosystem. A-04 establishes what a device must demonstrate to receive the single Lite qualification. A qualification requirement does not create hardware capability; `installPreset` and `personaTemplate` do not change the required test results, grant permissions or create separate Lite editions.

### Architectural consequences and limits

- Qualification must combine the local OS workload with the mandatory phone functions and power lifecycle listed above.
- Wi-Fi/Bluetooth and phone-function tests must exercise end-to-end hardware/firmware/service behavior, not controller detection alone.
- Optional features are recorded separately and do not silently become universal requirements.
- Thresholds for performance, autonomy, temperature, test duration and repetition are **not** set by this decision.
- This decision does not select a device, implementation, boot path, driver, runtime, ABI, security mechanism or test procedure.

## A-05.4 — User review of Lite qualification test inputs

These append-only entries record the user's explicit decisions on 2026-12-01 for the twelve bounded A-05.4 questions. They refine qualification-test inputs under A-04; they do not amend A-03 or A-04. `USER_DECISION — DEFERRED` is not approval of a network, profile, or substitute test.

### D-01 — Protected-component categories and ordinary-user role

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 1.

**Approved scope and consequences**

- Use the protected-component categories already required by A-04: boot, security, application/package management, basic OS operation, and recovery.
- The exact component inventory is implementation-specific. Each tested build must provide a versioned manifest classifying its components as `protected` or `optional`; the manifest is reviewed for that test campaign.
- An ordinary user cannot remove or replace a protected component. Optional software remains user-controllable under the declared product policy.
- If the build-specific manifest or tested user role is absent, T-L-09 cannot pass.

**Limits:** This does not select a protection mechanism, administrator/root policy, package manager, or implementation.

### D-02 — Cellular test geography and network context

**Status:** `USER_DECISION — DEFERRED`  
**Date:** 2026-12-01  
**Decision:** Option 3.

**Recorded consequence**

- No region, operator, band, SIM/APN configuration, public network, or radio-lab context is approved by this entry.
- T-P-01…T-P-05 remain partial or blocked until a concrete, safe campaign context is defined. No network-dependent mandatory test may pass on an unspecified context.
- This deferral does not weaken A-04's calls, SMS, contacts, network registration, call-audio, or mobile-Internet requirements.
- Emergency calls are not authorized as test cases; real calls, SMS, network attachment, and RF activity require a separate safe plan and authorization.

### D-03 — Bluetooth baseline

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 2.

**Approved scope and consequences**

- The proposed baseline is profile-neutral Bluetooth data transfer between compatible test peers, with actual connection, transfer, reconnection, and sleep/wake recovery evidence.
- An independent reviewer must verify that the test contract is unambiguous and does not silently assume a particular Bluetooth profile.
- Bluetooth profiles and audio capabilities remain separate claims and must be tested/reported separately; no specific profile is approved here.
- If a genuinely profile-neutral contract cannot be established, T-P-08 remains blocked rather than inferring a profile.

**Limits:** No A2DP, HFP, HID, peer model, device capability, or radio implementation is selected.

### D-04 — Mobile-Internet transfer scenario

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 1.

**Approved scope and consequences**

- The mandatory test scenario includes both upload and download of a known synthetic payload, with integrity verification.
- The endpoint and test network are assigned per campaign after the test equipment and device context are established.
- T-P-05 cannot pass if either direction or its integrity check is omitted.

**Limits:** This sets no payload size, endpoint, operator, region, throughput, latency, repetition count, or physical-network authorization.

### D-05 — Source of truth for forced/advertising software checks

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 3.

**Approved scope and consequences**

- Use a versioned manifest for the exact test image and an independent, bounded sample verification.
- Compare declared system/optional/user components with the installed inventory and relevant ordinary-user UI/reboot observations.
- Preserve privacy-safe evidence; do not collect unrelated user data.
- An artifact hash identifies an artifact but does not, by itself, prove trust or provenance.

**Limits:** This selects no signing system, trust root, package format, scanner, or security mechanism. If the tested image and its inventory evidence are unavailable, T-L-09e cannot pass.

### D-06 — Error severity, transient failures, and repeats

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 2 with the critical invariants from option 1.

**Approved scope and consequences**

- Use severity classes `critical`, `major`, `minor`, and `informational`, with the impact recorded for each test.
- A breach of an A-04, security, or safety invariant, or loss/corruption of data within the tested operation, is a critical event and immediately fails the affected mandatory test; a repeat cannot erase that result.
- Any repeat rule must be declared before the campaign. Preserve the initial failure and every subsequent run separately.
- A transient/recoverable classification requires the approved test-specific recovery condition to be met and recorded.

**Limits:** No numeric retry count, test duration, error-rate threshold, or performance threshold is selected here. The detailed classification table in V3 remains proposal text until the specification is separately approved.

### D-07 — Energy/thermal safety process

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Combination of options 1 and 2.

**Approved scope and consequences**

- A text-only safety protocol/checklist may be prepared without conducting measurements.
- Any future baseline requires review of the procedure and battery condition, an exact test device, defined workloads and stop/recovery conditions, suitable equipment, and a separate explicit authorization for physical measurement.
- Acceptance thresholds are reviewed only after baseline evidence; until then observations cannot yield an objective T-P-10 `PASS`.
- Stop testing if a potentially unsafe condition is observed.

**Limits:** No measurement, device, battery, instrument, temperature/current/energy threshold, or physical test is authorized by this decision.

### D-08 — Synthetic fixtures, test identities, data retention

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 2.

**Approved scope and consequences**

- Define a minimal synthetic test corpus, test-identity/permission matrix, data retention/export/cleanup rules, and artifact redaction in an append-only test-fixture specification.
- Test records and fixtures must be versioned and identifiable; cleanup must be non-destructive and must not affect user data.
- Use synthetic/non-personal data for qualification fixtures.

**Limits:** This does not choose a production package format, signer, trust policy, cryptography, security mechanism, or specific permission architecture. T-L-07/T-L-08 remain blocked where those implementation contracts are prerequisites.

### D-09 — Sleep/wake states and service recovery

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 1.

**Approved scope and consequences**

- Test only power states actually implemented and declared for the exact device/profile.
- For each declared state, list which mandatory A-04 functions/services must recover and verify their state after wake.
- A state not supported by the exact profile is reported as `UNSUPPORTED`, never as a pass; mandatory A-04 requirements remain in force.

**Limits:** This selects no device-specific sleep mode, wake source, timing threshold, or service implementation.

### D-10 — Integrated workload

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Option 2.

**Approved scope and consequences**

- Use a staged test design: local baseline workload; each radio workload separately; then selected pairwise/integrated combinations with their selection justified.
- Record service health and data integrity for applicable integrated cases.
- The staged design supplements, and does not remove or weaken, any mandatory A-04 test.

**Limits:** Exact combinations, device/build, memory limits, latency, battery duration, and other numeric acceptance targets remain to be defined from the test profile/evidence. No resource budget is approved.

### D-11 — Data recovery and export

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Combination of options 1 and 2.

**Approved scope and consequences**

- The minimum test claim covers preservation of committed test data through explicitly defined normal app/service/OS restart cases.
- A local export/backup path must also be tested by checking exported contents before any separately authorized destructive test.
- Power-loss/power-cut durability is a separate test scope and is not implied by normal restart or export success.
- No arbitrary-failure recovery guarantee may be inferred.

**Limits:** This does not authorize fault injection, power-cut testing, or operations on user data, and does not set filesystem/transaction implementation semantics.

### D-12 — `systemTier` changes after installation

**Status:** `USER_APPROVED`  
**Date:** 2026-12-01  
**Decision:** Combination of options 1 and 2.

**Approved scope and consequences**

- A `systemTier` change creates a new configuration revision. Qualification evidence remains tied to the exact device/build/tier; affected criteria must be reassessed.
- Qualification is never inherited automatically across a tier change.
- The UI/status record must show a mismatch between the selected tier, exact capabilities, and qualification evidence rather than silently changing the qualification result.
- The `systemTier` remains a user-changeable A-03 axis; this decision does not imply OS reinstallation.

**Limits:** This does not define the profile schema, compatibility matrix, exact retest set, hardware capability, or authority policy. Those require later design/evidence.
