# MEILIS — Stage 02: minimum common-contract decision packet

**Date:** 2026-12-10  
**Status:** `USER_APPROVED — COMMON-CONTRACT SCOPE; STAGE 03/05 MODELS SEPARATELY ACCEPTED; NO PRODUCTION IMPLEMENTATION`  
**Purpose:** reduce the process/authority/storage blockers to the smallest dependency-ordered set of choices. This document creates no kernel, syscall, storage format, runtime integration or acceptance claim. It neither changes existing `APPROVED`/`PROPOSED`/`BLOCKED` records nor promotes the private N-01 experiment.

## 1. What is already constrained

| Area | Existing record that remains in force | What it does *not* decide |
|---|---|---|
| Product/platform | MAD-001/002/003: independent MEILIS, own platform direction, LEGACY FIRST | kernel family, implementation language, exact device or boot route |
| Profiles | A-03 | `systemTier`, `installPreset`, `personaTemplate` are independent; they are not authority classes |
| Protected components | A-04 / D-01 | protected/optional inventory is required; mechanism and administrator model remain open |
| Data recovery | D-11 | committed data survives defined normal restarts and local export is tested before destructive work; no power-loss guarantee follows |
| Error evidence | D-06 | critical data loss/corruption fails and repeats do not erase prior failures |
| Component direction | Component Boundaries / Unified Architecture (proposals) | Kernel mechanism, Core supervision, Security policy and Storage are distinct responsibilities; their contract is not approved |
| N-01 | N-01 proposal and graphical evidence | private note wire/recovery is not common storage, ABI, isolation, authority or durability evidence |

## 2. Minimum order

The first common implementation slice cannot safely begin from storage alone. Its contracts must be fixed in this order:

1. **Boundary and boot order** — name the enforcement owner and the unprivileged lifecycle owner.
2. **Authority lifetime** — define how a caller identifies a scoped resource and what happens after close/revoke/restart.
3. **Process/service lifecycle** — define states, ownership, quotas and observable failure outcome.
4. **IPC control plane** — versioned bounded request/reply/error/cancellation semantics, without prematurely choosing the bulk data path.
5. **Storage service transaction contract** — object namespace, principal/rights, explicit commit result, normal-restart recovery and export; no on-disk format selection yet.
6. **Common error/recovery vocabulary** — no false success, no silent retry beyond a declared policy, retained diagnostic outcome.

The kernel family, exact syscall register ABI, shared-memory/DMA path, filesystem family, encryption/key hierarchy and physical durability remain evidence-blocked technical selections. They must not be smuggled into this decision set.

## 3. Decisions requested

### C-01 — Kernel/Core/Security boundary

**Recommended option:** **A.** Kernel owns only privileged mechanisms and enforcement; Core is the first user-space supervisor; Security is a separate policy/consent/audit service that cannot override a Kernel denial.

| Option | Consequence |
|---|---|
| **A — recommended:** Kernel mechanisms; user-space Core supervisor; separate Security policy | Resolves C-06 ownership ambiguity and gives a reviewable startup DAG. Requires a small bootstrap authority contract. |
| B — Core remains a product umbrella but the same three technical boundaries are mandatory in every spec | Preserves terminology, but documentation must always distinguish the three boundaries. |
| C — one undifferentiated privileged Core | Smaller vocabulary but leaves TCB, failure and authority ownership ambiguous; not recommended. |

This does not choose microkernel, monolithic or hybrid placement.

### C-02 — Bootstrap and fail-closed authority

**Recommended option:** **A.** Kernel creates one constrained bootstrap-supervisor domain and gives it only the explicit startup capabilities; it starts Security before sensitive services. If Security is unavailable, recovery/console and already-safe local operations remain available, but new sensitive grants, package activation and app-data access are denied.

| Option | Consequence |
|---|---|
| **A — recommended:** constrained bootstrap root + fail-closed sensitive services | Provides a safe first boot/recovery path without granting ambient authority to Core. |
| B — Core may run all services before Security and reconcile policy later | Easier early bring-up, but creates an authority window and weakens permission claims. |
| C — no Core service until Security is fully healthy | Simplifies sensitive policy but risks losing local recovery/status when Security itself fails. |

Exact initial objects and boot-image trust are still separate contracts.

### C-03 — Capability and resource lifetime

**Recommended option:** **A.** Opaque, unforgeable handles refer to one object with explicit rights, bounds, generation and quota; delegation can only attenuate; close/revoke invalidates future use and yields a stable `REVOKED`/`STALE_HANDLE` result. In-flight shared-memory/DMA revocation stays unsupported until its separate contract exists.

| Option | Consequence |
|---|---|
| **A — recommended:** bounded handles, attenuation, generation invalidation | Gives U-12/U-14/U-18 an enforceable negative-test target while avoiding an unproven immediate-revocation promise. |
| B — identity/rights only, with no generation or revocation until later | Smaller early model but unsafe stale reuse and no credible restart/removal behavior. |
| C — ambient identities/path permissions | Familiar but contradicts least-authority direction and complicates delegation/audit. |

No choice here authorizes raw MMIO, DMA, all-filesystem access or an app “root” authority.

### C-04 — First lifecycle and IPC control contract

**Recommended option:** **A.** Supervisor-owned domains follow `created → starting → active → stopping → exited | faulted → reaped`; start/stop requires authority; bounded restart policy is per service; IPC v1 uses fixed-width versioned copied control messages with a declared maximum size, reply token, deadline, cancellation result and queue/backpressure error. Bulk/shared-page IPC is deferred.

