# MEILIS Lite Qualification V2 — independent audit

**Review:** A-05.3  
**Date:** 2026-12-01  
**Audit result:** **AUDIT_PASS_WITH_BLOCKERS**  
**Scope:** audit of V2 as an engineering test specification. No MEILIS test, build or hardware qualification was performed.

## 1. Purpose and boundaries

The central question was: could an independent specialist follow V2 and execute every mandatory check, then unambiguously decide `PASS`, `FAIL`, `NOT TESTED` or `BLOCKED`?

V2 now has a substantial test-design structure: one overall qualification gate; local and phone test cards; the A-04 requirements mapped to tests; protected-component cases; evidence-source boundaries; and explicit device/build records. It correctly keeps A-04 requirements mandatory, does not claim that optional hardware exists on every device, and does not use QEMU as physical-phone evidence.

**It is not yet a reproducible acceptance standard.** Some cards can be used to draft or conduct preliminary tests once a profile is selected, but no complete campaign can issue `QUALIFIED` independently until missing user definitions and test fixtures are supplied. No test results are claimed by this audit.

This audit:

- leaves A-03 and A-04 unchanged;
- does not modify V2, A-05.1, the original A-05 proposal or any ADR/MAD;
- treats proposals and measurement candidates as unapproved;
- does not set numeric performance, autonomy, temperature, duration or error-rate thresholds.

## 2. Sources reviewed and SHA-256

Hashes below identify the source snapshots reviewed. The Worklog hash is the **pre-A-05.3 append snapshot**; a dated audit record is appended after this audit is created.

| Source | SHA-256 |
|---|---|
| `FOUNDATION/MEILIS_LITE_QUALIFICATION_SPECIFICATION_V2_PROPOSAL.md` | `b67bb6a960da46c29c8d5a08f421bf58ef78be6deb3dfbbb5b707f30045a094c` |
| `FOUNDATION/MEILIS_LITE_QUALIFICATION_AUDIT.md` | `8ccc7cb86b108a263ead10fe1a45eef6c5bac043fb81bf177d2b058825acc27d` |
| `FOUNDATION/MEILIS_LITE_QUALIFICATION_SPECIFICATION_PROPOSAL.md` | `ee13ff40b1cf37ff334b0f8970e85946cb459338f976f0fceb6a572ea1b06e6c` |
| `FOUNDATION/MEILIS_USER_DECISIONS.md` | `b2f651d564b36b1802ed4b58b816b26da0a023722f780599275b181da54b506d` |
| `FOUNDATION/MEILIS_LITE_PRODUCT_WORKLOAD.md` | `433542b63f0a5cb90caa8c8d9946bcdc264d5462acc307355fa9c49e6c504053` |
| `WORKLOG.md` (before the A-05.3 audit append) | `26e1cee211ecbcbe4fdde98eba7cfb91164bf85c4008550e89e0152544105591` |

## 3. A-03 and A-04 conformance

### A-03

V2 preserves the approved separation of `systemTier`, `installPreset` and `personaTemplate`; it says a preset/template cannot remove an A-04 mandatory capability or change security authority. This is compatible with A-03.

**Remaining mapping issue:** Q-00 checks `installPreset` and `personaTemplate` combinations while holding `systemTier=Lite`; it does not explicitly test changing `systemTier` after installation or enumerate compatible combinations. That is a coverage gap for A-03 profile behavior, not a contradiction with A-04.

### A-04

V2 faithfully keeps **one overall MEILIS Lite qualification** and represents the mandatory calls, SMS, contacts, mobile registration, call audio, mobile Internet, Wi-Fi, Bluetooth and power lifecycle requirements. It preserves separate statuses for optional hardware and does not revive “Lite Local” / “Lite Phone” as qualification levels.

No weakened A-04 interpretation was found. An unknown, unsupported or untested mandatory requirement cannot pass. A-04 and A-03 remain `USER_APPROVED`; no re-approval is requested.

## 4. Coverage totals

For counting, the audit assessed **21 functional test cards** (`T-L-01…11`, `T-P-01…10`) plus **Q-00**, for 22 checks:

