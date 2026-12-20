# MEILIS Lite Qualification V3 — independent audit

**Review:** A-05.6 / V3  
**Date:** 2026-12-01  
**Audit result:** **`AUDIT_PASS_WITH_BLOCKERS`**  
**Scope:** documentary engineering-specification review. No build, qualification test, network/RF action, physical-device action, installation, power-cut, or fault injection was performed.

> This is a separate, criteria-based second-pass review of V3, not an external third-party audit. The same OpenCode agent/session prepared V3 and this report; no independent human reviewer participated. The findings assess the text and its evidence boundaries and should not be represented as external certification.

## 1. Executive conclusion

V3 incorporates the recorded D-01…D-12 decisions without changing A-03/A-04, keeps the one overall MEILIS Lite qualification, makes D-02 explicitly deferred, and prevents untested/unsupported mandatory functions from passing. It does **not** make a Lite qualification campaign reproducible or executable to an unconditional result. The V3 readiness ledger itself identifies missing campaign contexts, test fixtures, permission oracles, recovery triggers, sleep/wake profiles, physical safety limits, and integrated combinations.

**Result: `AUDIT_PASS_WITH_BLOCKERS`.** The document is internally usable as a proposal and accurately exposes its blockers. It is not yet a complete acceptance standard. No tests or support claims are established.

## 2. Sources and identity

| Source | SHA-256 |
|---|---|
| V3 proposal reviewed: `MEILIS_LITE_QUALIFICATION_SPECIFICATION_V3_PROPOSAL.md` | `859fe3a547ca1212e68e36b8da239cfec0684704a8f863a788e0825e76997030` |
| User-decision record after append-only D-01…D-12: `MEILIS_USER_DECISIONS.md` | `c7455c61e51c355c59d723e04af31c6cc8c0bac4f0527eeaa05b159bf5ab0b0e` |
| V2 baseline: `MEILIS_LITE_QUALIFICATION_SPECIFICATION_V2_PROPOSAL.md` | `b67bb6a960da46c29c8d5a08f421bf58ef78be6deb3dfbbb5b707f30045a094c` |
| Historical A-05.3 audit (unchanged): `MEILIS_LITE_QUALIFICATION_V2_INDEPENDENT_AUDIT.md` | `f239595396f1d0e84fa6e136b0b861f764e57803a4c379088981744b8e189094` |
| V2 count reconciliation note | `33300465890a28591c3bc7a49c9ff5aef9d4716a07f88b433cdd9a2a7264d706` |

The A-03/A-04 portion of the user-decision record remains byte-for-byte unchanged: its pre-D-01…D-12 prefix has SHA-256 `b2f651d564b36b1802ed4b58b816b26da0a023722f780599275b181da54b506d`, matching the previously audited A-03/A-04 snapshot. New records were appended after it.

## 3. D-01…D-12 status and conformance

| ID | Recorded user status | Audit assessment |
|---|---|---|
| D-01 | `USER_APPROVED` | V3 uses A-04 protected categories and per-build protected/optional inventory; no mechanism is selected. |
| D-02 | `USER_DECISION — DEFERRED` | Correctly does not name a region, operator, network, band, SIM/APN, or lab. Dependent mobile-network cards remain blocked. |
| D-03 | `USER_APPROVED` | Profile-neutral Bluetooth transfer is conditional on independent feasibility review; no profile/audio support is inferred. |
| D-04 | `USER_APPROVED` | Both upload and download with synthetic-payload integrity are required; endpoint remains campaign-specific. |
| D-05 | `USER_APPROVED` | Versioned image manifest plus bounded independent sample; hash is not treated as proof of trust. |
| D-06 | `USER_APPROVED` | Four labels, critical invariants, predeclared repeats and preservation of results are represented. Detailed adjudication remains proposed/open. |
| D-07 | `USER_APPROVED` | Text protocol allowed; physical baseline/thresholds deferred; separate authorization required. |
| D-08 | `USER_APPROVED` | Synthetic fixture and identity/permission-matrix requirements are present; production format/security policy is not chosen. |
| D-09 | `USER_APPROVED` | Exact-profile implemented sleep/wake states only; `UNSUPPORTED` is not counted as pass. |
| D-10 | `USER_APPROVED` | Staged integration is represented by T-I-01; exact combinations remain unselected and blocked. |
| D-11 | `USER_APPROVED` | Normal restart preservation and local export are distinguished from power-loss durability. |
| D-12 | `USER_APPROVED` | New configuration revision and evidence binding; no automatic qualification inheritance; no reinstall is implied. |

## 4. A-04 coverage and test-state audit

### A-04 traceability

