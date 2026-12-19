# Stage 10 — private Storage `UNCERTAIN → reopen/query` model

**Date:** 2026-12-10  
**Status:** `AUTHORIZED BOUNDED HOST-ONLY CONTRACT/MODEL — NOT A STORAGE SERVICE OR DURABILITY CLAIM`  
**Authority:** D-13 C-05/C-06; D-15 §§1,4  
**Dependency:** Stage 05's private two-bank outcome model and Stage 09 H1's deliberately incomplete Storage outcome vocabulary.

## 1. Purpose and narrow boundary

An `UNCERTAIN` commit result is deliberately not saved-success. It must not be retried automatically by the same service instance. This stage tests only the next safe caller-visible step: after that instance is closed, a **new** host-model service session may reopen its scoped object and query whether the particular bounded candidate is observable as the recovered committed value.

The model must expose one of exactly three query outcomes:

- `RESOLVED_COMMITTED`: the recovered, checksum-valid value equals the candidate identified by the uncertainty ticket;
- `RESOLVED_NOT_COMMITTED`: the recovered, checksum-valid value differs from that candidate (including the known prior value);
- `UNAVAILABLE_READ_ONLY`: recovery is corrupt or ambiguous, so the model must disclose no resolution and accept no writes.

A query result is a recovery observation, not retroactive permission to render the original `UNCERTAIN` commit as saved-success. Only a later `RESOLVED_COMMITTED` result may permit a UI to present the **reopened value** as currently saved. The ticket, grants and medium are test-controlled private objects; no unforgeability claim is made.

## 2. Declared fixture

- One serialized workspace, at most 256-byte values, and the existing in-memory two-bank/checksum/generation representation.
- A private uncertainty ticket binds only `serial`, `candidate SHA-256`, candidate length, prior generation and the service-session generation that created it; it carries neither a raw payload nor an authority grant. The test medium retains exact issued-ticket metadata solely to refuse forged or mutated tickets after reopen; it is not persistent ticket storage.
- A new service instance increments the model session generation. `reopen_query` rejects a ticket used in its originating session, a stale/revoked read grant, malformed ticket metadata, or a candidate digest/length mismatch before it reports any resolution.
- Every deterministic failure phase from Stage 05 (`bank`, `flush_bank`, `descriptor`, `flush_descriptor`, `readback`) yields `UNCERTAIN`, latches that instance read-only, issues exactly one ticket, and performs no retry.
- A fresh service observes its medium through normal recovery. It may query a valid ticket once; repeated, cross-session, stale or malformed tickets are refused. The query does not modify the medium.
- If recovery is corrupt or generation-ambiguous, the only allowed query result is `UNAVAILABLE_READ_ONLY`; writes remain unavailable.

## 3. Required acceptance

A new runner must create a non-existent output directory and copy every executed source before testing. Two isolated host processes must run byte-identical copied inputs, pass `py_compile` and targeted tests that prove:

1. every injection phase remains `UNCERTAIN`, never `COMMITTED`, with no same-instance retry;
2. a fresh reopen/query returns either `RESOLVED_COMMITTED` with the candidate or `RESOLVED_NOT_COMMITTED` with the recovered prior value, never an invented third value;
3. query is unavailable in the originating session and ticket/grant/session/digest/length mutation refuses before resolution;
4. query is single-use and has no write side effect;
5. corrupt or ambiguous recovery remains read-only and reports only `UNAVAILABLE_READ_ONLY`;
6. the UI mapping accepts saved-success only for `RESOLVED_COMMITTED`, never for `UNCERTAIN`, `RESOLVED_NOT_COMMITTED` or unavailable recovery.

A passing output must record copied-source SHA-256 values and identical transcript digests. Failed attempts are retained and never overwrite an existing output.

## 4. Explicit non-claims and stop conditions

This is not an on-disk protocol, MEILFS01 path, filesystem, Storage IPC service, app-data API, public ABI, capability-security proof, process boundary, kernel enforcement, FLUSH/power-loss/durability proof, backup/migration design, QEMU adapter, OS restart, physical-device result or independent review. No canonical ELF, QEMU runtime, Builder/launcher, N-01, MEILFS01, production/user data, frozen evidence or physical device may be read or changed.

Stop after a deterministic private host-only model and its copied acceptance evidence. Do not use this result to remove U-11/U-15 or U-12…U-18, to claim full Stage 09 H1/SPIC-1.0 conformity, or to begin ARMv7/QEMU integration.