| Option | Consequence |
|---|---|
| **A — recommended:** copied control plane first, bulk path deferred | Smallest inspectable contract; supports lifecycle, storage requests and negative tests without falsely claiming ARMv7 performance. |
| B — include shared pages/rings in v1 | May reduce copies but requires mapping, cache, ownership, crash and revocation semantics before the base model is proven. |
| C — direct in-process calls between system services | Fast for a prototype but provides no service isolation or restart contract. |

This defines a first safe scope, not the final IPC data plane or syscall ABI.

### C-05 — Initial application-data/storage service contract

**Recommended option:** **A.** A dedicated Storage service owns placement and transaction recovery. Callers receive a scoped workspace/object capability, not raw sectors, arbitrary paths or another principal's namespace. `commit` has only three externally visible terminal results: `COMMITTED` (durably acknowledged under the currently declared device contract), `NOT_COMMITTED` (rejected before publication), or `UNCERTAIN` (caller must reopen/query; it must not display saved). Normal restart must recover either the last committed state or a read-only/reportable recovery state. Local export is a separately authorized service operation.

| Option | Consequence |
|---|---|
| **A — recommended:** object/workspace capabilities + explicit three-result commit | Directly incorporates N-01’s no-false-save lesson while keeping the on-disk format open. |
| B — path-based shared filesystem API first | Familiar but requires global namespace, identity and traversal rules before basic data ownership is settled. |
| C — let each app place bytes in its own block area | Small initial code surface but prevents backup/migration/recovery policy and duplicates unsafe storage logic. |

This does not select MEILFS01 writability, journal/COW/log format, `fsync`/rename semantics, encryption, migration format, power-loss guarantee or physical eMMC support.

### C-06 — Required error and recovery observation

**Recommended option:** **A.** Every common contract returns a machine-readable status class (`OK`, `INVALID`, `DENIED`, `NOT_FOUND`, `CONFLICT`, `QUOTA`, `TIMEOUT`, `CANCELLED`, `UNAVAILABLE`, `REVOKED`, `STALE_HANDLE`, `NOT_COMMITTED`, `UNCERTAIN`, `CORRUPT_OR_READ_ONLY`) plus bounded contextual code. Only `OK`/`COMMITTED` permits success UI. Failures retain a bounded local diagnostic/audit event without user content by default.

| Option | Consequence |
|---|---|
| **A — recommended:** stable bounded status vocabulary | Makes refusal/recovery behavior testable across process, IPC and storage layers. |
| B — component-specific strings/errors | Faster locally but blocks interoperability and permits misleading success states. |
| C — automatically retry/recover until success | Hides uncertain writes and can duplicate effects; incompatible with D-06 and N-01 lessons. |

## 7. Approval record — 2026-12-10

The user explicitly selected the recommended option for all six decisions: **C-01A** separate Kernel/Core/Security boundary; **C-02A** constrained fail-closed bootstrap; **C-03A** generated attenuating handles; **C-04A** copied bounded IPC control plane; **C-05A** scoped Storage commit outcomes; **C-06A** shared bounded status vocabulary. The authoritative append-only record is [D-13](MEILIS_USER_DECISIONS.md).

This approval authorizes only the bounded common-contract scope. It permits copied/disposable conformance models, not production or QEMU runtime integration. The Stage 03 cross-contract model has separately accepted host/QEMU fixture evidence, while the narrower [Stage 05 Storage transaction/recovery model](MEILIS_STAGE_05_STORAGE_RECOVERY_SLICE.md) has host-only evidence; both remain within their documented limits and technical selections/gates are unchanged.

## 8. Explicitly deferred after these choices

- kernel family and driver placement; exact CPU/MMU/syscall-register ABI;
- bulk shared-memory, DMA and IOMMU/bounce policy;
- filesystem data structures, writable MEILFS01, cryptography, keys, migration bytes and package format;
- process count, scheduler algorithm, quotas and numeric memory budgets;
- user/package identity, signing/revocation keys, physical boot chain and update policy;
- physical device actions, fault/power-cut qualification and production publication.

## 9. First safe implementation after approval

With C-01…C-06 approved, the earliest allowed implementation would be a copied/disposable **contract conformance model**, not a production integration: two simulated domains, supervisor lifecycle transitions, attenuated handle/revocation tests, bounded copied request/reply, and a storage-service mock that exposes `COMMITTED`/`NOT_COMMITTED`/`UNCERTAIN`. It would not alter the canonical ELF, existing private N-01 writer, MEILFS01, Builder, user data or physical devices. A later separate approval and targeted acceptance plan would be required to turn any model into a QEMU kernel/service slice.

## 10. Sources reconciled

- `FOUNDATION/MEILIS_USER_DECISIONS.md` — A-03, D-01, D-06 and D-11.
- `FOUNDATION/MEILIS_ARCHITECTURE_DECISION_REGISTER.md` — MAD-001…003, MAD-012…015.
- `FOUNDATION/MEILIS_ARCHITECTURE_DECISION_REVIEW.md` — ADR-012, 013, 018, 019 and 021 are proposals only.
- `FOUNDATION/MEILIS_COMPONENT_BOUNDARIES.md` and `FOUNDATION/MEILIS_UNIFIED_SYSTEM_ARCHITECTURE.md` — proposed ownership/DAG.
- `FOUNDATION/MEILIS_SECURITY_AND_AUTHORITY_MODEL.md` — proposed capability/object/lifecycle principles.
- `FOUNDATION/MEILIS_TECHNICAL_DECISIONS_BLOCKED.md` — technical choices deliberately deferred for missing evidence.
- `UNFINISHED_TASKS.md` U-11…U-18 and `FOUNDATION/MEILIS_PERSISTENT_NOTE_SLICE_N01_PROPOSAL.md` — current gates and private N-01 limits.
