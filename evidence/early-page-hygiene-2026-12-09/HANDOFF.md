# Early-page hygiene — handoff

## Completed bounded scope

Runtime `pages_release` wipes the whole page before freeing its owner slot, after all validation. Existing boot self-check verifies full-page data and immediate-release zeros. Host-v3 PASS: exact pages.c with explicitly adapted host header/address, ASan/UBSan, 200000 unique steps repeated (400000 steps), 16 masks/4095 offsets/canaries/full-byte comparisons. Eight compiled mutants detected: seven assertions and one SIGBUS/UB crash, not eight assertions. Failed host-v1/v2 retained.

Original-header ARM/QEMU: two identical clean builds, two positive cold boots and two no-release-wipe mutant failures at ERROR PAGES. Existing regression 32/32 plus prior isolated scratch persistence PASS. New isolated ELF `6c5794047af168948db0a013f89568bf3ba4b0db95448909e45253a15cb0e3f8`; canonical ELF remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`.

[Result/limitations](README.md), [host result](host-v3/result.json), [QEMU result](qemu-v1/result.json), [final readback](roundtrip-verification.json).

## Recovery

No installed artifact or user profile restore is needed: neither was replaced. Baseline bytes/hashes are in `before/` and `baseline.json`; never blindly restore these over later user work. To revert this source-only stage, compare later edits and restore only the intended `pages.c` change, remove new tests only after verifying their identity/absence of later work, and record a new checkpoint. Do not truncate append-only logs or rewrite evidence. Reverting the source removes the new release hygiene and requires fresh acceptance; do not call it an installed application rollback.

Do not rerun one-shot start/finalizer or write to frozen output directories. New experiments require fresh isolated paths. Do not open frozen/production SQLite. Check own-process absence with `ps`, not GUI state calls that can relaunch the old package.

## Next bounded prerequisite

Audit the **existing** user-task launch/close/failure cleanup paths against the improved allocator, then add directed isolated resource-return tests for any uncovered paths. First capture exact task/MMU/page/source baseline and distinguish existing one-task mechanism from real processes. No new process/IPC architecture, canonical publication, real service launch or automatic model integration is authorized by these PASS results. Keep storage/authority/hardware gates and protected decisions; changes to installed Builder/shortcut require separate confirmation.

U-12/U-13/U-14/U-18 remain BLOCKED. No independent reviewer/security audit, VM/hostile owner/concurrency/DMA/physical-erasure proof, original-ABI host qualification, hardware/modem/RF/Lite, old GUI/full rollback, native physical/AppKit/mouse/package acceptance or new organizer persistence/delivery. Mind U-37 remains last/NOT_STARTED and optional, changeable invocation, separate voice opt-in.
