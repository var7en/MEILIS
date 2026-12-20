# MEILIS — first user decisions

**Stage:** 0.8 — first product-level decision set  
**Date:** 2026-12-01  
**Status:** discussion packet. It distinguishes existing user direction from open proposals; nothing is approved by being listed here.

## How to read each item

- **Already confirmed** repeats only a recorded user requirement or exact-scope `APPROVED` register row.
- **Proposal** means a research recommendation awaiting the user; it is not a decision.
- **Decision requested** states the bounded product question. Some items are included for confirmation of meaning, not to reopen an approved principle.
- Detailed ABI, code, tests, numerical budgets and hardware claims remain outside this packet.

## 1. Kernel and Core: separate mechanisms from supervision?

**Historical state:** Worklog uses “Core” broadly for processes/resources/services. C-06 and later Kernel designs propose Kernel as privileged mechanisms/enforcement and Core as a user-space supervisor. The source documents were not reconciled into one normative definition.

**Already confirmed:** MEILIS should own its kernel/platform as a strategic goal (MAD-002). No family, process layout or ABI is thereby approved.

**Proposal:** Reserve **Kernel** for CPU/memory/scheduler/IRQ/IPC/capability mechanisms and **Core** for service lifecycle/session/orchestration. If “Core” remains an umbrella product name, explicitly distinguish the two layers.

**Decision requested:** Which vocabulary/boundary should future specifications use?

**Options and consequences:**

- **Kernel mechanisms + user-space Core supervisor:** clear boundary and smaller named TCB; requires a startup/initial-authority design.
- **Core as umbrella, with Kernel mechanisms separately named:** preserves project language while requiring disciplined diagrams and terms.
- **Core includes an undifferentiated privileged foundation:** fewer names but retains C-06 ambiguity and makes failure/security ownership harder to review.

**Not included in this decision:** who launches Security, bootstrap capability contents, kernel family and syscall/IPC ABI; those require further design.

## 2. Three profile axes or one combined profile?

**Historical state:** Names were explicitly requested. MAD-005 approves the names only; MAD-006 and ADR-017 propose separating their meanings.

**Already confirmed:** Lite/Standard/Advanced are configurations in one ecosystem (MAD-004). The requested name sets are preserved (MAD-005).

**Proposal:** Use `systemTier` (resource/feature ceiling), `installPreset` (initial apps/setup), and `personaTemplate` (editable presentation defaults) as separate axes. “Kids” alone is not parental control.

**Decision requested:** Confirm the three-axis interpretation, or choose another naming relationship before designing schema/defaults.

**Options and consequences:**

- **Three independent axes:** composable and explicit; more UI/schema/migration work.
- **Two axes or one combined profile list:** simpler UI; risks mixing device capability with setup/appearance and confusing “Standard.”
- **Retire/rename one set:** fewer fields; changes historical names and needs explicit migration.

**Still open:** exact apps/defaults, whether choices are per-user or per-device, precedence, customization and guardian controls.

## 3. What does `.meilis` mean to a user?

**Historical state:** earlier documents use `.meilis` for Workspace; later request includes an application Package. MAD-007 remains `BLOCKED`; MAD-017 and ADR-015 are proposals. Stage 6.6 K-DEC-005 preferred Workspace-only, but it does not settle the later conflict.

**Already confirmed:** the magnetic workspace remains an important product concept; package opening must not silently execute code.

**Proposal:** Separate Workspace data from Package/System trust and actions under every naming option.

**Decision requested:** Choose only the high-level naming/association direction.

**Options and consequences:**

- **`.meilis` Workspace-only:** clearest document behavior; packages/system bundles need other names.
- **One typed `.meilis` family:** one familiar extension with validated Workspace/Package/System kinds; more parser and file-association complexity.
- **Separate suffixes with shared tooling:** clearer kind boundaries; more names and migration/UI paths.

**Still open:** container bytes, signatures, key lifecycle, format migration, permissions and system-update/recovery. The typed-container proposal is not approved.

## 4. Should software 2D be the baseline graphics fallback?

**Historical state:** Lite Graphics and Stage 0.5 describe software-first rendering and optional GPU as research proposals; ADR-020 remains `PROPOSED`. Linux Weston/DRM/Pixman/LVGL/Lima are comparison material, not selected MEILIS dependencies.