The V3 traceability table maps the one qualification gate and all mandatory phone groups:

- incoming/outgoing calls — T-P-01;
- send/receive SMS — T-P-02;
- contacts integrated with calls/SMS — T-P-03;
- supported mobile-network registration — T-P-04;
- call microphone/speaker/receiver routing — T-P-06;
- mobile Internet — T-P-05;
- Wi-Fi connection/data/reconnect/sleep-wake — T-P-07;
- Bluetooth connection/data/reconnect/sleep-wake — T-P-08;
- protected core and optional user control/no forced ads — T-L-09a–e and T-L-07;
- power/charging/shutdown/sleep-wake/recovery/thermal-energy — T-L-01, T-L-10, T-P-09/10.

Q-00 covers the single qualification gate and A-03 axes. A-03 gets a separate traceability table for `systemTier`, `installPreset`, and `personaTemplate`. The local-system cards remain tied to Stage 0.3 workload, and V3 labels their detailed acceptance as proposal text rather than silently promoting it to `USER_APPROVED`.

### V3 check count and present readiness

V3 inherits **21 functional cards** and Q-00, and adds **T-I-01**:

- 22 functional cards + Q-00 = **23 V3 checks**.
- Readiness ledger: **8 partial** (Q-00, T-L-01…05, T-L-09, T-P-07), **15 blocked**, **0 fully executable campaigns**.
- These are specification-readiness classifications, not test results. V3 correctly states that all actual test outcomes remain `NOT TESTED`.

### Result/status semantics

V3 separates test outcome (`PASS`/`FAIL`/`NOT TESTED`), blocker reason/state (`BLOCKED`), and feature capability (`SUPPORTED`/`PARTIAL`/`UNSUPPORTED`/`UNKNOWN`). A confirmed unsupported mandatory feature cannot pass; `UNKNOWN` remains not tested. No evidence is promoted to PASS.

## 5. A-05.3 arithmetic reconciliation

The historical audit says **21 functional cards plus Q-00 = 22 checks**. Its enumerated partial set is Q-00 + T-L-01…05 + T-P-01…07 + T-P-09:

- partial functional cards: 5 + 7 + 1 = **13**;
- Q-00 partial policy check: **1**;
- partial checks total: **14**;
- blocked functional cards: T-L-06…11 (6) + T-P-08 (1) + T-P-10 (1) = **8**;
- all checks: 14 + 8 = **22**.

There was **no arithmetic error**. The terminology “14 partial and 8 blocked cards” can be read as if the counts were for functional cards only; in fact those totals count Q-00 as a check. The functional-card-only distribution was 13 partial and 8 blocked. The separate reconciliation note records the evidence. The historical A-05.3 audit was not edited.

## 6. Findings

