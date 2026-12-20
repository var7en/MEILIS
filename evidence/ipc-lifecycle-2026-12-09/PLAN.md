# IPC request lifecycle experiment plan · 2026-12-09

## Scope

Separate host-only serialized composition with the frozen authority experiment. Implement bounded copy request/reply transport, not syscalls/processes, not a selected kernel architecture, not an adopted public ABI. U-12/U-13/U-14/U-18 remain BLOCKED for their full results. No existing runtime/Builder/source inventory change except named status/log files. Mind U-37 remains last and NOT_STARTED.

## Contract to implement before acceptance

- Trusted harness identities/pointers; authority domains/grants retain their existing meanings. Service binds an endpoint to its own root grant with ALL rights. Sender holds WRITE to that exact root object; no ambient service names or discovery. Independent endpoint/request generations refuse counter wrap.
- Fixed fixture limits: 4 endpoints, 16 request slots, 64 bytes each direction; per-sender outstanding quota fixed by the experiment at 4, per-endpoint active credits chosen at open (1…16). Request/response copies are stored once in the slot, no caller pointer retained. Active credits include queued/inflight/unread replies; terminal failures consume only the sender/global slot until taken, cancelled sender can still fill its own quota. No hidden allocation, blocking, queue growth or retries.
- FIFO receive per endpoint using endpoint-local strictly increasing uint64 sequence; no global ordering guarantee. At sequence exhaustion sends refuse unchanged until endpoint lifetime ends. Receiver identity must match bound service; reply must match exact received request and endpoint generation. Duplicate/late replies fail without mutation.
- QUEUED→INFLIGHT→REPLIED→take+wipe. Sender may cancel Q/I/R and subsequently take CANCELLED; failures TIMEOUT/REVOKED/GONE are terminal. Revocation of send grant invalidates descendants through authority model; unread replies are not exempt. Endpoint/root close produces GONE to live senders. Sender close immediately wipes its slots without notification. Reconciliation happens synchronously in provided lifecycle wrappers, never via polling thread.
- Explicit monotonically nondecreasing logical time via harness advance; deadline must be strictly in the future. Expire Q/I/R at deadline including unread replies, scrub payloads, preserve terminal status until take. Advance is not a timer/scheduler or real clock. Equality expires; absolute UINT64_MAX is allowed, never add/wrap time. No external operation rollback: cancellation/revoke cannot undo effects already performed by a service or erase caller copies.
- All denials preserve model/output bytes. Valid accessible non-overlapping caller memory only; NULL allowed only for length zero with otherwise valid operation. Not user-copy, hostile struct validation, authentication, cryptography or actual capability enforcement.

## Acceptance

1. Directed owner/rights/object/version/length/null checks; FIFO after slot reuse, independent endpoints, queued/inflight/replied cancel/revoke/close/timeout, sibling survival, late duplicate reply, sender/receiver restart, global/endpoint/sender limits, wipe and all generation/order/time exhaustion edges.
2. ASan/UBSan with strict Clang C11; LeakSanitizer explicitly disabled (host unsupported). Independent Python event/list oracle two seeds × 100000 transitions, repeated; full semantic snapshots periodically; unchanged state/output on error and invariants after each operation. Targeted deliberately broken copies must be detected.
3. ARMv7 freestanding compile-only; no ARM runtime, link/boot, concurrency, security or latency qualification inferred.
4. Preserve all 273 baseline source hashes except named status/roadmap/log files; protect installed/production inventories and prior frozen evidence as raw bytes. Save exact executable inputs, corpora, versions and logs. No UI launch/install/network/hardware/publication. Final recursive manifest plus readback; logs append only.

## Stop conditions

Unexpected protected-byte change; unbounded retries; mismatch with oracle; sanitizer finding; invalid caller-memory assumptions; need for new authority/architecture decisions. Keep failures, fix only experiment, run into fresh output paths. Do not integrate after a model PASS alone.

## Acceptance extension after host run-v1

Retain original scope and no-integration gates. Add explicit copy-independence/tail sanitation for every size 0…64, terminal-state stability and intermediate-domain-close sibling survival. Re-run the full host acceptance in a fresh `run-v2`. Additionally build the same directed C assertions into a separate privileged ARMv7 Cortex-A15/QEMU fixture using its own entry/linker/stack/PL011 and semihost exit. Two cold-process runs, no disk/network, bounded timeout, exact logs and inputs. This is directed model runtime only: not full ARM corpus, MEILIS runtime integration, user tasks, MMU enforcement or hardware qualification. Keep failed link attempts as evidence. No main ELF or existing PL011 modification.
