# Managed project manifest guards · 2026-12-09

**Bounded source-only U-36 PASS.** Existing managed Builder project manifests are loaded with a 64 KiB bound and supported schemaVersion=1 before open logging, update writes or confirmed deletion staging. Parsed manifest is reused by open, removing its second unbounded read. Format/SQLite v2/config.toml and installed package remain unchanged.

## Acceptance

- Baseline actual copied crate: **6 assertion failures reproduced** (unknown version and oversized open/update/delete); 8 other tests passed. [Output](host-baseline-v1/stdout).
- Final expanded actual copied crate: **43 passed + 1 explicitly ignored ×3**, 16 new tests; previous CRUD/importer/config/SQLite migration suites retained. [Acceptance](host-final-v2/acceptance.json).
- **12/12 compiled assertion mutants detected**; source restored and final full suite repeated. Production-config offline library check PASS.
- Short-read/error/consumed-byte probes, exact limit/one byte over/1 MiB, malformed UTF-8/JSON/versions/IDs/static paths, maximum writer metadata/Unicode/unknown-field compatibility. Rejected synthetic projects and in-memory SQLite rows/schema/version/sequence/log/cascade fixtures unchanged.
- [Preservation manifest](final-verification.json) and [disk readback](roundtrip-verification.json): required freeze checks, including baseline paths plus additions, 16 prior frozen stages, protected raw inventories/canonical ELF, append-only logs and all 46 stable task IDs.

[Private contract](../../OS-BUILDER/docs/PROJECT_MANIFESTS.md), [plan](PLAN.md), [audit](AUDIT.md), [handoff](HANDOFF.md). `host-final-v1` retains the earlier 41-pass/1-ignored version before reader probes were added. Baseline-only test template `manifest_tests.rs` is deliberately earlier than the final source test module.

## Boundaries

Not a guest storage API/migration, signature, hostile-filesystem race defense, complete transaction/durability solution, all Builder-operation guard, package/physical/device qualification or completed U-36. Unknown JSON fields stay accepted; normal update still rewrites defined fields as before. No independent review obtained, and no installed toolchain formatter available; no dependency/component installed.

No production/frozen SQLite open, GUI/app launch, network/download/install, published ELF/package replacement, commit/push or hardware/RF action. U-08 evidence is immutable; this stage records the correction that previous update/delete already deserialized the manifest through safe_project_dir, but without a version/size guard. A-03/A-04/D-01…D-12 intact, D-02 deferred and Mind last. The whole backlog is not complete.

Frozen one-shot runners must not be rerun. Rejected files remain unchanged: do not manually downgrade schemaVersion or truncate content. Future recovery/import/backup work needs its own scoped contract and new fixtures.
