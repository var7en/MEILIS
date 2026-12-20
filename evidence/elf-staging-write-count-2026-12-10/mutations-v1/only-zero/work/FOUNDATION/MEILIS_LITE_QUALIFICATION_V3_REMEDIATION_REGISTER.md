# V3 audit blocker remediation register

**Stage:** A-05.6 remediation analysis  
**Date:** 2026-12-02  
**Status:** analysis and closure plan; no product decision or test authorization.  
**Audited source:** [`MEILIS_LITE_QUALIFICATION_V3_INDEPENDENT_AUDIT.md`](MEILIS_LITE_QUALIFICATION_V3_INDEPENDENT_AUDIT.md).

## 1. Classification key

- **A — Document-only:** exact wording, structure, status separation, or traceability can be corrected without a new decision or implementation choice.
- **B — Technical contract:** requires a bounded, implementation-neutral test/interface contract; does not itself select OS architecture or technology.
- **C — User decision required:** a new product/acceptance policy choice is necessary. Do not decide it on the user's behalf.
- **D — Hardware/campaign dependent:** exact device, build, network, peer, instrument, or separately authorized test campaign is required.

An item may have a primary group and secondary dependencies. `YES` under “Document-only closure” means the current gap can be fully closed by editing text alone; it does not mean later hardware evidence is unnecessary.

### Group assignment summary

The groups can overlap; the per-finding entry below records the primary class and secondary dependencies.

| Group | Findings | Interpretation |
|---|---|---|
| **A — Document-only** | No one of the eleven findings is fully closable by wording alone. | V4 corrects supplementary editorial inconsistencies (canonical evidence fields, version labels, status vocabulary, and separate blocker/outcome wording); those changes do not close a substantive V3 audit finding. V3-AUD-M03 is only partly addressed by provenance wording. |
| **B — Technical contract** | H02, H03, H05, H06, H07, H08, M01, M02 | Requires implementation-neutral transport, severity/retest, fixture, sampling, recovery, workload, profile-matrix, or campaign-template contracts. |
| **C — User decision required** | H01 (if reopening deferred context), H04 (later acceptance limits), H05 (expected permission policy), M03 (if local workload details become normative); H02 only if neutral transfer is infeasible and a profile choice is wanted. | No such decision is taken in this register. Existing D-01…D-12 scopes remain intact; D-02 stays deferred. |
| **D — Hardware / campaign dependent** | H01, H04, H06, H07, H08, M02 | Needs exact test context/build/device/instrumentation, safe recovery, or separately authorized campaign evidence. Documentation alone cannot create a hardware result. |

## 2. Findings — each original audit item kept separate

### V3-AUD-H01 — D-02 cellular context

- **Исходная формулировка:** “D-02 is explicitly `DEFERRED`; no region/operator/band/SIM/APN or test network is selected.”
- **Severity:** HIGH.
- **Раздел V3:** §13.1 D-02; §15 T-P-01…T-P-05; preconditions of T-P-01…T-P-05.
- **Почему проблема:** the mandatory call, SMS, contacts-to-phone, registration, and mobile-data cases cannot be run against an unspecified network context or independently produce a campaign PASS.
- **Затрагиваемое требование/решение:** A-04 calls, SMS, contacts integration, supported mobile registration, mobile Internet; D-02 is explicitly `USER_DECISION — DEFERRED`.
- **Зависимости:** exact test handset/profile, available service, test SIM/APN and safe endpoint; D-04 upload/download contract; T-P-06 also depends on call context.
- **Классификация:** primary **D**; future context selection is a new user decision **C**. D-02 must remain deferred until such a choice.
- **Можно ли закрыть без нового решения:** no, not for campaign execution or network support claims.
- **Можно ли закрыть только документально:** only the blocker/status wording; not the A-04 network test.
- **Что требуется:** keep all dependent tests `BLOCKED`/`NOT TESTED`; later, if a campaign is requested, define a bounded, safe, exact context without retroactively converting D-02 to approval.
- **Критерий закрытия:** a separately dated user decision names the campaign context; test fixtures/endpoints and safety conditions are recorded; no general support claim is inferred.
- **Остаточный риск:** even one successful region/operator/SIM does not establish support for another.

### V3-AUD-H02 — Profile-neutral Bluetooth baseline

