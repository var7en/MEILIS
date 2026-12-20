# U-40/U-42 · Special chess transitions · 2026-12-09

**Test-only result; no runtime defect reproduced or product patch.** This fills specific coverage gaps rather than replaying the prior6338-position/perft campaigns. [PLAN](PLAN.md)/[315-path checkpoint](checkpoint.json) precede tests/edits. [Reusable live test](../../system/virt-armv7/ui/test_chess_special.c), [scope/run instructions](../../system/virt-armv7/ui/CHESS_SPECIAL_TESTS.md).

## Results

- [host-v3](host-v3/result.json): strict Clang ASan/UBSan, four selected cases48/24/32/222 grouped checks; full **326 fixture/probe/controller checks ×3 fresh processes**, no diagnostics. Full run groups assertions and is not326 independent game positions. Exact unchanged rules/bot/games/pieces source inputs retained.
- Castling both colours/directions: rights, each blocker, attacked origin/transit/destination, non-path b-file attack allowed; exact moved king/rook positions/flags. En passant both colours: victim removal, vertical/horizontal discovered self-check, check evasion, expiration, double-push entitlement; full-byte legality-probe restoration on allowed/denied moves. Four promotions straight/capture/colour. Actual game_ui controller calls: both orientations, special moves, pending promotion and post-move undo, one history entry, other game/control/settings preservation and zero save-hook calls.
- Promotion-button expected order is independent test-local data, not production's `promotions` array. Controller's expected transition invokes the production rule function and is an integration oracle, not an independent engine; direct fixture assertions separately cover rule effects.
- [11 targeted compiled assertion mutants](mutations-v1/result.json): castle rights/transit/rook placement, ep victim/probe restoration/self-check/expiry, forced queen promotion, missing controller history, swapped promotion buttons, missing undo copy. All failed named test assertions after successful compilation, not compiler/ASan/UBSan failure.
- [Directed ARM](guest-v1/result.json): **2 byte-identical original-header ARMv7 builds/2 cold QEMU runs**, exact326-check output. Test adapters only libc/assert/output/entry; stub graphics/timer/save remain. Privileged serialized harness, not actual desktop/render/QMP touch/input/installed package or process isolation. No disk/network attached.

## Retained earlier outcomes

[host-v1](host-v1/result.json) compiled all four selectors but each execution failed before assertions: current macOS AddressSanitizer does not support `detect_leaks=1`. This is a harness/platform failure, not game failure/PASS. [host-v2](host-v2/result.json) sets only `detect_leaks=0`, passes326×3 with original test. Before mutations the promotion-button oracle was strengthened to independent expected data in the stage/live test; **host-v3** runs fresh copied strengthened inputs. v1/v2 sources/output bytes are retained; no runtime/header changes or repeated frozen runners. No LeakSanitizer qualification claimed.

## Preservation and limits

All315 baseline source/doc paths unchanged except three status/backlog documents and append-only WORKLOG/DAILY_PROGRESS. New live test and its documentation are not in the shipped57-input list. Runtime headers/kernel/Builder/board/schema/save formats unchanged, so earlier full OS/Builder campaigns are not replayed/newly claimed. U-40/U-42 remain IN_PROGRESS; full tournament draws/repetition/move counts/history persistence/network/3D/magic/rewards remain open. All46 IDs/A-03/A-04/D/storage-authority-hardware gates/Mind-last retained; no independent review.

[Final manifest](final-verification.json) and [separate-process byte readback](roundtrip-verification.json) verify317 sources/docs,23 predecessor frozen stages, raw protected production56/installed5/canonical ELF, current evidence/log append prefixes. No production/frozen SQLite opens, installed/as-built/shortcut/canonical replacement, new guest integration, dependency/toolchain installation, network/device/RF/purchase/publication/commit/push.

[Audit and handoff](HANDOFF.md). Frozen one-shot evidence runners must not be replayed over their outputs; future validation uses new owned copied inputs/output directories.
