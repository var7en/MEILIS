# Runtime input — checkpoint 2026-12-08

## Baseline saved before runtime edits

- Read project AGENTS/HANDOFF, current status/backlog/roadmaps, relevant journals and protected decisions. Earlier entries are historical snapshots, not current claims.
- `inventory.py`: PASS, 325853 files / 20510 directories / 667 links under parent `Meilis OS`; no traversal/UTF-8 errors. `inventory-before.jsonl` records path/stat without following links; 236 first-party text files hashed in `source-before.json`. This is NOT a semantic audit of every file or binary/dependency verification. Build outputs, archives and user data were not rewritten.
- Original prospective runtime sources and recovery docs copied into `before/`.
- Canonical ELF remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; installed Builder/shortcut and production data must not be replaced.

## Plan / acceptance

1. Preserve existing action-only keyboard API for non-phone screens; add raw evdev events for phone focus routing, release/repeat/modifier handling and fail-closed input.
2. Share bounded UTF-8 editor between dial, SMS and reminder text. Keep caller buffers/counters synchronized. Validate complete candidate phone numbers; never submit/send from Enter implicitly. Preserve Home RAM retention and Close/remove wipes, including stale focus invalidation.
3. Render cursor/selection and provide coherent EN/RU on-screen/physical input; do not claim IME/grapheme/bidi/security or persistence.
4. Update Builder source inventory for transitive includes. Build only isolated ELF; run host sanitizer and QEMU focus/navigation/communications regressions. Preserve failures.
5. Append actual results and next step to logs/status. No entire-backlog completion claim.

## Current state at initial checkpoint

Only inventory/backups/documentation have been written for this stage; runtime implementation/build/tests NOT YET performed. Input/organizer models were tested in the preceding stage, not equivalent to integrated runtime.

Independent review unavailable: attempts to invoke child with non-existent session IDs were rejected (no agent started; no review claim). Continue local review/tests without presenting them as independent audit.

## Implementation checkpoint (after initial baseline)

- Created `ui/text_entry.h`, integrated shared editor into dial/SMS/reminder, raw virtio release/repeat events, cursor/selection and full UTF-8 code-point decoding. Updated three transitive Builder inputs; old action API retained.
- First isolated fixture ARMv7 build PASS (`build-first.log`), before latest decoder/SYN_DROPPED/focus changes; not final acceptance.
- New `ui/test_text_entry.c`: Clang ASan/UBSan PASS (`host-entry-first.log`), 200000 transitions and explicit ownership/modifier/UTF-8/number-boundary cases. No QEMU integrated input result yet.
- Pointer focus is synchronized after each tap, not only after a redraw, so batched pane transitions cannot retain a stale focus generation.
- Further review attempts again failed before spawning (invalid session IDs); no independent review claimed. Do not repeat these IDs.
- Canonical ELF/installed Builder/production data remain outside this stage's build targets. U-06 remains IN_PROGRESS until runtime tests; no whole-backlog completion.

## Final acceptance — isolated runtime, 2026-12-08

Earlier checkpoints above are historical. All jobs listed below have completed; no pending job remains at this checkpoint.

| Check | Final evidence | Result / boundary |
|---|---|---|
| Shared private models | `models.log` | ASan/UBSan, 115805 UTF-8 records, 30000 edits, 100000 input and 50000 organizer transitions, 49673 UTC dates PASS; ARMv7 model compile-only |
| Actual runtime bodies/editor | `host-runtime-fourth.log`, `host-runtime-fourth/` | ASan/UBSan PASS; focus/counts/full wipe, UTF-8 decoder/renderer, navigation draw/hit-test, raw bounds/releases/repeats/SYN_DROPPED/failure; 200000 adapter transitions |
| All-apps build/repro | `build-v3.log`, `build-v3-repro.log`, `fixture-v3/`, `fixture-v3-repro/` | All 23 regular files, including objects/config/programs/init/ELF, byte-identical; fixed local toolchain/profile, not cross-toolchain reproducibility |
| Raw keyboard + screen input | `input-qemu-fifth.log`, `input-qemu-fifth/serial.log` | fixture-v3 PASS: number limits/cursor/select/gap, EN/RU/editing, dual Shift/Ctrl/Caps, held/stale key/modifier across Home/overlay, Enter no-send, recipient roundtrip, Home retention and Close/remove/restore wipe for dial/SMS/note; legacy navigation |
| Controls/backward compatibility | `controls-final.log`, `controls-final/` | fixture-v3 PASS: correct legacy ELF, 3 styles × 3 nav, MEILUI01/CRC/persistence/cold boot/Close/local toggles |
| Communications/settings | `communications-final.log`, `communications-ram-final.log` | fixture-v3 PASS in 3 styles with disposable MEILUI01 and without disk; unavailable modem never reported as sent/called |
| Full core regression | `regression-final.log`, `regression-final/` | final sources, canonical layout: 32/32 QEMU plus isolated persistence PASS; two clean identical program/init/ELF builds |
| Builder bundle | `embedded-final.log`, `embedded-final/` | 52 inputs include closure/compile/ELF/console boot PASS; added text_entry/text_input/text_keyboard transitive headers |
| Android companion | `android-native-second.log`, `android-native-second/result.json` | focus sync after tick/tap/Back; Back uses phone_back; native compile/link ARM64+ARMv7 PASS only, no APK/install/ADB/runtime |

