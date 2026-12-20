# MEILIS — security and authority model

**Stage:** 0.6 architecture decision preparation  
**Date:** 2026-12-01  
**Status:** proposed security architecture for review. No kernel, capability ABI, trust chain, key policy or app sandbox is implemented or approved by this document.

## 1. Security objective and trust limitations

MEILIS security should constrain what software may do, make grants understandable and revocable, preserve local data and expose uncertainty. It does not claim absolute security, proof from a language, or trust from a package signature alone.

**External trust facts:** SoC Boot ROM, OEM loader, secure monitor/fuses, board wiring, silicon, modem firmware and proprietary drivers are outside MEILIS ownership. A locked loader can refuse MEILIS; an unlocked but unverifiable path may run MEILIS without verified-boot assurance. A measured CPU family does not authenticate the device tree or device identity.

### Protect and defend

| Protected asset | Threats relevant to legacy mobile systems |
|---|---|
| Boot and update integrity | Locked/unknown vendor policy, compromised loader, wrong board profile, rollback/key loss, interrupted update. |
| User workspace/documents and app data | Malicious app/service, parser confusion between `.meilis` data and package, corruption/power loss, accidental update deletion. |
| Device authority | Driver requests excessive MMIO/IRQ/DMA, stale handle after restart, forged profile, app or Mind attempts to activate a driver. |
| Confidential data | Unauthorized file/network/camera/microphone/location access, weak pairing, leaked debug logs or backup keys. |
| Availability and integrity | Memory/CPU/storage exhaustion, unbounded queues, interrupt storm, DMA corruption, crash/restart loops, battery/thermal limits. |
| Supply chain | Compromised seed compiler, build inputs, signer or repository; self-hosting mistakenly treated as compiler proof. |

Physical attacks, malicious silicon, covert vendor backdoors, side channels and absolute prevention require a separately agreed threat model. Old OEM firmware may itself be unsupported or unverifiable.

## 2. Proposed authority hierarchy

```mermaid
flowchart TB
  ROOT[Hardware ROM / OEM trust state — external]
  BOOT[Permitted MEILIS loader + image/profile verifier]
  POLICY[Bounded bootstrap policy / exact profile + trust status]
  K[MEILIS Kernel enforcement: address spaces, handles, IRQ, memory, IPC]
  CORE[Core supervisor / lifecycle coordinator]
  SEC[Security policy service / consent / audit]
  DF[Driver Framework]
  DRIVER[Driver domain: only granted MMIO / IRQ / DMA / power]
  RT[Runtime / Package service]
  APP[Application sandbox]
  EXP[Experience / consent UI]
  MIND[Optional Mind — read-only evidence + intent]
  STORE[Optional Store/repository]

  ROOT --> BOOT --> POLICY --> K
  K --> CORE
  K --> SEC
  K --> DF
  CORE --> SEC
  CORE --> DF
  DF --> DRIVER
  SEC --> RT
  RT --> APP
  SEC --> EXP
  EXP -->|user consent| SEC
  MIND -. suggestion / intent only .-> CORE
  STORE -. untrusted catalog input .-> RT
```

This graph is a **policy proposal**, not a one-component/one-process prescription. Trust in `ROOT` is inherited from the device and can be marked `unknown/unverified`; signing a MEILIS image does not repair an untrusted upstream chain. A profile is bounded data: it can describe resources/status but cannot by itself insert executable code or broaden Kernel-enforced authority.

### Proposed responsibilities

