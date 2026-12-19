# Stage 11 — private common app-data record / authority / migration contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED BOUNDED HOST-ONLY CONTRACT/MODEL — NO RUNTIME OR PRODUCTION STORAGE INTEGRATION`  
**Authority:** D-13 C-05/C-06; D-15 §§1,4  
**Dependencies:** Stage 05 private outcome model; Stage 10 bounded `UNCERTAIN → reopen/query` result; D-13 Storage ownership.

## 1. Purpose

This contract defines the smallest private record envelope and lifecycle needed to stop treating one note-specific writer as a future common app-data interface. It permits only a serialized host-model candidate for a single bounded Organizer-style record. It does **not** select a filesystem, an application ABI, an IPC wire format, a production identity system, or an on-disk MEILIS format.

The narrow question is whether a record owner can validate, version, migrate, export, and distinguish recoverable read-only/uncertain state without accidentally converting malformed input, unrecognized future data, or an uncertain write into a successful save.

## 2. Private record envelope

The candidate envelope has only these logical fields:

| Field | Required bound / rule |
|---|---|
| `magic` | exact private fixture marker `MAPP` |
| `schema_version` | positive integer; accepted readers support only v1 and v2 |
| `record_kind` | only private `ORGANIZER_NOTE` fixture kind |
| `record_id` | fixed 16-byte opaque test identifier, copied verbatim |
| `revision` | positive monotonic integer, maximum `2^63 - 1` |
| `payload` | copied UTF-8 bytes, 1…256 bytes; v1 uses `title\nbody`, v2 uses `title\nbody\nstate` |
| `checksum` | exact fixture checksum over canonical metadata and payload |

No paths, filenames, raw sectors, arbitrary field maps, executable content, capabilities, passwords, keys, or user identity are part of this boundary.

## 3. Authority and operations

The private model must use explicit generation-bearing test handles bound to one record ID and only these attenuable rights:

- `read` — validate/decode and obtain an immutable copied record;
- `write` — stage a bounded v2 record; it does not publish;
- `commit` — invoke the already bounded outcome surface;
- `export` — serialize a validated record into the same private envelope.

A handle may delegate only a non-empty subset of its rights for the same record ID. Parent revocation recursively closes descendants. A stale, revoked, foreign-record or insufficient-right handle refuses before parsing/publishing. Handles and IDs remain test-controlled and forgeable: this is not a capability-security proof.

## 4. Validation, versioning and migration

1. Validate length bounds, magic, kind, ID, revision, checksum, UTF-8 and exact field count **before** migration, draft mutation, export, or UI mapping.
2. v1 is read-only input. Valid v1 decodes to a semantic record and is deterministically migrated in memory to v2 with `state = "open"`; migration does not itself publish bytes.
3. Valid v2 decodes directly. A staged update must retain record ID and strictly increase revision.
4. Unknown/future versions, invalid UTF-8, checksum failure, unknown kind, malformed field count, oversize payload, zero/overflow revision and non-monotonic writes are `INVALID`/`NOT_COMMITTED`; none becomes a fallback record.
5. An export always emits canonical v2 bytes for an accepted record. Export does not publish or change revision.

## 5. Storage outcome and reopen relationship

Stage 11 consumes only the semantic distinction already bounded by Stages 05 and 10:

- `COMMITTED` is the only immediate save success.
- `NOT_COMMITTED` changes no published record.
- `UNCERTAIN` remains non-success and read-only for that instance; it requires the separate Stage 10 reopen/query boundary.
- A later `RESOLVED_COMMITTED` may expose a recovered validated v2 record. `RESOLVED_NOT_COMMITTED` may expose only the previous validated record. `UNAVAILABLE_READ_ONLY` exposes no writable record.

This contract does not supply actual persistent bytes or connect its record fixture to Stage 10's private value/ticket model. That connection is a later separately planned model, not an assumption.

## 6. Required pre-code acceptance plan

Before a candidate source is accepted, it must publish a fresh copied-input runner and prove in two isolated host processes:

1. exact v1/v2 valid decoding; deterministic v1-to-v2 migration; canonical v2 export;
2. malformed envelope precedence before migration/export/draft mutation;
3. copied input/output bytes and immutable read/export observations;
4. authority attenuation, recursive revoke, stale/foreign handles and operation-right rejection;
5. ID/revision invariants and no mutation on rejected staging;
6. explicit mapping of `COMMITTED`, `NOT_COMMITTED`, `UNCERTAIN`, `RESOLVED_*`, and unavailable-read-only into non-deceptive UI eligibility;
7. deterministic generated malformed/version/revision corpus plus a targeted mutation that proves validation cannot be bypassed.

`result.json` must record source hashes, declared bounds, commands, checks, limitations, and equal repeat transcripts. Failed outputs are retained and never overwritten.

## 7. Non-claims and stop conditions

Do not implement this in MEILFS01, N-01, the canonical ELF, Builder/launcher, user/production data, frozen evidence, QEMU runtime, or a physical device. This contract is not a stable/public API, filesystem, database, durable transaction layer, backup implementation, migration release mechanism, cross-app storage system, encryption design, process/IPC service, security enforcement, compatibility promise, or independent review.

Stop after the bounded private host-model and copied acceptance output. Do not claim Organizer persistence, production migration/export/backup, or lift U-11/U-15/U-12…U-18. A later integration proposal must separately select placement, medium/flush semantics, record namespace, principal identity, quotas, migration rollout/rollback, backup confidentiality, process/IPC route, recovery UX, and physical qualification.