- **Исходная формулировка:** “V3 does not specify the concrete profile-neutral transfer contract or compatible peer setup.”
- **Severity:** HIGH.
- **Раздел V3:** T-P-08; §§13.1 D-03 and 15.
- **Почему проблема:** “profile-neutral data transfer” is not yet a reproducible procedure/oracle; testers may accidentally assume a Bluetooth profile or different peer behavior.
- **Затрагиваемое требование/решение:** A-04 Bluetooth connection, data transfer, reconnection, sleep/wake; D-03 approves a profile-neutral baseline only if it is independently shown to be unambiguous. No profile/audio profile is approved.
- **Зависимости:** test peer capabilities, transport contract, fixture corpus, exact device/firmware; an independent review of the profile-neutral claim.
- **Классификация:** primary **B**; exact peer/device execution is **D**. If no neutral contract is technically possible, a new **C** decision would be needed to select a profile or keep it blocked.
- **Можно ли закрыть без нового решения:** the contract can be researched within D-03; selecting a named profile cannot.
- **Можно ли закрыть только документально:** a contract can be proposed and reviewed; functional Bluetooth operation cannot.
- **Что требуется:** define precisely what connection and bidirectional transfer observable constitute the baseline without naming a profile; identify compatible peer requirements; retain the independent feasibility gate.
- **Критерий закрытия:** two reviewers can independently apply the same procedure with the same peer/corpus contract and reach the same result without an unstated profile assumption.
- **Остаточный риск:** actual peer interoperability, firmware, sleep/wake, and physical radio behavior still require exact-device evidence.

### V3-AUD-H03 — Severity and repeat adjudication

- **Исходная формулировка:** “The repeat rule preserves runs, but campaign disposition after a recoverable transient/repair is not fully defined.”
- **Severity:** HIGH.
- **Раздел V3:** §2.3; T-L-11; §15.
- **Почему проблема:** preserving first and later runs is not enough to decide whether a transient failure followed by a successful run leaves the test/campaign failed, blocked, or eligible for another predeclared adjudication.
- **Затрагиваемое требование/решение:** D-06 approves four severity labels, per-test impact, predeclared repeats, preservation of every result, and immediate failure for specified critical invariants. It approves no retry count/duration or numeric error threshold.
- **Зависимости:** test-specific expected results, safe software/simulator triggers, recovery condition and build identity.
- **Классификация:** primary **B**. A change outside the approved D-06 scope (for example changing critical invariants or permitting a repeat to erase them) would require **C**.
- **Можно ли закрыть без нового решения:** a nonnumeric adjudication contract can be drafted within D-06; numeric retry limits or a different critical policy cannot.
- **Можно ли закрыть только документально:** policy structure can be documented; observed transient behavior cannot.
- **Что требуется:** define event/run/remediation identities, what counts as a new test instance, and a deterministic decision table for first failure, recovery, retest, and unresolved transient. Never delete or overwrite the first run.
- **Критерий закрытия:** two evaluators given the same sequence of run records reach the same test and campaign status; critical-event precedence is unambiguous.
- **Остаточный риск:** campaign-specific counts/timings and actual recovery behavior remain unmeasured.

### V3-AUD-H04 — Energy/thermal acceptance

- **Исходная формулировка:** “V3 cannot objectively PASS the ‘no dangerous heat/anomalous energy’ requirement today; no physical evidence exists.”
- **Severity:** HIGH.
- **Раздел V3:** T-P-09/T-P-10; §§13.1 D-07 and 15.
- **Почему проблема:** an observation without an approved baseline, safe method, and reviewed acceptance boundary cannot produce an objective PASS.
- **Затрагиваемое требование/решение:** A-04 charging, power, sleep/wake and no dangerous heat/anomalous energy; D-07 approves procedure preparation and a later baseline/review sequence, not measurements or thresholds.
- **Зависимости:** exact device, battery condition, charger/instrumentation, workload, stop/recovery criteria, safe baseline, later user review and separate authorization.
- **Классификация:** primary **D**; later numerical limit review is **C**. D-07 already establishes the process and must not be re-asked.
- **Можно ли закрыть без нового решения:** no for acceptance limits or physical measurement authorization; a text procedure can be improved safely.
- **Можно ли закрыть только документально:** no for an objective physical PASS.
- **Что требуется:** keep T-P-10 `BLOCKED` for acceptance; prepare only a non-operational safe-method checklist if needed; after authorized baseline, present evidence and candidate limits for user review.
- **Критерий закрытия:** reviewed safe protocol + exact-device baseline + explicit later acceptance limits + authorized physical test and evidence.
- **Остаточный риск:** thresholds apply only to the tested battery/device/build/environment; QEMU cannot close this item.