- **Kernel — enforcement, not user policy:** isolate address spaces; validate object handles and rights; enforce memory/CPU/device/IRQ/IPC boundaries; apply resource quotas; reject unauthorized syscalls. It must not depend on Mind, Store, cloud or Experience to enforce a denial.
- **Initial bootstrap — minimum authority:** starts the first Core/Security/Driver Framework domains with a bounded policy derived from a verified loader/profile or a clearly marked unverified recovery path. Exact bootstrap root, default-deny rules and rescue account require an ADR.
- **MEILIS Core — orchestration:** manages service lifecycle/session/health and coordinates requests. It cannot invent rights beyond its own delegated capabilities.
- **Security service — policy/consent/audit:** maps identity, user choices and profile policy to allow/deny/limit decisions, with a record of actor, requested object, scope, reason and outcome. It cannot weaken Kernel checks or grant itself additional authority.
- **Driver Framework — controlled device grants:** validates driver identity/profile, requests a bounded resource set, stages startup, monitors health and revokes resources on failure.
- **Runtime/Package — application boundary:** validates ABI/profile, shows permissions before install, stages signed artifacts and starts apps with only the declared/approved grants.
- **Experience — user-visible consent and status:** shows meaningful device/app permissions and unsupported/unknown states. UI is not a security authority merely because the user interacts with it.
- **Mind — advisory, optional:** can summarize selected diagnostic evidence or submit a typed proposed intent; cannot grant, sign, flash, run arbitrary shell/kernel code or bypass user/security policy.

## 3. Capability concept (proposal, not ABI)

A capability would be an **unforgeable reference to a particular object or service plus a bounded right set**. Candidate grants carry provenance and can be restricted by object, operation, range, direction, time/session, quota and expiry. The concrete object model, wire encoding and revocation algorithm remain open.

### Candidate capability classes

| Resource | Example rights that may be delegated | Non-negotiable boundary / open issue |
|---|---|---|
| Process/thread | create, start, stop, observe health, set bounded priority/budget | Only supervisor/authorized manager may create domains; app cannot set arbitrary scheduler priority. |
| Memory | map, read, write, execute, share, revoke a particular memory object/range | No arbitrary physical memory to apps; execute permission and DMA pinning are separately constrained. |
| IPC endpoint | send, receive, reply, subscribe to named event | Message length/rate/queue bounded; no ambient endpoint enumeration; handle generation protects against stale reuse. |
| IRQ/event | receive notifications for a specific interrupt source | IRQ source cannot be shared/acked arbitrarily; Kernel retains routing, masking and storm control. |
| MMIO/device | access an identified, bounded device resource through a driver API | Raw resource mapping is rare, profile-bound and auditable; userspace driver isolation does not contain DMA. |
| DMA/buffer | map a particular buffer to a particular device and direction | Require verified IOMMU/SysMMU requester coverage, bounce buffer or explicit trusted classification; otherwise mark function unsupported. |
| File/workspace | read, create, append, rename, delete, export a named object/subtree | Separate user data from executable package/system activation; enforce lifetime/backup policy. |
| Display/input | present surface, subscribe to a window/input stream, show consent prompt | Apps do not read raw global input/other apps' surfaces; screen capture and accessibility rights are scoped. |
| Network/radio | connect to a declared endpoint/profile or specific radio feature | Wi-Fi, Bluetooth, cellular, location and cross-device Connect are separate rights, not a single “network/root” grant. |
| Camera/microphone/location | access a named sensor/provider while foreground/session/purpose policy permits | Visible user state, revocation, hardware status and optional permissions; Mind has no implicit access. |
| Update/signing | verify, stage, commit or authorize a specific system update under a release role | Runtime app, Store client and Mind never receive release signing keys or a general boot-partition write grant. |

**Delegation proposal:** rights may only be attenuated when passed onward: a recipient cannot receive a broader object/range/right/quota than its delegator holds. Revocation should invalidate derived grants or rotate a generation/token, and notify dependants. The exact revocation semantics are high-risk because shared-memory mappings, DMA in-flight transactions and crashed drivers may outlive an ordinary process handle.

## 4. Driver and hardware authority

Driver isolation must be claimed per device, not from “runs in userspace.”

1. Hardware Foundation provides a versioned evidence record for exact model/revision/controller, boot state, MMIO/IRQ/clock/reset/power dependencies, firmware hashes/licenses, DMA address width/coherency and test status.
2. Driver Framework matches the profile and software ABI, verifies driver identity/provenance, requests the minimal capabilities and checks resource conflicts.
3. Kernel maps only required pages/resources, routes only approved IRQs and accounts DMA buffers. It never trusts a driver-provided raw address without checking it against the validated profile.
4. A driver without isolated DMA is either (a) constrained by verified per-requester IOMMU/SysMMU, (b) uses bounded bounce buffers/non-DMA path, or (c) marked explicitly trusted/unsupported. User-mode placement alone is not isolation.
5. Crash/timeout path revokes access, stops further IO when safe, protects dependent services and records a bounded restart/degraded mode. Not every physical controller can be reset safely without vendor documentation.

