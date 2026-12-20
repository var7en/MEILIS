# Limited automatic chess material draws

## Contract

The chess controller now ends a completed legal move with `CHESS_DEAD_MATERIAL = 3` when the resulting material is one of:

- king versus king;
- king and one bishop versus king;
- king and one knight versus king;
- kings and any number of bishops, provided **every bishop occupies the same square color**, regardless of ownership.

Exactly one king of each color is required. Pawns, rooks, queens, unknown piece values, missing/duplicate kings, two knights, bishop plus knight, and bishops on both square colors are not classified. Two knights versus king is intentionally excluded: inability to force mate is not the same as impossibility of any mate. This is only a sufficient test for a subset of dead positions, not a complete solver.

`dead_material()` is a pure private material predicate. It does not validate king adjacency, check, move history, promotion provenance or full position reachability. Arbitrary synthetic arrays accepted by the material predicate are not thereby certified legal chess positions. Transition fixtures use synthetic legal positions rather than replayed complete games.

`finish_turn()` updates turn/side and clears selection/promotion as before, then checks this predicate for chess only, before the existing legal-next-move early return. Standard setup remains playable; captures and promotions can enter a recognized class. No automatic initial-position import adjudication is added, because there is no new board import/resume path.

## Result consumers and lifecycle

- Wins remain `+1` / `-1`; stalemate remains `CHESS_STALEMATE = 2`.
- The bot's actual terminal-node path values both named draw codes at zero.
- The UI displays `Ничья: нет материала`, separately from `Пат. Ничья` and either winner.
- The existing controller blocks further board moves and computer turns on a terminal result. Existing RAM history can undo the move into the draw.
- The board declaration, history capacity, save format, layout and Builder's literal 57-file list are unchanged. No board persistence or new save call is added. Draughts paths retain their previous results and capture-chain handling.

## Checks and boundaries

See [versioned evidence](../../../evidence/dead-material-draws-2026-12-09/README.md). The live [`test_dead_material.c`](test_dead_material.c) includes the actual rules, bot and games controller with explicitly stubbed drawing/platform functions. It checks full-byte predicate purity, material classes, bishop square-color pairs and ownerships, a deterministic 100000-array corpus, transitions/captures/promotions, stalemate/mate, draughts, actual terminal bot scores and controller undo/no-save. Additional signed-byte extremes and actual atlas metrics are evidence-only checks.

Strict Clang ASan/UBSan runs disable unsupported LeakSanitizer (`ASAN_OPTIONS=detect_leaks=0`). Directed ARM/QEMU also stubs platform/drawing functions and runs one privileged harness; it does not qualify physical input, AppKit, actual rendered draw screens, package/device integration or isolation. Static atlas metrics place the new status ink within x=24…280, y=142…165, before the board at y=190; this is not screenshot acceptance.

Not implemented: all dead positions, repetition, move-count draws, draw offers/claims, clocks, complete tournament rules, persisted unfinished games, network play or 3D variants. U-40 remains **IN_PROGRESS**. Installed Builder, shortcuts, canonical ELF and production profiles are not replaced by these source-only changes.

## Future verification

Do not rerun frozen one-shot evidence scripts. Copy current UI sources into a fresh disposable directory, compile `test_dead_material.c`, `test_rules.c` and `test_games.c` with the same strict sanitizer flags recorded in evidence, and place binaries/logs only in a new output. Use a separately copied ARM source tree for `image.py test --out <new-evidence-output>`; never default to the canonical build directory. A failure must remain separately recorded rather than being overwritten by a corrected run.
