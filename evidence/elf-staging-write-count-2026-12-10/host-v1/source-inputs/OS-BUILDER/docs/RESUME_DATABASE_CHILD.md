# Resume database failure and direct-child ownership

`resume` owns its newly started direct preview child until receipt publication **and** the existing profile metadata operation succeed. U-36 remains IN_PROGRESS. This extends the earlier [receipt-only handoff](PREVIEW_CHILD_HANDOFF.md) without changing public APIs, SQLite/receipt formats, startup/readiness or guest code.

## Order

1. Validate the bounded last-screen receipt, retain its previous session and allocate/unpack the source using existing behavior.
2. Private `open_saved_then` writes existing saved/digest inputs, invokes existing start, records PID and publishes the same receipt.
3. Invoke one private post-save callback while still owning the direct child. For ordinary project-open, the `open_saved` wrapper supplies a no-op. For resume, the callback performs the same `AppState::open`, connection lock and `UPDATE phone_screens SET session=?1 WHERE session=?2` with new/previous session parameters.
4. Receipt/callback error: best-effort kill then wait of this owned direct child, then return the original error. Success: background waiter; child remains running.

The callback runs only after successful receipt publication. It receives the same result metadata, not a mutable new protocol. Success still permits zero matched SQLite rows; matching multiple rows updates them, unrelated rows/config/snapshot/bank/unknown metadata remain unchanged in the fixtures.

## Evidence

Five baseline assertions reproduced live children after nonregular/future/malformed database and before-update SQLite ABORT/FAIL failures. Ten opt-in Unix [`resume_child_tests.rs`](../src-tauri/src/builders/resume_child_tests.rs) tests compare exact production resume/open_saved/open_saved_then bodies with a test adapter. Only source allocation/unpack, managed-root and start are substituted. Actual `AppState` and SQLite operate on new private paths; the backend is an owned `/bin/cat` with held stdin, not QEMU/Preview/GUI. Fixture teardown drops only its own pipe. Existing receipt-child tests also assert exact wrapper/helper bodies.

Actual copied crate **98 passed/1 ignored ×3** and locked/offline non-test library PASS. Targeted compiled mutants and their exact failures are recorded separately in [evidence](../../evidence/resume-database-child-2026-12-09/README.md). No new guest32/embedded57 claim: those remain attributed to the immediately preceding consolidated regression. No independent review.

## Limits

Receipt publication occurs before SQLite. A later error can leave last-screen.json naming a now-terminated child; source/log files, directories and database initialization/migration work can remain. No file/receipt/SQLite transaction, rollback, crash atomicity or retry guarantee. SQLite FAIL can retain earlier row changes; tests refuse the first row and do not prove arbitrary statement-side-effect rollback. No new SQLite migration or schema is introduced.

Kill/wait are best effort, not guarantees on OS failure, descendants or other processes; no process-tree supervisor, thread-creation-failure recovery, crash/power-loss/hostile-filesystem defense, physical/AppKit/package/device/security qualification. Test adapters do not exercise actual start/resume unpacking or GUI; source equality does not substitute for those gates. No production/frozen SQLite opens, installed/canonical/shortcut replacement or publication.

Use new copied inputs and exclusive outputs; never replay frozen one-shot evidence runners. [Receipt bounds](RESUME_RECEIPTS.md), [startup logs](STARTUP_LOGS.md).