| ID / severity | Exact location | Evidence | Consequence | Required correction / gate |
|---|---|---|---|---|
| **V3-AUD-H01 — HIGH** | V3 §13.1 D-02; §15 T-P-01…T-P-05; T-P-01…05 preconditions | D-02 is explicitly `DEFERRED`; no region/operator/band/SIM/APN or test network is selected. | Calls, SMS, contacts-to-phone actions, registration, and mobile-data acceptance cannot produce campaign PASS without a later context. A-04's requirements remain mandatory. | Keep these cards `BLOCKED`/`NOT TESTED`. Before a campaign, define a safe exact context and evidence oracle without converting D-02 into approval by implication. |
| **V3-AUD-H02 — HIGH** | T-P-08 §§5/13.1; §15 | D-03 approves a profile-neutral baseline only if an independent reviewer finds it unambiguous; V3 does not specify the concrete profile-neutral transfer contract or compatible peer setup. | Different testers could implement “profile-neutral transfer” differently; Bluetooth baseline cannot yet pass reproducibly. | Specify the minimal neutral transport/test-peer contract and independently review that it does not imply a Bluetooth profile. If it cannot be made neutral, retain the blocker; do not infer A2DP/HFP/HID. |
| **V3-AUD-H03 — HIGH** | §2.3 and T-L-11 | Critical/major/minor/informational operational meanings are marked as V3 proposal. The repeat rule preserves runs, but campaign disposition after a recoverable transient/repair is not fully defined. | Two reviewers could disagree whether a campaign with an initial failure and a later successful run can qualify. | Define a versioned per-campaign adjudication rule before testing, preserving initial and retest records. Do not invent numeric repeat counts or erase failures. |
| **V3-AUD-H04 — HIGH** | T-P-09/T-P-10; §§13.1 D-07, 15 | D-07 deliberately defers thresholds until a safe, separately authorized physical baseline. | V3 cannot objectively PASS the “no dangerous heat/anomalous energy” requirement today; no physical evidence exists. | Retain T-P-10 as `BLOCKED` for acceptance. Later require a reviewed safe protocol, baseline evidence, user review of limits, and separate physical-test authorization. |
| **V3-AUD-H05 — HIGH** | T-L-08; §§13.2, 15 | D-08 approves fixture governance but does not choose threat model, rights vocabulary, or expected allow/deny decisions. V3 describes a fixture schema, not a populated fixture set/matrix. | Isolation, permission denial, and revocation tests lack an objective oracle and cannot pass. | Create/version the synthetic fixture set and permission matrix from an approved policy before testing. Keep architecture and security mechanisms unselected. |
| **V3-AUD-H06 — HIGH** | T-L-09; §§13.1 D-01/D-05, 13.3, 15 | The per-build manifest and independent sample verification are required, but no actual build manifest or sampling procedure exists. | Protected/optional and forced-software checks cannot be executed against a named image; PASS cannot be claimed. | Supply exact-build manifest, ordinary-user test identity, reproducible independent sample procedure, and privacy-safe evidence for each campaign. No protection/signing technology is selected. |
| **V3-AUD-H07 — HIGH** | T-L-06/T-L-10; §§13.1 D-11, 15 | D-11 approves normal restart cases and local export but leaves the implementation's commit point, transaction semantics, exact recovery path, and safe fault triggers open. | Data preservation/export PASS criteria remain implementation-dependent; power-loss durability is explicitly not proven. | Define commit semantics and exact non-destructive test cases for the implementation; retain separate authorization for destructive or power-loss tests. |
| **V3-AUD-H08 — HIGH** | T-I-01 §13.4; §15 | D-10 approves a staged method but not the actual pairwise/integrated combinations. T-I-01 requires those combinations to be preselected and justified. | The Legacy First co-existence workload is not executable or a PASS oracle yet; isolated card success does not replace it. | Select and justify a campaign-specific combination list after exact profile/fixtures exist; define service-health/data-integrity observations without inventing numeric budgets. |
| **V3-AUD-M01 — MEDIUM** | Q-00; §13.5; §15 | V3 requires a compatible profile matrix and tier-transition checks, but the profile schema/compatibility matrix is not available. | Q-00 remains partial; the full set of compatible axis combinations and affected tests cannot be independently enumerated. | Supply the matrix with the profile schema; verify tier change revisions and evidence binding. Do not infer universal compatibility or device capability. |
| **V3-AUD-M02 — MEDIUM** | T-P-07; §15 | Wi-Fi access-point/security/peer and exact profile context remain campaign-specific; readiness is correctly only `PARTIAL`. | A generic method is not a reproducible test fixture, and a virtual link cannot prove physical Wi-Fi. | Version a safe per-campaign AP/peer/test-corpus profile and preserve exact hardware evidence before PASS. |
| **V3-AUD-M03 — MEDIUM** | §§1, 4, 8 traceability | V3 distinguishes the general A-04 local-system gate from detailed Stage 0.3-derived local cards; those detailed acceptance operations remain proposals. | Readers could otherwise mistake the local-card scope for an exact product decision approved by A-04. The provenance note reduces but does not eliminate later acceptance review. | Preserve the provenance distinction; before adopting V3 as a standard, review/approve the local test workload and scripts without weakening A-04. |

No finding justifies changing A-03/A-04, selecting a technology, or changing the `USER_DECISION — DEFERRED` status of D-02.

## 7. Safety, scope, and evidence checks

- The one overall Lite result and all mandatory A-04 phone/power functions are retained.
- D-02 is not converted into an approved network or region.
- No Bluetooth profile, phone, operator, architecture, language, package format, cryptography, or security mechanism is selected by this audit.
- No numerical threshold is invented.
- QEMU/emulator evidence is not substituted for physical phone/radio/power evidence.
- No test result or support claim is asserted. No test, build, install, RF activity, physical measurement, flash/unlock, power-cut, or fault injection was run.
- A-03/A-04, V2, A-05.1, A-05.3, ADR/MAD, and historical reconciliation records remain unchanged.

## 8. Verdict

**`AUDIT_PASS_WITH_BLOCKERS`.** V3 is a coherent, traceable proposal that preserves approved product decisions and visibly blocks the deferred or evidence-dependent cases. Its own readiness ledger is accurate in treating the affected tests as partial or blocked, not passed. The findings above prevent V3 from being used as an unconditional acceptance standard or issuing `QUALIFIED` until the named campaign-specific policies, fixtures, contexts, and evidence exist and the remaining proposed rules are reviewed.

This audit is a substantive second-pass review, but it is not external certification or a third-party audit.
