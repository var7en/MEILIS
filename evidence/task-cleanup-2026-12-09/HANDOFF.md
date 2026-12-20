# Task cleanup handoff

## Accepted bounded result

Existing private task cleanup checked in final host-v2 ASan/UBSan/repeat/9 assertion mutants and same directed source in original-header privileged ARM control-plane QEMU (two identical builds/runs). MMU/timer/User entry are mocks in both directed environments; actual OS regression separately 32/32 plus prior scratch persistence/reproducibility, two exact-source cold boots PASS. Only runtime change: inactive task_launch_step returns IMAGE_FAILED before MMU/timer/User entry; original baseline failure preserved. [README](README.md), [audit](AUDIT.md), [readback](roundtrip-verification.json).

Isolated runtime ELF 59cb38cf61f98a48f6c725aa739265121efa20f27ecba39072c97c08a8dd50ad; canonical 944e700e985d2d16d7d5d3dc9fdbbd318850b549857920f5da9e5b487bc76cdb untouched. No new allocator/process/IPC architecture. Untrusted pointers, forged metadata, async/sync direct concurrent calls and physical erasure not qualified. Independent review absent.

## Recovery

Installed/user-data restore is not needed: those bytes were not replaced. Source backup/hash baseline in before/ and baseline.json. Revert only after checking for later user edits: task.c adds only the inactive guard; three new test files are stage-owned but must not be deleted blindly if later work exists. Do not truncate append-only logs or rewrite historical evidence. Reversion loses the guard and needs fresh acceptance, not an application rollback claim. One-shot scripts and frozen outputs must not be reused.

## Next safe local prerequisite

Audit existing offline component/profile manifests and Builder read-only inventory for U-34/U-35 before designing a bounded local verifier. Exact profile/provenance/hash/dependency checks, unknown fail-closed and deterministic local tests are candidates, **not** permission for network downloads, automatic installation/hot reload, new trust root, signatures fabricated from hashes, GUI relaunch, canonical publication or physical device actions. Reuse existing inventory/schema rather than create a parallel format without first inspecting it. Capture a fresh baseline before any changes.

U-12/U-13/U-14/U-18 remain BLOCKED, all storage/authority/hardware/security/recovery gates and A-03/A-04/D-01…D-12 retained, D-02 deferred. Full U-01…U-46 not finished; Mind optional/last/NOT_STARTED, voice separate opt-in.
