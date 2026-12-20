# Private supervisor/restart lifecycle experiment · 2026-12-09

## Scope and prior checkpoint

Follow IPC final manifest `b66cd59846510eca333d3621cfba97ee12d6967c702f75eeb9236f56720e26da`. Separate trusted serialized policy model composing unchanged authority/IPC. No process launch/scheduler/VM/kernel integration/ABI/Builder/storage/hardware. Preserve 284 prior sources except the same seven status/log files; installed/production inventories and all previous frozen evidence protected. U-12/U-13/U-14/U-18 remain BLOCKED; Mind last NOT_STARTED. Numeric limits are fixtures, not approved Lite budgets.

## Contract before implementation

- One zero-initialized model, boot once to mint a trusted controller domain, four service records with generation-scoped IDs. All memory/identity/pointers trusted; no concurrent calls, resets/copies of a live instance or direct lifecycle edits. Controller identity is a harness check, not authentication.
- Register policy: total start-attempt limit 1…4 per explicit recovery epoch (includes first attempt), nonzero fixed retry delay and startup/health TTL in uint64 logical time. Never replenish budget on successful readiness/heartbeat, graceful stop or time passage. Explicit trusted recover (STOPPED/FAILED) resets budget without starting; remove/register creates a new service generation. Neither is an automatic fallback.
- STOPPED→explicit start; attempt increments budget even when allocation fails. A successful allocation creates a fresh authority domain, own root ALL object and endpoint (credit 4); no inherited capabilities, client grants, automatic discovery, replay or side-effect retry. STARTING requires exact current domain token to report ready before TTL; RUNNING heartbeats extend TTL. Stop/remove synchronously close domain and all its resources via IPC wrappers.
- Accepted attempt may end STARTING, BACKOFF (future retry) or FAILED. Return true means accepted transition, not successful service launch. Denials preserve all model/output bytes. Partial allocation failure closes the partial domain, including generations already consumed; not a transaction rollback. Reasons bounded: crash, watchdog, resource exhaustion, clock exhaustion; no unbounded log/queue.
- Current-run crash report must match exact service generation/domain lifetime; stale ready/heartbeat/crash fail. Failure closes service domain immediately, wipes sender-owned IPC/authority bytes, invalidates service endpoint and old granted client routes. Surviving clients receive GONE unless already terminal. Restart does not repair old routes or retry requests, and cannot undo already performed external effects.
- Advancing logical time is monotonic and first advances IPC expiry, then expires active service leases at `deadline <= now`; then attempts at most one due BACKOFF restart per service. Retry delay >0, attempt count bounded and no loop over missed intervals: large time jump never burns multiple starts for one record in one tick. No wall-clock thread/watchdog/timer, actual launch, progress guarantee or running-process liveness.
- Addition overflow never wraps: start with unrepresentable TTL consumes an accepted attempt and enters FAILED/CLOCK; failure with unrepresentable retry time enters FAILED/CLOCK. Ready/heartbeat extension overflow denies unchanged; existing lease can expire normally. At max time no viable future service start exists.
- Externally supplied IPC caller code may manipulate client-owned resources through the existing wrappers, not close/revoke controller or managed service lifetimes outside supervisor APIs. Readiness is not enforced by raw IPC: harness must not publish service root/grants before RUNNING. No claim of dependency graph/security policy/supervisor self-recovery.

## Acceptance

1. Strict C11 ASan/UBSan directed tests: stale events, each Q/I/R × stop/crash/watchdog/remove cleanup, all resource-allocation failure stages/partial cleanup, bounded retries despite readiness/stops/large ticks, manual recovery, no automatic replay/grant resurrection, fixed service capacity/generation retirement and uint64 time exhaustion. LeakSanitizer explicitly disabled on unsupported host.
2. Separate Python policy oracle composed with saved event/list authority/IPC oracle; two 100000-step control-plane corpora, each repeated, results + all semantic snapshots every 257 steps/final, invariants/denial preservation per op. Random control-plane corpus has no client message workload; resource/IPC composition checked by directed tests, not misrepresented as randomized coverage.
3. Targeted mutants must compile and fail assertions. ARMv7 compile-only probe, not runtime/architecture qualification. No real service launches.
4. Preserve failed outputs, exact executable source dependencies and tools. Fresh output paths, recursive hashes, final manifest/readback, append-only logs and ps cleanup check. No GUI/SQLite/production writes/publication.

## Stop conditions

Protected bytes changed, invalid caller assumptions, unbounded retry, oracle/sanitizer mismatch, need for architecture adoption or hardware/real-service integration. Fix only private experiment and rerun to fresh path; do not claim full backlog completion.
