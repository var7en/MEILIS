# Private bounded IPC lifecycle experiment

**Private serialized model; tested on host and in an isolated ARMv7/QEMU harness, not kernel IPC, processes, a public ABI, security enforcement or an adopted architecture.** Preparatory U-12/U-14/U-18 work; their full results remain BLOCKED. See [plan](../../../../evidence/ipc-lifecycle-2026-12-09/PLAN.md), [kernel proposal](../../../../FOUNDATION/MEILIS_KERNEL_DESIGN.md), [authority proposal](../../../../FOUNDATION/MEILIS_SECURITY_AND_AUTHORITY_MODEL.md).

## Calling and lifetime contract

One zero-initialized `im_model`; all caller memory/identity trusted, all calls serialized. Do not copy/reset a live instance and reuse its keys. Tokens are meaningful only within the same instance; no encoded instance epoch. Callers cannot be hostile apps: structs are editable, keys forgeable, pointers not validated beyond NULL/length. Input/output buffers must be accessible, correctly sized and not overlap model memory or each other. Errors leave model/output unchanged. No pointers are retained.

`authority` composes the [private authority model](../authority/README.md) unchanged. `am_domain_create`, `am_page_create`, `am_delegate`, `am_read` and `am_write` may be used on this submodel by the trusted harness. **All revocation/domain close must use `im_revoke`/`im_domain_close`**, not the underlying `am_` destructive APIs: these wrappers synchronously reconcile endpoints and requests. No direct field editing except deliberate, invariant-preserving exhaustion test fixtures. This integration requirement is not a concurrency-safe implementation.

- Fixtures, not production budgets: 4 endpoints, 16 request slots, 64 bytes/request and 64 bytes/reply, sender outstanding limit 4. No heap, IO, blocking waits, background thread or retries.
- An endpoint is explicitly bound to the service's own root ALL-rights authority grant. One live endpoint per root grant. No ambient name resolution/discovery. Sender needs a WRITE grant referencing that exact object; READ is not send authority. DELEGATE alone is not enough. Recipients and service identities are supplied by the trusted harness, not authenticated.
- Fixed version `IM_VERSION=1` checked before send. It is an experimental schema tag, not wire encoding. C structures, endian/packing and pointers are **not** an IPC ABI. No protocol/parser or peer-version negotiation is claimed.
- `im_send` copies caller bytes into one request slot, returns generation-scoped request key. Input may immediately change; no borrowed buffer lifetime. `NULL,0` is accepted after normal validation; length >64, missing nonzero input or nonfuture deadline fails. Successful sends consume sender/global slots and active endpoint credit. Endpoint limit is chosen at open (1…16).
- `im_receive` is restricted to the endpoint's owner, selects FIFO by per-endpoint sequence and copies a sanitized message out. It then wipes the stored request bytes and marks INFLIGHT. Independent endpoints have independent FIFO. No global fairness or scheduler is promised. The receiver copy remains outside the model's wipe guarantee.
- `im_reply` requires that exact endpoint lifetime, owner and INFLIGHT request. It copies a bounded reply and marks REPLIED. Duplicate/late replies fail. `im_take` is sender-only and consumes REPLIED or terminal failures, wiping the slot and returning a sanitized bounded result. QUEUED/INFLIGHT cannot be taken.
- QUEUED, INFLIGHT and **unread REPLIED** all consume endpoint credits. Replies have no separate overflow queue. Cancel/timeout/revoke/endpoint loss scrub both payload arrays and drop endpoint credits immediately; a small terminal result still consumes sender/global slots until taken or sender close. Cancellation itself can therefore not bypass sender quota. No notifications are queued separately or silently discarded.
- Sender may cancel any Q/I/R request; terminal states CANCELLED/TIMEOUT/REVOKED/GONE cannot change. Transport cancellation/revocation cannot roll back service side effects or erase its caller-owned copies. An INFLIGHT operation is only logically abandoned, not forcibly preempted by this model.
- Domain close wipes its sender requests immediately. Service/root close or explicit endpoint close destroys endpoints and yields GONE to still-live senders. Revoking a send grant/subtree yields REVOKED, including unread replies; unaffected siblings survive. Reconciliation precedence within an operation: dead sender→wipe, missing endpoint→GONE, missing send grant→REVOKED, elapsed deadline→TIMEOUT. Previously terminal failure stays terminal, unless its sender closes.
- `im_advance` supplies nondecreasing **logical** uint64 time; time moves only through this API. At `now >= deadline` Q/I/R expires, including unread replies. A reply does not extend TTL. This is end-to-end unread-result lifetime, not simply a server execution timeout. UINT64_MAX absolute deadline is supported without addition; after time reaches max no new future request is possible. No clock driver, timer, wakeup, delivery or wall-clock policy exists.
- Endpoint/request lifetimes increment nonzero uint32 generations and permanently retire at max instead of wrapping. Authority generations retain the same policy. Endpoint send order is uint64 monotonic and refuses new sends at max without mutation; close/reopen creates a new endpoint generation and resets its order. Restart does not reconnect or retry old requests.

