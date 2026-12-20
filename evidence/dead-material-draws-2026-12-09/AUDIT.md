# Audit · limited material draw adjudication

## Concrete defect and minimal change

Original `finish_turn` returned on any legal next move, including positions with kings alone, one minor, and same-color-square bishops. `baseline-v2` compiled the copied original header under ASan/UBSan and reproduced four `end=0` versus expected3 assertion failures. New code adds only a pure material scan, named terminal constants, the chess-only completion hook, bot draw scoring and separate UI text. The board declaration is textually identical; before/after diffs are in `supplemental-v1`.

The predicate counts exactly one positive/negative king, permits at most one minor or bishops-only material with one common square color, rejects all other piece codes/material. It does not prove general legality/reachability; exhaustive material-array fixtures are not exhaustive legal positions. Positive move fixtures are synthetic legal setups, not full-game replays. K+NN/K and inability-to-force-mate cases are deliberately not broadened.

## Coverage actually executed

- New host test includes actual `games.h` → `rules.h`/`bot.h` and piece pixels. Only platform/drawing functions are stubs. Exhaustive 62×61 ordered bishop-square pairs ×4 ownership combinations include bishop+knight and two-knight negatives; single minor/heavy/unknown classes, missing/duplicate kings, both bishop square colors, 100000 deterministic arrays compared to a separately written switch/mask oracle. Full bytes of each input board remain unchanged after the predicate.
- Actual legal move→play transitions for four classes/both side orientations, king/bishop captures, four promotion choices, K+NN non-draw, stalemate, Fool's Mate, normal/giveaway draughts and mandatory continuation. Supplemental signed-char range −128…127 × both sides plus extra multi-bishop and opposite-color/bishop+knight move negatives.
- Actual `search_node` leaf scores for both draw codes/side signs/same-or-switched parent side and a complete bare-king search to a terminal child. Actual `game_ui` move/capture/draw text, terminal move/computer blocking, full-board undo, stalemate/winner text and no save callback.
- Host strict C11 warnings-as-errors, ASan/UBSan, three complete new runs, previous perft197281/rules and games suites. LeakSanitizer disabled as unsupported; no leak claim.
- Ten compiled assertion mutants: no draw, mixed bishop square colors, two knights, bishop+knight, absent black king, ignored heavy piece, wrong square color, absent finish hook, wrong bot leaf and wrong draw UI text. Restored-copy test PASS; failed v1 mutant compilation is not included.
- ARM directed harness uses exact game headers and unchanged test bodies, only libc/assert/output plus entry/exit adaptation. Two clean identical ELF builds/two identical QEMU boots. One privileged test context, stub UI/timers, no production kernel integration of the harness or physical/GUI acceptance.
- Fresh actual OS copy: existing 32/32 QEMU plus scratch persistence/reproducibility, and literal 57-file Builder closure/compile/console boot. The top-level wrapper's wrong wording assertion failed after two zero-exit subprocesses; a separate non-executing readback verifies actual markers, 121 captured/work/live source files and equal OS/embedded ELF bytes. Do not describe the original wrapper itself as PASS.
- New text uses actual size2 atlas metrics: advance256/ink bounds [24,142,280,165], fits before the board. Static metrics only; no screenshot/rendered end-state/physical pointer/AppKit result is claimed.

## Preservation and nonclaims

[Final verification](final-verification.json) and [separate readback](roundtrip-verification.json) validate predecessor source inventory, explicitly allowed three runtime headers/test+contract/document additions, append-only logs, 19 frozen predecessor stages, protected production56/installed5 raw files and canonical ELF. Production/frozen SQLite is never opened, only byte-hashed. As-built packages and earlier snapshots remain immutable; no frozen one-shot runner is re-executed.

Not complete dead-position analysis, initial position import/resume adjudication, repetition, 50/75-move rules, draw claims/offers/clocks, persistent unfinished games, network, 3D, public game ABI or security enforcement. No independent review: attempts could not create a usable child session; no reviewer ran. Full U-01…U-46 remains incomplete, U-40 IN_PROGRESS/U-12/U-13/U-14/U-18 BLOCKED/Mind last. A-03/A-04/D-01…D-12 and D-02 deferred are unchanged.
