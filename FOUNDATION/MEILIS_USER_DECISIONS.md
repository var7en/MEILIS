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

## D-13 — Minimum common-contract scope

**Status:** `USER_APPROVED`  
**Date:** 2026-12-10  
**Decision type:** architectural contract boundary; bounded experimental implementation authorization

### Approved decisions

The user selected option A for every decision in [the Stage 02 packet](MEILIS_STAGE_02_COMMON_CONTRACT_DECISION_PACKET.md):

1. **C-01A:** Kernel owns privileged mechanisms and enforcement; Core is the first user-space supervisor; Security is a separate policy/consent/audit service and cannot override a Kernel denial.
2. **C-02A:** Kernel mints one constrained bootstrap-supervisor domain with explicit startup capabilities. Security starts before sensitive services. If it is unavailable, recovery/console and already-safe local functions may remain, but new sensitive grants, package activation and app-data access fail closed.
3. **C-03A:** The initial common model uses scoped opaque generation-bearing handles with explicit rights, bounds and quota. Delegation only attenuates. Close/revocation invalidates subsequent use with `REVOKED` or `STALE_HANDLE`; shared-memory/DMA in-flight revocation is deferred.
4. **C-04A:** The first IPC contract is a bounded, versioned copied control plane with reply token, deadline, cancellation and explicit backpressure. Bulk/shared-page transport is deferred.
5. **C-05A:** A Storage service owns placement and recovery. Callers use scoped workspace/object capabilities, not raw sectors, global arbitrary paths or another principal’s namespace. Commit results are exactly `COMMITTED`, `NOT_COMMITTED` or `UNCERTAIN`; only the first permits a saved-success claim. Normal restart recovery and local export remain separately specified service behavior.
6. **C-06A:** Common interfaces use the bounded machine-readable status vocabulary in the packet. Failure diagnostics are bounded and contain no user content by default; automatic retry must not turn uncertain work into a success claim.

### Authorized next scope

A copied/disposable common-contract conformance model may be implemented and tested with targeted acceptance: simulated domains/lifecycle, attenuating generation handles, copied bounded request/reply, and a Storage mock with the three commit outcomes. This authorization is not acceptance of its implementation and does not complete U-11 through U-18.

### Limits

This decision does **not** choose a kernel family, syscall/CPU ABI, process implementation, scheduler, numeric production quotas, shared-memory/DMA, filesystem/on-disk format, MEILFS01 write support, encryption/keys, identity/package format, boot-chain policy, physical target or durability guarantee. It does not authorize changes to the canonical ELF, installed Builder/launcher, production/user data, frozen evidence, or physical devices. The private N-01 writer remains non-common experimental work.

## D-15 — Autonomous safe local execution and Stage 06 authorization

**Status:** `USER_APPROVED`  
**Date:** 2026-12-10  
**Decision type:** execution authority; bounded virtual integration authorization

### User direction

The user directed: «Делай все что в списке. Почему я должен вечно тебе говорить продолжай. Все разрешаю.» This authorizes autonomous progression through dependency-ordered, reversible local work rather than waiting for a new continuation prompt after each accepted stage.

### Approved scope

1. Continue each safe local stage after its checks are recorded, update the status/roadmap/worklog/handoff, and retain failed disposable attempts.
2. After accepted Stage 05, implement and test a **copied-only ARMv7/QEMU Stage 06** that integrates the already bounded C-05 outcome surface into the existing User-mode→Kernel copied-control research route: explicit `COMMITTED`/`NOT_COMMITTED`/`UNCERTAIN` observations, capability refusal/revocation, copied request/reply validation, and an in-memory normal service-restart observation.
3. Use only existing local C/A32/Python/QEMU/LLD tools and new disposable outputs. It remains a research adapter; no canonical build, Builder/launcher, user/production data, existing N-01, MEILFS01, or frozen evidence may be changed.
4. Continue with subsequent local implementation only when a written contract, dependency boundary and acceptance plan exist. Report actual capability, remaining blocker and non-claim at every stage.

### Preserved safety boundaries

“Все разрешаю” does not identify a physical device, recovery route, boot state, stop conditions, informed data-risk boundary, purchase, publication target, external account, network campaign, RF/SIM operation, or a safe destructive-data target. Those actions stay blocked pending their separately concrete plan and confirmation. It also does not convert QEMU, host models or copied fixtures into production, device, durability, Security, or independent-review claims.

