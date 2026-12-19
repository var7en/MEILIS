# Stage 20 — G-07 migration and backup contract

**Date:** 2026-12-10  
**Status:** `ACCEPTED — BOUNDED PRIVATE HOST-ONLY SEMANTIC MODEL`  
**Authority:** D-13 C-05/C-06; D-15; Stage 13 G-07; Stages 11–12 and 14–19.

## 1. Boundary

This contract constrains a future explicit export/import and compatible-record transition after G-01 through G-06 validation. It selects no common record format, backup container, key/encryption design, storage location, transport, UI, service/API, scheduler or delivery mechanism.

An export is a bounded snapshot of one fully validated, scoped object revision. An import is a separately authorized visible operation: it never silently overwrites, downgrades, merges or repairs a current record.

## 2. Version and restore rules

1. A future version registry declares accepted source schemas, canonical target representation and unsupported-version refusal before import processing.
2. Export binds object identity, object generation, record revision, schema identity and payload integrity. A bundle missing or mismatching any binding is invalid and cannot disclose payload or create data.
3. Import validates all bundle bindings and integrity before target lookup, migration or publication.
4. Import may only create a new object or publish a strictly newer target revision through the separately specified G-04/G-05 operation. Equal revision is an exact no-op only where all canonical content agrees; any mismatch is conflict/refusal.
5. Unsupported, future, malformed, foreign, corrupt, revoked or ambiguous bundles fail without source/target mutation. No automatic downgrade or destructive migration is allowed.
6. Restore result distinguishes `RESTORED`, `ALREADY_PRESENT`, `REFUSED` and `UNAVAILABLE_READ_ONLY`; it never turns a prior `UNCERTAIN` into saved-success.
7. Export/import diagnostics contain bounded reason/correlation data and no payload, raw authority, placement or key data.

## 3. Mandatory private acceptance boundary

A disposable host-only fixture may model only bounded immutable bundles, version acceptance and monotonic import decisions. It must demonstrate exact export/import, future/foreign/corrupt refusal before mutation, no downgrade, exact replay no-op, same-revision conflict refusal, read-only source refusal, no mutation on export/query, bounded diagnostics, generated corrupted bundle corpus and assertion-detected integrity-validation bypass.

## 4. Non-claims

This creates no backup file/container, encryption/key policy, export UI, transport, retention/rotation, filesystem, common API/service, actual data migration, user data, durable backup, conflict-resolution UI, rollback implementation, Kernel enforcement, QEMU integration or delivery qualification. U-11/U-15/U-12…U-18 remain blocked.
