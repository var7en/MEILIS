# IPC lifecycle experiment · 2026-12-09

## Result and limits

**PASS — private serialized model only.** [Contract/source](../../system/virt-armv7/experiments/ipc/README.md), [plan](PLAN.md), [handoff](HANDOFF.md). Not a completed U-14, IPC syscall, process/VM isolation, public ABI, adopted kernel architecture, security audit or full OS completion. U-12/U-13/U-14/U-18 remain BLOCKED, Mind U-37 last/NOT_STARTED. No runtime/Builder integration.

Fixture: 4 service endpoints, 16 request slots, 64 bytes in each direction, sender quota 4, configurable endpoint credit 1…16. Endpoints bind service-owned root ALL grant; send needs WRITE on same authority object. FIFO per endpoint, generation retirement, copied Q→INFLIGHT→REPLIED→take, terminal cancel/timeout/revoke/gone, synchronous close/revoke reconciliation, absolute monotonic logical deadlines. Unread replies expire and revoke too. Terminal results retain sender/global quota until take, sender close wipes. Cancellation does not undo external effects or copies held by a service. All callers/memory/identities trusted and serialized.

## Actual runs

| Evidence | Outcome | What it proves |
|---|---|---|
| [run-v1](run-v1/result.json) | PASS, superseded | Initial strict ASan/UBSan host suite, two corpora × 100000 steps/repeat, snapshots, 8 targeted mutants |
| [run-v2](run-v2/result.json) | Final host PASS | Same IPC implementation; additional explicit every-length 0…64 copy independence/tail sanitation, terminal stability and intermediate close/sibling checks; full suite repeated |
| [guest-v1 link stderr](guest-v1/link.stderr) | FAILED link | Missing freestanding AEABI memclr8/memcpy8 support; no guest execution/acceptance claimed; exact inputs kept |
| [guest-v2](guest-v2/result.json) | Final directed ARMv7 PASS | Same final directed C test source, separate Cortex-A15/QEMU ELF, two cold-process runs, identical UART output |

Final host metrics: 200000 unique Python event/list oracle transitions, 400000 C executions including exact repeats; all 13 operations have both success and denial on both seeds. 390 full semantic snapshots/seed include authority memory, endpoints, all request/reply arrays and free generations; operation payload/output comparisons on every receive/take. Invariants after each operation, byte-for-byte state/output preservation on denials. Eight isolated deliberate code mutations compile then fail runtime assertions. Directed generation/time/order exhaustion uses synthetic near-max fixtures, not probabilistic corpus coverage. LeakSanitizer explicitly disabled on this unsupported macOS host; ASan/UBSan enabled.

Guest ELF SHA-256: `7fcb52a96fad970dd9e7ee24efc0997598e4f622f3f1f081828a9d38fad0cf76`. Own entry/linker/128 KiB stack, PL011 test output, semihost exit; no disk or network devices, no GUI. Single privileged context, MMU/caches off. This is **directed model runtime only**, not the host oracle corpus on ARM, kernel integration, task isolation, driver/hardware, performance or RAM-budget qualification. The host runner's separate probe is still compile-only; do not merge the two claims. `guest-v2/commands.json` records exact tools/options; versions, linked segments, source inputs and logs retained.

Independent child review did not run (session lookup failures); self-oracle/mutation testing is not independent review. No kernel enforcement inferred from a private trusted struct model.

## Preservation / recovery

`checkpoint.json` and 273 baseline source copies/hashes precede implementation. Authority dependency unchanged. [Final verification](final-verification.json) recursively covers this stage's actual inputs/results/failures, plus current protected source hashes; [roundtrip](roundtrip-verification.json) reads them back. Prior frozen stages, installed app and production profile are checked as raw files without opening SQLite or launching GUI. Logs append only, receipts recorded. No test Builder/helper/QEMU left by this stage; process check uses `ps`, never app-state relaunch.

Installed Builder/shortcut, canonical ELF, HOME4/MEILUI01 layouts, production projects/disks/SQLite, immutable Preview and previous evidence are not replaced. No install, publication, commit/push, hardware, ADB or RF. Protected A-03/A-04/D-01…D-12 unchanged, D-02 deferred. To abandon the experiment, leave its directory/evidence unreferenced: no production runtime rollback is needed. If restoring status docs is desired, use the saved `before/` copies only after comparing later work; never blindly replace live user files or truncate append-only logs.

## Next safe work

Separate supervisor/restart-budget contract and model: bounded failure loops, fresh service lifetime, explicit stop/recovery, no authority resurrection or automatic retry of potentially side-effecting IPC. Do not start actual services or integrate into kernel/Builder based on this PASS. Storage/persistence/delivery/security/hardware/package-input gates remain open. The full U-01…U-46 list is not complete.
