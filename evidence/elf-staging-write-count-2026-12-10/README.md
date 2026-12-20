# ELF staging write-count · evidence · 2026-12-10

A bounded defensive fix in `phone_project.py::prepare`: reject a staging write report unequal to the bytes requested before publishing the digest-named ELF. Existing finally best-effort cleans only the unpublished temporary path; full-count success unchanged. This is not a claim about short-write frequency of normal macOS buffered regular files.

## Executed

- [Baseline](baseline-v1/result.json): **8 behavioral assertion failures/1 full-write pass**. Real fixture filesystem target bytes were truncated, `replace` and `portable` each called once, original helper returned success. The runner's own postcheck counted assertion text twice (traceback source/message); raw unittest/byte outputs and failed runner retained. [Separate classifier](classify_baseline.py) verified the already executed run without replay.
- [Host](host-v1/result.json): **120 Python cases×3 PASS**: inventory43/packers24/ELF inspect16/staging37 (old14 ELF+14 real ZIP+9 new count tests). No build/QEMU/GUI invoked; helper fixture build/screen/portable only, actual temporary staging/replacement I/O.
- [Builder](builder-v1/result.json): fresh actual copied crate **98 passed/1 ignored**, locked/offline non-test library PASS. No start/GUI/profile/device acceptance.
- [Mutants](mutations-v1/result.json): **8 unique Python syntax-compiled helper mutants**, each detected by unittest assertion failures, no syntax/import/test errors. Omitted/zero-only/one-byte-short/None checks, silent early return, masked count error, early portable, missing pending cleanup.

[Contract](../../OS-BUILDER/docs/PROJECT_ELF_STAGING_CLEANUP.md), [plan](PLAN.md), [audit](AUDIT.md), [handoff](HANDOFF.md), [final manifest](final-verification.json), [separate readback](roundtrip-verification.json).330 source/doc paths/31 frozen predecessor stages/production56/installed5/canonical and all46 statuses/gates/Mind-last preserved. Frozen runners never replayed; independent review unavailable.

No ZIP write-count defense, dishonest full-count detection, source TOCTOU fix, crash/durability/hostile-FS/symlink/rollback guarantee. Layout/logs can remain, unlink failure can leave staging, already published ELF survives later portable failure. No new guest32/embedded57/native/physical/AppKit/QEMU/GUI result; installed/as-built/shortcut/production untouched. No protected SQLite opens, network/install/device/RF/purchase/publication/commit/push. Not completion of all46 tasks or proof that every safe local task is exhausted.
