# Resume database child ownership · scope notes

The evidence directory was allocated as part of the 2026-12-09 execution sequence; work continued on 2026-12-10. Timestamps in raw runs/manifests determine execution times.

## Intended guarantee, only if reproduced and verified

Keep ownership of the newly started direct child until receipt publication and the caller's post-save metadata operation succeed. Ordinary project-open has no post-save operation. Resume performs the same AppState::open, connection lock and UPDATE, with the same parameters and successful zero-match behavior. On either receipt or callback error, best-effort kill/wait of this direct child precedes returning the original error. Success hands it to a background wait thread.

## Explicit exclusions

- AppState::open can create directories, configure SQLite and migrate schema; this work is not rolled back on later failure. No new migration or transaction format is introduced.
- Receipt publication precedes the callback. A callback error can leave last-screen.json describing an already terminated child; logs/source files and earlier writes remain. No receipt/database/files transaction or retry/crash-atomicity guarantee.
- SQLite FAIL may preserve earlier row changes in a multi-row statement; these fixtures use before-update failure on the first row and do not promise rollback of arbitrary side effects.
- OS kill/wait refusal, child descendants, application-wide process supervision, background-thread creation failure, crash/power loss and hostile filesystem concurrency are not qualified.
- Tests use exact production method bodies with test-only managed-root/unpack/start adapters and actual SQLite on new private paths. They do not exercise real start/QEMU/Preview/AppKit/GUI or the installed package.
- Existing receipt limits/fields/session-bank distinction and prior successful project behavior must remain; no wider storage/security/architecture/hardware gate is removed. Independent review unavailable.
