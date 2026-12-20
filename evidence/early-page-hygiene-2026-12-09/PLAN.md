# Existing early-page release hygiene · 2026-12-09

## Scope before edits

Follow frozen supervisor manifest `bf3956cb3d47bc256c7db8980044c37d987f2b1afc52e0e6014e16b594ce831f`. Preserve 290 baseline files and eleven previous frozen stages; only pages.c, its runtime README, five status documents and two append-only logs may change. Add exact-source host tests under `system/virt-armv7/tests/`. No canonical ELF, Builder/package/installed/shortcut/production/SQLite/layout/PL011 changes, no architecture adoption or hardware.

Existing allocator is a fixed four-page trusted single-CPU boot pool, not application authority. pages_acquire already zeros before handing ownership out. pages_release currently validates then clears owner without wiping: residual bytes remain until reuse. Implement volatile whole-page zero AFTER all denial checks and BEFORE owner becomes zero. Reuse existing API/addresses/owner rules. Strengthen boot self-check to dirty/check full pages and inspect zero immediately after release, not only after acquire. No owner-generation retrofit, concurrency, global memory discovery or claim of complete secure erasure.

## Acceptance

1. Strict C11 Clang ASan/UBSan exact pages.c host test. Map a private region at the fixture address using hint only, never MAP_FIXED; if unavailable fail closed rather than clobber existing host mappings. Canary adjacent/reserved pages; exhaustive sixteen reservation masks, owner/range/alignment/edge denials with byte-identical metadata and memory, full-page release/acquire zero, reuse and double free. Bounded deterministic model sequences verify every byte/state after each transition. LSan unsupported/disabled explicitly.
2. Targeted release mutants (no wipe, partial wipe, missing owner/reservation/range/alignment rejection) compile and must be rejected; do not weaken source/test when unsafe mutants merely fault. Preserve outputs.
3. Build fresh isolated QEMU image and run image.py test with isolated --out after inspecting its dispatch; never publish. At least two deterministic builds and standard boot/task/fault/timeout/console/storage/UI regressions. Real existing boot self-check must detect no-wipe mutant in private QEMU image if feasible. No physical/hardware qualification.
4. Fresh output directories/input copies/hashes, prior evidence/installed/production inventories, links/backlog IDs, append-only logs, process cleanup and final recursive manifest/readback. Preserve failures.

## Boundaries

Trusted validated boot record and metadata; no malicious raw pointers or arbitrary owner identity. Volatile overwrite covers addressed pool bytes, not stale CPU/register/external copies, RAM remanence, DMA, persistence or concurrent observers. Runtime single CPU and serialized callers remain required. U-12/U-13/U-14/U-18 remain BLOCKED; Mind last NOT_STARTED. Stop on protected-byte change, test discrepancy, mapping unavailable, unsupported toolchain or need to change architecture/security gates.
