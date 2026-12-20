# U-36 · preview receipt failure child ownership

## Result

Source-only `VirtualMachine::open_saved` handoff fix: retain its direct child until the receipt is persisted; failure uses established best-effort kill/wait and returns the original receipt error, success transfers it to the existing waiter. Receipt schema/source index/guest/SQLite remain unchanged. U-36 IN_PROGRESS, no installed replacement.

- [PLAN](PLAN.md)/[checkpoint](checkpoint.json):317 baseline sources/docs, raw production56/installed5, prior special-transitions manifest verified before tests/edits.24 frozen predecessor stages preserved by finalization.
- baseline-v1: retained Rust E0583 nested-module path compilation failure; no runtime assertion reached, not counted as defect.
- baseline-v2: exact original open_saved adapter; **five direct child-liveness assertions fail**, three tests pass. Owned cat stdin closes during fixture Drop even on panic; no real preview/GUI/profile/QEMU.
- host-v1: eight new Unix tests, full locked/offline copied actual crate **88 passed/1 ignored ×3**; equality test checks adapter body against production. Ignored real_projects/QEMU not newly qualified.
- lib-check-v1: non-test locked/offline lib check PASS.
- mutations-v1: runner uniqueness assertion stopped before compilation (same cleanup text also exists in start); partial input preserved, not counted.
- mutations-v2: narrow open_saved-only mutation in both exact bodies; **seven unique successfully compiled assertion mutants detected**: skip cleanup, kill success, wrong PID, wrong session, lost metadata, wrong receipt bytes, wrong error prefix. Equality alone is not the oracle.

## Scope and limits

[Live contract](../../OS-BUILDER/docs/PREVIEW_CHILD_HANDOFF.md), [audit](AUDIT.md), [handoff](HANDOFF.md), [byte manifest](final-verification.json), [separate readback](roundtrip-verification.json). Manifest SHA is byte identity, not signature/trust/review.

Tests substitute only SourceDirectory/start backend, not the copied open_saved body: `/bin/cat`, private held stdin, null output. They establish control-flow/direct-child ownership under tested OS calls, **not actual start/resume/QEMU/GUI**, process-tree enforcement, kill/wait-failure handling or independent review. Static occupied regular/directory/symlink/missing-parent/rename-error fixtures preserve sentinels; success preserves exact JSON/PID/unknown data/live child, pre-start errors spawn none. No mid-write injection/disk-full/crash durability/hostile-FS race guarantee. Staged receipt may remain, result/source-local fields may change; later resume SQLite boundary is outside this stage.

No guest regressions replayed because guest/build.rs57 unchanged. No production/frozen SQLite open, installed/as-built/shortcut/canonical replacement, network/install/device/RF/publication/commit/push. All46 IDs/gates/Mind-last retained. Frozen one-shot runners must not be replayed; use fresh versioned owned copied inputs/outputs.
