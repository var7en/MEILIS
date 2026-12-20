# Game history and search ownership · 2026-12-10

## Result: bounded PASS, not completion of U-40 or MEILIS

Undo previously cancelled the other game's search retained through Home. Four strict sanitizer-built baseline cases (both target games × both orientations) fail at `search_kind==old_owner` after actual `game_ui` Undo. The only runtime change now invalidates search when `search_kind==(int)draughts`. Selection/promotion reset, rules, board/save layout and human+bot-round Undo semantics remain.

[Contract and reusable test](../../system/virt-armv7/ui/GAME_HISTORY.md) · [plan](PLAN.md) · [retained failed attempts](ATTEMPTS.md) · [handoff](HANDOFF.md).

| Executed campaign | Result and scope |
| --- | --- |
| [Baseline](baseline-v1/result.json) | Four actual-controller assertion failures, not sanitizer crashes. Actual other-game search started and advanced four nodes before Undo. |
| [Host](host-v1/result.json) | 26800 grouped history/ownership checks per run ×3 strict Clang ASan/UBSan; leak detection disabled. Rules/games/dead-material/cleanup/special-transition suites also each ×3. |
| [Mutation](mutations-v1/result.json) | Ten unique compiled behavioral mutants each detected by an assertion, no sanitizer error. Wrong owner/never cancel/chess-only, no selection reset, wrong snapshot, eviction/chain/duplicate-entry faults. |
| [Directed ARM](arm-v2/result.json) | Two byte-identical builds/two cold QEMU runs,26800 grouped checks each; exact game headers, same test bodies with libc/assert/output/entry adapters and drawing/platform stubs. Not renderer or physical input acceptance. |
| [Fresh OS/Builder](regression-v1/result.json) | Copied actual OS32/32, private persistence/reproducibility, unchanged literal57 Builder input closure/compile/ELF/console boot. Fresh guest and embedded ELFs match SHA `19b113fd06c58bf3e71a51a0e2562df1194bc5a676b782e001c37d5916b01f76`. Not compared for equality with protected old canonical. |

Coverage includes 129 reversible legal controller turns and chronological capacity64 snapshots/all64 Undos for both games/orientations; branching after seven Undos; mandatory/free capture-chain and free-stop normal/give-away snapshots; pending promotion at full history; actual incremental bot response then decision-point Undo; foreign search full nodes/counters/seed ownership; other game's dedicated state/settings/no-save. Counts are grouped checks, not independent legal-position counts. No claim of replaying the historical6338-position campaign.

## Retained limitations and unsuccessful attempts

`arm-v1` compiled but failed linking before QEMU because its reused libc adapter lacked `__aeabi_memcpy4`. V2 adds only that byte-copy wrapper to the private support copy. Original outputs/runner remain. A mistaken request using historical `ses_invalid` started no subagent: this is an assistant execution error, not independent review. See [attempt record](ATTEMPTS.md). No further lookup/retry performed.

No physical/AppKit/mouse/package acceptance, new real-ramfb ownership campaign, game persistence, repetition/fifty-move/full tournament rules, storage durability, malformed-board validation, process/security enforcement or all-copy erasure is claimed. Existing close/remove contract is separate; Undo does not zero all historical bytes. No Rust/native host source change or new Rust/native campaign in this stage. Mind remains last.

## Integrity and reproducibility

The before snapshot and [checkpoint](checkpoint.json) pin330 existing source/doc paths and predecessor `fbccdc6b1543aac809c5f3f3fedb7c312eccac892547141b952241299dccc726`. Two live files are added: `GAME_HISTORY.md` and `test_game_history.c`; Builder's57 list is unchanged. [Final manifest](final-verification.json) and [separate-process readback](roundtrip-verification.json) verify indexed source, stage evidence, frozen predecessors, append-only log prefixes, protected production56/installed5 files, canonical ELF and unchanged46 task statuses. Protected SQLite files are hashed as raw bytes only, never opened with SQLite. Frozen runners must not be replayed; new campaigns require fresh copied sources/output directories.

All work is local, uncommitted/unpushed; installed/as-built/shortcut/production/canonical are not replaced. No install/network/device/RF/purchase/publication action. User date is 2026-12-10; UTC timestamps are recorded as actually reported by the host, not relabelled.
