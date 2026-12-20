# Resume SQLite failure · direct-child cleanup evidence

Work began in the 2026-12-09 sequence and continued on 2026-12-10; the directory name is retained. Only one bounded runtime change: keep ownership of the direct child through the existing resume profile metadata operation.

## Results

- [Baseline](baseline-v1/result.json): five actual child-liveness assertion failures, five passes. Nonregular/future/malformed SQLite and before-update ABORT/FAIL errors returned while the owned test child was still alive. No compile error counted as reproduction.
- [Host](host-v1/result.json): ten new Unix exact-body adapter tests; actual copied crate **98 passed/1 ignored ×3**, locked/offline non-test library PASS. Successful multiple-row session updates/zero matches, unrelated rows/config/snapshot, metadata/bank/PID/receipt bytes and live child preserved. Invalid receipt/prestart write failures create no database or child.
- [Mutations-v2](mutations-v2/result.json): eight unique compiled variants test-detected by assertions or Result-expectation panics, no compiler errors or adapter-mismatch failures. Partial [mutations-v1 analysis](mutations-v1-analysis.md) and original runner/output retained, not PASS.
- No actual start/QEMU/Preview/GUI/physical test, independent review, guest/schema/receipt protocol change or new guest32/embedded57 result.

[Contract](../../OS-BUILDER/docs/RESUME_DATABASE_CHILD.md), [plan](PLAN.md), [scope and limits](SCOPE.md), [audit](AUDIT.md), [handoff](HANDOFF.md). Final byte verification: [manifest](final-verification.json), [separate-process readback](roundtrip-verification.json). One-shot runners are not replayable.

327-path checkpoint from consolidated manifest e03ccfdafa00846e93b43a291439054042298e50c85d141019676dd05486ea0f; new reusable test/contract make329 source/doc paths.30 predecessor stages and raw production56/installed5/canonical inventories remain protected. All46 IDs/statuses/gates/Mind-last retained; U-36/U-40/U-42 remain IN_PROGRESS. No installed/as-built/shortcut replacement, live/frozen SQLite opens, network/install/device/RF/purchase/publication/commit/push.

The receipt may already describe a child that is stopped after a later database error. Earlier files/database initialization and arbitrary SQL side effects are not rolled back. Cleanup is best effort for the owned direct child, not descendants, kill/wait failure/crash recovery or cross-resource atomicity.
