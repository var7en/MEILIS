# U-36 · Rejected project update ordering · 2026-12-09

**Bounded source-only correction**, not cross-resource atomic storage or completion of Builder/U-36.

## Defect and change

[PLAN](PLAN.md) and [checkpoint](checkpoint.json) preceded runtime edits. Original `project_manager::update` wrote JSON/TOML before starting SQLite transaction/metadata/log changes. [Baseline](baseline-v1/result.json): actual crate compiled, **5 passed/7 failed**, all seven intended full-tree equality assertions show files already renamed after SQLite refusal. Baseline work adds only test module registration/test file; original update body is unchanged and source copies are retained.

Runtime change in [mod.rs](../../OS-BUILDER/src-tauri/src/project_manager/mod.rs) moves **one existing file-writer call** after successful transaction/metadata UPDATE/changed-count/operation-log staging and before the existing COMMIT. Added cfg(test) module and [12 tests](../../OS-BUILDER/src-tauri/src/project_manager/update_tests.rs). Validation/managed manifest checks/SQL statements/error strings/schema2/manifest1/TOML encoder/UI/guest/57-input list unchanged. [Precise contract](../../OS-BUILDER/docs/PROJECT_UPDATES.md).

## Verification

- [Actual crate](host-v1/result.json), locked/offline copied inputs: **80 passed/1 ignored ×3**. All prior SQLite migration/settings/project CRUD/manifest/import/resume/startup tests included. `real_projects` deliberately remains ignored: no new guest build/boot claimed for a host-only ordering fix.
- Owned temporary two-project trees and in-memory SQLite: active caller transaction, query_only, UPDATE RAISE ABORT/FAIL/IGNORE, rejected operation log, rollback of trigger side effects. Entire tree paths/types/bytes plus logical database schema/sequence/rows/cascade fixtures/settings/version and integrity checked. Caller-owned transaction remains active on acquisition failure.
- Success checks metadata/created_at/JSON/TOML/one update log/actual open/other project/sentinel. Static directory/symlink file guards roll back staged SQL. Invalid input and future-version manifest still fail before transaction acquisition.
- Eight distinct compiled assertion mutants accepted: first five in [v1 records](mutations-v1/records.json), final three in [v2 records](mutations-v2/records.json). Early write before transaction/metadata/log; ignoring changed-row count; missing operation log; missing writer; dropping instead of commit; early commit before file guard. [v2 result](mutations-v2/result.json).
- v1 also compiled the missing-writer mutant but its selected test reached an `open(...).unwrap()` error before a direct assertion. The strict runner stopped and retained that partial failure; **not** counted as an assertion acceptance. v2 selects an existing maximum-writer manifest test for that mutant and runs only the remaining three, without changing live tests/runtime or replaying the first five. This is a test-oracle correction, not another product fix.
- [Non-test lib check](check-v1/result.json) uses the copied crate and installed toolchain offline. No rustfmt installation; no dependency/network/toolchain/package installation.

## Limits and preservation

Files still use sequential existing writes: partial file write/second-file failure/COMMIT error/power loss can leave file/database mismatch. No file rollback/recovery protocol/fsync or hostile-FS race enforcement is introduced. Logical row comparisons do not promise unchanged SQLite total_changes counters/access timestamps/allocator state. No GUI/package/device/physical input/security architecture or independent review qualification.

[Final manifest](final-verification.json) verifies313 baseline paths plus new test/contract,22 frozen predecessors, raw protected production56/installed5/canonical ELF,46 IDs/gates/Mind-last and local links. [Readback](roundtrip-verification.json) independently rehashes final bytes in a separate process without tests/DB open. Logs append only. Prior guest campaigns not replayed; all guest sources unchanged. No installed/as-built/shortcut/canonical replacement, production/frozen SQLite open, network/install/device/RF/publication/commit/push. U-36/U-40 remain IN_PROGRESS; architecture/storage/hardware gates remain blocked.

[Audit](AUDIT.md), [handoff](HANDOFF.md). Never rerun frozen one-shot scripts over their outputs; future validation needs fresh copied inputs/outputs.