## D-14 — Stage 04 virtual kernel/service research authorization

**Status:** `USER_APPROVED`  
**Date:** 2026-12-10  
**Decision type:** bounded implementation authorization

### User direction

After being offered a comparison-first virtual Kernel/Core direction, temporary local tools, and a physical-action boundary, the user directed: «Делай все что нужно. Главное что бы работало» and «Мне нужен полностью готовый проект». This entry records only the safe, concrete implementation consequences of that direction; it does not turn unspecified physical actions or production claims into authorization.

### Approved scope

1. Run the [Stage 04 virtual Kernel/Core/Security slice](MEILIS_STAGE_04_KERNEL_SERVICE_SLICE.md) in disposable local ARMv7/QEMU outputs.
2. For that virtual slice, use an experimental hybrid arrangement: Kernel owns exception/MMU/SVC mechanisms and enforcement; Core/Security are constrained protocol roles above it. This is **not** a permanent selection of MAD-012 or a production kernel-family decision.
3. Use already-installed local C/A32/Python/QEMU/LLD/Rust utility tooling only. This is not a choice of MEL, permanent implementation language, seed compiler or a right to install dependencies.
4. Preserve the physical-device safety gate: no connection, unlock, flash, RF/SIM activity, purchase or external publication follows from this entry. A separately named device, recovery route, stop conditions and user confirmation are required before such work.

### Acceptance and limits

Stage 04 must satisfy its copied-build, cold-QEMU, positive/negative-control and retained-failure acceptance criteria. It may not modify canonical ELF, installed Builder/launcher, production or user data, frozen campaigns/manifests, and it cannot claim completion of U-11 through U-18, production readiness, physical qualification, durable storage, Security review or independent review.

## D-16 — Stage 07 bounded supervisor-lifecycle research authorization

**Status:** `USER_APPROVED`  
**Date:** 2026-12-10  
**Decision type:** bounded implementation authorization under D-13 and D-15

### Approved scope

Under D-15’s autonomous local-execution direction, a written, copied-only ARMv7/QEMU Stage 07 may exercise the existing User/MMU/SVC research route with one bounded supervisor lifecycle test record. The allowed observations are malformed/stale refusal, generation-bearing test reply copy, current ready/fault reporting, deterministic bounded backoff/restart, stale report refusal, exhausted restart refusal, and preservation of existing User protection checks. Failed disposable outputs must be retained and an acceptance output must be fresh.

### Limits

This does not implement or select a process model, scheduler, Core or Security service, IPC/public ABI, clock/time source, quota/resource policy, Storage/recovery service, kernel family, physical target, or independent review. The canonical ELF, Builder/launcher, MEILFS01, N-01, user/production data, frozen evidence and physical/RF/boot state remain excluded.

## D-17 — Open-source direction and preservation of the MEILIS idea

**Status:** `USER_APPROVED INTENT — PUBLICATION BLOCKED PENDING A SEPARATE PLAN`  
**Date:** 2026-12-10  
**Decision type:** long-term project-governance intent; no publication or legal authorization

### User direction

The user directs that the finished MEILIS project should later be open source so that other people may improve it, while preserving the `MEILIS` name and clearly recording that it is the owner's childhood dream and intended original idea.

### Approved local consequences

1. Maintain a durable [open-source intent record](MEILIS_OPEN_SOURCE_INTENT.md) that preserves this distinction: official MEILIS versus experiments, forks and unsupported builds.
2. Keep provenance, non-claims, accepted evidence and limitations clear enough that a future public baseline cannot misrepresent a virtual experiment as a completed product or hardware qualification.
3. Do not publish, create an external repository/account, upload source/artifacts, select a license, assert trademark rights, accept contributions, or make public support/security promises under this decision.

### Publication gate

A future public-release plan must separately identify the platform/account and source boundary; select code/documentation/assets licensing and name/logo rules; complete secrets/user-data/third-party-rights review; define provenance/build/release/support/security-disclosure/contribution governance; and obtain any needed legal review. D-17 neither lowers current technical/safety gates nor authorizes external action.