| Reproducibility class | Count | Meaning |
|---|---:|---|
| Fully reproducible acceptance cards | **0** | No card yet has a fixed fixture/profile, complete repeatable inputs, final acceptance limits and all expected outputs needed to run it independently without further specification. |
| Partially reproducible outlines | **14** | The method is understandable, but one or more test contexts, scripts, criteria, profiles or limits remain open. |
| Blocked / not independently executable yet | **8** | A named prerequisite is missing: persistence policy, package/ABI test setup, security policy, protected-component list, device-specific recovery path, severity taxonomy, Bluetooth baseline profile or energy/thermal limits. |
| Requirements with no test outline at all | **0** | Every A-04 area has at least an outline or an explicit blocked test. This does not mean every area has an adequate acceptance method. |

The 14 partial checks are Q-00, T-L-01…05, T-P-01…07 and T-P-09. The eight blocked checks are T-L-06…11, T-P-08 and T-P-10.

At A-04 group level, the single qualification policy is represented; eight functional groups have partial outlines (calls, SMS, contacts, mobile registration, call audio, mobile Internet, Wi-Fi and power lifecycle); Bluetooth profile acceptance and protected-component/user-control acceptance are blocked by missing definitions. The power/thermal acceptance boundary is also blocked even though lifecycle testing is outlined.

## 5. Card-by-card audit: Q-00 and all 21 test cards

Every `T-L`/`T-P` card contains the requested numbered field structure, but a heading or generic instruction does not by itself make the field reproducible.

| ID | Coverage and content audit | Independent-execution finding |
|---|---|---|
| **Q-00** | Defines one overall Lite result, profile-axis consistency, evidence and a document-review procedure. | **Partial.** No implemented qualification record or compatibility matrix exists. It checks presets/templates at `systemTier=Lite`, not all A-03 post-install changes or combinations. |
| **T-L-01 Boot/session/shutdown** | Identifies a cold boot, session-ready state, restart/shutdown and logs. | **Partial.** No fixed boot-stage checklist, cycle count, target boot profile or accepted recovery route for an exact device. |
| **T-L-02 Experience/canvas** | Exercises canvas operations and persistence, with input/present evidence. | **Partial.** The “predefined sequence” is not supplied; no approved limits for stalled frame, dropped input or responsiveness. |
| **T-L-03 Touch/alternate navigation** | Includes touch coordinates, calibration, fallback and event logs. | **Partial.** Touch-target set, calibration tolerances and acceptable event loss are undefined; alternate-only qualification remains open. |
| **T-L-04 Settings/status** | Changes supported settings and checks persistence/unavailable status. | **Partial.** “Each required setting” has no canonical list; permission and hardware-control test fixtures are unspecified. |
| **T-L-05 Files/Workspace** | Tests CRUD, safe opening, malformed Workspace handling and hashes. | **Partial.** Corpus/version, file sizes/types, capacity conditions, parser fixtures and exact flush behavior are absent. |
| **T-L-06 User-data persistence** | Saves, restarts and compares data hashes. | **Blocked.** Requires an approved data-retention/transaction rule and defined failure points; a normal restart does not establish power-loss durability. |
| **T-L-07 App lifecycle** | Installs, launches, stops and removes a package with permission/data checks. | **Blocked.** Package format, ABI, signer/trust policy and reference test package are not selected; a local test fixture cannot be assumed. |
| **T-L-08 Isolation/permissions** | Attempts allowed and denied access and permission revocation. | **Blocked.** No approved threat model, rights vocabulary, test principal/object matrix or audit oracle. |
| **T-L-09 Protected components/user control** | Five subcases cover removal, replacement, app writes, boot/recovery, optional removal and forced ads. | **Blocked.** Exact protected-component inventory and ordinary-user role are undefined. The no-ad/forced-software inspection lacks an authoritative expected inventory and detection procedure. |
| **T-L-10 Recovery** | Injects app/Experience/service failures and checks local recovery/data export. | **Blocked.** Exact-device recovery entry and approved non-destructive failure triggers are prerequisites; they are not established for a target. |
| **T-L-11 Critical-error handling** | Proposes controlled faults, logging, severity and restart-loop checks. | **Blocked.** No approved severity mapping, transient-failure rule or permitted test-trigger list. |
| **T-P-01 Calls** | Covers incoming/outgoing call state and restoration; records device/SIM/network context. | **Partial.** No approved operator/region/band matrix, call-state suite, test endpoint or repetition rule. No emergency test is authorized. |
| **T-P-02 SMS** | Covers both directions, encoding/storage/permission and restart. | **Partial.** Message corpus/encoding set, delivery oracle and supported service context are undefined. |
| **T-P-03 Contacts** | Covers CRUD, linked call/SMS action, persistence and access. | **Partial.** Synthetic contacts are suggested, but no fixed corpus, import/duplicate cases or explicit wrong-recipient test oracle. |
| **T-P-04 Network registration** | Tests actual registration and truthful no-service/unsupported reporting. | **Partial.** User-approved country/operator/band scope is absent; the source of truth for registration and coverage conditions is unspecified. |
| **T-P-05 Mobile Internet** | Transfers a known corpus, disconnects/reconnects and records network state. | **Partial.** The wording “both directions if the approved use case requires it” leaves a mandatory criterion conditional. Endpoint/service type and no-coverage/authentication/APN failure oracles are not fixed. |
| **T-P-06 Call audio** | Tests mic/uplink and receiver/speaker/downlink routes, mute/end/recovery. | **Partial.** Route matrix, reference signal and functional/quality oracle are not defined. |
| **T-P-07 Wi-Fi** | Tests scan, connection, data, disconnect/reconnect, sleep/wake and reboot. | **Partial.** AP/security matrix, signal/coverage preconditions, transfer corpus and reconnect acceptance conditions remain open. |
| **T-P-08 Bluetooth** | Tests discovery/pairing/connection/data/reconnect/sleep-wake and claimed profiles separately. | **Blocked.** A-04 requires Bluetooth data transfer but does not choose a baseline profile. V2 correctly leaves the profile set open; no profile-specific pass can be inferred. |
| **T-P-09 Power lifecycle** | Tests charging state, shutdown, sleep/wake and service restoration. | **Partial.** States are listed, but known-good battery criteria, sleep modes, radio restoration set and safe recovery procedure are unspecified. |
| **T-P-10 Energy/thermal** | Requests physical measurements across idle, interaction, call/data, charge and sleep. | **Blocked.** No safe-test protocol or user-approved pass boundary exists for “dangerous heat” or “anomalous energy”; observations alone cannot yield an objective PASS. |

