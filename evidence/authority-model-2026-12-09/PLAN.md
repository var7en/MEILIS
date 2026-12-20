# Private resource-lifecycle experiment · 2026-12-09

## Scope

Host-only, single-threaded executable model of generation-scoped domains, bounded page objects and attenuated grants. Relates to U-12/U-13/U-14/U-18 prerequisites, **does not unblock their production result**. No kernel/Builder/UI/guest/storage integration. No architecture ADR/public ABI/security qualification. A-03/A-04/D-01…D-12 unchanged; D-02 deferred.

1. Verify profile-restore manifest/readback, preserve previous 267 source hashes and installed/production inventories before edits.
2. Create `system/virt-armv7/experiments/authority/` only: explicit private contract, freestanding C model, deterministic directed/property/differential host tests and ARMv7 compile-only probe.
3. Acceptance: cross-owner/stale tokens rejected without state/output change; rights only attenuate; handle/object quotas and exhaustion; subtree revoke; process close wipes released objects; slot reuse cannot resurrect stale references; counter exhaustion fails closed. Model invariants after every randomized transition; independent simple oracle for liveness/delegation where practical; sanitizer/strict warnings; repeat deterministic run.
4. No physical mappings, DMA, IRQ, timers, scheduler, IPC transport, authentication, crypto, persistence or app permissions claimed. Numeric model limits are test fixtures, not Lite budgets. Root mint/domain creation are trusted harness operations, not exposed services.
5. Save evidence, failures, source hashes, protected-source readback; update status/roadmaps and append-only logs. Close own tests. No install/publication/production changes.
