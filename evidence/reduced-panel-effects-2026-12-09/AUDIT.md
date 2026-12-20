# Audit · U-08 reduced panel effects

## Scope and implementation

Four existing runtime files change: `ui/phone.h` owns one zero-initialized shell RAM flag; `ui/panels.h::glass()` returns after an opaque fill within the same bounds; `ui/panels.h::panel_action()` replaces the old destructive zero-effects action with a flag toggle; `ui/settings.h` exposes the second route; `ramfb.c` reports the private diagnostic. No `volume.h`, layout field, icon, slot, build index, kernel/API or dependency change.

The panel's wallpaper branch still calls `flip()` and `emit_layout()`; the override branch does neither. Existing theme/material/style/navigation controls keep their normal semantics. Configured values are not a rollback snapshot: edits made while overridden are the values used when returning to normal rendering. Shared glass rendering includes shade, appearance, app folders and system groups. It does not disable every effect in the shell.

## Verification history

- Initial actual-body host run passed. Acceptance-v1 then exposed a surviving `panel-stuck-on` mutant: alternating entry routes let a broken panel route hide behind the settings toggle. This was a **test-oracle defect**. The preserved v1 failure was fixed by 50,000 consecutive calls per route, without runtime changes.
- Acceptance-v2 passed three strict ASan/UBSan host runs × 100,000 toggles; all seven compiled mutants triggered assertions. Full-panel pixels/canaries and scratch unchanged in reduced mode, materials 0–3, strengths 0–100, two colours/group paths, and off-mode comparison to captured pre-change rendering are covered. Full-panel cases sample strengths 0/25/50/75/100; the smaller scratch test visits every integer strength. Off-mode reference comparison uses strength 67, not an exhaustive image matrix.
- V2 actual guest passed 32/32 checks plus existing scratch persistence/reproducibility; directed with/without private volume, three styles/both routes, shade/folder pixel samples, no toggle disk/HOME4 writes, theme still functioning, preserved configured material/effects and separate-process cold boot.
- Acceptance-v3 added system groups and enabled-mode Home/Close across nine style/navigation combinations; the with-volume directed suite completed, but the runner was interrupted at the harness's 120-second background limit (SIGTERM 143). Its partial output is retained and is **not** final acceptance. No surviving relevant child process was observed before starting v4 with an adequate timeout.
- Final expanded acceptance-v4 **PASS**: all host/mutation/32 guest/persistence/reproducibility checks repeated; nine enabled-mode style/navigation Home-retain/Close-wipe combinations and three group routes per disk mode passed. Three legacy host suites, three legacy input suites and nine legacy/current controls combinations passed; 22 rebuilt fixture files identical.
- Supplemental-v1 **PASS**: exact 57-file Builder include closure compile/ELF/boot, plus communications with/without disposable volume. This supplements source acceptance, not installed Builder GUI/package qualification.

The host program extracts actual rendering/action/section-10 bodies but uses explicit stubs outside them. The QEMU campaign uses synthetic QMP input, not physical/AppKit/native mouse qualification. A screenshot pixel is a bounded colour assertion, not whole-screen visual equivalence.

## Visual inspection

Three lossless PNG derivatives of v2 PPMs were opened: section-10 settings, restored appearance panel and reduced shade. The RAM toggle/explanation and chip labels were reviewed. Actual font-atlas widths were also checked: panel labels 180/157 px fit 190 px chips; settings toggle 259 px and explanation 346 px fit their available width. This is not a human usability or accessibility audit; rectangular opaque corners are intentional.

## Adjacent work not implemented

- U-07: guest custom icon data are currently build-time const input; safe guest import/reset/storage needs a contract.
- U-40: unfinished chess/checkers sessions need app-data persistence, not arbitrary new MEILUI01 fields.
- Solar theme lacks explicit native location/time-provider semantics.
- A read-only next-prerequisite audit found that Builder `project_manager/mod.rs` deserializes `ProjectManifest.schema_version` without checking support, and uses unbounded manifest reads before managed open/update/delete. That is a candidate for a separate bounded U-36 stage, not a U-08 change or an authorization to touch live projects.

## Gates

No independent review was obtained; failed child-session lookups created no reviewer. No runtime memory/process/authority/security enforcement, persistence/delivery, real device qualification, measured latency/RAM/battery benefit, Lite acceptance, installed-package update or full backlog completion is established. Installed/profile/canonical/as-built evidence must pass raw-hash preservation before finalization; production/frozen SQLite are never opened. All A-03/A-04/D-01…D-12 gates remain; D-02 deferred and Mind last.
