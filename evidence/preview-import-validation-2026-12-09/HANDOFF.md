# Preview import validation handoff

## Accepted

Existing host importer strict booleans/newest numeric HOME record/bounded read. Baseline three failures preserved; final actual-crate 27 passed/1 ignored ×3, 13 import tests, 50,000 corpus inputs/run, 8 compiled assertion mutants. [Audit](AUDIT.md), [contract](../../OS-BUILDER/docs/PREVIEW_LAYOUT_IMPORT.md), [readback](roundtrip-verification.json). Not guest schema/security boundary/package qualification.

## Preservation/recovery

Baseline 298 source hashes/copies under `before/`; exact changed paths/new paths in final manifest. Restore only changed local files after checking for later user work. Remove newly added test/doc only as part of an explicitly selected revert, not the frozen evidence. `phone.rs` is source-only; installed/previous Preview/canonical ELF/production untouched. No application rollback claimed. Source-inputs and results/logs frozen; copied work/temp/cargo-target are disposable build outputs, not part of the final evidence closure. Do not rerun one-shot stage scripts into existing outputs or modify any frozen previous stage.

## Continue

Audit U-07/U-08/U-40 against existing guest state/storage contracts before coding a bounded feature. Their persistent icon/save-game changes cannot be put arbitrarily into MEILUI01 or phone snapshot. Keep U-36 IN_PROGRESS and U-01 physical/window/old-GUI/restore/install gates unchanged. No independent review, filesystem race/security assurance, new QEMU/device qualification or full-backlog completion. A-03/A-04/D-01…D-12 intact, D-02 deferred; Mind optional/last/NOT_STARTED.
