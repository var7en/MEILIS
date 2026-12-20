# Existing task cleanup — bounded acceptance 2026-12-09

## Result

**PASS within the checks below**, not U-12/U-13/U-14/U-18 completion. Existing single-active-task code in `task.c` remains the mechanism; authority/IPC/supervisor experiments are not adopted. Only production code change: `task_launch_step` now rejects an inactive task **before** MMU/timer/User entry. [Audit and caller limits](AUDIT.md).

The [baseline](host-baseline-v1/result.json) preserved a concrete failure: directed cleanup checks passed, but an inactive call reached the mocked MMU with zero task pages and asserted (-6). This was a private-call precondition defect, not an observed screen/device exploit; current screen code already guards `running`.

## Final directed acceptance

- [Host-v2 result](host-v2/result.json): exact runtime `task.c` and `pages.c`, strict C11/ASan/UBSan, repeated identical stdout and no sanitizer output. LeakSanitizer disabled. Test-only header rebase to 0x140400000 and range.base uintptr_t; **not original ARM boot-record ABI**. Hint-only private mmap/no MAP_FIXED; adjacent host-page and reserved canaries checked.
- All 1024 valid 4-byte-aligned image lengths through 4096 and every invalid length through 4100. Code copy/zero tail/stack zeros; full-page zeros immediately after release. No-free-page and one-free-page failures; partial allocation rollback, unrelated retained owner/page, duplicate begin/close, relaunch after cleanup.
- Exit, all current terminal fault statuses, timeout, unknown terminal status; pause/resume retains code/dirty stack/context while unmapping each interval; close/fault/expiry after pause clear 17 context words and return both pages. At simulated 8192 Hz: 127 nonfinal intervals and final expiry; expiry overrides nominal successful result. Exit-code output is written only for success. Inactive step after cleanup has no MMU/timer/entry/memory effect.
- **9/9 compiled unsanitized mutants assert (-6):** inactive guard, partial-allocation rollback, stack/code release, saved-context clear, stale page table, budget decrement, pause retention and stack XN. Sensitivity samples, not exhaustive proof. Host-v1 PASS is retained but superseded by v2's more faithful pause-only saved-context mock and shared ARM test source.
- [Guest-v1 result](guest-v1/result.json): same final directed C harness, exact task/pages and **unmodified original early.h/task_defs.h**, two identical clean ELF builds/two cold QEMU runs/identical stdout. Original pool addresses and 32-bit descriptor arithmetic. **Still mocked MMU/timer/User entry**, privileged MMU/cache-off C harness, not actual User execution/enforcement. Reuses unchanged private IPC guest bootstrap/support solely as test scaffolding; no IPC model linked. Guest ELF `030fee429e3ee55c156967cfd439e58cc3626a65952de733a456d1a03e9e26ea`.

## Actual existing OS regression, separately

[QEMU source closure/result](qemu-v1/result.json): full original-header runtime snapshot, two clean identical builds of all four artifacts and two cold boots. ELF `59cb38cf61f98a48f6c725aa739265121efa20f27ecba39072c97c08a8dd50ad` matches [separate regression](regression-v1/meilis.elf). [Full log](qemu-v1/regression-v1.log): **32/32 existing QEMU checks plus prior isolated scratch persistence/reproducibility PASS**, including existing User-mode/fault/IRQ/timeout/close/relaunch coverage. New directed inactive-step check itself is not invoked by this OS suite; it belongs to the mock control-plane harness. QMP UI input is not native AppKit/mouse/package qualification. Scratch persistence is not organizer/general storage or physical durability.

## Preservation

[Checkpoint](checkpoint.json) captured 292 baseline source files. [Final manifest](final-verification.json) and [separate readback](roundtrip-verification.json) cover allowed source/docs, three new tests/runners, 12 prior frozen stages, installed/production raw inventories, 46 backlog IDs, local links and append-only logs. No SQLite opened. Canonical ELF remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; installed Builder/shortcut/as-built Preview/production/projects/disks unchanged. No package rebuild, install/download/publication/commit/push/ADB/RF/device operation. Repeated child-session lookup failures created no child; independent review absent.

## Limits and safe rerun

Trusted serialized pool/metadata/pointers/owners and single active task. Shared synchronous/async map state relies on existing caller serialization, not public reentrancy. No hostile-call/capability/VM/multi-process enforcement, concurrency/DMA/cache/register/physical-erasure proof, lifetime generations, real background service, new persistence/delivery or hardware qualification. All prior gates remain; Mind U-37 last/NOT_STARTED.

Fresh isolated output only; do not rerun one-shot start/accept_qemu/finalize or write to frozen evidence/default canonical build:

```sh
python3 system/virt-armv7/tests/test_task_cleanup.py --out evidence/task-cleanup-new-host
python3 system/virt-armv7/tests/test_task_cleanup_guest.py --out evidence/task-cleanup-new-guest
python3 system/virt-armv7/image.py test --out evidence/task-cleanup-new-regression
```

[Recovery and next scope](HANDOFF.md).
