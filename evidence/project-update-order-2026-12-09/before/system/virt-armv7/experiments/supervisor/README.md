# Private supervisor/restart policy experiment

**Trusted serialized host-only model, not a process supervisor, scheduler, kernel enforcement, public ABI or adopted architecture.** Nothing launches a real service. Numeric limits are test fixtures, not approved MEILIS Lite budgets. Related U-12/U-13/U-14/U-18 remain BLOCKED; Mind U-37 stays last/NOT_STARTED.

## Contract

Zero-initialize one `sm_model`, then `sm_boot` once. Boot mints a controller authority domain; calls check this exact generation-scoped identity. All structs, keys, callers and memory are trusted: these forgeable values are not unforgeable capabilities/authentication. Never reset/copy an active model, call it concurrently or edit its internals outside test fixtures. Output/caller buffers must not alias model memory. No dynamic allocation or wall-clock work.

Four service records have generation-scoped IDs; remove wipes a record but retains its generation, which retires rather than wraps at UINT32_MAX. Each registration defines total start attempts 1…4, nonzero fixed retry delay and lease TTL. These are private policy inputs, not externally approved OS budgets. State graph:

- `STOPPED` → explicit trusted `sm_start` → `STARTING` (or allocation-failure `BACKOFF`/`FAILED`).
- `STARTING` → exact current lifetime reports ready → `RUNNING`. Running heartbeat extends lease. Readiness/heartbeat never replenish attempt budget.
- Current-lifetime crash or logical lease expiry closes the domain immediately, then `BACKOFF` if attempts remain and retry time is representable, otherwise `FAILED`.
- Trusted stop handles STARTING/RUNNING/BACKOFF → STOPPED, closes any domain, and does **not** reset attempts. Start is denied at spent budget, even after a graceful stop.
- Only explicit controller recovery of STOPPED/FAILED resets attempts; it never starts automatically. Remove/re-register creates a new service ID. These privileged operations deliberately permit a new policy epoch; the budget does not constrain a malicious controller.

Return `true` for start means **accepted attempt**, not successful allocation/launch. Each accepted attempt consumes one unit, even if clock/domain/object/grant/endpoint resources fail. Success creates a fresh authority domain, own root ALL page and IPC endpoint with credit 4. Partial failure closes the partial domain through `im_domain_close`; consumed generations are not rolled back. No inherited client grants, automatic discovery, dependency graph, replay, grant resurrection or retry of external side effects. Root objects initially contain zeros.

Ready/heartbeat/crash require exact service ID and exact current domain lifetime. Old reports cannot affect a replacement. Readiness is not enforced in raw IPC: trusted harness code must not publish service grants before RUNNING. IPC close wipes outgoing sender-owned messages; surviving callers' nonterminal Q/I/R requests become GONE, old routes stay invalid after restart. Already terminal results remain terminal. Model wipe cannot erase copies already delivered to external caller buffers or undo side effects.

`sm_advance(controller, now)` rejects backward logical time. First advance IPC expiry, then expire all active service leases with `deadline <= now`, then attempt at most one already-due restart per record. Positive delay prevents same-tick failure/restart loops. Missed intervals are not replayed; new lease is relative to current logical time, not old deadline. Equal time is accepted. No real timer, scheduling, progress guarantee, dependency restart, supervisor self-recovery or process liveness proof exists.

All uint64 additions fail closed. Unrepresentable start TTL consumes accepted attempt and enters FAILED/CLOCK without allocating. Unrepresentable retry time enters FAILED/CLOCK. Unrepresentable ready/heartbeat extension denies unchanged (existing lease can expire). Generation exhaustion retires slots. There is no future start at max time. Denied calls preserve all model bytes; creation returns a zero key, booleans return false.

All destructive lifetime changes for managed/controller domains must go through supervisor APIs. External clients may operate only their own resources through existing authority/IPC contracts, with destructive authority operations through IPC wrappers. Directly closing managed domains/revoking their root/endpoint violates this experiment's caller assumptions; there is no background reconciliation to make that safe. This is policy composition over earlier **trusted models**, not enforcement against a hostile caller.

## Verified runs · 2026-12-09

`run-v1` PASS; `run-v2` repeats the full acceptance after adding explicit resource-release→successful retry, zeroed replacement root, simultaneous service expiries/restarts and authority-domain generation retirement. Implementation header unchanged between runs. Final run-v2: 200000 unique control-plane transitions, exact repeat (400000 C executions), 390 semantic snapshots/seed; each of 9 operations has success and denial on both seeds. Eight selected mutants all compile and fail assertions; ARMv7 freestanding probe compile PASS, no link/runtime. No independent child review ran (session lookup errors), no security audit. [Frozen results/recovery](../../../../evidence/supervisor-lifecycle-2026-12-09/README.md).

## Acceptance runner

```sh
python3 system/virt-armv7/experiments/supervisor/test_supervisor.py --out /absolute/fresh/output
```

Creates a fresh immutable input copy (supervisor, IPC and authority dependencies), exact command log, strict C11 Clang `-Wall -Wextra -Werror -pedantic` ASan/UBSan host binary, directed resource/IPC cleanup suite, two 100000-step Python control-plane oracle corpora with exact repeat and full semantic snapshots every 257 steps/final. Denial preserves all state bytes; invariants run after every transition. Eight separate selected mutants must compile then fail runtime assertions. LeakSanitizer is disabled because unsupported on host; mutation executables are deliberately unsanitized assertion-sensitivity checks, not sanitizer results. Timeouts bound runner subprocesses.

The random oracle uses separate dict/event/list state on the frozen IPC/authority Python oracles. It exercises supervisor control policy, not randomized client message traffic or global resource pressure: directed tests cover Q/I/R cleanup and all four allocation-failure stages. Oracle/mutations are self-tests, not independent review. Strict ARMv7 Cortex-A9 freestanding **compile-only** probe touches the APIs; no supervisor ARM link/boot/runtime qualification claimed. Test binaries include the earlier IPC compile-probe function as a small directed API smoke test; prior sources are not edited.

[Plan and evidence](../../../../evidence/supervisor-lifecycle-2026-12-09/PLAN.md). Never reuse a run output path or one-shot checkpoint/finalizer. Failed outputs must be retained. No kernel/Builder/main image/profile/SQLite/PL011/package/installed app/hardware changes, no install/download/publication. Model PASS alone must not integrate it or complete blocked backlog items.
