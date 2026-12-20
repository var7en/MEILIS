# Private authority/resource lifecycle · 2026-12-09

## Result: PASS in the private model only

Created `system/virt-armv7/experiments/authority/`: bounded generation-scoped domains, simulated objects, attenuated grant trees, per-domain unique-object/grant accounting, subtree revoke and synchronous domain close with cleanup. No production/runtime/Builder integration. [Calling contract and limits](../../system/virt-armv7/experiments/authority/README.md), [plan](PLAN.md).

Final code campaign: [run-v3/result.json](run-v3/result.json).

- Clang strict C11 warnings-as-errors, host ASan/UBSan, directed cases PASS.
- Two deterministic independent Python graph-oracle corpora: **100000 transitions each, then each repeated**; 200000 unique scenario steps / 400000 C executions. Success and denial occur for each of 7 operations in both seeds.
- Every transition compares result/returned key/read value/live masks; each rejection preserves the C state/output, invariants run after every step. Complete semantic snapshots match every 257 operations and at end: **390 per seed**, including dead-slot generations, all rights/owners/parent/object references, quotas and object bytes; no hash-collision/padding shortcut for these snapshots.
- Directed cases include all 7 source-right sets × 16 child-right combinations, owner mismatch, range/overflow/null boundaries, object and grant quota/pool pressure, sibling survival, intermediate-domain close, reachable **reverse-slot delegation chain depth 32**, stale reuse, wipe/zero-on-reacquire and final-generation/retired-slot exhaustion.
- **7/7 intentionally broken copies rejected by assertions:** owner check, attenuation, insufficient collection passes, unwiped bytes, domain/grant wrap and object quota. Isolated copies and logs retained in `run-v3/mutations/`; not exhaustive mutation analysis or security audit.
- ARMv7-A freestanding strict compile PASS; **not link, boot or ARM runtime**.

## Earlier runs / limitations

`run-v1` stopped because macOS ASan reports `detect_leaks is not supported on this platform`, before directed tests executed. LeakSanitizer was explicitly disabled, not reported as passed. Model uses fixed arrays/no dynamic allocation. `run-v2` passed the earlier, smaller tests; only `run-v3` qualifies final code. Final run preserves the five exact code/test inputs and tool version logs. README is explanatory, not executable input.

A separate agent review could not be obtained: attempted calls returned session lookup errors, no child reviewed this code. Python oracle and mutation tests are **self-tests**, not independent review. The private model assumes trusted caller identity, non-overlapping valid buffers and serialized access; editable structs and numeric keys are not unforgeable capabilities. No syscalls, virtual/physical mappings, DMA, scheduler, actual processes/permissions, IPC, timers, persistence or cryptography. No boot/security/Lite qualification, public ABI or adopted revocation policy.

U-12/U-13/U-14/U-18 remain **BLOCKED** for full results. Existing organizer/groups still RAM-only; old GUI/package/physical input/authority/storage/hardware gates remain open. No new dependency/library/model download, install, publication, commit/push, ADB, RF or hardware actions. A-03/A-04/D-01…D-12 unchanged; D-02 deferred.

## User clarification: Mind is last

U-37 remains NOT_STARTED, **last implementation priority**. Optional assistant: default invocation name «Мейлис», user can change the invocation name/phrase. Opt-in provider choice (compatible local model, explicitly connected online provider, future own option), based on verified device resources. Invocation settings do not imply always-on microphone access or silently using cloud. Only requirements were recorded; no assistant code/model implemented.

## Preservation / recovery

`checkpoint.json`, `baseline.json` and `before/` preserve 267 earlier source files; installed/production inventories were inherited from the verified profile-restore checkpoint. `final-verification.json`/`roundtrip-verification.json` record final source/evidence and readback. Production is only inventoried as bytes, never opened through SQLite. Source restore, if necessary, is a deliberate selection from `before/`, not an automatic overwrite of subsequent work. New experiment has no runtime entrypoint and can be left unreferenced; never remove its evidence to simulate rollback.

`start.py` and `finalize.py` are one-shot. Do not rerun in this stage. Run tests only into fresh paths. Prior frozen evidence is not edited. Final process readback uses `ps`, not a GUI tool that could relaunch apps. No project UI was opened by this experiment.

**Next bounded candidate:** explicit host-only IPC request/queue lifecycle contract (bounded buffers, sender generation, cancellation, backpressure, close/revoke and stale response rejection) in a separate experiment/checkpoint. Define ownership and lifetime semantics before code. No implicit adoption or guest integration is authorized by this result.
