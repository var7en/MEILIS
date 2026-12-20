# Handoff · Managed manifest guards

## Result and tested source

Bounded U-36 source PASS, not installed-package/all-projects acceptance: only runtime change is `OS-BUILDER/src-tauri/src/project_manager/mod.rs`; added `manifest_tests.rs` and `OS-BUILDER/docs/PROJECT_MANIFESTS.md`. Existing manifest v1/SQLite v2/config.toml unchanged; bounded loader before managed open log/update files/delete staging; open reuses parsed value. Existing path/ID/name/unknown-field behavior preserved.

Baseline actual copied crate 6 assertion failures/8 passed; final expanded 43 passed/1 ignored ×3, 16 new tests, 12 compiled assertion mutants and production-lib offline check PASS. Ignored real_projects remains NOT RUN here. Current guest code/canonical ELF unchanged from frozen U-08; host tests do not establish a new QEMU/device result. [Audit](AUDIT.md), [acceptance](host-final-v2/acceptance.json), [manifest](final-verification.json), [readback](roundtrip-verification.json).

## Recovery and safety

Do not rerun one-shot runners or modify `source-inputs`/prior frozen evidence. Working copies and new Cargo target/temp are disposable but must not be confused with source evidence. No automatic restore over later user changes. The loader writes nothing to recover rejected files: unsupported versions and oversized documents remain on disk for a separately designed copy/migration, never a silent downgrade/truncation. Raw protected inventories only; production/frozen SQLite never opened. Installed Builder/shortcut/as-built Preview/canonical ELF not replaced.

No independent review; failed child lookup is not review. Existing formatter absent, no install attempted. Trusted quiescent filesystem scope only: no hostile-FS race/hard-link/FIFO/concurrent-edit/crash-atomicity/durability guarantee, no universal guard for screen/build/generated snapshot commands. U-36 IN_PROGRESS, all storage/process/authority/hardware gates intact and optional Mind last.

## Next safe work

Audit remaining local parsing/ownership prerequisites rather than adding uncontracted guest persistence. In particular, inspect existing Builder screen/snapshot/version boundaries and their public entry points using only source and synthetic fixtures; identify a concrete failing assertion before making another runtime change. Separate managed manifest JSON from generated `virtual-armv7/project.json` screen snapshots. Do not broaden this 64 KiB guard into screen/art/import data without compatibility and bound analysis. Do not infer a general backup/restore or storage transaction design from this PASS.

U-07 guest icon import/U-11 organizer/U-40 unfinished games remain storage-dependent; U-12/U-13/U-14/U-18 BLOCKED. Physical/AppKit/package acceptance still separate. If no justified reversible defect is found, record that limit rather than pretending the U-01…U-46 backlog is finished.
