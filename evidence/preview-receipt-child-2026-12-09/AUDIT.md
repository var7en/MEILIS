# Audit — direct child handoff

## Evidence and provenance

Checkpoint verified prior special-transitions SHA34bb684349061c195a0e31bab167c92c1c6f7f20cdba776d7dfa5d2608277b88,317 source/doc snapshots and protected raw production56/installed5 before tests/runtime edits. Fresh copied actual crate/Cargo.lock and offline cached dependencies; no installations/network. Production or frozen databases never opened; helper crate tests use owned temp/in-memory fixtures.

Exact original-body adapter first reproduced five assertions that the returned receipt error left its own child alive. Eight Unix tests include source equality and success/pre-start checks. Baseline module path error and mutant text-ambiguity error are preserved, not defects or passes. Fixed body changes only handoff order and established best-effort error cleanup; finalizer reconstructs exact minimal runtime diff against baseline plus cfg(test) module. Actual production-body and private adapter equality is checked, but real start is substituted: this is not full launch/resume acceptance.

Full copied crate88 passed1 ignored×3, non-test lib PASS. Seven unique compiled assertion mutants mutate production and adapter open_saved together: liveness/success/PID/session/metadata/exact bytes/error prefix, not merely source-equality detection. Final byte verification checks each source snapshot/mutated bodies/logs and24 predecessor manifests/evidence, raw protected inventory/canonical ELF and stable46 IDs/gates. Separate readback repeats bytes only, not tests or SQLite opens. No independent reviewer exists or is claimed.

## Boundaries

- Direct owned cat only; private pipe Drop releases even failed baseline fixtures. No arbitrary process/PID kill, real user app or QEMU launch.
- Best-effort kill/wait results intentionally unchanged from existing start error path. No descendant/process-tree supervisor, OS failure/hung wait proof or fail-safe application teardown.
- Receipt create/write/rename remains old filesystem behavior: no partial-write cleanup, crash transaction, hard-link/symlink/race defense, disk quota, rollback or durability guarantee. Old staged/session sentinel paths never deleted by this patch.
- Source-local saved/digest/result mutations can precede failure; resume's later profile SQL error is not part of this fix. No architecture decision/storage protocol silently adopted.
- No guest/shipped inputs/board/save/schema/SQLite version changes; no physical/AppKit/window/package/device/firmware/RF acceptance, no measured performance/energy claim.
- Installed/as-built/canonical/production/shortcut untouched. U-36 IN_PROGRESS; all storage/authority/hardware/A-03/A-04/D gates and Mind-last persist.

See [results](README.md) and [live contract](../../OS-BUILDER/docs/PREVIEW_CHILD_HANDOFF.md).
