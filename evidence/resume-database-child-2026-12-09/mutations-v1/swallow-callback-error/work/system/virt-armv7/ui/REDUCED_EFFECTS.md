# Reduced panel effects · private ARMv7 UI contract

`reduced_effects` is an optional **RAM-only shell rendering override**, default `false`. It is not a persistent setting, an energy-saving service, a new material or a change to the layout/storage formats.

## Behaviour

- Settings → Appearance → Style/material → **Без эффектов панелей (RAM)**; the appearance panel also has **Без эффектов (RAM)** / **Вернуть эффекты**. Either route toggles the same flag.
- While enabled, `glass()` fills its existing panel rectangle with `BACKGROUND` and returns before transparency, blur, corner capture and material processing. The shade, appearance panel, app folders and system-tile groups share this path. Opaque rectangular corners are intentional.
- Panel geometry, content, controls and hit targets do not change. This is not a blanket disable of wallpaper, icon antialiasing, all rounded controls or every visual effect in MEILIS.
- The flag does **not** modify `effects[4]`, `material`, `material_strength`, theme, style, navigation, system slots, groups, shortcuts, folders or app data. Existing controls still edit their configured settings normally; while overridden, their glass/material changes become visible when the override is disabled.
- Toggling does not call `emit_layout()`/`save_screen_volume()` and does not emit HOME4. Other explicit actions, such as theme changes, retain their existing save/report semantics; this is not a global write blocker.
- Turning it off restores rendering from the current configured values, not a separately captured snapshot. The previous destructive appearance-panel action that zeroed effects/material is replaced by this reversible override.
- Home, panel close and application Close do not reset this shell-level flag. They retain their existing application/session semantics. A new guest boot starts with the flag off, even with a saved MEILUI01 volume.
- `adaptive` diagnostics report `panel-effects: reduced=0|1 persistence=absent`. This private line is not a public ABI, authenticated protocol or persistent layout field.

## Boundaries

HOME4, MEILUI01, generated layout schema, Builder's literal 57 guest-input paths and `volume.h` remain unchanged. No new header/build dependency is introduced. Existing framebuffer geometry assumptions remain private to the portrait shell, not an untrusted rendering API.

There is no measured latency, RAM, battery, thermal or accessibility qualification. The implementation skips a specific rendering path; that fact does not establish device energy savings or Lite qualification. No native solar-time/place provider, persistent guest icon import, app-data storage, new process/authority enforcement or hardware support is supplied by this setting.

## Tests and recovery

- `test_reduced_effects_host.py --out NEW_DIR --reference-panels PRE_CHANGE_PANELS`: strict Clang ASan/UBSan, extracted actual `glass`/rectangle/mix/action/settings bodies; drawing helpers outside the tested bodies are explicit stubs. Independent consecutive toggles per route, no save/config loss, full panel pixels/canaries/unchanged scratch and comparison against the pre-change renderer.
- `test_reduced_effects_input.py ELF CONFIG --out NEW_DIR [--without-volume]`: headless QMP on new private disks/processes, three styles, both toggles, opaque panel captures, group/folder routes, nine style/navigation combinations with Home/Close semantics, no toggle HOME4/disk writes and separate-process cold-boot default.
- Final evidence and limitations: [reduced-panel-effects stage](../../../evidence/reduced-panel-effects-2026-12-09/README.md).

Always use new output directories. Never re-run the frozen one-shot evidence runners, overwrite canonical build artifacts, or restore `before/` over later user work. Disabling the flag or cold boot needs no disk rollback; source rollback, if ever requested, must first compare current files against the stage hashes and restore only the agreed changes.
