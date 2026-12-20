# Existing task cleanup acceptance · 2026-12-09

## Scope before implementation

Audit and test the existing private single-active-task mechanism in `task.c` against the just-accepted release wipe. Do not adopt authority/IPC/supervisor models, change process architecture or claim U-12/U-13/U-14/U-18 completion. Mind remains last/NOT_STARTED.

Checkpoint 292 current source hashes/backups, installed/production raw inventories and the previous early-page final manifest before changes. Preserve frozen evidence and canonical ELF. Allowed subsequent edits: bounded existing `task.c` lifecycle validation only if tests demonstrate a defect, new directed test/runner files, runtime lifecycle/readme and five status documents plus append-only logs. Do not change ARM public/private boot layout, task exception assembly, storage/Builder/native inputs, installed artifacts or user data without a new explicit scope.

## Acceptance plan

1. Exact-source C control-plane harness for `task.c` + `pages.c`: stub only MMU/timer/User-entry boundaries and explicitly do not call this real User-mode/MMU enforcement. Preserve exact source; host may use the same documented test-only header/address adaptation as early-page host acceptance.
2. Denials/length bounds, no free page / one free page allocation rollback, code+stack wipe, pause retention then resume, exit/fault/timeout, explicit close, double close, resource stats, context wipe, restored mappings and next-launch recovery. Inputs are trusted private callers; not a hostile-pointer API or forged metadata test.
3. Probe inactive step and synchronous/async shared-context exclusion against existing callers. Any added guard needs a before/after failing/passing directed check, not speculative architecture work.
4. Strict host ASan/UBSan, selected compiled mutations; where feasible original-header ARM control-plane directed harness. Keep mocks distinct from original QEMU runtime; use separate isolated full regression and positive/mutant evidence. No canonical output/default build publication.
5. Record failures without overwriting, status/limits, frozen chain/protected inventories, recursive manifest and separate readback. Existing early-page PASS cannot substitute for these results.
