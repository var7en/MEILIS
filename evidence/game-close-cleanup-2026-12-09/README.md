# U-40 · Built-in game Close/remove cleanup · 2026-12-09

Bounded source-only fix to private serialized game state; **not** a process/security architecture or completion of U-40.

## Reproduction and implementation

[Plan](PLAN.md) and [checkpoint](checkpoint.json) preceded edits. Five original assertions in [baseline-v1](baseline-v1/result.json) reproduce retained board/history/controls/search and unconditional cancellation of the other game's search. Only runtime edit: `end_game` and a private volatile byte-clearing helper in [games.h](../../system/virt-armv7/ui/games.h). [Contract](../../system/virt-armv7/ui/GAME_LIFECYCLE.md), [live test](../../system/virt-armv7/ui/test_game_cleanup.c).

Close/confirmed catalogue remove clear every target board/64-history byte and target controls. Other game and saved settings are preserved. Shared nodes/counters clear if idle or target-owned; other active owner retains the entire snapshot. Home retains RAM. New-game still resets then sets up the board through the actual menu. No board/save/layout/index change, new persistence or allocation/process teardown.

## Acceptance

- [Host](host-v1/result.json): strict Clang ASan/UBSan, cleanup5712 full-byte/ownership/lifecycle checks/run ×3 plus existing rules/games/dead-material suites ×3. Full256-pattern/two-game/three-owner matrix, other-state snapshots, settings/framebuffer canaries, repeated Close and actual menu restarts/moves.
- [Mutations](mutations-v1/result.json):12 compiled mutants fail intended assertions, not compilation/sanitizer-crash substitutes. Missing target/history/control/node clears, wrong ownership/idle handling, counters, last-byte, settings and other-history corruption.
- [Directed ARM](guest-v1/result.json): two identical builds/two cold QEMU runs of actual headers/test bodies, with libc/assert/output/entry adaptations and drawing/platform stubs.
- [Actual OS regression](regression-v1/result.json):32/32 QEMU plus scratch persistence/reproducibility, literal57 Builder closure/compile/ELF/console boot, copied sources/explicit private outputs. No publication.
- [Real pointer/RAM](pointer-v2/result.json):two identical actual-OS fixture builds/four cold QMP runs (twice diskless/twice private disk). Actual phone/rules/controller/kernel/ramfb/virtio input, no cleanup/render/input stubs. Copied-only legal played boards/history/paused Checkers search plus volume-tag declaration; exact adaptations recorded in [fixture diff](pointer-v2/ramfb.c.diff) and [layout diff](pointer-v2/layout.h.diff).
- Read-only QMP physical RAM dump addresses/sizes come from ELF symbols. Entire board/history bytes including padding and controls/shared search are compared. Home/reopen exact; Chess Close target zero with Checkers search unchanged; Checkers owner Close shared zero; actual menu restart/moves then catalogue first confirmation unchanged/confirmed remove target zero with other state/settings preserved. Full frames and RAM hashes repeat per disk mode.
- `seed_state` is compiler-eliminated from the actual-OS ELF; no separately observed QMP-byte claim. It is checked in source/host/directed ARM. [pointer-v1 observer failure](pointer-v1/result.json) is retained: it stopped before QEMU after two completed builds. Version2 transparently transforms the original runner/observer into fresh outputs and accepts only that documented optional symbol; no guest probe injected.
- Private5632-byte disk initial/post-Home+Close hashes match, not a transient-write trace. Later actual new-game/remove intentionally save configuration; final scenario disk identity is **not** claimed.

## Preservation and limits

[Final verification](final-verification.json) freezes current inputs/evidence and checks21 earlier stages, raw protected production56/installed5, canonical ELF,46 backlog IDs/gates and local doc links. [Separate-process readback](roundtrip-verification.json) checks final bytes without replaying tests or opening databases. Logs append only. No installed/as-built/shortcut/canonical replacement, network/install/device/RF/publication/commit/push.

Shared other-owner nodes may include stale deeper historical data: no all-copy secret-erasure claim. No memory freeing/process isolation/security enforcement, scheduling redesign, physical/AppKit/package/device acceptance or independent review. No game persistence/full tournament rules. U-40 **IN_PROGRESS**; U-12/U-13/U-14/U-18 **BLOCKED**, storage/authority/hardware gates and Mind-last retained. Whole backlog remains incomplete.

Frozen one-shot runners must not be replayed. See [audit](AUDIT.md), [handoff](HANDOFF.md).
