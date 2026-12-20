# Handoff · Reduced panel effects

## Result

U-08 bounded source implementation and expanded acceptance-v4 PASS: reversible RAM-only opaque shared panels, both toggle routes, configured values retained, no toggle writes/new format. 3 × 100,000 actual-body sanitizer transitions, 7 assertion mutants, actual guest 32/32 plus persistence/reproducibility, identical 22-file fixture, with/without disk, 3 styles and 9 enabled navigation combinations/mode. Existing runtime/organizer/groups host+input and legacy/current controls regressions passed. Supplemental exact 57-file closure compile/ELF/boot and communications with/without disposable volume **PASS**. Preservation/readback must be PASS before treating the stage as frozen.

## Files

- Runtime: `system/virt-armv7/ui/phone.h`, `panels.h`, `settings.h`, `system/virt-armv7/ramfb.c`.
- New tests/contract: `system/virt-armv7/ui/test_reduced_effects_host.py`, `test_reduced_effects_input.py`, `REDUCED_EFFECTS.md`.
- [README](README.md), [audit](AUDIT.md), [acceptance-v4](acceptance-v4/acceptance.json), [supplemental](supplemental-v1/acceptance.json), [manifest](final-verification.json), [readback](roundtrip-verification.json).

V1 failure and v2 PASS retained; v3 is timeout-interrupted, not a final PASS. Use only new output paths; do not rerun one-shot frozen runners. The `work/ui/layout.h` generated fixture intentionally differs from captured source; everything else must match tested source closure. Captured `source-inputs` are immutable evidence.

## Preservation and rollback

300 baseline source/artifact paths and 3 additions, 15 previous frozen stages, production raw inventory and installed package, canonical ELF, append-only logs and 46 IDs are verified by finalizer/readback. Never open production/frozen SQLite, launch old GUI without permanent isolation, replace installed Builder/shortcut or publish canonical ELF automatically. RAM override clears on reboot; source rollback requires current-hash comparison and agreement, not copying the entire baseline over subsequent work.

## Next safe prerequisite

A read-only audit found existing Builder `project_manager/mod.rs` accepts a deserialized but unchecked `schemaVersion` and reads project manifests without a content bound, including before managed update/delete. A separate U-36 bounded host-only stage can reproduce these issues using synthetic projects and in-memory SQLite, then add an explicit supported-version/content-limit guard **before any write**. Do not use production projects, promise hostile-filesystem race protection, redesign storage transactions, change schema/version or infer package acceptance. Check current format/real project compatibility before selecting the limit. Preserve this frozen stage before editing new runtime source.

U-07 guest icon import and U-40 unfinished chess/checkers persistence need app-data/storage contracts; do not expand MEILUI01 arbitrarily. Solar theme needs actual place/time semantics. U-08 IN_PROGRESS; U-12/U-13/U-14/U-18 BLOCKED. A-03/A-04/D-01…D-12 intact, D-02 deferred, Mind optional/last/NOT_STARTED. No independent review, physical/AppKit/package/device qualification, measured energy/latency benefit or full backlog completion.
