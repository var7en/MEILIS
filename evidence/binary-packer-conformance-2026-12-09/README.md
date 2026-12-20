# U-42 · binary packer conformance evidence

Test-only [coverage/limits](../../OS-BUILDER/docs/BINARY_PACKER_TESTS.md) and [reusable suite](../../system/virt-armv7/test_binary_packers.py). No production defect reproduced; no production patch.

- [Plan](PLAN.md), [checkpoint](checkpoint.json), [321-path baseline](baseline.json): frozen ELF predecessor/source hashes and protected raw production56/installed5/canonical preserved before work.
- [Host](host-v1/result.json):24 tests×3,512 generated MINI+256 MEILFS01 fixtures/run. Copies of exact production writers and test with source hashes/commands/raw stdout/stderr; private TMPDIR empty after runs.
- [Mutants](mutations-v1/result.json), [records](mutations-v1/records.json): eight unique syntax-valid writer variants detected by unittest assertions, not syntax/import errors. MINI count/alignment/offset/total size, MEILFS01 data CRC/directory CRC/first sector/exclusive CLI output. Full raw outputs retained.
- Independent oracle validates serialized fields/payload bytes/padding and CRCs, not round-trip through a production decoder; real pack_disk CLI uses disposable files only. Counts, names, text alphabet, byte limits, BSS-independent executable byte alignment, valid maxima, symlinks/directories, source data/mode/mtime preservation tested.
- [Audit](AUDIT.md), [handoff](HANDOFF.md), [final manifest](final-verification.json), [separate-process readback](roundtrip-verification.json).323 final source/doc paths,26 frozen predecessor stages, append-only logs and protected inventories.

No guest/format/packer/index/runtime/Cargo wiring changes, new QEMU/Builder/package/physical qualification, SQLite opens, GUI/network/install/device/RF/publication/commit/push. Not arbitrary image reader validation, writable app storage, crash/hostile-FS security, trust/provenance/license/ABI or physical device acceptance. Independent review unavailable. U-42 IN_PROGRESS/all46 IDs/gates/Mind-last retained; no frozen one-shot runner replay.
