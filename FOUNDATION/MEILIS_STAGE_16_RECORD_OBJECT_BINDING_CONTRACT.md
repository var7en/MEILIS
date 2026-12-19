# Stage 16 — G-03 record-to-object binding contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Authority:** D-13 C-03A/C-05A/C-06A; Stage 13 G-03; Stages 11, 12, 14 and 15.

## Boundary

A future record value is bound to one live namespace object and exact object generation. Canonical record bytes must declare the same object identity, kind and revision expected by the scoped authority and resolved reference. The record, reference, authority and object are independently validated before content disclosure, publication or saved-success.

This selects no record/on-disk format, checksum algorithm, encoding, Storage API, filesystem, IPC/ABI or durable medium.

## Required rules

1. A binding contains object workspace/object identity/generation, kind and monotonic positive record revision.
2. Candidate record identity/kind/object generation mismatch is `DENIED` or `STALE_HANDLE` without disclosing content.
3. A revision must be strictly newer than the currently bound revision to publish; duplicate or older candidate is `NOT_COMMITTED` without mutation.
4. Integrity failure, malformed record or unknown schema/version fails closed before binding comparison.
5. A canonical record from one object cannot be replayed into another object even with identical content/revision.
6. Binding validation does not turn `UNCERTAIN` into success; recovery requires the distinct Stage 10/12-style fresh-context validation policy.
7. Deletion, object-generation replacement, revoke or stale authority invalidates future binding use.

## Acceptance requirements

A private candidate must cover exact matching publication, cross-object replay, generation/kind mismatch, stale/revoked authority, duplicate/older revision, malformed/corrupt record before disclosure, copied candidate mutation, no-side-effect failure and mutation detection of object-ID/revision checks.

## Non-claims

No shared record format, record implementation, Storage service, transaction, recovery, migration, filesystem, MEILFS01 route, Kernel enforcement, process/IPC/QEMU integration, durability or independent review is authorized.