For GT-I9300, upstream DTs describe GIC/combiner, MCT, eMMC/SD host, FIMD/display, MIPI DSI/panel, Melfas touch, PMIC, audio and some radio/camera connections. This does not establish a MEILIS driver, exact physical revision, a complete per-master DMA isolation map, or firmware licensing. See [`MEILIS_BOOT_AND_HARDWARE_MAP.md`](MEILIS_BOOT_AND_HARDWARE_MAP.md).

## 5. Application authority and `.meilis`

### Proposed install/run lifecycle

`Discover → bounded parse → verify publisher/content/target → show requested rights → user/admin choice → stage transactionally → create constrained app domain → grant minimal capabilities → launch → monitor/revoke/recover`.

- A manifest may declare package identity/version, signer, target ISA/profile, Runtime/API level, dependencies, permissions and resource estimates. These fields are candidates, not a final schema.
- Parsing/opening an attachment must not execute it. Installation and system activation are distinct privileged actions.
- App-to-app communication is denied by default; a declared service capability, mediated file/document handoff or user consent can create a scoped channel.
- Apps receive service APIs, not raw MMIO, physical memory, modem control or unrestricted filesystem roots.
- App resource limits may include memory, CPU time, handles, IO and background activity; the policy, quotas and user-facing behavior remain unresolved.

### `.meilis` conflict

The archive records an earlier user-workspace/document intention and a later app-package request. ADR-015 and MAD-007 remain `PROPOSED/BLOCKED`, so this document does **not** select the typed-container proposal.

Choices still available:

1. `.meilis` for Workspace, distinct suffix/schema for app and system bundles.
2. One bounded outer container with mandatory `Workspace`, `Package` or `System` type, strict per-kind parser/trust and explicit install action.
3. Other naming/container split if it better separates data from executable content.

Regardless of suffix: Workspace is data-only; Package requires verified target/permission review; System image/update has a separate platform trust and recovery policy. Do not let a shared extension make a Workspace executable or a Package open as ordinary canvas content.

### Android APK compatibility

MAD-016 approves research only. APK metadata/import, app-porting tools, selected API compatibility and a complete Android runtime/framework are different work scopes. None is required for Lite boot or the native MEILIS ABI; no APK execution claim is made.

## 6. Boot trust, updates and recovery

| State | Meaning to report | Security consequence |
|---|---|---|
| **Verified/anchored** | A known firmware/root-of-trust chain authenticated the loader/profile/system image for that exact board and policy. | Stronger claim possible only after key ownership, validation, rollback and recovery are specified. |
| **Permitted but unverified** | An image can run, but upstream loader/signature/key state cannot be independently established. | Label unverified; reduce assurance claims and never imply hardware-root verification. |
| **Blocked** | OEM policy/boot path does not permit the MEILIS stage or required recovery evidence is absent. | Device is not a supported MEILIS OS target under this path; do not bypass or flash. |

Update policy should keep build, review, signing and runtime roles separate; verify offline; bind image to ISA, exact profile and version; preserve user data; define failure rollback only where a slot/loader actually supports it. Anti-rollback needs trustworthy monotonic state. Recovery bundles and key revocation/rotation must not depend on Store or network.

Cryptographic algorithms are not to be invented. Algorithm selection, certificate model, key custody, revocation, user data encryption, recovery keys and build-trust evidence require separate threat model and security ADR. Self-hosted compiler or a valid signature does not by itself prove a trusted build.

## 7. Failure and abuse cases

