# Supervisor lifecycle evidence · 2026-12-09

## Result and scope

**PASS — private trusted serialized host policy experiment only.** Four generation-scoped service records compose the unchanged authority and IPC experiments. Bounded attempts, fixed backoff, startup/health leases, fresh domain/root/endpoint per attempt, explicit recovery, and synchronous stop/crash/watchdog/remove cleanup. No real service launch, processes, scheduling, timer, VM enforcement, public ABI, architecture adoption or Builder integration.

[Contract and source](../../system/virt-armv7/experiments/supervisor/README.md) · [Plan](PLAN.md) · [Handoff](HANDOFF.md).

## Actual acceptance

- [run-v1/result.json](run-v1/result.json): PASS, preserved. [Final run-v2](run-v2/result.json): complete acceptance repeated after adding resource-release→successful retry, zeroed replacement root, simultaneous leases/retries, and authority domain lifetime retirement. Implementation header unchanged; directed test source differs, each run retains exact inputs.
- Strict Clang C11 `-Wall -Wextra -Werror -pedantic`, host AddressSanitizer/UndefinedBehaviorSanitizer. LeakSanitizer disabled as unsupported. [Directed output](run-v2/directed.stdout): budget/readiness/heartbeat/stop/manual recovery/stale reports; queued/inflight/replied requests × stop/crash/watchdog/remove; sender wipe, surviving-client GONE, no replay, expiry before close; domain/object/grant/endpoint exhaustion and partial cleanup; resource recovery, simultaneous leases, generation retirement and uint64 boundary cases.
- Two 100000-transition Python control-plane oracle corpora, each repeated: 200000 generated transitions / 400000 C executions per accepted run, 390 semantic snapshots per seed, success and denial for all nine operations on both seeds. Random corpus has no client messages or global resource pressure; those composition cases are directed, not randomized coverage.
- [Eight targeted mutants](run-v2/mutations/result.json): all compile and fail assertions. Stop replenishment, stale crash, leaked domain, late watchdog, wrong controller, early retry, service-generation wrap, unchecked deadline. Mutants deliberately unsanitized; not an independent audit.
- ARMv7 freestanding API probe **compile-only**. No supervisor ARM link/boot/runtime result. The earlier IPC guest harness is not supervisor execution.
- No independent review completed: prior child-session lookups failed and no child was created. No security review or proof claimed.

## Preservation and readback

[Checkpoint](checkpoint.json): 284 baseline source files; exact backups under `before/`. Only seven predeclared status/log files may change; six supervisor source/doc files are new. Source inputs include supervisor, unchanged IPC and unchanged authority. Previous ten frozen stages are recursively checked, along with raw installed/production file inventories; SQLite is not opened. WORKLOG and DAILY_PROGRESS are appended, not rewritten.

[Final verification](final-verification.json) records source/evidence SHA-256, previous manifests, local links, all 46 backlog IDs and protected inventories. [Roundtrip](roundtrip-verification.json) is separate readback. These one-shot outputs must not be rerun or replaced after success. Both accepted run directories remain immutable.

No GUI launch/install/download/publication/commit/push/ADB/RF/hardware, no canonical ELF/installed/shortcut/production replacement. Process readback checks own test Builder/helper/QEMU/model executables absent without LaunchServices relaunch.

## Remaining gates

U-12/U-13/U-14/U-18 remain BLOCKED. Trusted controller identity is a forgeable model token, not authentication; raw IPC does not enforce readiness. Managed resources must not be closed/revoked outside supervisor APIs. No concurrent access, hostile callers, restart dependency graph, supervisor self-recovery, side-effect cancellation or replay safety beyond rejecting automatic replay. Limits are fixtures, not approved Lite budgets.

Old GUI isolation/full application rollback, physical AppKit input, background mouse/package acceptance, durable persistence/delivery, qualified device/driver/modem/RF and process/security architecture remain unverified. Mind U-37 remains optional, last, NOT_STARTED. Next bounded work: existing early-page release hygiene with host full-page wipe/denial/reservation tests and a separate QEMU image, not a new allocator or process architecture.