### Artifact identity and preservation

- All-apps fixture-v3 / fixture-v3-repro ELF: `316267d30c733395a852715d8dbc75ccd17881276fa15c77419a25b25b7b7519`.
- Canonical-layout final-regression ELF: `314b15e3b12fe528e7eab1f8d00238484fa96c899eefb7b8831381ff99af1324`. Layout differs from all-apps fixture; unequal hashes are expected and not a reproducibility failure.
- Canonical published ELF remains `944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb`; its four release artifacts, canonical layout and protected decisions match the earlier baseline. No publication/installation/commit/push.
- All 56 observed production files under `~/Library/Application Support/org.meilis.osbuilder/` still match `../backlog-development-2026-12-08/production-observed-hashes.json`, with no additions. This is an observed-set comparison, not an atomic/full user-data audit. Installed Builder/shortcut/projects/SQLite/disks were not replaced.
- Prior backlog-development evidence hashes remain unchanged; frozen controls evidence/manifests are not rewritten. New source/evidence identities and checks are in `final-verification.json`, produced by `finalize.py` after the recovery records are updated.
- Earlier Preview was built before this runtime-input stage and is **not** a package of these new sources. Its separate guest-window visual verification remains NOT VERIFIED. Three QEMU captures here (mixed selection, number cursor, reminder input) were viewed; they do not prove Preview window behavior.

### Preserved failed attempts

- `host-runtime.log`: unused `no_service` harness warning under `-Werror`, fixed by asserting expected state.
- `input-qemu-first.log`: tap on the edge of Select; corrected to its center. `input-qemu-third.log`: Python immutable string assignment, corrected to list. `input-qemu-fourth.log`: wrong expected note byte count after valid Home retention; now explicitly tests retention and clears before entering a new sample. These are harness/oracle failures, not established runtime defects.
- `controls.log`: missing/wrong legacy fixture path; final run uses `evidence/settings-readiness-2026-12-07/device-final/meilis.elf`.
- `android-native.log`: missing Python image import path, corrected in disposable compile harness. Earlier intermediate PASS logs remain historical, not final-source acceptance.
- Independent review did not occur: child session requests were rejected before an agent started. Local checks are not presented as independent review or security audit.

### Limits / next code step

U-01/U-06/U-09 remain IN_PROGRESS; U-04 NOT_STARTED; U-01…U-46 is not complete. Input integration is private to dial/SMS/note: no stable ABI/IME/grapheme/bidi/normalization/full Unicode font or third-party input qualification. Unsupported code points render as one fallback glyph; focus generations are not authority. No new third-party runtime component was imported in this stage.

New organizer store remains RAM-only and is not connected to UI, persistence or delivery. `org_due()` is a repeatable query, not a background delivery service. Next safe code scope: RAM-only shared organizer UI with separate entry points and no duplicate store; then explicit storage/time/lifecycle/permission gates for persistence/signals. MEILFS01 stays read-only; second-FLUSH failure does not guarantee rollback/durability. Password manager/Security/Mind, physical boot/recovery/drivers/modem/RF and Android/Windows/Linux runtime remain unqualified. A-03/A-04/D-01…D-12 preserved, D-02 deferred, V4 PROPOSED, Lite not qualified, T-P-08 BLOCKED/NOT TESTED.

## Reproduction (from project root, use new output names)

```sh
python3 system/virt-armv7/ui/test_runtime_host.py --out evidence/input-runtime-2026-12-08/host-new
python3 evidence/input-runtime-2026-12-08/build_fixture.py --target fixture-new
python3 system/virt-armv7/ui/test_runtime_input.py evidence/input-runtime-2026-12-08/fixture-new/meilis.elf evidence/input-runtime-2026-12-08/fixture-new/config.json --out evidence/input-runtime-2026-12-08/input-new
python3 system/virt-armv7/image.py test --out evidence/input-runtime-2026-12-08/regression-new
python3 evidence/input-runtime-2026-12-08/test_android_compile.py --out evidence/input-runtime-2026-12-08/android-new
```

Do not reuse frozen output directories, run `image.py` without isolated `--out`, or run Android packaging in production/source directories. Model/embedded/communications/controls runners have their own output/scratch options. Final manifest script is one-shot and refuses an existing result.

## Recovery

Start with `AGENTS.md`, current top of `PROJECT_STATUS.md`, this file, `HANDOFF.md`, `final-verification.json` and latest WORKLOG/DAILY_PROGRESS entries. Check recorded source hashes against current files before resuming; do not restore `before/` blindly over subsequent work. No job is pending at final checkpoint. New logs/evidence must use new paths; frozen prior evidence/manifests remain unchanged.
