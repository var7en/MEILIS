# Audit · Managed project manifest guards

## Evidence and implementation

The prior U-08 stage passed a new-process disk readback at checkpoint: 303 baseline paths and 1,582 evidence files matched manifest `e092ef5d8f245dc8ec1d284f63c0fe78edcb550061f7406dad72e373529ced45`; installed 5 files and production 56 paths matched raw hashes. No production/frozen SQLite opened.

Baseline actual copied crate, with only the staged test module injected, compiled and ran 14 tests: **8 passed, 6 failed assertions**. Unsupported schemaVersion and oversized manifests were accepted independently by open/update/delete. Existing malformed/ID/name/path checks and normal/exact-boundary CRUD already passed; they are not newly invented fixes.

One runtime file changes: `OS-BUILDER/src-tauri/src/project_manager/mod.rs`. Common loader preserves existing static symlink/path/ID checks, verifies descriptor regularity, reads through `take(65537)`, rejects >65536 bytes and versions other than 1. `safe_project_dir` returns parsed manifest plus directory; open avoids its old duplicate read. Update/delete pass the same guard before file writes/staging. Creation/update still serialize schemaVersion=1; SQLite v2 and config.toml unchanged.

The predecessor handoff loosely described reads before update/delete. Detailed audit confirms they already passed `safe_project_dir` deserialization and ID validation. The defect was unbounded/version-unchecked loading, not zero validation. That correction is recorded in this stage rather than editing frozen evidence.

## Final verification

- First final copied crate: 41 passed/1 ignored, including 14 new public-operation tests. Retained as `host-final-v1`.
- Expanded final copied crate `host-final-v2`: **43 passed/1 ignored, three full runs**, 16 new tests, all previous 13 importer tests (including their deterministic 50,000-input corpus), old CRUD/configuration/SQLite migration tests. One real_projects workflow remains explicitly ignored, not claimed PASS by this stage.
- Consumed-byte probes run chunks 1/7/4096 with ordinary/exact-boundary/oversized/1 MiB streams: at most 65,537 bytes observed, injected read errors returned, no silent truncation. Every proper prefix of the serializer fixture, duplicate schemaVersion and deep malformed input rejected.
- Public operations: unsupported 0/2/3/u32::MAX, malformed versions/documents/non-UTF8, missing file, wrong IDs, open name mismatch, static symlink/dangling/directory; no-write checks snapshot complete synthetic file trees, database rows/schema/version/sequence/cascade data and total_changes; integrity_check remains ok.
- 65,535 and 65,536-byte whitespace-padded valid fixtures accepted by all three operations; 65,537 and 1,048,576 rejected. Version-1 unknown fields/Unicode remain accepted; update still drops unknown fields just as before, not a new lossless extension contract.
- Actual writer maximum names/descriptions for control/four-byte Unicode/Cyrillic/quote/backslash fit below half the limit and roundtrip. Normal current writer format remains usable; no live-project semantic read was needed.
- **12/12 compiled mutants** caused test assertion failures: version bypass/old/future, truncation-at-limit, unbounded read, boundary rejection, size bypass, ID/name checks, update/delete bypass and symlink follow. No compile failure counted as detection; accepted work source restored before final full PASS.
- Production-config `cargo check --locked --offline --lib` PASS. Dependencies came only from existing local cache; no application/GUI/package execution. Cargo target/temp are new disposable stage paths, not prior frozen outputs.

## Review and limitations

No independent reviewer was created: attempted lookup of a nonexistent child session failed, and is not review. `rustfmt` was unavailable in the installed toolchain; no component was downloaded or installed. No change to toolchain/dependencies/lockfile was made.

Read/file/path checks are not race-free descriptor-relative access. Hard links, hostile concurrent replacement/FIFO races, concurrent edits, crash consistency, multi-file/DB update atomicity and durability are not solved. Returned errors preserve rejected fixtures in the tested quiescent model, not every future failure condition. This loader covers managed open/update/delete, not list/get, screen/build commands or the unrelated generated virtual-armv7 screen snapshot also named project.json.

No guest runtime changed. Current guest source and canonical ELF must remain hash-identical to the prior U-08 checkpoint; no new QEMU run is inferred from host PASS. Installed Builder/shortcut/as-built Preview/production data remain untouched. U-36 stays IN_PROGRESS; U-12/U-13/U-14/U-18 and storage/hardware/trust gates remain, D-02 deferred, Mind optional/last.