### V3-AUD-H05 — Synthetic fixtures and permission oracle

- **Исходная формулировка:** “V3 describes a fixture schema, not a populated fixture set/matrix.”
- **Severity:** HIGH.
- **Раздел V3:** T-L-08; §§13.2 and 15.
- **Почему проблема:** listing principals, objects, operations, and expected decisions does not define the actual fixture records or an authoritative allow/deny oracle.
- **Затрагиваемое требование/решение:** app isolation, permission denial/revocation, privacy and synthetic-only data; D-08 approves a versioned test-fixture/identity/retention specification, not a production permission architecture.
- **Зависимости:** synthetic corpus and identities; threat model, permission vocabulary, policy owner and expected-decision matrix; exact tested build.
- **Классификация:** primary **B**; approval of substantive rights/permission policy may require **C**. No security architecture or mechanism may be selected here.
- **Можно ли закрыть без нового решения:** fixture schema and synthetic data can be specified; expected grants/denials cannot be invented where policy is absent.
- **Можно ли закрыть только документально:** fixture specification can be created, but implementation behavior needs later safe test evidence.
- **Что требуется:** versioned synthetic fixture specification; explicit principal/object/operation rows whose expected values cite an approved policy; retention/export/cleanup/redaction and non-destructive reset rules.
- **Критерий закрытия:** every T-L-05…08 fixture is versioned/hashed, contains no personal data, and has an approved expected-result source; absent rows are explicitly blocked.
- **Остаточный риск:** a complete fixture does not establish that the implementation enforces the policy or contains DMA.

### V3-AUD-H06 — Protected inventory and independent image sample

- **Исходная формулировка:** “The per-build manifest and independent sample verification are required, but no actual build manifest or sampling procedure exists.”
- **Severity:** HIGH.
- **Раздел V3:** T-L-09; §§13.1 D-01/D-05, 13.3 and 15.
- **Почему проблема:** no exact build inventory exists to identify which items are protected/optional, and “bounded independent sample” lacks a reproducible selection/recording procedure.
- **Затрагиваемое требование/решение:** A-04 protected boot/security/package/basic-OS/recovery components, optional user control and no forced advertising; D-01/D-05 approve per-build manifest plus independent sample, not a signing/trust mechanism.
- **Зависимости:** exact image/build, package/service inventory, ordinary-user test identity, independent reviewer and UI/reboot evidence.
- **Классификация:** primary **D** for build-specific evidence; reusable sample method is **B**.
- **Можно ли закрыть без нового решения:** a bounded method can be documented within D-05; the exact manifest needs a concrete build.
- **Можно ли закрыть только документально:** the procedure/template, yes; the installed image and independent sample evidence, no.
- **Что требуется:** specify a reproducible nonnumeric selection method, evidence sources and discrepancy handling; generate a manifest for each future test build and keep the sample independent of the manifest author.
- **Критерий закрытия:** an independent reviewer can select/record a bounded sample, compare it with exact-build artifacts and installed inventory/UI, and reproduce the result with privacy-safe evidence.
- **Остаточный риск:** manifest/hash presence alone does not prove completeness, provenance, trust, or absence of all imposed software.

### V3-AUD-H07 — Committed data, recovery, and export

