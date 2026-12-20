# Portable ZIP write-count investigation — 2026-12-10

## Scope / plan before runtime changes

1. Snapshot 334 predecessor-indexed source/doc paths, calendar PASS/readback and raw protected production/installed inventories. Never open protected SQLite or replace canonical/installed/as-built artifacts.
2. On disposable output directories reproduce whether real Python ZipFile silently accepts an injected short underlying write and publishes an incomplete archive. Cover ELF payload, local header, rewritten header and central directory/end records. No runtime patch without concrete reproduction.
3. If reproduced, introduce a private checked file-object adapter that rejects any write result unequal to input length before publication; preserve the existing temporary-path cleanup and successful archive contents. No retry, whole archive reread, new package schema or guest inputs.
4. Run focused exact live-source fault tests, previous archive/ELF suites, consolidated Python tests, offline Rust library checks and distinct behavioral mutants. Source-only host export change does not require claiming new guest/GUI/device acceptance.
5. Record failures and limitations, freeze source/evidence hashes, append logs only after validation, then separately verify bytes. Keep all 46 statuses, gates, Mind-last, existing disk/projects and 57-file Builder guest closure unchanged.

## Limits

Injected regular-file writes are not a field macOS fault campaign. A dishonest full-count writer, crash, fsync/durability, source TOCTOU, malicious filesystem/symlink and multi-artifact rollback remain unqualified. No network/install/device/RF/purchase/publication/commit/push.

## Attempts

- Before this stage was created, two erroneous independent-review tool calls referenced nonexistent sessions. Both failed and started no reviewer; no independent review is credited and those invalid lookups will not be retried.
