# U-40 · Limited dead-material draws · source-only acceptance

A concrete missing adjudication was reproduced before the runtime patch: four original-header fixtures made a legal move into a recognized material class but retained `end=0`. The new limited predicate now finishes those games as draws without treating code 3 as a white win in UI or bot.

## Results

| Layer | Evidence | Result |
|---|---|---|
| Checkpoint | [checkpoint.json](checkpoint.json) | 309 predecessor paths captured; latest startup manifest and protected raw inventories checked |
| Original baseline | [baseline-v2/result.json](baseline-v2/result.json) | Four compiled assertion failures, one per material class; original header copies retained |
| Strict host | [host-final-v2/result.json](host-final-v2/result.json) | Actual three headers, ASan/UBSan; new test ×3, 146403 predicate/leaf checks per run plus transitions/controller; previous rule/perft and games suites PASS |
| Mutations | [mutations-v2/result.json](mutations-v2/result.json) | 10/10 compiled mutants fail assertions, accepted copies restored and retested |
| Directed ARM | [guest-v2/result.json](guest-v2/result.json) | Two byte-identical builds/two identical QEMU cold runs, exact three headers, platform/drawing stubs |
| Additional checks | [supplemental-v1/result.json](supplemental-v1/result.json) | 512 signed-byte/side cases, multi-bishop and negative transition cases, unchanged board declaration, actual atlas static text bounds |
| Actual OS/Builder | [regression-readback-v1/result.json](regression-readback-v1/result.json) | 32/32 QEMU plus existing scratch persistence and reproducibility; 57-file bundled-source include closure/compile/ELF/console boot, both execution exit codes 0 |
| Preservation | [final-verification.json](final-verification.json), [roundtrip-verification.json](roundtrip-verification.json) | One-shot final inventory and separate-process readback; no package replacement/SQLite open |

The regression wrapper's post-execution report check used the wrong expected wording and failed after both subprocesses succeeded. The separate readback uses actual established PASS markers and verifies captured/work/live sources and ELF equality, **without rerunning** the suite. The original failed wrapper/report remains intact.

## Limited behavior

Only K/K, K+B/K, K+N/K and bishops-only material with every bishop on the same square color. Exactly one king of each color; reject other material/missing or duplicate kings/unknown piece values. Not a full legal-position validator or dead-position solver. Board declaration, wins ±1/stalemate2, draughts, layout/save/build index retained; new private terminal code3, bot zero, distinct Russian status. No new storage/API/ABI/save operation.

[Runtime contract](../../system/virt-armv7/ui/DEAD_MATERIAL.md) · [Audit](AUDIT.md) · [Handoff](HANDOFF.md) · [Plan](PLAN.md)

## Failed attempts retained

- `baseline-v1`: unsupported macOS LeakSanitizer option stopped before main; not a reproduced defect.
- `host-final-v1`: incorrect stalemate test fixture moved queen to give check; corrected fixture only, runtime patch unchanged.
- `mutations-v1`: no-draw mutant caused unused-counter `-Werror`, not counted as an assertion detection. V2 retains variable uses.
- `guest-v1`: test adapter omitted `guest_main`; headers compiled, link failed before execution. V2 adds entry/exit wrapper.
- `regression-v1`: successful test executions but failed outer wording assertion; independently postchecked as described above.

No independent review occurred. Child-session lookup calls failed; no reviewer ran and failed lookups are not review evidence. No toolchain/dependency install, network download, GUI launch, device/RF, publication, commit or push. Local/uncommitted changes only; U-40 and the full backlog remain incomplete, storage/process/authority/hardware gates and Mind-last retained.