### Detailed field completeness

- **Goal/equipment/preconditions/setup:** present, but often expressed as categories rather than a fixed test fixture.
- **Steps/expected result:** present in all 21 cards; a number of steps refer to an “approved” or “predefined” script not included in V2.
- **PASS/FAIL/NOT TESTED:** present; PASS frequently depends on future approved limits, policy or list. Q-00 has a policy-review result rather than a full functional-card schema.
- **BLOCKED:** the overall result model defines it, but several cards say `NOT TESTED` with a blocked reason rather than assigning a per-card BLOCKED result. Reporting should keep both: test result plus block reason.
- **Logs/evidence/reproduction/limits:** fields exist, but fixtures, redaction/retention, failure-injection points, clock method and exact reproduction packages remain underspecified.

## 6. Functional-proof and test-source audit

V2 correctly distinguishes presence from operation. Its cases require more than detecting a component:

- Wi-Fi: actual scan/connect/data/reconnect/sleep-wake.
- Bluetooth: actual peer pairing, transfer and recovery; profiles/audio separately.
- Modem: network registration is not treated as proof of call, SMS or mobile-data operation.
- Call audio: microphone and receiver/speaker routes are tested separately from a boot sound.
- Power: battery display alone is not treated as safe charge/suspend behavior.
- Apps: launch is not treated as proof of isolation; denied access and revocation tests are included.

The **evidence-source matrix is structurally complete**: QEMU, Android Emulator, exact physical handset, radio lab and operator network are separated. It correctly prevents one source from proving another’s scope. Actual evidence remains absent, and the radio-lab row does not replace a real operator-network test.

## 7. A-05.1 finding closure

