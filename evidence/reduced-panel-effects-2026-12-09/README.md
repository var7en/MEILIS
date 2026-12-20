# Reduced panel effects · 2026-12-09

**Bounded source-only U-08 PASS.** An optional RAM-only opaque panel override replaces the old destructive zero-effects action. Configured effects, material and strength are retained; both Settings and appearance-panel routes toggle the same flag without save/HOME4 emission. Default is off; Home/application Close retain the shell setting, a new boot clears it. No persistent layout/schema/build-index change.

## Evidence

- [Final expanded acceptance-v4](acceptance-v4/acceptance.json): three strict ASan/UBSan actual-body runs × 100,000 consecutive route toggles; framebuffer/canaries/scratch, all materials/strengths with explicitly bounded sampling, pre-change renderer comparison; **7/7 compiled assertion mutants**.
- Actual OS **32/32 QEMU checks plus existing scratch persistence/reproducibility**. Fixture rebuild identical across 22 files; 118 captured source inputs.
- Directed with/without disposable MEILUI01 volume: three styles, both routes, opaque shade/appearance/folder/group pixel samples, unchanged toggle disk/HOME4, configured values retained, real local theme toggle and cold-boot default false.
- Nine enabled style/navigation Home-retain/Close-wipe combinations **per volume mode**; three pre-existing host suites, three pre-existing input suites, nine legacy/current controls combinations.
- [Supplemental closure/communications](supplemental-v1/acceptance.json): **PASS**. Exact 57-file Builder include closure compile/ELF/boot; communications with/without private disk. This is not packaged Builder GUI acceptance.
- [Preservation manifest](final-verification.json) and [separate disk readback](roundtrip-verification.json): required final checks of 300 baseline paths plus three additions, 15 prior frozen stages, raw installed/production inventories, canonical ELF, append-only logs, local links and 46 stable IDs.

## History and limitations

`host-v1`, failed `acceptance-v1`, passed `acceptance-v2` and interrupted `acceptance-v3` remain intact. V1 exposed an alternating-route test-oracle defect; corrected consecutive route tests detect the surviving mutant without runtime changes. V3 hit the harness's 120-second SIGTERM timeout; v4 is a new run, not an overwrite. See [audit](AUDIT.md) for test extraction/stubs, sampling and visual inspection limitations.

Representative v2 settings/restored appearance/reduced shade PNG derivatives were viewed. Opaque square panel corners are intentional. This disables a particular shared glass path, not all effects. No measured RAM/latency/energy saving or accessibility/Lite qualification is claimed. No independent review obtained; failed child-session lookups are not review. Synthetic QMP is not physical/AppKit/mouse/device/package qualification.

Installed Builder/shortcut/as-built Preview/canonical ELF/production projects/disks remain unchanged. Production/frozen SQLite never opened. No network/download/installation/publication/commit/push/hardware/RF action. **U-08 remains IN_PROGRESS**, and storage/process/authority/hardware gates remain. U-07 guest icons, U-40 unfinished-game persistence and native solar providers are not implemented; Mind last.

## Continue safely

Read [contract](../../system/virt-armv7/ui/REDUCED_EFFECTS.md), [plan](PLAN.md), [audit](AUDIT.md) and [handoff](HANDOFF.md). One-shot runners are frozen evidence, not reusable commands; use new copies/output paths. Disabling the RAM flag or rebooting needs no disk rollback. Never restore `before/` blindly over later user changes.
