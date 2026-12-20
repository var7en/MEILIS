# Preview receipt and owned child handoff

## 2026-12-10 extension

The original receipt-only contract and results below describe the 2026-12-09 stage. Current `open_saved` delegates to exact-body-tested `open_saved_then` with a no-op callback; resume supplies its existing SQLite operation before child handoff. Later database errors now use the same direct-child best-effort cleanup, not rollback of an already published receipt. See [resume database ownership](RESUME_DATABASE_CHILD.md) for the separate reproduction, tests and explicit transaction/process limits.

`VirtualMachine::open_saved` starts the existing preview workflow and saves `virtual-armv7/last-screen.json`. This contract concerns ownership of the **direct child returned by start**, not guest services, other user processes or a process-tree supervisor. U-36 remains IN_PROGRESS.

## Order

1. Write existing source-local `saved`/`digest` inputs. Existing failure here starts no child.
2. Existing `start` performs readiness/startup handling and returns its owned direct child.
3. Put the child PID in the same result object; create the same new session JSON, write the same bytes and rename it to `last-screen.json`.
4. Only after successful receipt persistence hand the child to the existing background waiter. On persistence failure, call kill then wait for this owned child before returning the original receipt error.

The receipt remains unversioned and keeps the existing shape, metadata, session/bank behavior and error prefix. No source/build index, SQLite/guest formats, timeout, startup readiness or GUI behavior is changed. A successful handoff still leaves the preview running.

## Verification method and boundary

The eight opt-in [`receipt_child_tests.rs`](../src-tauri/src/builders/receipt_child_tests.rs) tests compile in the actual crate on Unix. Their nested private `VirtualMachine`/`SourceDirectory` use an **exact copied production open_saved body**, checked against `include_str!("virtual_machine.rs")`. Only `start` is substituted: an owned `/bin/cat` with a private held stdin pipe, null output, no shell/network/QEMU/GUI. This adapter lets tests distinguish liveness after returned receipt errors from ordinary successful handoff. Closing each fixture drops the pipe so even failed baseline assertions release the test child; no other process is killed.

Five baseline assertions reproduced live children after receipt failure. Selected cases: occupied session JSON regular file/directory/symlink, missing receipt parent, failed rename over a nonempty directory. Existing/neighbor sentinel bytes are preserved in these static fixtures. Success checks fresh and replaced last receipt, exact serialized bytes/PID/unknown metadata and a live child. Three pre-start missing sha/saved-path/digest-path errors produce no child. After the patch, fresh copied locked/offline actual-crate tests pass **88 tests/1 ignored ×3**; the ignored real_projects/QEMU test is not newly claimed. Initial baseline-v1 module-path compilation error is retained separately, not a reproduced runtime defect.

This does not inject a mid-write or kill/wait OS failure, does not run actual start/resume/QEMU/AppKit, and is not independent review or package/device qualification.

## Limits

Kill/wait calls use the existing best-effort cleanup pattern; failure of those OS calls is not converted into a process-tree termination guarantee. No promises about grandchildren, external applications, a hung OS wait, background-thread scheduling, or a process that already exited. Creating/replacing a receipt is not a cross-resource transaction: result/source-local files may already change, a partially written or completed staged session JSON may remain on write/rename failure, and old filesystem crash/durability/race/hard-link/symlink policies remain unchanged. No cleanup of pre-existing session paths, atomic storage protocol, retry/fallback, backup or rollback is added. `resume` can still fail later when opening/updating its private SQLite profile after preview/receipt success; that later boundary is outside this change.

Use fresh owned copied crate/output/TMPDIR and locked/offline Cargo. Do not replay frozen runners. [Versioned evidence](../../evidence/preview-receipt-child-2026-12-09/README.md), [receipt-reader contract](RESUME_RECEIPTS.md), [startup-reader contract](STARTUP_LOGS.md).