| A-05.1 finding | Closure assessment |
|---|---|
| **AUD-01 Protected-component testing** | **Partially addressed:** T-L-09a–e add concrete cases; exact protected list/role and objective no-adware inventory remain blocked. |
| **AUD-02 Overall qualification gate** | **Partially addressed:** overall status precedence is explicit; threshold and critical-severity policy still prevent a complete acceptance decision. |
| **AUD-03 Reproducible procedures** | **Partially addressed:** all 21 cards have the requested fields, but scripts, fixtures and pass oracles are not fully specified. |
| **AUD-04 Telephony conditions** | **Partially addressed:** context fields are recorded; supported network scope and fixed scenarios remain open. |
| **AUD-05 Wi-Fi/Bluetooth** | **Partially addressed:** scenarios are included; BT baseline profiles and AP/peer matrices remain undecided. |
| **AUD-06 Power/safety criteria** | **Partially addressed:** measures and states are requested; no approved boundary gives PASS/FAIL for thermal/energy safety. |
| **AUD-07 App isolation/security** | **Partially addressed:** negative tests exist; test principals, rights and package/signing policy are not approved. |
| **AUD-08 Data recovery** | **Partially addressed:** persistence/recovery cases exist; transaction, failure point and physical media procedures are open. |
| **AUD-09 Evidence-source matrix** | **Resolved structurally:** five evidence sources are differentiated; this is not evidence that any test passed. |
| **AUD-10 Legacy First resources** | **Partially addressed:** memory/CPU/power impact is acknowledged, but no integrated mandatory-phone workload or updated RAM accounting is provided. |

## 8. CRITICAL, HIGH, MEDIUM and LOW findings

| ID / severity | Exact V2 location | Why it remains a problem | What must happen before qualification |
|---|---|---|---|
| **A53-C01 — CRITICAL** | §6 T-L-09 and its preconditions | The exact protected-component list and ordinary-user authority are not defined. The test correctly blocks PASS, but an independent reviewer cannot yet know the complete object set to check. | User/product owner defines the protected inventory and ordinary-user role. No protection technology is selected by this audit. |
| **A53-C02 — CRITICAL** | §2.3, T-L-11, T-P-10 | Severity policy and energy/thermal pass boundaries are explicitly pending approval. This means a qualification cannot yet yield an objective PASS for critical-error handling or “no dangerous heating/anomalous energy.” | Approve severity/transient-error policy and, after safe physical baseline measurement, review acceptance limits. Until then keep affected tests BLOCKED/NOT TESTED. |
| **A53-H01 — HIGH** | T-L-09e | “Check inventory/UI/network metadata” does not define a complete source of truth or reproducible method for detecting forced apps/advertising. | Define an approved installed-image/app inventory and privacy-safe verification procedure. |
| **A53-H02 — HIGH** | T-P-01…T-P-05 | Device/network context is collected but no approved operator/region/band/SIM/APN scope or fixed test endpoint is specified. | User defines supported contexts; test plan distinguishes unsupported coverage/configuration from MEILIS regression. |
| **A53-H03 — HIGH** | T-P-05 | “Both directions if the approved use case requires it” leaves the mandatory mobile-Internet PASS criterion conditional. | Define the required data-transfer scenario and integrity/result oracle. |
| **A53-H04 — HIGH** | T-P-08 | The A-04 baseline requires Bluetooth data transfer, but V2 gates the test on an approved peer/profile list that does not exist. | User selects the minimum profile or a profile-neutral test contract; do not infer audio/profile support. |
| **A53-H05 — HIGH** | T-P-09/T-P-10 | Sleep/wake and service restoration states are broad; safety/energy measurements lack an approved test protocol and acceptance boundary. | Define states and measurement method; user reviews limits after physical baseline data. |
| **A53-H06 — HIGH** | T-L-06…T-L-10 | Package trust, permissions, retention, recovery route and protected inventory are dependencies, not yet stable test fixtures. | Freeze only the prerequisite policies/test identities needed for the acceptance campaign; maintain unselected implementation choices. |
| **A53-H07 — HIGH** | §§3, 5, 6, 10 | Cards do not define a shared test-fixture bundle, reset/cleanup, log retention/redaction, clock source or repeatability campaign. | Version test scripts/corpora/fixtures and specify evidence retention/privacy and repetitions. |
| **A53-H08 — HIGH** | §§4–5, 10 | Tests are mostly isolated. No integrated workload demonstrates all required phone services with canvas, storage, radio coexistence and memory pressure simultaneously. | Add a staged integration scenario and measure unique memory, wakeups, service health and data integrity on the exact profile. |
| **A53-H09 — HIGH** | Q-00 | Q-00 fixes `systemTier=Lite` and varies presets/templates, but A-03 also makes `systemTier` editable; compatible combinations and post-install transition behavior are not enumerated. | Define the compatible-profile matrix and test changes to each axis without inventing how unsupported hardware becomes capable. |
| **A53-M01 — MEDIUM** | T-L-02/T-L-03 | Canvas steps and touch targets are “predefined/agreed” but no common input script is included. | Supply a versioned interaction script and expected observations; numeric latency remains a separate decision. |
| **A53-M02 — MEDIUM** | T-L-05/T-L-06 | File formats, package test corpus, transaction guarantees and uninstall data-retention policy are unresolved. | Define synthetic test corpora and expected data policy before final test execution. |
| **A53-M03 — MEDIUM** | T-P-03/T-P-06 | Contacts and audio cases have logical operations but no complete source/route matrix. | Define synthetic contact set, route names and test signal when relevant policies/equipment are available. |
| **A53-M04 — MEDIUM** | §3/Q-00 and §8 traceability | The traceability table links requirements to tests, but compatible `installPreset`/`personaTemplate` combinations and system-tier change cases have no enumerated matrix. | Maintain an explicit matrix as profile schema emerges; do not treat every theoretical combination as hardware-qualified. |
| **A53-L01 — LOW** | Document terminology | `BLOCKED` is both an overall campaign result and a reason attached to `NOT TESTED`; implementers may record these inconsistently. | In a later revision, store test-result status and block reason as separate fields. |