**Already confirmed:** no evidence establishes a MEILIS display or GPU driver; QEMU CLCD failure is not successful display output.

**Proposal:** Require a software-renderable basic canvas where a supported scanout path exists; make GPU acceleration optional and profile-specific. If scanout is unavailable, use a documented low-graphics/console recovery mode.

**Decision requested:** Confirm this baseline/fallback principle.

**Options and consequences:**

- **Software 2D required; GPU optional:** avoids excluding devices solely for missing GPU drivers; requires measuring old CPU, scanout and buffer cost.
- **GPU required:** may enable richer effects on some boards; excludes unsupported GPU/display/firmware profiles and increases dependency risk.
- **Console-only baseline:** smallest early engineering target; does not satisfy the proposed interactive Experience workload.

**Not decided:** framebuffer format, renderer/compositor API, buffer count, toolkit, driver, latency target or physical support.

## 5. What authority should MEILIS Mind have?

**Historical state:** optional/advisory Mind and no unlimited authority recur in user/project direction. ADR-022 is still `PROPOSED`; it covers the detailed Adaptive/Mind model, not an already implemented security mechanism.

**Already confirmed:** Mind must not gain unlimited access because it is AI; base boot/local work must not require it.

**Proposal:** Mind may summarize explicitly allowed evidence and submit typed intents. Ordinary Kernel/Security policy, signatures and user consent govern actions. No direct permission grant, signing key, driver activation, arbitrary shell, boot write or flash authority.

**Decision requested:** Confirm that advisory-only boundary; later define what user data/evidence it may access.

**Options and consequences:**

- **Advisory typed intents only:** smaller authority and clear review; fewer autonomous actions.
- **Narrow, individually authorized actions:** more convenience; needs exact action scopes, revocation, audit and anti-confusion tests.
- **Broad autonomous system access:** conflicts with the explicit no-unlimited-authority requirement and expands privacy/security risk; not recommended.

**Not decided:** on-device/cloud model, data retention, permitted context, logs and consent presentation.

## 6. Independence from Linux: what is already settled?

**Historical state:** older Lite docs recommend Linux + Buildroot for a near-term experiment. Stage 6.6 records a later direct user direction for an own Rust-based Kernel. Subsequent Stage 0 directions and the current constraint say not to treat Rust as selected and not to use Linux as the OS base.

**Already confirmed:** MEILIS is independent and Linux/another foreign kernel is not its product foundation (MAD-001); own kernel/platform is a strategic goal (MAD-002). Linux may still be studied as historical evidence/comparator.

**Decision requested:** None needed to re-approve independence. If useful, clarify what “from scratch” means for public hardware protocols and temporary development tools without weakening the product-foundation boundary.

**Options and consequences:**

- **Use public standards and external research while owning product implementation:** consistent with recorded direction; still requires explicit approval for any temporary compiler/tool dependency.
- **Historical rejected alternative — Linux as the shipped kernel:** not a current choice; it conflicts with the approved independent-product boundary.
- **Reject all public protocols/tools:** not required by the independence goal and could make real hardware support less feasible.

The first is a boundary clarification, not a decision to adopt Linux, Rust or another toolchain.

## 7. What does LEGACY FIRST approve?

**Historical state:** MAD-003 approves ARMv7-A / 512, 768 MiB and 1-GiB test classes, with ARM64/x86-64 following.

**Already confirmed:** old ARMv7 devices define the early pressure target; a 1-GiB GT-I9300 cannot qualify 512-MiB Lite.

**Decision requested:** None to restate priority. If needed, clarify that “test class” does not mean every phone in that class is supported.

**Options and consequences:**

- **Keep test classes as research buckets and require exact-profile qualification:** honest and device-specific; slower to make broad support claims.
- **Infer support from RAM/CPU family:** simpler marketing but unsupported by current evidence and risks conflating nominal specs with boot permission, drivers and usable RAM.

No numeric threshold, physical handset or comfort claim is approved by LEGACY FIRST.

## 8. Should local Lite and full-smartphone qualification be separate?

**Historical state:** Stage 0.3 distinguishes a local canvas/files/settings/app experience from a higher full-smartphone feature bar; ADR-027 remains `PROPOSED`. Connect and old Worklog descriptions mention phone and cross-device features, but no exact modem/radio/audio path is MEILIS-qualified.

