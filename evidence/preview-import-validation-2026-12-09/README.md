# Existing preview import validation · 2026-12-09

**Bounded source-only PASS.** Hardened the existing Rust host HOME2/3/4 importer, no new schema or guest output format.

- Baseline copied actual crate: **6 passed / 3 failed** (strict bool tokens, bare/truncated latest record, unknown numeric version fallback). Only the test-module binding/new tests were added for reproduction; the importer body was still the prior version.
- Final copied actual crate: **27 passed / 1 ignored, three full runs**, including **13 new tests / 50,000 deterministic parser inputs per full run** and existing project/storage/migration tests. **8/8 compiled assertion mutants** detected. [Acceptance](host-final-v1/acceptance.json).
- Strict ASCII boolean parsing, fail on latest unsupported numeric HOME tag or incomplete known tag, bounded 2,000,001-byte read/reject above 2,000,000, existing Screen validation and explicit transactional compare-and-import preserved.
- [Plan](PLAN.md), [audit](AUDIT.md), [contract/limits](../../OS-BUILDER/docs/PREVIEW_LAYOUT_IMPORT.md), [handoff](HANDOFF.md).
- Fresh 298-source [checkpoint](checkpoint.json) from prior offline-inventory final manifest `1d593f26814e8e6a0d2b6c3968a9b6910a041bc44693aed11148872544bbd2bd`. Prior evidence immutable, protected installed/production paths only raw-hashed; no SQLite opens or app launches.

## What this does not establish

Trusted local managed log path, not signed/hostile-file-safe protocol or atomic filesystem snapshot. No new GUI/QEMU/package/device result, independent reviewer, build-cache hermeticity, guest storage/permissions/lifecycle feature or full U-36 completion. All process/storage/authority/hardware gates and Mind-last remain. Canonical ELF/build.rs list/runtime/native/installed Builder/shortcut/as-built Preview/production unchanged. No network/download/install/publish/commit/push/ADB/RF.

## Evidence / replay

`host-baseline/` retains failing tests. `host-final-v1/` retains input hashes, source-inputs, command/environment, stdout/stderr, exact mutant Rust files and mutation/restored-run logs. The 372 captured local input files include the 298 baseline paths, new test, existing icon assets and frontend dist; **not** all cached Rust dependencies, which are selected by Cargo.lock in offline mode. Cargo build scripts execute normally on the writable copy; no application/ignored guest workflow is executed. `work/`, `temp/` and stage `cargo-target/` are disposable writable outputs, excluded from the frozen evidence closure. Exact source-inputs and logs/results are included. Toolchain versions are in [host-environment](host-environment.json).

Do not rerun `start.py`, `run_host.py`, `accept_host.py` or finalizer into existing outputs. To run the new tests in a fresh trusted source copy with cached dependencies and a separate target/temp directory, from its `OS-BUILDER/src-tauri`:

```bash
"$HOME/.cargo/bin/cargo" test --locked --offline --lib import_tests -- --test-threads=1
```

Do not enable ignored `real_projects` unless intentionally conducting a separate guest workflow campaign. Current host tests include disposable file writes and in-memory SQLite, not just parsing.

[Final preservation manifest](final-verification.json), [separate readback](roundtrip-verification.json).
