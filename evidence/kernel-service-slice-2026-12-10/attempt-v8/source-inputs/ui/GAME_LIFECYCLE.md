# Built-in game RAM lifecycle

Private serialized Chess/Checkers state, not a process ABI or security boundary.

## Contract

- **Home** changes the visible tool, retaining the game board, history, options and paused search state. It does not call `end_game`.
- **Close** and confirmed catalogue **remove** call `end_game` for the target game. Every byte of that game's board and 64-board history is zeroed, along with `saved_moves`, `draft_mode`, `player`, `inverted` and `menu_open`. A first remove/confirmation tap does not clear anything.
- The other game's dedicated state and both saved `game_mode` settings remain unchanged. Reopening a closed game initializes the menu/draft from those settings; the cleared zero board is inactive, not a legal playable position.
- Search storage is shared. If idle (`search_kind < 0`) or owned by the target, every byte of `nodes` is zeroed and `level`, `visited`, `seed_state` are reset; `search_kind` becomes -1. If owned by the other game, the entire shared snapshot is preserved. This corrects the previous unconditional cancellation of the other search.
- Starting/restarting a game still calls `end_game` before `setup_board`; selected options are held in the existing menu locals. Subsequent menu initialization reads saved settings. At the Close/remove checkpoint, Undo/rules/history capacity/board declaration were unchanged.
- Subsequent bounded Undo correction (2026-12-10): invalidate shared search only if owned by the game being undone, preserving a foreign search paused through Home. The 64-entry human-decision-point history, bot-round Undo, rules and board/save layout remain unchanged. See [history contract and tests](GAME_HISTORY.md).

`clear_game_bytes` uses volatile byte stores, including padding, without introducing a freestanding libc dependency. This is not a guarantee that every historical copy disappears: an active other-owner search can contain stale deeper nodes; local stack temporaries, rendering buffers and previously copied data are outside this contract. No allocation is freed, no address space/process is destroyed, no enforcement is added. Shared `resetting` and the other UI/settings/navigation states are not owned by this helper.

## Verification

[Versioned evidence](../../../evidence/game-close-cleanup-2026-12-09/README.md) records five original assertion failures. [`test_game_cleanup.c`](test_game_cleanup.c) includes actual rules/bot/games with drawing/platform stubs: strict ASan/UBSan, full-byte target checks, complete other-state/search snapshots, settings/framebuffer canaries, idempotence, actual menu restart/moves and all 256 nonzero byte patterns × two games × idle/two owners. Separate existing rules, games and dead-material suites remain required. Directed ARM uses the same test bodies with libc/assert/output/entry adapters and drawing/platform stubs; it is not real renderer acceptance.

Four cold actual-OS QMP runs (twice diskless/twice with a private MEILUI01 disk), from two identical builds, also use real phone/controller/kernel/ramfb/virtio pointer routes. The copied-only fixture sets up two legal played positions, history and a paused Checkers search; a copied-layout volume tag enables screen-volume builds. No cleanup routine or drawing/input function is stubbed. Read-only QMP physical-RAM dumps use ELF symbol addresses and sizes, including struct padding. Home/reopen retains exact snapshots; closing Chess clears only Chess while preserving the Checkers search; closing Checkers clears the shared stack; catalogue confirmation preserves state, confirmed removal clears its target and preserves the other game/settings. Frames and RAM hashes repeat within each disk mode. The compiler eliminated `seed_state` from this actual-OS ELF, so that global is checked in source/host/directed ARM, not claimed as a separately observed QMP symbol. The first observer's missing-symbol failure is retained; the revised observer accepts only this documented optional symbol, without injecting a guest probe.

The private disk has equal initial/post-Home-and-Close bytes, not a transient-write trace. Actual new-game/remove actions intentionally save configuration; final whole-disk identity is **not** claimed for the full scenario. These are synthetic QMP fixtures, not physical/AppKit/package/device qualification or independent review.

Fresh actual-OS regression and Builder's unchanged literal57-input compile/ELF/boot use copied sources and explicit private output directories. Canonical output, installed/as-built packages, production profiles and SQLite are not replaced or opened. Further real-pointer RAM observations and their precise limitations belong to the evidence record; do not infer physical input or process/security qualification from QMP.

No game persistence, background-search scheduling redesign, complete tournament rules, storage/trust/device or public architecture is introduced. U-40 remains **IN_PROGRESS**. Frozen evidence runners must never be replayed over their outputs; future tests require new copied inputs and a new output directory.
