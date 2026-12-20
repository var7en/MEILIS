# Special chess transition coverage

[`test_chess_special.c`](test_chess_special.c) is an opt-in host test of the existing exact `rules.h`/`bot.h`/`games.h`/`pieces.h`, not a shipped OS input, a new chess implementation or a board/save-format change. It adds directed coverage missing from the prior start-position perft/happy-path rules test: **326 fixture/probe/controller checks per full run**. These are grouped assertions, not 326 independent legal positions or a tournament-compliance count.

## Fixtures and oracles

- Castling, both colours and directions: initial and final king/rook squares/moved flags, side/turn/pass; deny moved king/rook, missing/wrong-colour rook, every intervening blocker, attacks on origin/transit/destination. Queenside attack on b-file alone must not deny castling.
- En passant, both colours: eligible capture removes the right pawn; deny vertical and horizontal discovered self-check; allow capture resolving a pawn check; entitlement expires after a different move; a double pawn push creates the correct immediate opponent capture. Every legality probe compares **all board bytes before/after**, including the captured-pawn square in rejected self-check probes.
- Promotion: knight/bishop/rook/queen, straight and capture, both colours; exact piece, squares/moved flags/side/turn/pass/pending selection checked.
- Actual controller calls, both board orientations/colours: castling/en-passant and all eight promotion paths, pending-choice undo and completed-move undo; full board snapshots, one history entry, no save hook calls, and other game's board/history/settings/controls unchanged. Promotion-button expected order is a separate test-local constant, not read from production's `promotions` array. Controller transition snapshots also call the existing rule functions; those comparisons are integration checks, not an independent rules engine. Direct fixture assertions separately check special-move effects.

Black fixtures reflect ranks (`i ^ 56`) and reverse piece signs/side, retaining files, castling directions and ep ownership. They are hand-constructed valid local scenarios, not a public FEN parser or arbitrary malformed-board contract. The test does not pass out-of-range square indices to private rule helpers.

## Running safely

Use a fresh owned output directory, and compile this test with the installed Clang and `-std=c11 -O1 -g -Wall -Wextra -Werror -Wno-unused-function -fsanitize=address,undefined -fno-omit-frame-pointer`. Set `ASAN_OPTIONS=detect_leaks=0:halt_on_error=1` on the current macOS toolchain (LeakSanitizer is unsupported); UBSan uses `halt_on_error=1:print_stacktrace=1`. Optional `-DSPECIAL_CASE=1/2/3/4` selects castling/en-passant/promotion/controller. Do not run frozen evidence runners over existing output directories.

[Versioned evidence](../../../evidence/chess-special-transitions-2026-12-09/README.md) records strict host ASan/UBSan runs, compiled assertion mutants and two identical directed ARMv7 builds/cold QEMU runs. ARM adapts only libc/assert/output/entry, retains exact headers and uses the same stub drawing/timer/save hooks. The harness is privileged and serialized; this is not actual UI rendering, QMP/physical touch, service isolation, installed-package acceptance or independent review. Host-v1's unsupported leak-check option failed before test assertions; host-v2 passed, and host-v3 strengthens the independent promotion-button oracle. No game runtime patch was needed.

Prior 6338-position comparison/start-position perft/full OS campaigns are not replayed or newly claimed. Threefold/fifty-move/complete dead-position rules, history persistence, future network/3D/magic/rewards and hardware/package gates remain open. U-40/U-42 remain IN_PROGRESS, Mind last. [Lifecycle](GAME_LIFECYCLE.md), [limited material draws](DEAD_MATERIAL.md).
