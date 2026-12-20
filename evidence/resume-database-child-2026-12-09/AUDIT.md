# Resume database child · audit

## Reproduction and minimal change

Baseline-v1 compiles exact production resume/open_saved bodies in the actual crate with actual AppState/SQLite. New private root/source paths and an owned cat backend substitute only managed-root/unpack/start. Five cases fail the explicit child-liveness assertion after an original database error; five controls pass. Error assertions execute before liveness assertions, so these are not unrelated errors. Baseline runtime functions remain unchanged; only test module registration is added to the copied work tree.

Current open_saved wraps private open_saved_then with a no-op. The old body moves into this helper, with one post-save callback chained after successful receipt rename and before its existing error cleanup/handoff. Resume's same AppState::open/lock/SQL/parameters move inside that callback. No schema/receipt format/start/readiness/guest change. Current Unix adapters compare exact wrapper/helper/resume bodies; ordinary receipt failure/success tests remain active. Resume reader's source-order assertion names the new private helper but retains validation-before-unpack/launch/database checks.

Host-v1:98 passed1 ignored×3, non-test library locked/offline PASS; ten new tests, actual temporary SQLite and direct child, not actual start/unpacking/GUI. Fresh source/work hashes and temp cleanup verified. Success updates two matching rows only, preserves third/config/snapshot/bank/opaque metadata/digest/tag/serialized receipt/PID; zero matching rows remains success.

## Mutation evidence

Mutations-v1 detected the first two variants, then stopped before third allocation because a global cleanup text match also found existing start cleanup. Partial output, source trees and original runner retained, not relabeled PASS. Fresh v2 restricts edits to the selected method; all eight unique variants compile and fail behavioral tests (assertions or Result-expectation panics), never solely adapter equality. Cases: omitted callback, swallowed callback error, omitted error cleanup, killed success child, wrong prior session, masked error, overwritten bank, rejected ordinary project success. No architecture/security review credit.

## Limits and preservation

Already published receipt, saved/digest/log files and AppState initialization/migration may remain on later error. Before-update FAIL fixtures refuse the first row; they do not qualify rollback of earlier SQL side effects. No storage transaction/retry/crash/descendant/OS-kill-wait-failure guarantee. Full guest32/embedded57 results remain predecessor-only; no new guest or physical/AppKit/mouse/full-package run is claimed. No production/frozen SQLite opens or installed GUI launch.

Finalization checks bounded source edits,329 source/doc paths,30 predecessor evidence manifests, raw production56/installed5/canonical, all46 backlog statuses/gates/Mind-last, append-only logs and local links; separate process reads frozen bytes without test replay. Independent review unavailable, rustfmt unavailable/no installs. All work local/uncommitted/unpushed. [Scope](SCOPE.md), [handoff](HANDOFF.md).
