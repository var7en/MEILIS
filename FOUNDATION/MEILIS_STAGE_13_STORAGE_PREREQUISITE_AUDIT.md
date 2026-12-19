# Stage 13 — Storage authority, binding and durability prerequisite audit

**Date:** 2026-12-10  
**Status:** `ACCEPTED WRITTEN PREREQUISITE AUDIT — NO API, FORMAT OR RUNTIME AUTHORIZED`  
**Authority:** D-13; D-15 §§1,4  
**Dependencies:** SPIC-1.0; Stages 05, 10, 11 and 12.

## 1. Purpose

This audit records the exact missing commitments between accepted private semantic fixtures and any proposal for real application persistence. It deliberately does **not** choose a filesystem, on-disk layout, IPC encoding, syscall, implementation language, Storage API, QEMU adapter or writable MEILFS01 route.

A Stage 05/10/11/12 result is evidence only for its serialized in-memory bounded fixture. No combination of these results establishes a production object namespace, Kernel-enforced authority, record-to-medium binding, disk durability or recovery across an OS reboot.

## 2. Mandatory future contracts, in dependency order

| Gate | Must be defined before implementation | Evidence required before promotion | Current state |
|---|---|---|---|
| G-01 principal and authority | Kernel-recognized principal, object scope, rights, attenuation, quota, expiry/revocation and audit ownership | Kernel/Security/Core/Storage review plus hostile-caller tests | private host semantic subset accepted; test handles are not Kernel authority proof |
| G-02 object namespace | Stable owner/workspace/object identity, creation/deletion rules, collision and reuse policy, privacy boundary | negative identity/reuse/concurrent-owner cases | private host semantic subset accepted; no production namespace or filesystem |
| G-03 record binding | Which canonical record bytes bind to which object revision, with revision conflict and compare rules | independent encoder/decoder and mismatch corpus | private host semantic subset accepted; no shared format/encoder or medium binding |
| G-04 Storage operation contract | Explicit operation surface, validation order, input/output bounds, statuses, idempotency, cancellation/deadline and no-side-effect rules | versioned contract plus conformance plan | private host semantic subset accepted; no common API/service or real time/cancellation |
| G-05 medium and transaction | Placement, atomic publication unit, descriptor/data ordering, checksum scope, device error model, flush/barrier semantics and read-only latch | fault injection over actual selected medium | private host semantic subset accepted; no selected medium, flush or durability proof |
| G-06 recovery | Crash/restart boundaries, scan/selection/conflict policy, rollback/roll-forward treatment and user-visible recovery UX | separate-process/OS/QEMU and later power-loss campaigns | private host semantic subset accepted; no crash/restart, scan, repair or durable-recovery proof |
| G-07 migration and backup | Version coexistence, rollout/rollback, retained compatibility, export/import, confidentiality, integrity and restore policy | migration/backup threat model and fault tests | private host semantic subset accepted; no actual migration, backup delivery, format or durable restore |
| G-08 resources and concurrency | Quotas, locking/serialization, fairness, cancellation side effects, write amplification and exhaustion behavior | concurrent hostile workload/resource tests | private host semantic subset accepted; no concurrent runtime, fairness or isolation proof |
| G-09 confidentiality | Key ownership, encryption boundary, metadata exposure, lock state, secure deletion and audit redaction | Security design and independent cryptographic review | private host policy subset accepted; no keys, encryption, confidentiality or secure-deletion proof |
| G-10 delivery qualification | Source provenance, versioned rollout, rollback, supported-device matrix and independent review | reproducible build/release plus hardware-specific campaign | private host manifest subset accepted; no release, supported-device, hardware or independent-review proof |

No lower gate may be inferred from completion of a higher-numbered gate.

## 3. Cross-component ownership constraints

| Component | Future responsibility | Prohibited shortcut |
|---|---|---|
| Kernel | enforce identity, object-capability lifetime and revocation mechanisms | deciding app policy, data placement or pretending test IDs are identities |
| Core | service lifecycle and declared dependency ordering | lending bootstrap/root authority to apps or Storage |
| Security | policy/consent/audit decision for sensitive classes and key-policy coordination | silently becoming app-data owner or overriding Kernel denial |
| Storage | placement, bounded transaction/recovery semantics and declared device contract | exposing raw paths/sectors or claiming durability beyond measured medium behavior |
| Application | own logical record semantics and present recovery truthfully | retrying `UNCERTAIN` automatically, inventing a saved state or retaining broad Storage authority |

`systemTier`, `installPreset` and `personaTemplate` are neither principals nor authority classes.

## 4. Immutable semantic obligations inherited by any future design

1. `COMMITTED` is the only immediate saved-success.
2. `UNCERTAIN` is terminal for the originating operation and must never trigger silent retry or retroactive UI success.
3. A later recovery observation may show saved state only after authority, object identity, integrity, version and record validation have succeeded in a new recovery context.
4. Invalid, stale, revoked, foreign, malformed, corrupt, ambiguous and resource-exhausted requests fail before dispatch or disclosure according to the future versioned precedence contract.
5. A recovery query has no write side effect unless a separately specified and user-visible repair operation is authorized.
6. Unknown schema/version/data is not silently downgraded, discarded, migrated or exported.
7. Backups, diagnostic events and user-visible errors must not disclose raw capabilities, keys or application content by default.

## 5. Entry criteria for a future bounded runtime proposal

A future proposal may begin only when G-01 through G-05 each have a separately reviewable contract, named owners, bounded acceptance matrix and explicit non-claims. It must then choose exactly one disposable target and keep canonical ELF, installed Builder/launcher, user/production data, MEILFS01 and physical devices outside scope until their own plan authorizes them.

## 6. Stop conditions

This audit does not authorize source changes outside documentation, a common Storage service/API, MEILFS01 writes, filesystem work, persistent Organizer data, processes/IPC, QEMU integration, disk images, device I/O, public release or hardware work. It does not change U-11, U-15 or U-12…U-18.
