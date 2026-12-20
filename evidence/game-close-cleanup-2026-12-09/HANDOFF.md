# Handoff · game Close/remove cleanup

Read [README](README.md), [audit](AUDIT.md), [contract](../../system/virt-armv7/ui/GAME_LIFECYCLE.md), [final manifest](final-verification.json) and [separate readback](roundtrip-verification.json). Do not replay these frozen one-shot runners or overwrite their outputs.

Runtime change only games.h helper/end_game. Target full-byte board/history/control clearing; preserve other dedicated game/settings. Idle/target-owned shared nodes/counters clear, other active owner preserved. Home retains. New-game menu, actual moves, rules/dead-material/bots/undo regression unchanged. No save/layout/index change or process architecture.

Five baseline failures retained; sanitizer4 suites×3/cleanup5712 checks/run,12 assertion mutants, identical directed ARM×2, actual OS32+scratch persistence/reproducibility/Builder57 compile boot, four actual QMP cold boots with full ELF-address RAM snapshots/frame repetition PASS. Copied legal played fixture/tag only, not physical input. pointer-v1 observer failed before QEMU on compiler-eliminated seed_state; v2 observers account for it without guest injection. Source/host/directed ARM checks cover seed, no separate actual-OS QMP symbol claim. Final-byte identity only before/after Home+Close; later new-game/remove config saves expected.

Private serialized lifecycle, not all-copy erasure, process freeing/teardown/security enforcement or independent review. Active other-owner nodes may hold stale deeper historical bytes. Physical/AppKit/package/device/persistence/tournament rules unqualified. U-40 IN_PROGRESS; storage/authority/hardware gates/U-12/U-13/U-14/U-18 BLOCKED/Mind-last remain. Production/frozen SQLite never opened; installed/as-built/shortcut/canonical not replaced.

Next: read-only choose another concrete reproducible reversible defect, not replaying accepted tests or inventing arbitrary features/limits. Storage/persistence/authority/device/trust contracts still gate their corresponding tasks. Do not turn this state-clearing helper into a claimed process supervisor or automatically wipe another active owner's search.