- **Исходная формулировка:** “D-11 … leaves the implementation's commit point, transaction semantics, exact recovery path, and safe fault triggers open.”
- **Severity:** HIGH.
- **Раздел V3:** T-L-06/T-L-10; §§13.1 D-11 and 15.
- **Почему проблема:** tests cannot objectively decide which records are committed or which recovery result is required without implementation-specific commit semantics and an exact recovery path.
- **Затрагиваемое требование/решение:** A-04 recovery; D-11 approves normal app/service/OS restart preservation and local export/backup, but does not approve power-loss durability, arbitrary-failure recovery, filesystem semantics, or fault injection.
- **Зависимости:** exact build/profile; commit acknowledgement semantics; synthetic data; export/backup verification; safe non-destructive trigger and recovery procedure.
- **Классификация:** primary **B**; exact recovery path is **D**. Any stronger user-data guarantee beyond D-11 would require **C**.
- **Можно ли закрыть без нового решения:** a protocol can be drafted without choosing a filesystem; stronger guarantees cannot.
- **Можно ли закрыть только документально:** criteria and test protocol can be specified; persistence/recovery behavior needs implementation evidence.
- **Что требуется:** define observable commit acknowledgement, known data hashes, normal restart cases, export/restore comparison and failure report; keep power-loss testing separate and unauthorized absent explicit scope.
- **Критерий закрытия:** an independent tester can distinguish committed/uncommitted synthetic data, reproduce the normal restart/export checks and determine the outcome without guessing filesystem semantics.
- **Остаточный риск:** no power-cut durability, flash endurance, or arbitrary crash recovery claim.

### V3-AUD-H08 — Staged integrated workload

- **Исходная формулировка:** “D-10 approves a staged method but not the actual pairwise/integrated combinations.”
- **Severity:** HIGH.
- **Раздел V3:** T-I-01 §13.4; §15.
- **Почему проблема:** T-I-01's PASS depends on a preselected combination list, but none exists; “selected and justified” alone is not a test plan.
- **Затрагиваемое требование/решение:** A-04 single qualification and mandatory coexisting phone functions; D-10 approves local baseline → individual radio cases → justified pairwise/integrated combinations, without numeric budgets.
- **Зависимости:** exact device/build/profile, fixture set, D-02 network context where relevant, safe power states, recovery, individual test outcomes.
- **Классификация:** primary **B** for dependency/risk-based combination selection; exact campaign is **D**.
- **Можно ли закрыть без нового решения:** a selection method can be documented under D-10; exact cases depend on device and service graph.
- **Можно ли закрыть только документально:** the plan can be defined, but actual coexistence PASS needs execution on the claimed profile.
- **Что требуется:** define a deterministic method to choose and justify combinations from A-04 service dependencies and Legacy First workload; identify gates, failure attribution and no numeric thresholds.
- **Критерий закрытия:** campaign plan lists exact ordered stages/combinations, inputs, expected observations and failure handling; then evidence is collected for exact profile.
- **Остаточный риск:** emulation cannot establish physical phone radio, power, or memory behavior.

### V3-AUD-M01 — Profile compatibility matrix and Q-00

- **Исходная формулировка:** “V3 requires a compatible profile matrix and tier-transition checks, but the profile schema/compatibility matrix is not available.”
- **Severity:** MEDIUM.
- **Раздел V3:** Q-00; §13.5; §15.
- **Почему проблема:** no exact list of compatible combinations or retest set exists, so Q-00 cannot enumerate all cases.
- **Затрагиваемое требование/решение:** A-03 axis independence/editability; D-12 revision/evidence binding and no inheritance. A-03 does not say every possible hardware/software combination is compatible.
- **Зависимости:** profile schema and compatibility policy; exact device/build/tier evidence.
- **Классификация:** primary **B**. A new user decision is not required unless a future schema would restrict A-03's approved scope.
- **Можно ли закрыть без нового решения:** yes, by deriving a compatibility matrix from a future profile schema without changing A-03.
- **Можно ли закрыть только документально:** the matrix can be specified; hardware capabilities still require evidence.
- **Что требуется:** define how compatible combinations are represented and how a `systemTier` revision invalidates/reassesses affected evidence; preserve the user ability to change axes without implied reinstall.
- **Критерий закрытия:** Q-00 iterates every schema-declared compatible combination and transitions and has an objective mismatch/no-inheritance oracle.
- **Остаточный риск:** a matrix does not prove that the declared device has the capabilities assigned to it.

### V3-AUD-M02 — Wi-Fi campaign profile

