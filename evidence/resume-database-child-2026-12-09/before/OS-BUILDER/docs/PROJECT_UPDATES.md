# Managed project update ordering

Private Builder host-storage behavior for existing `project_manager::update`, not a guest storage API or a cross-resource transaction protocol.

## Contract

Input validation, database lookup and managed-directory/manifest validation retain their previous order. Before writing `project.json` or `config.toml`, update now:

1. Acquires the SQLite transaction.
2. Stages the metadata UPDATE and verifies exactly one changed project row.
3. Stages the `project.update` operation log in the same transaction.

An error in those steps returns **without changing project files**. SQLite's transaction drops/rolls back staged row and trigger effects on error. An already-active caller transaction is not owned by this function and remains active if transaction acquisition fails. If the file writer returns an error after staging, the SQLite transaction also rolls back. The commit still occurs only after file writing succeeds.

This small ordering correction prevents demonstrated early SQLite failures from leaving new file metadata beside old database metadata. It does not require a new file schema, operation type, migration, dependency, UI command or guest source input.

## Explicit limits

- File writes remain two existing sequential `fs::write` calls. Failure after truncating/writing a file can leave partial/new bytes, and failure of `config.toml` after successful JSON writing can leave differing files. Early static file-type guards are tested, but are not a guarantee for every write failure.
- SQLite COMMIT can fail after files have been written; there is no new file rollback, staging journal, recovery or power-loss/FLUSH guarantee. Do not describe this as an atomic SQLite-plus-files transaction.
- Holding a SQLite transaction during file writing does not establish hostile-filesystem protection or concurrent edit safety. Existing trusted/quiescent ownership/path/symlink-race limitations remain.
- Trigger fixtures verify returned errors and logical row rollback; they are tests, not new production triggers. SQLite `total_changes()` can increase for rolled-back statements; unchanged counters/page allocator/access timestamps are not promised.
- Existing manifest version1/bounds, database schema2, TOML encoding, project IDs, created_at and validation remain unchanged. Unknown manifest extensions retain the existing rewrite behavior, not a new preservation promise.

## Verification

[Versioned evidence](../../evidence/project-update-order-2026-12-09/README.md) preserves seven original assertion failures with actual update body unchanged. [`update_tests.rs`](../src-tauri/src/project_manager/update_tests.rs) uses in-memory SQLite and owned temporary two-project trees: active transaction, query_only, UPDATE ABORT/FAIL/IGNORE, rejected operation log and rollback of trigger side effects. Full tree bytes/types, logical database/schema/sequence/cascade/settings/version and integrity are compared. Success verifies metadata/files/TOML/one update log/created_at/other project/sentinel, and actual `open`; static directory/symlink file guards roll back staged SQL. Input/future-manifest checks still precede transaction acquisition.

Copied locked/offline actual-crate tests include existing project/manifest/settings/import/resume/startup suites. Targeted compiled assertion mutants test early file writing, missing row/log/write/commit and committing before the writer. No installed GUI, production/frozen database, actual preview/resume launch or guest execution is needed for this host-only change. Installed/as-built/canonical artifacts are not replaced; U-36 remains IN_PROGRESS and all storage/authority/hardware/Mind-last gates remain.

Future validation uses new copied inputs/output directories; never replay frozen one-shot evidence runners over their outputs.