| Case | Required defensive outcome (proposal) | Remaining proof |
|---|---|---|
| Malformed DTB/profile/manifest or arithmetic overflow | Reject before allocation or MMIO; retain a recovery/report path. | Parser specification, fuzz/property tests and profile signing model. |
| App requests another app’s data/device | Deny; return explicit reason; audit sensitive denial/grant. | Object identity, namespace and consent UX specification. |
| Driver crash after DMA begins | Stop/revoke if hardware allows; fence/bounce/mark dependent feature degraded; never assume process kill stopped DMA. | Per-controller abort/reset and IOMMU/buffer model; exact silicon tests. |
| Security/Core service unavailable | Do not issue new sensitive grants; preserve safe local/recovery operations under bootstrap policy. | Bootstrap policy root and service dependency/availability contract. |
| Mind proposes a privileged action or driver | Convert to typed proposal; require same policy, signature, review and user confirmation as any other request. | Intent schema, logging, privacy budget and UI anti-confusion tests. |
| Package signature/key invalid or revoked | Refuse staging/activation; do not execute; preserve existing data/system slot. | Key hierarchy, offline revocation freshness and update rollback. |
| Memory/CPU exhaustion or restart loop | Enforce quotas/backpressure, stop optional work first, protect Core/recovery and preserve files. | Measured tier budgets, priority policy and OOM/recovery prototype. |
| Boot chain untrusted or denies MEILIS | Report `unverified` or `blocked`; do not claim verified boot or bypass vendor policy. | Exact SKU boot state and authorized restore/installation evidence. |
| Power failure during filesystem/update transaction | Recover to a consistent old/new state, or mount/export read-only and report failure. | Filesystem transaction design, fault-injection prototype and eventually physical eMMC. |

## 8. Questions for future user decisions / ADRs

- Accept the Kernel-mechanism / Core-supervisor division, or retain “Core” as an umbrella name with a distinct Kernel sub-boundary?
- Which authority object types, attenuation, transfer and revocation semantics are mandatory at first boot?
- May any legacy driver be explicitly trusted if no usable IOMMU/bounce path exists, or should the feature/device be unsupported?
- Which boot trust states are acceptable for a research preview vs. production/security claims?
- What data are Mind and Connect allowed to see, for what purpose, for how long, and how can users revoke access?
- Which `.meilis` suffix/container choice is understandable and safe for Workspace, Package and System artifacts?
- What are the app installation/signer trust, local offline install, update and recovery roles?
- What exactly does “full-smartphone” mean relative to capability-limited local Comfortable Lite?

## 9. Sources and relation to existing decisions

- [`MEILIS_SECURITY_DESIGN.md`](MEILIS_SECURITY_DESIGN.md), [`MEILIS_COMPONENT_BOUNDARIES.md`](MEILIS_COMPONENT_BOUNDARIES.md), [`MEILIS_RUNTIME_DESIGN.md`](MEILIS_RUNTIME_DESIGN.md), [`MEILIS_FORMAT_SPECIFICATION_PROPOSAL.md`](MEILIS_FORMAT_SPECIFICATION_PROPOSAL.md).
- [`MEILIS_ARCHITECTURE_DECISION_REVIEW.md`](MEILIS_ARCHITECTURE_DECISION_REVIEW.md) ADR-002, 011–016, 021–022; [`MEILIS_ARCHITECTURE_DECISION_REGISTER.md`](MEILIS_ARCHITECTURE_DECISION_REGISTER.md) MAD-007–013, 017–018, unchanged.
- [`MEILIS_KERNEL_RISK_REGISTER.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_RISK_REGISTER.md), [`MEILIS_KERNEL_SECURITY_MODEL.md`](../ARCHITECTURE/KERNEL/MEILIS_KERNEL_SECURITY_MODEL.md) — Stage 6.6 proposals, not adopted security decisions.
- [AOSP Verified Boot](https://source.android.com/docs/security/features/verifiedboot), [AOSP bootloader lock/unlock](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking), [AOSP app sandbox](https://source.android.com/docs/security/app-sandbox) — Android references, not MEILIS implementation contracts.
- [seL4 capability and verified-configuration documentation](https://docs.sel4.systems/projects/sel4/verified-configurations.html) — proof scope is configuration-specific and excludes some hardware/boot boundaries.
- [Linux DMA mapping](https://docs.kernel.org/core-api/dma-api-howto.html), [Linux MMIO](https://docs.kernel.org/driver-api/device-io.html), [Devicetree](https://devicetree-specification.readthedocs.io/en/stable/) — hardware-contract and risk-study references, not a Linux dependency.
