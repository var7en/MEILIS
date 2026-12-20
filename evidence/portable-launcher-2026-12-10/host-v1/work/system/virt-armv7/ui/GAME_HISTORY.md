# Bounded game Undo and shared-search ownership

Private serialized Chess/Checkers controller; not a process ABI, security boundary, persistence format or complete tournament implementation.

## Behavior

- Human decision points retain at most **64** full board snapshots for each game. On adding the65th, evict the oldest snapshot, shift the remaining63 chronologically, then append the new pre-move board. Undo restores the newest retained snapshot; empty history is a no-op. A new move after Undo replaces the discarded future branch; there is no Redo.
- In two-player mode each completed human turn is independently reversible. A mandatory multi-capture or freely stopped Checkers chain occupies one history entry, not one per landing. A pending Chess promotion already owns its pre-move entry, including when capacity is reached; cancelling it via Undo does not restore an already evicted oldest entry.
- In bot mode history remains a **human decision-point** history: Undo returns to before the player's move, also reverting a completed bot response. It does not create an extra snapshot for each computer ply. This preserves the existing guest `moves=2 → moves=0` expectation; an initial computer opening has no human history to undo.
- Undo restores the target board, clears its selection/pending promotion and decrements only its history count. If the shared search is owned by that target, invalidate it (`search_kind=-1`) because its root may now be stale. If the shared search belongs to the **other** game, preserve its complete nodes, owner, level, visit count and seed. An idle search stays idle. No search buffers are newly wiped by Undo; Close/remove follow [their separate contract](GAME_LIFECYCLE.md).
- Other-game board/history/controls, both settings and save hooks remain unchanged. Undo is RAM-only; it makes no claim to clear all old snapshot bytes. Only Close/remove owns the full-byte clear.

## Fix and verification

The previous Undo unconditionally set `search_kind=-1`, cancelling an unrelated search retained through Home. Four exact-controller baseline assertions reproduce this for both games and orientations. The runtime patch changes only that invalidation condition; rules, bot mode, capacity, board declaration, save layout and Builder's literal57 list are unchanged.

[`test_game_history.c`](test_game_history.c) is an opt-in host test of actual `rules.h`/`bot.h`/`games.h`/`pieces.h`, with stub drawing/timer/save hooks. Each full run performs **26800 grouped checks**, not independent legal-position counts. It checks:

- actual started/partially advanced search snapshots, foreign-owner retention, own-owner invalidation, empty Undo;
-129 legal reversible knight/Checkers-king controller turns, all retained chronological snapshots and64 successive Undos, both games/orientations;
-80 turns,7 Undos, a different legal branch, Undo and exhaustion of the retained prefix;
- mandatory/free capture chains and free-stop, normal/give-away, both orientations; pending promotion at full history;
- actual incremental bot reply then decision-point Undo in both games; other dedicated state/settings/no-save throughout.

Compile in a fresh owned output directory with `clang -std=c11 -O1 -g -Wall -Wextra -Werror -Wno-unused-function -fsanitize=address,undefined -fno-omit-frame-pointer test_game_history.c -o <private-output>`. On this macOS set `ASAN_OPTIONS=detect_leaks=0:halt_on_error=1` and `UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1`; leak detection is not claimed. Optional argument0…3 selects one foreign-owner baseline path (low bit game, next bit orientation).

[Versioned evidence](../../../evidence/game-history-ownership-2026-12-10/README.md) records strict host runs, compiled assertion mutants, fresh copied guest32/32+private persistence/reproducibility and Builder57 compile/ELF/boot. Directed ARM uses the same test bodies with libc/assert/output/entry adapters and drawing/platform stubs; see evidence for accepted vs failed attempts. None of this qualifies physical/AppKit/package input, all themes/rendering, storage durability, background-service isolation, arbitrary malformed boards, repetition/fifty-move/full tournament rules or independent review. U-40/U-42 remain IN_PROGRESS; Mind last.
