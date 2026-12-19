# MEILIS — semantic consistency matrix, Stages 05–13

**Date:** 2026-12-10  
**Status:** `AUDIT RECORD — NO NEW RUNTIME CONFORMANCE CLAIM`  
**Scope:** authoritative written contracts and their stated host-only evidence boundaries.

## 1. Outcome vocabulary and UI eligibility

| Meaning | Stage 05 | Stage 08 / 09 | Stage 10 | Stage 11 | Stage 12 | Required UI result |
|---|---|---|---|---|---|---|
| immediate durable-looking fixture publication | `COMMITTED` | Storage vocabulary only | not produced | `COMMITTED` | `COMMITTED` internal fixture path | only status eligible for immediate saved UI |
| pre-publication refusal | `NOT_COMMITTED` | `NOT_COMMITTED` | not produced | `NOT_COMMITTED` | `NOT_COMMITTED` internal fixture path | non-success |
| I/O-phase indeterminacy | `UNCERTAIN` | distinct non-success | ticket source | non-success/read-only | ticket source/non-success | never saved, never automatic retry |
| candidate observed after fresh recovery | not named | deliberately absent | `RESOLVED_COMMITTED` | consumed semantic status | `RESOLVED_COMMITTED` after v2 validation | only reopened validated value may show currently saved |
| prior/noncandidate observed | restart prior possible | deliberately absent | `RESOLVED_NOT_COMMITTED` | consumed semantic status | `RESOLVED_NOT_COMMITTED` with validated prior only | non-success |
| corrupt/ambiguous recovery | `CORRUPT_OR_READ_ONLY` | non-success vocabulary | `UNAVAILABLE_READ_ONLY` | `READ_ONLY` / unavailable semantic input | `UNAVAILABLE_READ_ONLY` | no record disclosure or writable state |

**Compatibility conclusion:** names differ only where Stage 08's generic control-plane vocabulary and Stage 10/12's recovery-specific vocabulary have deliberately different layers. No document permits `UNCERTAIN`, `NOT_COMMITTED`, prior recovery or read-only recovery to become saved-success.

## 2. Validation and disclosure order

| Boundary | Mandatory order | Audit result |
|---|---|---|
| SPIC-1.0 | envelope/length → generation/revocation → route/availability/policy/time/quota/cancel → dispatch | specified, not runtime implemented |
| Stage 05 | capability/draft validation → publication phases → restart selection | bounded fixture only |
| Stage 10 | ticket/grant/session/digest/length validation → recovery outcome | bounded fixture only |
| Stage 11 | envelope bounds/magic/kind/ID/revision/checksum/UTF-8 → migration/export/UI | bounded fixture only |
| Stage 12 | authority/session/ticket → medium validity → envelope validation → candidate comparison → record disclosure/UI | bounded fixture only |

**Compatibility conclusion:** Stage 12 strengthens rather than relaxes Stage 10/11: recovered bytes are validated before ticket-match success is exposed. A future integrated contract must preserve this order and declare how generic SPIC status precedence maps to Storage outcomes.

## 3. Authority semantics

| Property | Contracted scope | Non-claim retained |
|---|---|---|
| attenuation and revocation | Stage 05/11 fixtures; SPIC logical capability model | fixture handles are forgeable; no Kernel enforcement |
| fresh-session recovery | Stage 10/12 ticket scope | no durable ticket store or OS restart identity |
| object scope | one bounded fixture object/record | no namespace, principal identity, app isolation or quota |
| Security ownership | SPIC requires fail-closed sensitive-service handling | no independent Security process/policy implementation |

## 4. Deliberately unresolved mismatches (not defects)

1. Stage 05, 10, 11 and 12 intentionally use separate private models rather than a shared production abstraction.
2. Stage 09 does not implement Stage 10/12 `reopen/query`; its partial acceptance remains unchanged.
3. Host process “restart” is not SPIC process recovery, OS restart, QEMU restart or medium recovery.
4. The `MAPP` envelope, two banks, checksums, ticket layout and 256-byte limits are fixture bounds—not selected production formats or limits.
5. There is no mapping from a logical record to a filesystem, block device, MEILFS01 object, encryption key, backup or migration rollout.

## 5. Evidence integrity record

| Evidence | Authoritative accepted result | Current source/evidence check |
|---|---|---|
| Stage 10 v2 | `evidence/storage-reopen-query-2026-12-10-v2/accepted/` | retained separately; not relabelled as integration |
| Stage 11 | `evidence/app-data-record-contract-2026-12-10/accepted/` | copied-source integrity rechecked 2026-12-10: PASS |
| Stage 12 | `evidence/recovered-record-binding-2026-12-10/accepted/` | copied-source integrity rechecked 2026-12-10: PASS |
| ARMv7 canonical ELF | `system/virt-armv7/build/meilis.elf` | SHA-256 `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb` |

## 6. Required next discipline

Any future candidate must cite this matrix, state which unresolved mismatch it addresses, retain all other rows as non-claims, and publish a new acceptance plan before source changes. It must not treat this audit as approval for a runtime implementation.
