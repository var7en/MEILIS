# Offline source-input inventory · 2026-12-09

**Bounded PASS:** developer-only read-only byte inventory of the existing literal Builder source list. Not a repository, hardware matcher, signed package verifier or compatibility/licence assessment.

- Final [host-v3 result](host-v3/result.json): **57 indexed inputs, 43 tests × 2, deterministic CLI snapshots, explicit local pin MATCH, 8/8 assertion mutants**.
- [Plan](PLAN.md), [audit and retained test failures](AUDIT.md), [helper contract/usage/exclusions](../../OS-BUILDER/docs/OFFLINE_INPUT_INVENTORY.md), [handoff](HANDOFF.md).
- Baseline: task-cleanup final manifest `889aadaac969aa7e58feac646da7a64dcbf69fd6cef424a9c904a8f1fe8cf60a`, 295 source hashes. One-shot [checkpoint](checkpoint.json) captured prior bytes before implementation. Installed/production only raw hash inventory, no SQLite opens/GUI.
- Added helper/tests/contract; existing build.rs list, runtime, Rust capabilities, frontend, canonical ELF, installed Builder/shortcut and as-built Preview unchanged. No downloads/install/publication/commit/push/ADB/RF/hardware.
- U-34 IN_PROGRESS for this prerequisite only; U-35 repository/resolver/network NOT_STARTED. U-12/U-13/U-14/U-18 BLOCKED. Mind last/NOT_STARTED. No independent reviewer, new QEMU/package/device result or claim of full backlog completion.

## Evidence layout and replay

`host-v1`/`host-v2` preserve failed test-development runs. Final `host-v3/source-inputs` captures exact tool/index/input/test bytes; `commands.json`, stdout/stderr, local snapshot, all mutants/results and `hashes.json` retain the checks. Do not overwrite these directories or rerun one-shot `start.py`/`accept_host.py`/`finalize.py` here.

For a fresh local check, run from trusted quiescent MEILIS root:

```bash
python3 -B OS-BUILDER/tests/test_offline_input_inventory.py
python3 -B OS-BUILDER/scripts/offline_input_inventory.py --root "$PWD" snapshot
```

These commands do not save output automatically; use a separately chosen fresh destination if wanted. Only `check` with an explicitly selected baseline and independently recorded local pin compares identity. See the contract; a local pin is not publisher authenticity.

Final preservation/readback: [manifest](final-verification.json), [separate readback](roundtrip-verification.json). All prior frozen evidence is immutable. Project logs are append-only; changed status docs preserve historical entries.