- **Исходная формулировка:** “Wi-Fi access-point/security/peer and exact profile context remain campaign-specific; readiness is correctly only `PARTIAL`.”
- **Severity:** MEDIUM.
- **Раздел V3:** T-P-07; §15.
- **Почему проблема:** scan/connect/data/reconnect/sleep-wake steps do not identify a reproducible AP/security/peer fixture for a specific campaign.
- **Затрагиваемое требование/решение:** mandatory A-04 Wi-Fi behavior. No network/security mode or hardware support was approved by D-01…D-12.
- **Зависимости:** exact device/firmware, safe AP and local test server, synthetic corpus, declared sleep/wake state.
- **Классификация:** primary **D** for exact campaign; reusable fixture fields are **B**.
- **Можно ли закрыть без нового решения:** template fields can be specified; a specific AP/peer campaign requires later scope and equipment.
- **Можно ли закрыть только документально:** not functional qualification; only the campaign template.
- **Что требуется:** version the AP/security/test-server profile, secret-redaction rules, signal/coverage preconditions, transfer corpus digest and reconnect states for each campaign.
- **Критерий закрытия:** a tester can recreate the named exact test setup; a physical pass still requires the exact handset.
- **Остаточный риск:** one AP/security mode does not imply universal Wi-Fi compatibility.

### V3-AUD-M03 — Local-workload provenance

- **Исходная формулировка:** “V3 distinguishes the general A-04 local-system gate from detailed Stage 0.3-derived local cards; those detailed acceptance operations remain proposals.”
- **Severity:** MEDIUM.
- **Раздел V3:** §§1, 4, 8 traceability.
- **Почему проблема:** A-04 requires the local-system gate but does not itemize every local operation; Stage 0.3's exact test content is a workload proposal, not automatically a separate `USER_APPROVED` requirement.
- **Затрагиваемое требование/решение:** A-04 local-system gate; Stage 0.3 workload; A-03 profile independence.
- **Зависимости:** traceability from each local test to its source; future approval of local acceptance scope if the proposed details are to become normative.
- **Классификация:** primary **C** for adopting additional local requirements as normative; **A** can preserve source/status labels.
- **Можно ли закрыть без нового решения:** the provenance distinction is already stated and can be made more explicit; adopting a specific local workload as binding requires user review.
- **Можно ли закрыть только документально:** provenance can be documented; product acceptance scope cannot be promoted by editing.
- **Что требуется:** keep A-04's general local gate authoritative and mark each Stage 0.3-derived acceptance detail as proposed until explicitly approved; do not weaken A-04.
- **Критерий закрытия:** every local test maps to its source and approval status; no Stage 0.3 hypothesis is presented as `USER_APPROVED`.
- **Остаточный риск:** the exact local acceptance workload may remain unresolved, preventing an unconditional qualification standard.

## 3. Supplementary document-only consistency fixes (not additional audit findings)

Inspection of V3 found these text/structure inconsistencies that can be corrected without new decisions or technology choices:

1. The traceability column header says “V2 section” inside V3.
2. §3 contains the expanded evidence-record fields, while §9 retains a shorter V2-era record string.
3. §2.2 and §14 use different vocabularies for optional-feature capability statuses.
4. T-I-01 §13.4 combines `NOT TESTED/BLOCKED` as if they were one status, contrary to §2.1's separate outcome and blocker fields.
5. T-L-06 retains generic fault-injection wording although D-11 explicitly does not authorize fault injection/power-cut work.

These are Group A/document-only. V4, if prepared, should correct only those editorial/control inconsistencies and preserve every D decision and all unresolved B/C/D dependencies. They do not close any of the eleven substantive findings by themselves.

## 4. Dependency summary and safe remediation order

1. **A/document-only:** normalize V3 headings, evidence-record schema, capability-status vocabulary and separate `NOT TESTED` outcome from `BLOCKED` reason; clarify D-11 non-authorization.
2. **B/technical contracts:** define Bluetooth-neutral procedure if feasible; severity/retest adjudication; fixture-manifest template and permission-policy input shape; commit/recovery observation protocol; integrated-combination selection method; profile-matrix schema; Wi-Fi campaign template.
3. **C/user-decision gates:** do not decide additional local product requirements or permission policy in the agent's name. If the technical work would alter D-01…D-12 or A-03/A-04 scope, stop for a new explicit decision.
4. **D/campaign gates:** exact network context (D-02 remains deferred), image/build manifest, physical battery/power baseline, Wi-Fi/BT peers and device-specific recovery require future campaign scope and explicit authorization.

No phase may translate documentation readiness into `PASS`, `SUPPORTED`, or `QUALIFIED`.