## Checks and execution

`im_invariants` checks the documented well-formed state: authority, endpoint root/owner uniqueness and credits, live sender/generation/rights/object references, active deadlines, unique endpoint order, sender quotas, state/payload shape and zeroed inactive bytes. It is not a validator of arbitrary hostile memory corruption.

`test_ipc.c` directed cases cover Q/I/R × cancel/expiry/grant/endpoint/service/sender close, descendant vs sibling revoke, FIFO after low-slot reuse, independent endpoints, sender/endpoint/global backpressure, unauthorized access and output preservation, exact/max lengths/NULL/version/object, stale reply and restart, generation retirement/order/time exhaustion. Corpus runner preserves all model and output bytes on every denial, checks invariants after each step and closes all remaining domains at end.

`test_ipc.py` uses a separate Python event/list model (FIFO lists rather than C minimum-order scans), composed with the already-tested authority graph oracle. Two deterministic 100000-step corpora each repeat byte-for-byte. Every operation result and receive/take payload compares exactly; every 257 operations and at corpus end, complete semantic snapshots include all authority bytes/generations, all endpoints/requests and both payload arrays, including free/terminal slots. Eight deliberate isolated mutants exercise specific directed assertions. This is self-testing, not independent human/security review or exhaustive fuzzing.

```sh
python3 system/virt-armv7/experiments/ipc/test_ipc.py --out /absolute/fresh/output/path
```

Requires normal Python (not `-O`) and host Clang ASan/UBSan with ARMv7 compile target. LeakSanitizer is explicitly disabled: unsupported by the macOS runtime. Runner builds exact saved source inputs and records compiler/Python versions, corpora, expected/actual/repeat output, mutant copies/logs and recursive hashes. ARMv7 probe is freestanding **compile only**, not link/boot/runtime or latency/RAM qualification. No new dependencies/downloads.

## Verified 2026-12-09

- `run-v2`: strict host Clang C11 ASan/UBSan, directed tests plus two 100000-transition corpora, each repeated; 390 complete semantic snapshots/seed. Eight targeted mutants rejected by runtime assertions. All lengths 0…64 explicitly verify independent request/reply copies and sanitized tails; intermediate domain close preserves independent sibling requests, terminal cancellation survives later revoke/close/expiry. `run-v1` also passed before these extra directed checks; it is superseded, not overwritten.
- `guest-v2`: exact same final `test_ipc.c` directed assertions, freestanding ARMv7 Cortex-A15 link plus two independent QEMU cold-process runs PASS. This private ELF has its own entry/stack/PL011/semihost exit, no disk/network, MMU/cache off, one privileged test context. No model operations execute through real IPC syscalls or isolated tasks. The large Python-oracle corpus was run on host only, not ARM. `guest-v1` failed to link missing AEABI memory helpers; logs/copies retained. Test support now provides those helpers. Production PL011/runtime sources untouched.
- Host runner's ARMv7 probe result remains compile-only; the separate guest result is a stronger but strictly **directed-model-only** runtime check. Neither result qualifies a process architecture or hardware. Independent child review unavailable; oracle/mutations are self-tests.

```sh
python3 system/virt-armv7/experiments/ipc/test_guest.py --out /absolute/fresh/guest-output
```

Guest runner uses existing Xcode Clang, local Rust `rust-lld` and QEMU; no install/download. Semihosting is enabled solely for this trusted fixture's exit call, never for untrusted packages. See [frozen evidence](../../../../evidence/ipc-lifecycle-2026-12-09/README.md).

## Not implemented

Syscalls, real process identity/VM/scheduler, synchronization/IRQ/SMP, user-pointer validation, DMA/shared pages, wait/wakeup, automatic timeout clock, cancellation acknowledgement, atomic external side effects/exactly-once operations, retries/idempotency policy, service supervisor/restart budgets, events/notifications, persistence, storage commits, crypto or actual permissions. Not integrated into runtime, image, Builder or canonical ELF. A-03/A-04/D-01…D-12 unchanged, D-02 deferred. Mind U-37 remains last and NOT_STARTED.