**Already confirmed:** LEGACY FIRST is a priority, not proof that any old phone supports calls, SMS, Wi-Fi, Bluetooth or call audio. No broad compatibility claim is approved (MAD-021 is `REJECTED`).

**Proposal:** name and test a capability-limited **local Lite experience** separately from a **full-smartphone-qualified** profile.

**Decision requested:** Must all devices called “Lite” pass the full-smartphone feature bar, or can local Lite be useful with unsupported radio features reported separately?

**Options and consequences:**

- **Separate local and full-phone labels:** allows local work without a modem path while avoiding a phone-function promise; requires precise UI/support wording.
- **Require the full feature bar for every Lite device:** stronger phone promise, but may exclude legacy devices with closed or unsupported modem/firmware/audio paths.
- **Use an undefined general “Lite phone” label:** simplest wording but likely to be mistaken for calls/SMS/support.

**Unknown:** exact supported carriers/radio features, modem access, emergency-call and audio behavior; these require per-device evidence.

## 9. Is mandatory cloud operation acceptable?

**Historical state:** Worklog, Zero Vision and Lite workload call for useful local/offline operation; Mind/Connect/Store are optional in the base design. No cloud backend or service is implemented.

**Already confirmed:** local work should not depend on AI/network/Store; the present product direction is local-first. The Stage 0.1 register has no separate MAD row defining a cloud service contract.

**Decision requested:** No need to decide whether boot and local workspace require a cloud service; that dependency conflicts with the recorded local/offline principle. A later choice may define optional cloud features and data flows.

**Options and consequences:**

- **No mandatory cloud for boot, permissions, local documents or offline package verification:** preserves local operation; online sync/AI/catalog features must degrade gracefully.
- **Optional opt-in cloud services:** can add sync/remote features; requires privacy, consent, retention, pairing and account/recovery decisions.
- **Mandatory cloud for base operation:** would conflict with the current local/offline direction and make availability/account control external.

**Not decided:** whether optional cloud services will exist or what they may store.

## 10. How much control should users have over apps and settings?

**Historical state:** Worklog product principles support editable settings and removing nonessential user software. `MEILIS_PROFILE_MODEL.md` proposes presets/templates remain editable; service/app removal rules are not formally approved.

**Already confirmed:** user control and editable appearance are product principles; the UI names are not security classes.

**Proposal:** users can change appearance/settings and install/remove ordinary apps; protect only components required for boot, Security, storage integrity and recovery, with transparent reasons and a safe restore path.

**Decision requested:** Confirm the user-control principle and decide later which minimum system services are protected.

**Options and consequences:**

- **Editable apps/settings with a small protected system core:** preserves control while keeping boot/recovery intact; requires a clear dependency graph and uninstall/data policy.
- **Protect a broad base image from changes:** simplifies support but limits customization and app management.
- **Allow removal of all components:** maximum freedom but may make the system unbootable or remove permission/recovery paths.

**Not decided:** exact protected list, package manager, rollback, profile defaults or who can manage child/guardian accounts.

## 11. Decision summary

### Already confirmed; do not ask as if undecided

- Independent MEILIS product and own-kernel/platform strategic goal (MAD-001/002 scope).
- LEGACY FIRST priority and test classes (MAD-003 scope).
- One ecosystem with Lite/Standard/Advanced (MAD-004).
- Requested profile names and MEL/filesystem/compatibility research goals (MAD-005, 009, 014, 016 exact scopes).
- Mind cannot have unlimited authority; local/offline base work is a project requirement.

### Suitable for a first bounded discussion

1. Kernel vs Core terms and service ownership boundary.
2. Three independent profile axes.
3. High-level `.meilis` naming/association.
4. Software 2D fallback and optional GPU.
5. Advisory Mind and what data/actions need later review.
6. Local Lite vs full-smartphone qualification.
7. User control over ordinary apps/settings with a transparent protected core.

### Not a user choice yet

Kernel family, boot ABI/path, seed language/compiler, numeric memory budgets, driver placement, IPC protocol, filesystem, native ABI/runtime, cryptography, secure boot, update/recovery mechanism, exact phone and physical support all need the evidence listed in [`MEILIS_TECHNICAL_DECISIONS_BLOCKED.md`](MEILIS_TECHNICAL_DECISIONS_BLOCKED.md).

Recommendations in this packet remain recommendations. The user must explicitly approve any change through the project’s decision process; no implementation follows automatically.