## 9. What A-05.1 findings were resolved?

**Resolved at document-structure level:** AUD-09’s evidence-source matrix; the overall result precedence in AUD-02; addition of a direct protected-component test family for AUD-01.

**Partially resolved:** AUD-01 through AUD-08 and AUD-10 as detailed in Section 7. V2 added test IDs, field structure, evidence boundaries and blockers, but did not make their tests fully runnable or thresholds user-approved.

## 10. Open user decisions (do not repeat A-03/A-04)

A-03/A-04 remain `USER_APPROVED`; no re-approval is requested. Remaining user decisions for an acceptance-ready A-05 include:

1. Define the protected-component list and ordinary-user actions for T-L-09.
2. Select supported operator/region/band/SIM/APN contexts for cellular qualification.
3. Decide the minimum Bluetooth data-transfer profile(s) and whether any audio profile is part of the baseline.
4. Define the mobile-Internet data scenario and whether both upload and download are required.
5. Decide the method for identifying forced/advertising software from an approved image inventory.
6. Approve severity/transient-error handling and test duration/repetition policy.
7. Define safe charging, temperature and energy measurement method; set numeric thresholds only after baseline evidence.
8. Define the local test corpus/app set, package trust/test signer and user-data retention policy.
9. Define supported sleep/wake modes and which services/features must recover in each.
10. Specify the integrated workload used to verify simultaneous local and phone operation.
11. Decide backup/export and data-recovery guarantees beyond the broad A-04 recovery requirement.
12. Confirm what must be verified when `systemTier` changes after installation, while preserving A-03 independence and compatibility rules.

No question here reopens the A-04 mandatory feature list. A decision about thresholds, BT profiles, supported networks or protected components must be recorded explicitly before it is treated as a test requirement.

## 11. Conclusion

**AUDIT_PASS_WITH_BLOCKERS.** V2 materially improves A-05.1 and supplies a strong, traceable test-card framework. It does **not** yet let an independent specialist execute all required cases and produce an unconditional qualification decision: zero cards are fully reproducible today, 14 are partial outlines, and eight are blocked on explicit inputs.

The document must remain `PROPOSED`. No test was run and no support claim follows from this audit.

