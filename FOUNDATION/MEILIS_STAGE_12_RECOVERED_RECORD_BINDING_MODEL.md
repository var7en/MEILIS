# Stage 12 — private recovered-record binding model

**Date:** 2026-12-10  
**Status:** `ACCEPTED BOUNDED HOST-ONLY SEMANTIC MODEL — NO STORAGE SERVICE OR DURABILITY CLAIM`  
**Authority:** D-13 C-05/C-06; D-15 §§1,4  
**Dependencies:** Stage 10 private `UNCERTAIN → reopen/query` semantics; Stage 11 private record/version/migration/authority model.

## 1. Purpose and narrow boundary

Stages 10 and 11 deliberately leave one gap: Stage 10 can observe a recovered opaque bounded value, while Stage 11 can validate and migrate one bounded record, but neither demonstrates that an observed recovery result is a valid record before a caller/UI consumes it. This stage permits only a new serialized in-memory host model joining those **private fixture semantics**.

It must prove the following narrow rule: an `UNCERTAIN` record commit remains non-success; after a distinct reopened model session, only a checksum-valid, fully decoded recovered record that equals the ticket candidate may be presented as `RESOLVED_COMMITTED`. A malformed, wrong-ID, wrong-revision, wrong-schema, corrupt or ambiguous recovery must never become a recovered saved record.

## 2. Declared fixture and precedence

- Exactly one 16-byte private record ID, one serialized workspace, v1/v2 record envelopes and 256-byte encoded record payload maximum as in Stage 11. Recovery output exposed to a caller is always a copied canonical v2 record, never raw recovered bytes.
- A private ticket binds the SHA-256 and byte length of a canonical staged v2 envelope, the prior committed revision and originating session. It has no raw payload, app authority, filesystem location or public meaning.
- The model may use a new private in-memory two-slot/checksum/generation representation solely to simulate recovery. It must not import or mutate Stage 10/11 accepted sources or evidence, and it selects no shared Storage representation.
- All recovered bytes are validated by the Stage 11-equivalent envelope checks **before** ticket comparison, record disclosure, migration, export or UI eligibility. v1 may be accepted only as an initial known prior input and becomes canonical v2 in memory; a recovered candidate for the Stage 12 commit must be v2.
- Outcome precedence is: malformed/stale/revoked/foreign authority → refusal; corrupt or equal-generation ambiguous medium → `UNAVAILABLE_READ_ONLY`; checksum-valid recovered value unequal to ticket candidate → `RESOLVED_NOT_COMMITTED` with only a validated known prior record; checksum-valid exact candidate → `RESOLVED_COMMITTED` with that validated record.
- A query is permitted exactly once and only from a new session. Same-session, reused, forged or metadata-mutated tickets refuse before any record or outcome disclosure. Query has no medium write side effect.
- No failure phase may publish a record as saved in the originating session. A fresh instance remains write-disabled when recovery is corrupt/ambiguous.

## 3. UI and migration rule

`UNCERTAIN`, `NOT_COMMITTED`, `RESOLVED_NOT_COMMITTED`, `UNAVAILABLE_READ_ONLY` and all refusal statuses are non-success. Only a later `RESOLVED_COMMITTED` may render the **reopened, validated v2 record** as currently saved. It does not retroactively convert the originating `UNCERTAIN` action to success.

Migration is not a publication: a valid v1 prior record may be interpreted/exported as canonical v2 only in the model. Stage 12 does not perform a migration release, roll back data, create a backup or expose an app-facing export path.

## 4. Required acceptance before implementation

A candidate must publish a new copied-input runner, retain failed outputs, and pass two isolated cold host processes with equal canonical transcripts. The candidate must prove:

1. every bounded injected write phase returns `UNCERTAIN`, has no saved success and only a new session may resolve it;
2. each exact recovered candidate resolves only as `RESOLVED_COMMITTED` with a fully validated canonical v2 record;
3. a recovered valid prior record resolves only as `RESOLVED_NOT_COMMITTED`, without candidate disclosure or saved UI;
4. corrupt/ambiguous medium, malformed bytes, bad checksum, future schema, wrong kind/ID/revision and v1 candidate recovery are `UNAVAILABLE_READ_ONLY`, never a fallback record;
5. ticket/authority/session/single-use boundaries refuse before recovery disclosure and query does not mutate medium state;
6. v1 prior migration stays in-memory/canonical and does not weaken candidate validation;
7. deterministic generated recovery-byte corpus and an assertion-detected mutation of the recovered-record validation path pass.

`result.json` must record actual copied-source hashes, all declared bounds, commands/checks, mutation result, transcript digest and explicit limitations.

## 5. Non-claims and stop conditions

This stage is not a filesystem, MEILFS01 write path, disk/on-disk format, common Storage API, app-data namespace, durable transaction, FLUSH/power-loss proof, actual restart, Organizer persistence, migration rollout/rollback, backup/export implementation, public ABI, IPC/process/security implementation, QEMU adapter, physical-device result or independent review.

Do not read or change canonical ELF, installed Builder/launcher, user or production data, MEILFS01, N-01, frozen evidence or physical state. Stop after one deterministic private host model and its fresh copied evidence. Do not lift U-11/U-15/U-12…U-18 or begin ARMv7/QEMU integration.
