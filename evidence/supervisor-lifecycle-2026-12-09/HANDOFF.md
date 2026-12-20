# Supervisor lifecycle handoff

## Frozen acceptance

Final host `run-v2/result.json` PASS; `run-v1` preserved PASS. Contract: `system/virt-armv7/experiments/supervisor/README.md`; executable input copies and hashes are within each run. Implementation header SHA-256: `3c8d537d80e6a5de8c2a9e4b3f4c4b6b2e2a55e5d50c05775d6e121b51f8a737`. Final directed C SHA-256: `2f0e38fbdc15b215c28c317d4f48f1a723cb11dfa7f402d590cd1e11cbe15eeb`.

Per run: strict host ASan/UBSan, two 100000-step control-plane corpora each repeated, 390 snapshots/seed, all nine operations success/denial, 8/8 targeted mutants. Directed IPC composition/allocation cleanup/generation/time/recovery; ARMv7 compile-only. LSan disabled; no independent review, no ARM runtime, no real processes or enforcement.

## Readback and recovery boundaries

Do not rerun `start.py` or `finalize.py`, overwrite runs, or modify earlier frozen sources/evidence. `final-verification.json` inventories all tracked sources and recursive evidence; `roundtrip-verification.json` records manifest readback. `before/` contains 284 baseline files, not a full-machine/application rollback. Installed and production inventories are byte-only and do not certify GUI rollback. Never open frozen/production SQLite for analysis; use disposable writable clones if authorized and needed.

The seven declared baseline edits are PROJECT_STATUS, MASTER_ROADMAP, UNFINISHED_TASKS, OS-BUILDER/ROADMAP, OS-BUILDER/CHANGELOG, and append-only WORKLOG/DAILY_PROGRESS. Six new experiment files: header, directed C, Python runner, mutation runner, compile probe, README. No canonical ELF, runtime, Builder input/package, installed app, shortcut, production profile or earlier authority/IPC source replacement.

## Continue safely

1. Verify final manifest/readback and exact protected inventories without GUI relaunch or SQLite opens.
2. Keep U-12/U-13/U-14/U-18 BLOCKED: model PASS does not adopt an architecture or authorize service integration. Retain all U-01…U-46 and A/D requirements; Mind last NOT_STARTED.
3. Inspect the existing private early allocator release path, checkpoint its exact runtime inputs, then implement bounded release-time wipe tests in a fresh evidence stage. Prove full-page wipe, denied-release byte preservation, reservation/canary safety and double-free handling on host; use separate QEMU build/output for runtime regression, without replacing canonical ELF.
4. Continue only local reversible work. Installed/shortcut replacement, risking user data, hardware/RF, publication, purchases and architecture adoption require their respective gates. Preserve old failed runs; new tests need new output directories.
